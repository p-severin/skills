import { execFile } from "node:child_process";
import { readFileSync, realpathSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(realpathSync(fileURLToPath(import.meta.url)));
const rules = readFileSync(resolve(here, "../rules/AGENTS.md"), "utf8").trim();
const reminder = readFileSync(resolve(here, "../scripts/reminder.txt"), "utf8").trim();
const lengthCheck = resolve(here, "../scripts/length_check.py");
const STATUS_KEY = "plain-talk";

type PiUI = {
  setStatus?: (key: string, text: string) => void;
  notify?: (message: string, level?: string) => void;
  theme?: { fg?: (color: string, text: string) => string };
};

type PiContext = {
  ui?: PiUI;
  mode?: "tui" | "rpc" | "json" | "print";
  sessionManager?: { getBranch: () => SessionEntry[] };
};

type SessionEntry = {
  type: string;
  message?: {
    role: string;
    stopReason?: string;
    content?: string | { type: string; text?: string }[];
  };
};

type PiEvent = {
  entries?: unknown[];
  continue?: boolean;
  messageType?: "user" | "custom";
  systemPrompt?: string;
  systemPromptOptions?: {
    sections?: Record<string, string>;
  };
};

type PiExtensionAPI = {
  on: (
    event: string,
    handler: (event: PiEvent, ctx?: PiContext) => unknown,
  ) => void;
  registerCommand?: (
    name: string,
    spec: {
      description: string;
      handler: (args: string, ctx?: PiContext) => unknown;
    },
  ) => void;
};

function renderStatus(ctx: PiContext | undefined, mode: "on" | "off"): void {
  if (!ctx?.ui?.setStatus) return;
  const label = `plain-talk: ${mode}`;
  const text =
    ctx.ui.theme?.fg?.(mode === "on" ? "success" : "muted", label) ?? label;
  ctx.ui.setStatus(STATUS_KEY, text);
}

function lastAnswer(ctx: PiContext): string {
  const last = ctx.sessionManager
    ?.getBranch()
    .filter((entry) => entry.type === "message")
    .at(-1)?.message;
  if (last?.role !== "assistant" || last.stopReason !== "stop") return "";
  if (typeof last.content === "string") return last.content;
  return (last.content ?? [])
    .map((part) => (part.type === "text" ? (part.text ?? "") : ""))
    .join("\n");
}

// Claude Code and Codex run the same script as a Stop hook. An error means no objection.
function reviewLength(text: string): Promise<string | undefined> {
  return new Promise((done) => {
    try {
      const child = execFile("python3", [lengthCheck], { timeout: 10_000 }, (error, stdout) => {
        if (error) return done(undefined);
        try {
          done(JSON.parse(stdout).reason);
        } catch {
          done(undefined);
        }
      });
      child.stdin?.on("error", () => {});
      child.stdin?.end(JSON.stringify({ last_assistant_message: text }));
    } catch {
      done(undefined);
    }
  });
}

export default function plainTalk(pi: PiExtensionAPI) {
  let mode: "on" | "off" = "on";
  let askedToShorten = false;

  pi.on("session_start", (_event, ctx) => {
    mode = "on";
    renderStatus(ctx, mode);
  });

  pi.on("before_agent_start", (event, ctx) => {
    renderStatus(ctx, mode);
    // Outside the terminal UI, a script or parent agent reads the answer and needs it uncut.
    if (mode === "off" || (ctx?.mode && ctx.mode !== "tui")) return;
    // Extensions can start runs too. Remind only after a message from the user.
    const message =
      event?.messageType === "custom"
        ? undefined
        : { customType: "plain-talk", content: reminder, display: false };
    if (event?.systemPromptOptions?.sections) {
      event.systemPromptOptions.sections.plain_talk = rules;
      return { message };
    }
    if (typeof event?.systemPrompt === "string") {
      return { message, systemPrompt: `${event.systemPrompt}\n\n${rules}` };
    }
  });

  pi.on("agent_before_settle", async (event, ctx) => {
    // Outside the terminal UI, a script or a parent agent reads the answer and needs all of it.
    if (mode === "off" || askedToShorten || event.continue || ctx?.mode !== "tui") return;
    const text = lastAnswer(ctx);
    const reason = text && (await reviewLength(text));
    if (!reason) return;
    askedToShorten = true;
    return {
      entries: [
        ...(event.entries ?? []),
        { type: "custom_message", customType: "plain-talk", content: reason, display: false },
      ],
      continue: true,
    };
  });

  pi.on("agent_settled", () => {
    askedToShorten = false;
  });

  pi.registerCommand?.("plain-talk", {
    description: "Toggle plain-talk rules for this session (on | off | toggle | status)",
    handler: (rawArgs, ctx) => {
      const arg = (rawArgs || "").trim().toLowerCase();
      if (!arg || arg === "status") {
        renderStatus(ctx, mode);
        ctx?.ui?.notify?.(`plain-talk: ${mode}`, "info");
        return;
      }
      if (arg === "on" || arg === "off") {
        mode = arg;
        renderStatus(ctx, mode);
        ctx?.ui?.notify?.(`plain-talk: ${mode}`, "info");
        return;
      }
      if (arg === "toggle") {
        mode = mode === "on" ? "off" : "on";
        renderStatus(ctx, mode);
        ctx?.ui?.notify?.(`plain-talk: ${mode}`, "info");
        return;
      }
      ctx?.ui?.notify?.("Usage: /plain-talk [on|off|toggle|status]", "warning");
    },
  });
}
