/** The repository on GitHub, where a tracked path is linked. */
export const REPO_BLOB = "https://github.com/MartinBlomqvistDev/antumbra/blob/main";

/**
 * A repository path as prose writes it: a top-level directory, then a path.
 * The trailing character class keeps a full stop or comma after the path out
 * of the link.
 */
export const REPO_PATH =
  /\b((?:docs|data|src|pipeline|tests|dbt|web|powerbi)\/[A-Za-z0-9_./-]*[A-Za-z0-9_])/g;

/**
 * The Commission's own address for a report, from its file name. Step 02
 * names each report <ref>_<file id>_<lang>.pdf, and the manifest's URL is the
 * download address for that file id; a test holds the two together.
 */
export function reportUrl(reportPath: string): string {
  const name = reportPath.split("/").pop() ?? "";
  const fileId = name.split("_")[1];
  return `https://ec.europa.eu/food/audits-analysis/audit-report/download/${fileId}`;
}
