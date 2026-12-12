// 2.7.0 (#625, BR-REM-LINK-001): web addresses typed in reminder text are shown as links. Link elements are built
// from the text (never HTML inserted), only http:// and https:// are linked, and trailing punctuation is left out.
import { Fragment, type ReactNode } from "react";

const URL_RE = /\bhttps?:\/\/[^\s<>"'`]+/gi;
const TRAILING = /[.,;:!?'"]+$/;

/** Split a found address from punctuation typed after it: "https://e.org/a)." -> ["https://e.org/a", ")."]. */
export function trimUrl(raw: string): [string, string] {
  let url = raw;
  let rest = "";
  for (;;) {
    const m = url.match(TRAILING);
    if (m) { rest = m[0] + rest; url = url.slice(0, -m[0].length); continue; }
    const last = url.slice(-1);
    const pairs: Record<string, string> = { ")": "(", "]": "[", "}": "{" };
    if (pairs[last] && url.split(pairs[last]).length - 1 < url.split(last).length - 1) {
      rest = last + rest; url = url.slice(0, -1); continue;
    }
    return [url, rest];
  }
}

export function ExternalLink({ href, children, title }: { href: string; children: ReactNode; title?: string }) {
  return <a href={href} target="_blank" rel="noopener noreferrer" title={title ?? href}>{children}</a>;
}

export function Linkify({ text }: { text: string | null | undefined }) {
  if (!text) return null;
  const out: ReactNode[] = [];
  let at = 0;
  for (const m of text.matchAll(URL_RE)) {
    const start = m.index ?? 0;
    const [url, rest] = trimUrl(m[0]);
    if (start > at) out.push(text.slice(at, start));
    out.push(<ExternalLink key={start} href={url}>{url}</ExternalLink>);
    if (rest) out.push(rest);
    at = start + m[0].length;
  }
  if (at < text.length) out.push(text.slice(at));
  return <>{out.map((p, i) => <Fragment key={i}>{p}</Fragment>)}</>;
}
