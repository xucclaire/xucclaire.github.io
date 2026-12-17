"""Build the site: render README.md into template.html -> _site/index.html."""
import html, re, shutil
from pathlib import Path
import markdown

md = Path("README.md").read_text(encoding="utf-8")
render = lambda s: markdown.markdown(s, extensions=["extra", "sane_lists"])

# Split into the intro (before the first "## ") and the "## " sections.
intro, *parts = re.split(r"^## ", md, flags=re.M)
name_m = re.match(r"#\s+(.+)", intro.strip())
name = name_m.group(1).strip() if name_m else "Home"
intro_body = intro.strip()[name_m.end():] if name_m else intro

def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")

nav, sections = [], []
for part in parts:
    title, _, body = part.partition("\n")
    title = title.strip()
    sid = slug(title)
    nav.append(f'<a href="#{sid}">{html.escape(title)}</a>')
    # "### " subsections become cards.
    head, *cards = re.split(r"^### ", body, flags=re.M)
    out = render(head)
    if cards:
        items = []
        for c in cards:
            ct, _, cb = c.partition("\n")
            items.append(f'<article class="card"><h3>{html.escape(ct.strip())}</h3>{render(cb)}</article>')
        out += '<div class="grid">' + "".join(items) + "</div>"
    sections.append(f'<section id="{sid}"><h2>{html.escape(title)}</h2>{out}</section>')

hero = (
    '<section id="home" class="hero"><p class="eyebrow">Hi there, I\'m</p>'
    f"<h1>{html.escape(name)}</h1>{render(intro_body)}</section>"
)

page = Path("template.html").read_text(encoding="utf-8")
page = (page.replace("{{title}}", html.escape(name))
            .replace("{{nav}}", "".join(nav))
            .replace("{{content}}", hero + "".join(sections)))

out = Path("_site")
shutil.rmtree(out, ignore_errors=True)
out.mkdir()
(out / "index.html").write_text(page, encoding="utf-8")
shutil.copy("style.css", out / "style.css")
for extra in ("CNAME", "assets"):
    p = Path(extra)
    if p.is_dir():
        shutil.copytree(p, out / extra)
    elif p.exists():
        shutil.copy(p, out / extra)
