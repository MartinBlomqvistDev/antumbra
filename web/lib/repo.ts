import { execSync } from "node:child_process";
import { join } from "node:path";

import { REPO_PATH } from "@/lib/repo-path";

let tracked: Set<string> | null = null;

/**
 * Every tracked file and every directory above one, read from git once per
 * build. A path the repository does not publish, such as a delivery folder
 * kept out of git, is not in the set and stays plain text, so no link on the
 * site can point at a file GitHub does not have.
 */
export function trackedPaths(): Set<string> {
  if (tracked) return tracked;
  const files = execSync("git ls-files", {
    cwd: join(process.cwd(), ".."),
    encoding: "utf-8",
    maxBuffer: 64 * 1024 * 1024,
  })
    .split("\n")
    .filter(Boolean);
  tracked = new Set<string>();
  for (const file of files) {
    const parts = file.split("/");
    for (let end = 1; end <= parts.length; end += 1) {
      tracked.add(parts.slice(0, end).join("/"));
    }
  }
  return tracked;
}

/** The tracked paths among those the given texts mention. */
export function linkablePaths(texts: (string | null | undefined)[]): string[] {
  const all = trackedPaths();
  const found = new Set<string>();
  for (const text of texts) {
    for (const match of (text ?? "").matchAll(REPO_PATH)) {
      if (all.has(match[1])) found.add(match[1]);
    }
  }
  return [...found].sort();
}
