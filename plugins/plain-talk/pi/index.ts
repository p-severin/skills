import { readFileSync, realpathSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(realpathSync(fileURLToPath(import.meta.url)));
const rules = readFileSync(resolve(here, "../rules/AGENTS.md"), "utf8").trim();

type BeforeAgentStartEvent = {
  systemPrompt?: string;
  systemPromptOptions?: {
    sections?: Record<string, string>;
  };
};

type PiExtensionAPI = {
  on: (
    event: string,
    handler: (event: BeforeAgentStartEvent) => unknown,
  ) => void;
};

export default function plainTalk(pi: PiExtensionAPI) {
  pi.on("before_agent_start", (event) => {
    if (event?.systemPromptOptions?.sections) {
      event.systemPromptOptions.sections.plain_talk = rules;
      return;
    }
    if (typeof event?.systemPrompt === "string") {
      return { systemPrompt: `${event.systemPrompt}\n\n${rules}` };
    }
  });
}
