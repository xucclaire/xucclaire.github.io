"""Build the site: render README.md into template.html -> _site/index.html."""
import html, re, shutil
from pathlib import Path
import markdown
from PIL import Image, ImageOps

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

ART = [
    ("still-life", "Still Life Drawings"),
    ("colored-works", "Colored Works"),
    ("portraits", "Portraits"),
]
IMG_EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif"}

def web_paths(f):
    """Web paths (full, thumb) for an original image; both are written as JPEGs."""
    base = f"assets/art/{f.parent.name}"
    return f"{base}/{f.stem}.jpg", f"{base}/thumbs/{f.stem}.jpg"

def save_resized(src, dest, max_side, quality):
    dest.parent.mkdir(parents=True, exist_ok=True)
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im).convert("RGB")
        im.thumbnail((max_side, max_side))
        im.save(dest, "JPEG", quality=quality, optimize=True, progressive=True)

def art_files(folder):
    return sorted(
        (f for f in Path("assets/art", folder).glob("*") if f.suffix.lower() in IMG_EXT),
        key=lambda f: f.name.lower(),
    )

def art_section():
    tabs, panels = [], []
    for i, (folder, label) in enumerate(ART):
        files = art_files(folder)
        sel = "true" if i == 0 else "false"
        tabs.append(
            f'<button role="tab" id="tab-{folder}" aria-controls="panel-{folder}" '
            f'aria-selected="{sel}">{label} <span>{len(files)}</span></button>'
        )
        if files:
            figs = "".join(
                f'<a href="{web_paths(f)[0]}" class="art-item"><img src="{web_paths(f)[1]}" '
                f'alt="{html.escape(re.sub(r"[-_]+", " ", f.stem))}" loading="lazy"></a>'
                for f in files
            )
        else:
            figs = '<p class="empty">Coming soon.</p>'
        hidden = "" if i == 0 else " hidden"
        panels.append(
            f'<div role="tabpanel" id="panel-{folder}" aria-labelledby="tab-{folder}"{hidden}>'
            f'<div class="art-grid">{figs}</div></div>'
        )
    return (
        '<section id="art"><h2>Art Portfolio</h2>'
        "<p>Still life drawings, colored works, and portraits.</p>"
        f'<div class="tabs" role="tablist">{"".join(tabs)}</div>{"".join(panels)}</section>'
    )

nav.append('<a href="#art">Art</a>')
# Place the art section right after Portfolio (or at the end if there is none).
idx = next((i + 1 for i, sec in enumerate(sections) if 'id="portfolio"' in sec), len(sections))
nav.insert(idx, nav.pop())
sections.insert(idx, art_section())

hero = (
    '<section id="home" class="hero">'
    '<div class="orbit" aria-hidden="true"><span class="star big"></span><span class="star small"></span>'
    '<span class="star tiny"></span></div>'
    '<p class="eyebrow"><span class="star" aria-hidden="true"></span> Hi there, I\'m</p>'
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
for f in ("style.css", "site.js"):
    shutil.copy(f, out / f)
for folder, _ in ART:
    for f in art_files(folder):
        full, thumb = web_paths(f)
        save_resized(f, out / full, 2000, 85)
        save_resized(f, out / thumb, 700, 80)
cname = Path("CNAME")
if cname.exists():
    shutil.copy(cname, out / "CNAME")
