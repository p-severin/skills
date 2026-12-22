import { readFileSync, realpathSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(realpathSync(fileURLToPath(import.meta.url)));
const rules = readFileSync(resolve(here, "../rules/AGENTS.md"), "utf8").trim();
const reminder = readFileSync(resolve(here, "../scripts/reminder.txt"), "utf8").trim();
const STATUS_KEY = "plain-talk";

type PiUI = {
  setStatus?: (key: string, text: string) => void;
  notify?: (message: string, level?: string) => void;
  theme?: { fg?: (color: string, text: string) => string };
};

type PiContext = {
  ui?: PiUI;
};

type BeforeAgentStartEvent = {
  messageType?: "user" | "custom";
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

function renderStatus(ctx: PiContext | undefined, mode: "on" | "off"): void {
  if (!ctx?.ui?.setStatus) return;
  const label = `plain-talk: ${mode}`;
  const text =
    ctx.ui.theme?.fg?.(mode === "on" ? "success" : "muted", label) ?? label;
  ctx.ui.setStatus(STATUS_KEY, text);
}

export default function plainTalk(pi: PiExtensionAPI) {
  let mode: "on" | "off" = "on";

  pi.on("session_start", (_event, ctx) => {
    mode = "on";
    renderStatus(ctx, mode);
  });

  pi.on("before_agent_start", (event, ctx) => {
    renderStatus(ctx, mode);
    if (mode === "off") return;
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
