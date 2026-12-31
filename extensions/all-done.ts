// When the agent changed a Git repository and is about to stop, check whether
// the work is saved, pushed and in a pull request. Ask the agent once to do
// what is missing, then show what is left for the user to decide.
import { execFile } from "node:child_process";
import { existsSync, statSync } from "node:fs";
import { homedir, tmpdir } from "node:os";
import { dirname, join, resolve, sep } from "node:path";
import type { ExtensionAPI } from "@earendil-works/pi-coding-agent";

type Snapshot = { head: string; files: Map<string, string> };
type Report = { place: string; todo: string[]; user: string[]; info: string[] };

const FAILED = new Set(["FAILURE", "ERROR", "TIMED_OUT", "ACTION_REQUIRED", "STARTUP_FAILURE"]);
const PENDING = new Set(["", "PENDING", "EXPECTED"]);
const PATHS = /(?:~|\$HOME|\$\{HOME\})?\/[^\s"'`$;|&<>()*:,\\]+/g;

function run(cwd: string, command: string, args: string[]): Promise<{ out?: string; error: string }> {
  return new Promise((done) => {
    execFile(command, args, { cwd, timeout: 15_000 }, (error, stdout, stderr) =>
      done({ out: error ? undefined : stdout, error: String(stderr) }),
    );
  });
}

async function git(root: string, ...args: string[]): Promise<string | undefined> {
  return (await run(root, "git", args)).out?.trim();
}

function repositoryOf(path: string): string | undefined {
  for (let dir = path; ; dir = dirname(dir)) {
    if (existsSync(join(dir, ".git"))) {
      return dir.startsWith(resolve(tmpdir()) + sep) ? undefined : dir;
    }
    if (dir === dirname(dir)) return undefined;
  }
}

function pathsIn(input: unknown, cwd: string): string[] {
  const fields = Object.values(input ?? {}).filter((v) => typeof v === "string" && !/\s/.test(v));
  const mentioned = JSON.stringify(input ?? {}).match(PATHS) ?? [];
  return [cwd, ...(fields as string[]), ...mentioned].map((path) =>
    resolve(cwd, path.replace(/^(~|\$HOME|\$\{HOME\})(?=\/|$)/, homedir())),
  );
}

async function snapshot(root: string): Promise<Snapshot | undefined> {
  const { out } = await run(root, "git", ["status", "--porcelain", "-z", "--no-renames"]);
  if (out === undefined) return undefined;
  const files = new Map<string, string>();
  for (const entry of out.split("\0").filter(Boolean)) {
    const stat = statSync(join(root, entry.slice(3)), { throwIfNoEntry: false });
    files.set(entry.slice(3), stat ? `${stat.mtimeMs}:${stat.size}` : "deleted");
  }
  return { head: (await git(root, "rev-parse", "--verify", "-q", "HEAD")) ?? "", files };
}

async function inspect(root: string, before: Snapshot): Promise<Report | undefined> {
  const now = await snapshot(root);
  if (!now) return undefined;
  const changed = [...now.files].filter(([file, state]) => before.files.get(file) !== state);
  if (!changed.length && now.head === before.head) return undefined;

  const branch = await git(root, "branch", "--show-current");
  const place = `${root.replace(homedir(), "~")} (${branch || "no branch"})`;
  const report: Report = { place, todo: [], user: [], info: [] };
  if (changed.length) {
    const names = changed.slice(0, 5).map(([file]) => file).join(", ");
    report.todo.push(`${changed.length} uncommitted: ${names}${changed.length > 5 ? ", ..." : ""}`);
  }
  if (!branch || !(await git(root, "remote", "get-url", "origin"))) return report;

  const head = await git(root, "symbolic-ref", "--short", "refs/remotes/origin/HEAD");
  const base = head?.replace("origin/", "") ?? (branch === "master" ? "master" : "main");
  const unpushed = await git(root, "rev-list", "--count", `origin/${branch}..HEAD`);
  if (branch === base) {
    if (Number(unpushed)) report.user.push(`push ${unpushed} commits to ${base}?`);
    return report;
  }

  const view = await run(root, "gh", ["pr", "view", branch, "--json",
    "number,state,url,isDraft,headRefOid,mergeable,labels,autoMergeRequest,statusCheckRollup"]);
  const pr = view.out ? JSON.parse(view.out) : undefined;
  if (pr?.state === "MERGED" && pr.headRefOid === now.head) {
    report.info.push(`PR #${pr.number} is merged`);
    return report;
  }
  if ((await git(root, "rev-list", "--count", `origin/${base}..HEAD`)) === "0") return report;
  if (unpushed === undefined) report.todo.push("the branch is not pushed");
  else if (unpushed !== "0") report.todo.push(`${unpushed} commits are not pushed`);

  if (pr?.state === "MERGED") report.todo.push(`new commits after PR #${pr.number} was merged`);
  else if (pr?.state === "CLOSED") report.user.push(`PR #${pr.number} was closed without a merge`);
  else if (pr) {
    const checks: string[] = (pr.statusCheckRollup ?? []).map(
      (check: { conclusion?: string; state?: string }) => check.conclusion || check.state || "",
    );
    if (checks.some((check) => FAILED.has(check))) report.todo.push(`checks fail on PR #${pr.number}`);
    else if (pr.mergeable === "CONFLICTING") report.todo.push(`PR #${pr.number} has a merge conflict`);
    else if (pr.autoMergeRequest || pr.labels?.some((label: { name: string }) => label.name === "auto-merge"))
      report.info.push(`PR #${pr.number} merges itself after its checks pass`);
    else if (checks.some((check) => PENDING.has(check))) report.info.push(`checks are running on PR #${pr.number}`);
    else if (!pr.isDraft && !report.todo.length) report.user.push(`merge PR #${pr.number}? ${pr.url}`);
  } else if (view.error.includes("no pull requests found")) report.todo.push("no pull request");
  return report;
}

export default function allDone(pi: ExtensionAPI) {
  let enabled = true;
  let worked = false;
  let asked = false;
  let lastRequest = "";
  let lastShown = "";
  const before = new Map<string, Snapshot>();
  // Paths that may become a repository after the call, such as a new worktree.
  const missing = new Set<string>();

  const forget = () => {
    before.clear();
    missing.clear();
    lastRequest = lastShown = "";
  };
  pi.on("session_start", forget);

  pi.on("tool_call", async (event, ctx) => {
    // Outside the terminal UI, a script or a parent agent owns the outcome.
    if (!enabled || ctx.mode !== "tui") return;
    worked = true;
    const roots = new Set<string>();
    for (const path of pathsIn(event.input, ctx.cwd)) {
      const root = repositoryOf(path);
      if (!root || !existsSync(path)) missing.add(path);
      if (root && !before.has(root)) roots.add(root);
    }
    await Promise.all(
      [...roots].map(async (root) => {
        const state = await snapshot(root);
        if (state) before.set(root, state);
      }),
    );
  });

  pi.on("agent_before_settle", async (event, ctx) => {
    if (!enabled || !worked || event.continue || ctx.mode !== "tui") return;
    for (const path of missing) {
      const root = repositoryOf(path);
      if (root && !before.has(root)) before.set(root, { head: "", files: new Map() });
    }
    const found = await Promise.all([...before].map(([root, state]) => inspect(root, state).catch(() => undefined)));
    const reports = found.filter((report) => report !== undefined);
    const lines = (label: string, key: "todo" | "user" | "info") =>
      reports.filter((r) => r[key].length).map((r) => `${label}${r.place}: ${r[key].join("; ")}`);

    const request = lines("- ", "todo").join("\n");
    if (request && !asked && request !== lastRequest) {
      asked = true;
      lastRequest = request;
      ctx.ui.notify(`Not finished yet, asking the agent:\n${request}`, "info");
      const content = `The work in these repositories is not finished:
${request}

Finish it now. Finished means committed on a branch, pushed, and in a pull request with passing checks where the repository uses them. Follow the user's instructions and each repository's rules. Leave an item alone and say why in one sentence if the user told you to stop or not to do it, if it waits for the user's decision, or if you did not make that change. Then give the user your complete answer again, because they read only your last message.`;
      return {
        entries: [...event.entries, { type: "custom_message", customType: "all-done", content, display: false }],
        continue: true,
      };
    }
    const shown = [
      ...lines("Your decision: ", "user"),
      ...lines("Not finished: ", "todo"),
      ...lines("Status: ", "info"),
    ].join("\n");
    if (shown && shown !== lastShown) ctx.ui.notify(shown, "info");
    lastShown = shown;
  });

  pi.on("agent_settled", (event) => {
    worked = asked = false;
    // After Escape, the unfinished changes stay as they are.
    if (event.aborted) forget();
  });

  pi.registerCommand("all-done", {
    description: "Finish work before the agent stops, for this session (on | off)",
    handler: async (args, ctx) => {
      const mode = args.trim().toLowerCase();
      if (mode === "on" || mode === "off") {
        enabled = mode === "on";
        forget();
      }
      ctx.ui.notify(`all-done: ${enabled ? "on" : "off"}`, "info");
    },
  });
}
