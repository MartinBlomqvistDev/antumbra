import { Fragment } from "react";
import { REPO_BLOB, REPO_PATH } from "@/lib/repo-path";

/**
 * Prose with every tracked repository path it names linked to GitHub. The
 * set of linkable paths is computed on the server and passed in, so the
 * component also works inside a client component.
 */
export function RepoText({
  text,
  linkable,
}: {
  text: string;
  linkable: ReadonlySet<string> | readonly string[];
}) {
  const allowed = linkable instanceof Set ? linkable : new Set(linkable);
  const parts: React.ReactNode[] = [];
  let last = 0;
  for (const match of text.matchAll(REPO_PATH)) {
    const path = match[1];
    const start = match.index ?? 0;
    if (!allowed.has(path)) continue;
    parts.push(text.slice(last, start));
    parts.push(
      <a key={start} href={`${REPO_BLOB}/${path}`}>
        {path}
      </a>,
    );
    last = start + path.length;
  }
  parts.push(text.slice(last));
  return <Fragment>{parts}</Fragment>;
}
