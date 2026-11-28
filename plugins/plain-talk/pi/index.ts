import { existsSync, mkdirSync, readFileSync, realpathSync, writeFileSync } from "node:fs";
import { homedir } from "node:os";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(realpathSync(fileURLToPath(import.meta.url)));
const rules = readFileSync(resolve(here, "../rules/AGENTS.md"), "utf8").trim();
const STATUS_KEY = "plain-talk";

function stateFilePath(): string {
  return (
    process.env.PLAIN_TALK_STATE_FILE ||
    join(homedir(), ".config", "plain-talk", "mode")
  );
}

function getMode(): "on" | "off" {
  const path = stateFilePath();
  if (!existsSync(path)) return "on";
  return readFileSync(path, "utf8").trim().toLowerCase() === "off" ? "off" : "on";
}

function setMode(mode: "on" | "off"): void {
  const path = stateFilePath();
  mkdirSync(dirname(path), { recursive: true });
  writeFileSync(path, `${mode}\n`, "utf8");
}

type PiUI = {
  setStatus?: (key: string, text: string) => void;
  notify?: (message: string, level?: string) => void;
  theme?: { fg?: (color: string, text: string) => string };
};

type PiContext = {
  ui?: PiUI;
};

type BeforeAgentStartEvent = {
  systemPrompt?: string;
  systemPromptOptions?: {
    sections?: Record<string, string>;
  };
};

type PiExtensionAPI = {
  on: (
    event: string,
    handler: (event: BeforeAgentStartEvent, ctx?: PiContext) => unknown,
  ) => void;
  registerCommand?: (
    name: string,
    spec: {
      description: string;
      handler: (args: string, ctx?: PiContext) => unknown;
    },
  ) => void;
};

function renderStatus(ctx?: PiContext, mode: "on" | "off" = getMode()): void {
  if (!ctx?.ui?.setStatus) return;
  const label = `plain-talk: ${mode}`;
  const fg = ctx.ui.theme?.fg;
  const text = fg ? fg(mode === "on" ? "success" : "muted", label) : label;
  ctx.ui.setStatus(STATUS_KEY, text);
}

export default function plainTalk(pi: PiExtensionAPI) {
  pi.on("session_start", (_event, ctx) => {
    renderStatus(ctx);
  });

  pi.on("before_agent_start", (event, ctx) => {
    const mode = getMode();
    renderStatus(ctx, mode);
    if (mode === "off") return;
    if (event?.systemPromptOptions?.sections) {
      event.systemPromptOptions.sections.plain_talk = rules;
      return;
    }
    if (typeof event?.systemPrompt === "string") {
      return { systemPrompt: `${event.systemPrompt}\n\n${rules}` };
    }
  });

  pi.registerCommand?.("plain-talk", {
    description: "Toggle plain-talk rules (on | off | toggle | status)",
    handler: (rawArgs, ctx) => {
      const arg = (rawArgs || "").trim().toLowerCase();
      if (!arg || arg === "status") {
        const mode = getMode();
        renderStatus(ctx, mode);
        ctx?.ui?.notify?.(`plain-talk: ${mode}`, "info");
        return;
      }
      if (arg === "on" || arg === "off") {
        setMode(arg);
        renderStatus(ctx, arg);
        ctx?.ui?.notify?.(`plain-talk: ${arg}`, "info");
        return;
      }
      if (arg === "toggle") {
        const next = getMode() === "on" ? "off" : "on";
        setMode(next);
        renderStatus(ctx, next);
        ctx?.ui?.notify?.(`plain-talk: ${next}`, "info");
        return;
      }
      ctx?.ui?.notify?.("Usage: /plain-talk [on|off|toggle|status]", "warning");
    },
  });
}
