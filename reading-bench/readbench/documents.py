"""Render team-facing Markdown documents safely for live and offline Reading Bench."""

from html import escape
from pathlib import Path
import re

from markdown_it import MarkdownIt

DOCUMENT_SPECS = {
    "progress": {
        "path": Path("report/progress-v2.md"),
        "eyebrow": "Project progress",
        "fallback_title": "Project progress",
    },
    "report": {
        "path": Path("report/technical-results-draft.md"),
        "eyebrow": "Technical report",
        "fallback_title": "Technical report",
    },
}

FIGURE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".svg", ".webp"}
# An italic paragraph that starts with one of these, right after an image, becomes its caption.
FIGURE_CAPTION_PREFIXES = ("Figure ", "图 ")
EXPORTED_RESULT_FILES = {"scorecard.md", "runs_scored.csv", "methods.md", "posthoc.md"}


def _slugify(text: str, used: set[str]) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "section"
    slug = f"doc-{base}"
    suffix = 2
    while slug in used:
        slug = f"doc-{base}-{suffix}"
        suffix += 1
    used.add(slug)
    return slug


def figure_path(root_dir: Path, name: str) -> Path:
    folder = (root_dir / "report/figures").resolve()
    path = (folder / name).resolve()
    if path.is_relative_to(folder) and path.suffix.lower() in FIGURE_EXTENSIONS and path.is_file():
        return path
    raise FileNotFoundError(name)


def list_figures(root_dir: Path) -> list[Path]:
    folder = root_dir / "report/figures"
    if not folder.is_dir():
        return []
    return sorted(
        path for path in folder.iterdir()
        if path.is_file() and path.suffix.lower() in FIGURE_EXTENSIONS
    )


def _inline_plain_text(token) -> str:
    if not token.children:
        return token.content
    parts = []
    for child in token.children:
        if child.type in {"text", "code_inline"}:
            parts.append(child.content)
        elif child.type in {"softbreak", "hardbreak"}:
            parts.append(" ")
    return "".join(parts).strip()


def _rewrite_link_href(href: str, root_dir: Path, doc_dir: Path, result_base: str) -> tuple[str | None, str | None, bool]:
    """Return (rewritten_href, display_repo_path, external) for a Markdown link."""
    if not href:
        return None, None, False
    if href.startswith("#/"):
        return href, None, False
    if href.startswith(("http://", "https://", "mailto:")):
        return href, None, True
    if href.startswith("#"):
        return None, None, False

    target_part, _, _fragment = href.partition("#")
    resolved = (doc_dir / target_part).resolve()
    root_resolved = root_dir.resolve()
    if resolved.is_relative_to(root_resolved):
        rel = resolved.relative_to(root_resolved)
        parts = rel.parts
        if len(parts) >= 3 and parts[0] == "results":
            set_id = parts[1]
            rest = "/".join(parts[2:])
            if rest in EXPORTED_RESULT_FILES and resolved.is_file():
                return f"{result_base.rstrip('/')}/{set_id}/{rest}", None, True
        return None, rel.as_posix(), False
    return None, target_part, False


def _render_markdown(text: str, root_dir: Path, doc_dir: Path, figure_base: str, result_base: str) -> tuple[str | None, str, list[dict]]:
    md = MarkdownIt("commonmark", {"html": False}).enable("table")
    tokens = md.parse(text)
    used_slugs: set[str] = set()
    toc: list[dict] = []
    title: str | None = None

    # First pass: extract the top-level H1 (if present), annotate H2 IDs for section jump buttons,
    # and mark standalone image + figure-caption paragraph pairs for semantic <figure> rendering.
    processed_tokens = []
    idx = 0
    n = len(tokens)
    while idx < n:
        tok = tokens[idx]

        # Extract the first document-level H1 so the view template can render eyebrow + H1 cleanly.
        if title is None and tok.type == "heading_open" and tok.tag == "h1" and idx + 2 < n:
            title = _inline_plain_text(tokens[idx + 1])
            idx += 3
            continue

        # Assign stable IDs to H2 headings and build TOC entries.
        if tok.type == "heading_open" and tok.tag == "h2" and idx + 2 < n:
            heading_text = _inline_plain_text(tokens[idx + 1])
            slug = _slugify(heading_text, used_slugs)
            tok.attrSet("id", slug)
            toc.append({"id": slug, "title": heading_text})
            processed_tokens.extend(tokens[idx:idx + 3])
            idx += 3
            continue

        # Convert a standalone image paragraph followed by an italic "Figure ..." caption paragraph
        # into a semantic <figure class="doc-figure"> block.
        if (
            tok.type == "paragraph_open"
            and idx + 2 < n
            and tokens[idx + 1].type == "inline"
            and tokens[idx + 1].children
            and len(tokens[idx + 1].children) == 1
            and tokens[idx + 1].children[0].type == "image"
        ):
            img_tok = tokens[idx + 1].children[0]
            src = img_tok.attrGet("src") or ""
            alt = _inline_plain_text(img_tok) or img_tok.content
            if src.startswith("figures/"):
                src = f"{figure_base.rstrip('/')}/{src[len('figures/'):]}"
            caption_tokens = None
            advance = 3
            if (
                idx + 5 < n
                and tokens[idx + 3].type == "paragraph_open"
                and tokens[idx + 4].type == "inline"
                and tokens[idx + 4].children
                and tokens[idx + 4].children[0].type == "em_open"
                and tokens[idx + 4].children[-1].type == "em_close"
                and _inline_plain_text(tokens[idx + 4]).startswith(FIGURE_CAPTION_PREFIXES)
            ):
                caption_tokens = tokens[idx + 4].children[1:-1]
                advance = 6
            tok.meta["figure"] = {"src": src, "alt": alt, "caption_tokens": caption_tokens}
            processed_tokens.append(tok)
            idx += advance
            continue

        processed_tokens.append(tok)
        idx += 1

    # Rewrite links and images inside inline tokens safely.
    def rewrite_inline(inline_children):
        if not inline_children:
            return
        new_children = []
        i = 0
        while i < len(inline_children):
            child = inline_children[i]
            if child.type == "image":
                src = child.attrGet("src") or ""
                if src.startswith("figures/"):
                    child.attrSet("src", f"{figure_base.rstrip('/')}/{src[len('figures/'):]}")
                child.attrSet("loading", "lazy")
                child.attrSet("decoding", "async")
                new_children.append(child)
                i += 1
                continue
            if child.type == "link_open":
                href = child.attrGet("href") or ""
                rewritten, repo_path, external = _rewrite_link_href(href, root_dir, doc_dir, result_base)
                if rewritten is not None:
                    child.attrSet("href", rewritten)
                    if external:
                        child.attrSet("target", "_blank")
                        child.attrSet("rel", "noopener")
                    new_children.append(child)
                    i += 1
                else:
                    # Unwrap unexported local repository links so the viewer never shows dead 404 links.
                    j = i + 1
                    inner = []
                    while j < len(inline_children) and inline_children[j].type != "link_close":
                        inner.append(inline_children[j])
                        j += 1
                    new_children.extend(inner)
                    if repo_path:
                        child.meta["unwrapped_repo_path"] = repo_path
                        new_children.append(child)
                    i = j + 1
                continue
            new_children.append(child)
            i += 1
        inline_children[:] = new_children

    for tok in processed_tokens:
        if tok.type == "inline" and tok.children:
            rewrite_inline(tok.children)
        if tok.meta.get("figure") and tok.meta["figure"]["caption_tokens"]:
            rewrite_inline(tok.meta["figure"]["caption_tokens"])

    # Custom renderer rules for tables, figures, and unwrapped repository paths.
    renderer = md.renderer
    orig_table_open = renderer.rules.get("table_open")
    orig_table_close = renderer.rules.get("table_close")
    orig_paragraph_open = renderer.rules.get("paragraph_open")
    orig_link_open = renderer.rules.get("link_open")

    def render_table_open(tokens_, idx_, options, env):
        inner = orig_table_open(tokens_, idx_, options, env) if orig_table_open else renderer.renderToken(tokens_, idx_, options, env)
        return f'<div class="table-wrap doc-table-wrap" tabindex="0">{inner}'

    def render_table_close(tokens_, idx_, options, env):
        inner = orig_table_close(tokens_, idx_, options, env) if orig_table_close else renderer.renderToken(tokens_, idx_, options, env)
        return f"{inner}</div>\n"

    def render_paragraph_open(tokens_, idx_, options, env):
        fig = tokens_[idx_].meta.get("figure")
        if fig:
            src_esc = escape(fig["src"], quote=True)
            alt_esc = escape(fig["alt"], quote=True)
            caption_html = ""
            if fig["caption_tokens"]:
                rendered_caption = renderer.renderInline(fig["caption_tokens"], options, env)
                caption_html = f"<figcaption>{rendered_caption}</figcaption>"
            # Figures load with the page so that their heights are known before a reader
            # jumps to a later section from the contents list.
            return (
                f'<figure class="doc-figure">'
                f'<img src="{src_esc}" alt="{alt_esc}" decoding="async">'
                f"{caption_html}</figure>\n"
            )
        if orig_paragraph_open:
            return orig_paragraph_open(tokens_, idx_, options, env)
        return renderer.renderToken(tokens_, idx_, options, env)

    def render_link_open(tokens_, idx_, options, env):
        repo_path = tokens_[idx_].meta.get("unwrapped_repo_path")
        if repo_path:
            return f' <code class="doc-source-path">{escape(repo_path)}</code>'
        if orig_link_open:
            return orig_link_open(tokens_, idx_, options, env)
        return renderer.renderToken(tokens_, idx_, options, env)

    renderer.rules["table_open"] = render_table_open
    renderer.rules["table_close"] = render_table_close
    renderer.rules["paragraph_open"] = render_paragraph_open
    renderer.rules["link_open"] = render_link_open

    html = renderer.render(processed_tokens, md.options, {})
    return title, html, toc


def render_document(
    root_dir: Path,
    doc_id: str,
    *,
    figure_base: str = "/api/report/figures",
    result_base: str = "/api/results",
    specs: dict | None = None,
) -> dict:
    spec = (specs or DOCUMENT_SPECS).get(doc_id)
    if spec is None:
        raise FileNotFoundError(doc_id)
    source = root_dir / spec["path"]
    if not source.is_file():
        raise FileNotFoundError(source)
    text = source.read_text(encoding="utf-8")
    title, html, toc = _render_markdown(text, root_dir, source.parent, figure_base, result_base)
    return {
        "id": doc_id,
        "eyebrow": spec["eyebrow"],
        "title": title or spec["fallback_title"],
        "html": html,
        "toc": toc,
        "source": spec["path"].as_posix(),
    }


def export_all_documents(
    root_dir: Path,
    *,
    figure_base: str = "assets/report/figures",
    result_base: str = "assets/results",
    specs: dict | None = None,
) -> dict[str, dict]:
    rendered = {}
    for doc_id in specs or DOCUMENT_SPECS:
        try:
            rendered[doc_id] = render_document(
                root_dir,
                doc_id,
                figure_base=figure_base,
                result_base=result_base,
                specs=specs,
            )
        except FileNotFoundError:
            continue
    return rendered
