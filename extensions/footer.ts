// A one-line footer: folder, branch, model, effort, context and subscription
// limit. Colour grows with how hard the model thinks and how full things are.
import { stripVTControlCharacters } from "node:util";
import {
  type ExtensionAPI,
  type ExtensionContext,
  SettingsManager,
} from "@earendil-works/pi-coding-agent";
import { truncateToWidth, visibleWidth } from "@earendil-works/pi-tui";

type Theme = ExtensionContext["ui"]["theme"];
type Quota = { used: number; resetsAt?: string };
type Window = {
  kind: string;
  percentRemaining?: number;
  resetsAt?: string;
};

// Pi provider -> quota-axi provider. Only subscription logins have a limit.
const QUOTA_PROVIDER: Record<string, string> = {
  anthropic: "claude",
  "openai-codex": "codex",
  openai: "codex",
  xai: "grok",
  "kimi-coding": "kimi",
  cursor: "cursor",
};
const LIMIT_WINDOWS = new Set(["session", "weekly", "monthly"]);
const QUOTA_MAX_AGE_MS = 120_000;
// Pi's built-in safety buffer. Only a larger reserve is a limit you chose.
const DEFAULT_RESERVE = 16_384;
const EFFORT_STRENGTH: Record<string, number> = {
  off: 0,
  minimal: 0.2,
  low: 0.35,
  medium: 0.6,
  high: 0.85,
  xhigh: 1,
  max: 1,
};

function parseQuota(json: string, provider: string): Quota | undefined {
  const found = JSON.parse(json).providers?.find(
    (p: { provider: string }) => p.provider === provider,
  );
  const windows: Window[] = (found?.windows ?? []).filter(
    (w: Window) =>
      LIMIT_WINDOWS.has(w.kind) && typeof w.percentRemaining === "number",
  );
  const tightest = windows.sort(
    (a, b) => a.percentRemaining! - b.percentRemaining!,
  )[0];
  const overall = found?.quotaSemantics?.effectiveAvailability?.find(
    (e: { scope: string }) => e.scope.startsWith("all"),
  );
  const left = overall?.effectivePercentRemaining ?? tightest?.percentRemaining;
  return typeof left === "number"
    ? { used: 100 - left, resetsAt: tightest?.resetsAt }
    : undefined;
}

function until(iso?: string): string {
  const minutes = Math.round((Date.parse(iso ?? "") - Date.now()) / 60_000);
  if (!(minutes > 0)) return "";
  if (minutes < 60) return `${minutes}m`;
  if (minutes >= 48 * 60) return `${Math.round(minutes / 1440)}d`;
  const rest = minutes % 60;
  return `${Math.floor(minutes / 60)}h${rest ? `${rest}m` : ""}`;
}

// Hide only known routine messages. Pi supplies styled text, not severity.
function routineStatus(key: string, text: string): boolean {
  const label = stripVTControlCharacters(text).trim();
  switch (key) {
    case "plain-talk":
      return label === "plain-talk: on";
    case "codex-fast-mode":
      return label === "⚡ fast" || label === "⚡ fast (inactive)";
    case "pi-lens-lsp":
      return /^(?:LSP Inactive|LSP ✓|LSP Active: [\w., +#-]+)$/.test(label);
    default:
      return false;
  }
}

function short(tokens: number): string {
  if (tokens < 1000) return `${tokens}`;
  if (tokens < 1_000_000) return `${Math.round(tokens / 1000)}k`;
  return `${Number((tokens / 1_000_000).toFixed(1))}M`;
}

/** Context and limit share one scale: the fuller, the louder. */
function heat(t: Theme, used: number | null, text: string): string {
  if (used === null || used < 50) return t.fg("muted", text);
  if (used < 70) return t.fg("text", text);
  if (used < 90) return t.fg("warning", text);
  return t.fg("error", `${text} !!`);
}

/** One hue, from grey to the full accent as the effort rises. */
function effort(t: Theme, level: string): string {
  const strength = EFFORT_STRENGTH[level];
  if (strength === undefined) return t.fg("muted", level);
  const rgb = (ansi: string) =>
    ansi
      .match(/38;2;(\d+);(\d+);(\d+)/)
      ?.slice(1)
      .map(Number);
  const from = rgb(t.getFgAnsi("muted"));
  const to = rgb(t.getFgAnsi("accent"));
  let coloured: string;
  if (from && to) {
    const mix = from.map((c, i) => Math.round(c + (to[i] - c) * strength));
    coloured = `\x1b[38;2;${mix.join(";")}m${level}\x1b[39m`;
  } else {
    // 256-colour themes cannot blend.
    coloured = t.fg(strength >= 0.6 ? "accent" : "muted", level);
  }
  return strength >= 1 ? t.bold(coloured) : coloured;
}

/** Keep the END of a long path or branch: that part tells them apart. */
function tail(value: string, max: number): string {
  return value.length <= max
    ? value
    : `…${value.slice(value.length - max + 1)}`;
}

export default function footer(pi: ExtensionAPI) {
  let session = 0;
  let timer: ReturnType<typeof setInterval> | undefined;
  let redraw = () => {};
  let dirty = 0;
  let reserve = 0;
  const quotas = new Map<string, { at: number; quota?: Quota }>();

  function quotaProvider(ctx: ExtensionContext): string | undefined {
    const model = ctx.model;
    if (!model || !ctx.modelRegistry.isUsingOAuth(model)) return undefined;
    return QUOTA_PROVIDER[model.provider];
  }

  function readReserve(ctx: ExtensionContext) {
    const compaction = SettingsManager.create(ctx.cwd, undefined, {
      projectTrusted: ctx.isProjectTrusted(),
    }).getCompactionSettings(ctx.model);
    reserve =
      compaction.enabled && compaction.reserveTokens > DEFAULT_RESERVE
        ? compaction.reserveTokens
        : 0;
  }

  async function refreshGit(cwd: string, started: number) {
    const git = await pi.exec(
      "git",
      ["--no-optional-locks", "status", "--porcelain"],
      { cwd, timeout: 5000 },
    );
    if (started !== session) return;
    dirty = git.code === 0 ? git.stdout.split("\n").filter(Boolean).length : 0;
    redraw();
  }

  async function refreshQuota(provider: string, started: number) {
    const cached = quotas.get(provider);
    if (cached && Date.now() - cached.at < QUOTA_MAX_AGE_MS) return;
    quotas.set(provider, { at: Date.now(), quota: cached?.quota });
    try {
      const result = await pi.exec(
        "quota-axi",
        ["--provider", provider, "--json", "--no-credential-refresh"],
        { timeout: 30_000 },
      );
      const quota = parseQuota(result.stdout, provider);
      quotas.set(provider, { at: Date.now(), quota });
      if (started === session) redraw();
    } catch {
      // quota-axi is missing or printed something else: the footer shows cost.
    }
  }

  function refresh(ctx: ExtensionContext) {
    readReserve(ctx);
    const provider = quotaProvider(ctx);
    if (provider) void refreshQuota(provider, session);
    void refreshGit(ctx.cwd, session);
    redraw();
  }

  function place(
    ctx: ExtensionContext,
    t: Theme,
    branch: string | null,
    width: number,
  ): string {
    const home = process.env.HOME;
    const cwd =
      home && ctx.cwd.startsWith(home)
        ? `~${ctx.cwd.slice(home.length)}`
        : ctx.cwd;
    let out = t.fg("text", tail(cwd, Math.max(16, Math.floor(width * 0.3))));
    if (branch) {
      const room = Math.max(12, Math.floor(width * 0.22));
      out += t.fg("muted", `  ${tail(branch, room)}`);
      if (dirty > 0) out += t.fg("warning", ` ±${dirty}`);
    }
    return out;
  }

  function status(ctx: ExtensionContext, t: Theme, width: number): string {
    const provider = quotaProvider(ctx);
    const quota = provider ? quotas.get(provider)?.quota : undefined;

    const usage = ctx.getContextUsage();
    const window = usage?.contextWindow ?? ctx.model?.contextWindow ?? 0;
    const limit = window - reserve;
    const tokens = usage?.tokens ?? null;
    const filled =
      tokens === null || limit <= 0 ? null : (tokens / limit) * 100;
    const context =
      tokens === null || filled === null
        ? `ctx ?/${short(limit)}`
        : `ctx ${short(tokens)}/${short(limit)} (${Math.round(filled)}%)`;

    let spent: string;
    if (quota) {
      const reset = quota.used >= 70 ? until(quota.resetsAt) : "";
      const text = `limit ${Math.round(quota.used)}%`;
      spent = heat(t, quota.used, reset ? `${text} · reset ${reset}` : text);
    } else {
      let cost = 0;
      for (const e of ctx.sessionManager.getEntries()) {
        if (e.type === "message" && e.message.role === "assistant")
          cost += e.message.usage.cost.total;
      }
      spent = t.fg("muted", `cost $${cost.toFixed(2)}`);
    }

    const name = (ctx.model?.id ?? "no model")
      .replace(/^claude-/, "")
      .replace(/-(\d+)-(\d+)(?=$|-)/, " $1.$2");
    const model =
      t.fg("text", name) +
      (ctx.model?.reasoning ? ` ${effort(t, pi.getThinkingLevel())}` : "");

    const numbers = [heat(t, filled, context), spent];
    const dot = t.fg("muted", " · ");
    const full = [model, ...numbers].join(dot);
    // In a narrow terminal the model name gives way before the numbers do.
    const minLeft = Math.min(20, Math.floor(width / 4));
    return visibleWidth(full) <= width - minLeft ? full : numbers.join(dot);
  }

  pi.on("session_start", (_event, ctx) => {
    clearInterval(timer);
    session++;
    if (ctx.mode !== "tui") return;

    ctx.ui.setFooter((tui, theme, data) => {
      redraw = () => tui.requestRender();
      return {
        dispose: data.onBranchChange(() => void refreshGit(ctx.cwd, session)),
        invalidate() {},
        render(width: number): string[] {
          const right = status(ctx, theme, width);
          const room = width - visibleWidth(right) - 2;
          let line = truncateToWidth(right, width, "…");
          if (room >= 8) {
            const branch = data.getGitBranch();
            const left = truncateToWidth(
              place(ctx, theme, branch, width),
              room,
              "…",
            );
            const gap = width - visibleWidth(left) - visibleWidth(right);
            line = left + " ".repeat(Math.max(2, gap)) + right;
          }
          const others = [...data.getExtensionStatuses()]
            .filter(([key, text]) => !routineStatus(key, text))
            .sort(([a], [b]) => a.localeCompare(b))
            .map(([, text]) => text.replace(/\s+/g, " ").trim())
            .join("  ");
          return others
            ? [line, truncateToWidth(others, width, theme.fg("muted", "…"))]
            : [line];
        },
      };
    });

    refresh(ctx);
    timer = setInterval(() => refresh(ctx), 300_000);
    timer.unref();
  });
  pi.on("model_select", (_event, ctx) => {
    if (ctx.mode === "tui") refresh(ctx);
  });
  pi.on("turn_end", (_event, ctx) => {
    if (ctx.mode === "tui") refresh(ctx);
  });
  pi.on("session_shutdown", () => {
    session++;
    clearInterval(timer);
  });
}
