"""Build the site into _site/.

- README.md          -> the home page (index.html)
- projects/*.md      -> one page per project (projects/<name>.html)
- assets/art/<cat>/  -> art portfolio carousels (images resized automatically)
"""
import html, re, shutil
from pathlib import Path
import markdown
from PIL import Image, ImageOps

OUT = Path("_site")
TEMPLATE = Path("template.html").read_text(encoding="utf-8")
IMG_EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
ART = [
    ("still-life", "Still Life Drawings"),
    ("colored-works", "Colored Works"),
    ("portraits", "Portraits"),
]
STAR = '<span class="star" aria-hidden="true"></span>'


def render(s):
    out = markdown.markdown(s, extensions=["extra", "sane_lists"])
    # Links to projects/x.md work on GitHub and become projects/x.html on the site.
    return re.sub(r'href="((?:\.\./)?(?:projects/)?[^"/:#]+)\.md"', r'href="\1.html"', out)


def slug(t):
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def split_title(md):
    """Return (title from the first '# ' line, remaining markdown)."""
    m = re.match(r"\s*#\s+(.+)", md)
    return (m.group(1).strip(), md[m.end():]) if m else ("", md)


def save_resized(src, dest, max_side, quality=85, fmt=None):
    """Write a downsized copy of src. fmt=None keeps the original format."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    if src.suffix.lower() == ".gif":  # keep animation
        shutil.copy(src, dest)
        return
    with Image.open(src) as im:
        im = ImageOps.exif_transpose(im)
        im.thumbnail((max_side, max_side))
        fmt = fmt or {".png": "PNG", ".webp": "WEBP"}.get(src.suffix.lower(), "JPEG")
        if fmt == "JPEG":
            im = im.convert("RGB")
        im.save(dest, fmt, quality=quality, optimize=True)


def page(title, nav, rail, content, root=""):
    return (TEMPLATE.replace("{{title}}", html.escape(title))
                    .replace("{{root}}", root)
                    .replace("{{nav}}", nav)
                    .replace("{{rail}}", rail)
                    .replace("{{content}}", content))


# ---------- Home page from README.md ----------
name, rest = split_title(Path("README.md").read_text(encoding="utf-8"))
name = name or "Home"
intro, *parts = re.split(r"^## ", rest, flags=re.M)

links, sections = [], []  # links: (id, label)
for part in parts:
    title, _, body = part.partition("\n")
    title = title.strip()
    sid = slug(title)
    links.append((sid, title))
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


def art_files(folder):
    return sorted(
        (f for f in Path("assets/art", folder).glob("*") if f.suffix.lower() in IMG_EXT),
        key=lambda f: f.name.lower(),
    )


def art_paths(f):
    """Web paths (full, thumb) for an art image; both are written as JPEGs."""
    base = f"assets/art/{f.parent.name}"
    return f"{base}/{f.stem}.jpg", f"{base}/thumbs/{f.stem}.jpg"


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
            items = "".join(
                f'<a href="{art_paths(f)[0]}" class="art-item"><img src="{art_paths(f)[1]}" '
                f'alt="{html.escape(re.sub(r"[-_]+", " ", f.stem))}" loading="lazy"></a>'
                for f in files
            )
            body = (
                '<div class="carousel">'
                '<button class="car-btn prev" aria-label="Previous images" disabled>&#8249;</button>'
                f'<div class="car-track" tabindex="0" role="region" aria-label="{label}">{items}</div>'
                '<button class="car-btn next" aria-label="More images">&#8250;</button>'
                "</div>"
            )
        else:
            body = '<p class="empty">Coming soon.</p>'
        hidden = "" if i == 0 else " hidden"
        panels.append(
            f'<div role="tabpanel" id="panel-{folder}" aria-labelledby="tab-{folder}"{hidden}>{body}</div>'
        )
    return (
        '<section id="art"><h2>Art Portfolio</h2>'
        "<p>Still life drawings, colored works, and portraits.</p>"
        f'<div class="tabs" role="tablist">{"".join(tabs)}</div>{"".join(panels)}</section>'
    )


# Place the art section right after Portfolio (or at the end if there is none).
idx = next((i + 1 for i, (sid, _) in enumerate(links) if sid == "portfolio"), len(links))
links.insert(idx, ("art", "Art"))
sections.insert(idx, art_section())


def top_nav(prefix):
    return "".join(f'<a href="{prefix}#{sid}">{html.escape(t)}</a>' for sid, t in links)


home_rail = (
    f'<a href="#home">{STAR}<span class="label">Top</span></a>'
    + "".join(f'<a href="#{sid}">{STAR}<span class="label">{html.escape(t)}</span></a>' for sid, t in links)
)

hero = (
    '<section id="home" class="hero">'
    '<div class="orbit" aria-hidden="true"><span class="star big"></span><span class="star small"></span>'
    '<span class="star tiny"></span></div>'
    f'<p class="eyebrow">{STAR} Hi there, I\'m</p>'
    f"<h1>{html.escape(name)}</h1>{render(intro)}</section>"
)

shutil.rmtree(OUT, ignore_errors=True)
OUT.mkdir()
(OUT / "index.html").write_text(
    page(name, top_nav(""), home_rail, hero + "".join(sections)), encoding="utf-8"
)

# ---------- Project pages from projects/*.md ----------
projects = Path("projects")
if projects.is_dir():
    for f in projects.rglob("*"):
        if f.is_dir() or f.name.startswith("."):
            continue
        dest = OUT / f
        if f.suffix.lower() == ".md":
            title, body = split_title(f.read_text(encoding="utf-8"))
            title = title or f.stem.replace("-", " ").title()
            content = (
                '<article class="project-page">'
                '<a class="back" href="../index.html#portfolio">&larr; Back to portfolio</a>'
                f"<h1>{html.escape(title)}</h1>{render(body)}</article>"
            )
            dest = dest.with_suffix(".html")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(page(f"{title} | {name}", top_nav("../index.html"), "", content, "../"),
                            encoding="utf-8")
        elif f.suffix.lower() in IMG_EXT:
            save_resized(f, dest, 2000)
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy(f, dest)

# ---------- Static files ----------
for f in ("style.css", "site.js"):
    shutil.copy(f, OUT / f)
for folder, _ in ART:
    for f in art_files(folder):
        full, thumb = art_paths(f)
        save_resized(f, OUT / full, 2000, 85, "JPEG")
        save_resized(f, OUT / thumb, 700, 80, "JPEG")
if Path("CNAME").exists():
    shutil.copy("CNAME", OUT / "CNAME")
