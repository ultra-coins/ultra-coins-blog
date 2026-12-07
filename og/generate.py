#!/usr/bin/env python3
"""Generate an OGP image (with the title) for every article.

    python3 og/generate.py            # only new / changed articles
    python3 og/generate.py --force    # all articles

For content/<dir>/index.md (or content/<name>.md) this writes
static/og/<page path>.png, e.g. static/og/sample.png for /sample/.
templates/base.html uses the image when it exists and falls back to
static/og-image.png otherwise.

- Incremental: an image is regenerated only when its title, date or authors,
  or this script, the background or the fonts change (see MANIFEST).
- Images of deleted / renamed / draft articles are removed.
- Images are rendered in parallel.
- Exits with 1 if an article cannot be processed (the others are still generated).
- `[extra] og_title = "..."` in the front matter overrides the title on the image.

Requires Python 3.11+ and Pillow (both provided by `nix develop`).
The background is the first view of ultra-coins-website without its text.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import tomllib
import unicodedata
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from datetime import date
from functools import cache
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
OG_DIR = ROOT / "og"
CONTENT_DIR = ROOT / "content"
OUTPUT_DIR = ROOT / "static" / "og"
# Cache keys of the generated images: {"<page path>": "<sha256>"}
# (outside static/, so that it is not published)
MANIFEST = OG_DIR / ".cache.json"

BACKGROUND = OG_DIR / "background.png"  # 2400x1260 (1200x630 @2x)
FONT_TITLE = OG_DIR / "fonts" / "SawarabiGothic-Regular.ttf"
FONT_LOGO = OG_DIR / "fonts" / "KronaOne-Regular.ttf"

SITE_NAME = "Ultra-Coins Blog"

# Same colors as the site (sass/base.scss)
COLOR_TEXT = (255, 255, 255)
COLOR_MUTED = (191, 191, 191)  # white at 70 % on the card
COLOR_ACCENT = (231, 181, 43)  # logo yellow
COLOR_CARD = (40, 40, 40, 235)
COLOR_CARD_BORDER = (255, 255, 255, 64)

# Layout (in pixels of the 2400x1260 canvas)
TEXT_WIDTH = 1700
TITLE_SIZES = (104, 92, 80, 72)  # tried in order until the title fits
TITLE_MAX_LINES = 3
LINE_GAP = 0.4  # of the font size
LOGO_SIZE = 40  # "Ultra-Coins Blog"
META_SIZE = 40  # date and authors
LOGO_GAP = 56  # between the logo and the title
META_GAP = 48  # between the title and the date
CARD_PADDING = (100, 80)  # horizontal, vertical
CARD_BAR = 8  # accent bar on the left, like the cards of the blog

# A line must not start with these characters (kinsoku)
NO_LINE_START = set("、。，．,.・：；:;？！?!)]）］｝〕〉》」』】ー〜ぁぃぅぇぉっゃゅょゎァィゥェォッャュョヮヵヶ")
# ... and must not end with these
NO_LINE_END = set("([（［｛〔〈《「『【")


def read_front_matter(path: Path) -> dict:
    """TOML front matter (+++ ... +++), as used by every article of this blog."""
    text = path.read_text(encoding="utf-8").lstrip("\ufeff")
    if text.startswith("---"):
        raise ValueError("YAML front matter (---) is not supported; use TOML (+++)")
    if not text.startswith("+++"):
        raise ValueError("no front matter (+++ ... +++)")
    end = text.find("\n+++", 3)
    if end == -1:
        raise ValueError("front matter is not closed with +++")
    return tomllib.loads(text[3:end])


def page_path(md: Path, front_matter: dict) -> str | None:
    """URL path of the page relative to base_url, e.g. "sample"."""
    if "path" in front_matter:
        return str(front_matter["path"]).strip("/")
    rel = md.relative_to(CONTENT_DIR)
    if md.name == "index.md":
        parts = list(rel.parent.parts)
    else:
        parts = [*rel.parent.parts, md.stem]
    if not parts:
        return None
    if "slug" in front_matter:
        parts[-1] = str(front_matter["slug"])
    return "/".join(parts)


def tokenize(text: str) -> list[str]:
    """Split into breakable units: Latin words (with their trailing space) and single CJK characters."""
    tokens: list[str] = []
    word = ""
    for char in text:
        wide = unicodedata.east_asian_width(char) in ("W", "F")
        if wide:
            if word:
                tokens.append(word)
                word = ""
            tokens.append(char)
        elif char == " ":
            tokens.append(word + " ")
            word = ""
        else:
            word += char
    if word:
        tokens.append(word)
    return tokens


def wrap(text: str, font: ImageFont.FreeTypeFont, width: int) -> list[str]:
    lines: list[str] = []
    line = ""
    for token in tokenize(text):
        candidate = line + token
        if not line or font.getlength(candidate.rstrip()) <= width:
            line = candidate
            continue
        # Kinsoku: keep forbidden characters on the previous line / move openers down
        if token[0] in NO_LINE_START:
            line = candidate
            continue
        if line[-1] in NO_LINE_END:
            lines.append(line[:-1].rstrip())
            line = line[-1] + token
            continue
        lines.append(line.rstrip())
        line = token.lstrip()
    if line.strip():
        lines.append(line.rstrip())
    return lines


def balanced_wrap(text: str, font: ImageFont.FreeTypeFont, width: int) -> list[str]:
    """Wrap with the narrowest width that keeps the same number of lines, so that lines are even."""
    lines = wrap(text, font, width)
    low, high = 1, width
    while low < high:
        middle = (low + high) // 2
        if len(wrap(text, font, middle)) <= len(lines):
            high = middle
        else:
            low = middle + 1
    return wrap(text, font, low)


@cache
def background() -> Image.Image:
    return Image.open(BACKGROUND).convert("RGBA")


@cache
def font(path: Path, size: int) -> ImageFont.FreeTypeFont:
    return ImageFont.truetype(str(path), size)


def fit_title(title: str) -> tuple[ImageFont.FreeTypeFont, list[str]]:
    for size in TITLE_SIZES:
        title_font = font(FONT_TITLE, size)
        lines = balanced_wrap(title, title_font, TEXT_WIDTH)
        if len(lines) <= TITLE_MAX_LINES:
            return title_font, lines
    # Still too long: truncate the last line
    lines = lines[:TITLE_MAX_LINES]
    last = lines[-1]
    while last and title_font.getlength(last + "…") > TEXT_WIDTH:
        last = last[:-1]
    lines[-1] = last.rstrip() + "…"
    return title_font, lines


def render(title: str, meta: str, output: Path) -> None:
    image = background().copy()
    overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    title_font, lines = fit_title(title)
    line_height = round(title_font.size * (1 + LINE_GAP))
    logo_font = font(FONT_LOGO, LOGO_SIZE)
    meta_font = font(FONT_TITLE, META_SIZE)

    # Size of the text block
    text_width = max(
        [title_font.getlength(line) for line in lines]
        + [logo_font.getlength(SITE_NAME), meta_font.getlength(meta)]
    )
    text_height = LOGO_SIZE + LOGO_GAP + line_height * len(lines) + (META_GAP + META_SIZE if meta else 0)

    # Card centered on the canvas (bordered, with an accent bar like the blog's cards)
    pad_x, pad_y = CARD_PADDING
    card_w, card_h = text_width + pad_x * 2, text_height + pad_y * 2
    left, top = (image.width - card_w) / 2, (image.height - card_h) / 2
    draw.rectangle((left, top, left + card_w, top + card_h), fill=COLOR_CARD, outline=COLOR_CARD_BORDER, width=2)
    draw.rectangle((left, top, left + CARD_BAR, top + card_h), fill=COLOR_ACCENT)

    x, y = left + pad_x, top + pad_y
    draw.text((x, y), SITE_NAME, font=logo_font, fill=COLOR_ACCENT, anchor="lt")
    y += LOGO_SIZE + LOGO_GAP
    for line in lines:
        # "lm": vertically centered in the line box, so the line gap is even
        draw.text((x, y + line_height / 2), line, font=title_font, fill=COLOR_TEXT, anchor="lm")
        y += line_height
    if meta:
        y += META_GAP
        draw.text((x, y), meta, font=meta_font, fill=COLOR_MUTED, anchor="lt")

    output.parent.mkdir(parents=True, exist_ok=True)
    # Default zlib level: about 3x faster than optimize=True for a 1-2 % larger file
    Image.alpha_composite(image, overlay).convert("RGB").save(output)


@dataclass(frozen=True)
class Article:
    source: Path
    path: str  # page path, e.g. "sample"
    title: str
    meta: str  # "2025/07/04 · author"

    @property
    def output(self) -> Path:
        return OUTPUT_DIR / f"{self.path}.png"

    def cache_key(self, generator: str) -> str:
        return hashlib.sha256(f"{generator}\0{self.title}\0{self.meta}".encode()).hexdigest()


def generator_fingerprint() -> str:
    """Changes when anything that affects the look of the images changes."""
    digest = hashlib.sha256()
    for file in sorted([Path(__file__).resolve(), BACKGROUND, *OG_DIR.glob("fonts/*.ttf")]):
        digest.update(file.read_bytes())
    return digest.hexdigest()


def find_articles() -> tuple[list[Article], list[str]]:
    articles: dict[str, Article] = {}
    errors: list[str] = []
    for md in sorted(CONTENT_DIR.rglob("*.md")):
        if md.name.startswith("_"):
            continue  # sections
        source = md.relative_to(ROOT)
        try:
            front_matter = read_front_matter(md)
        except (ValueError, tomllib.TOMLDecodeError) as error:
            errors.append(f"{source}: {error}")
            continue
        if front_matter.get("draft") or "title" not in front_matter:
            continue
        path = page_path(md, front_matter)
        if path is None:
            continue
        if path in articles:
            errors.append(f"{source}: same path as {articles[path].source} ({path})")
            continue
        published = front_matter.get("date")
        authors = front_matter.get("authors", [])
        if isinstance(authors, str):
            authors = [authors]
        meta = " · ".join(
            part
            for part in (
                published.strftime("%Y/%m/%d") if isinstance(published, date) else "",
                ", ".join(map(str, authors)),
            )
            if part
        )
        # [extra] og_title: a shorter title for the image, if the title is too long
        title = front_matter.get("extra", {}).get("og_title") or front_matter["title"]
        articles[path] = Article(source, path, str(title), meta)
    return list(articles.values()), errors


def render_article(article: Article) -> None:
    render(article.title, article.meta, article.output)


def remove_stale(articles: list[Article]) -> list[Path]:
    """Remove images whose article no longer exists (deleted, renamed or draft)."""
    expected = {article.output for article in articles}
    removed = []
    for image in sorted(OUTPUT_DIR.rglob("*.png")):
        if image not in expected:
            image.unlink()
            removed.append(image)
    # Empty directories of nested sections
    for directory in sorted(OUTPUT_DIR.rglob("*"), reverse=True):
        if directory.is_dir() and not any(directory.iterdir()):
            directory.rmdir()
    return removed


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate the OGP images of the articles.")
    parser.add_argument("--force", action="store_true", help="regenerate all images")
    args = parser.parse_args()

    articles, errors = find_articles()
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    removed = remove_stale(articles)

    generator = generator_fingerprint()
    keys = {article.path: article.cache_key(generator) for article in articles}
    cached: dict[str, str] = {}
    if MANIFEST.exists() and not args.force:
        try:
            cached = json.loads(MANIFEST.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            pass  # rebuild the cache
    todo = [
        article
        for article in articles
        if cached.get(article.path) != keys[article.path] or not article.output.exists()
    ]

    # Cache of the images that are up to date after this run
    done = {path: key for path, key in keys.items() if cached.get(path) == key}
    if todo:
        with ProcessPoolExecutor() as executor:
            futures = [(article, executor.submit(render_article, article)) for article in todo]
            for article, future in futures:
                try:
                    future.result()
                except Exception as error:  # noqa: BLE001 - report and go on with the others
                    errors.append(f"{article.source}: {error!r}")
                    done.pop(article.path, None)
                    continue
                done[article.path] = keys[article.path]
                print(f"generated {article.output.relative_to(ROOT)}  ({article.source})")
    MANIFEST.write_text(json.dumps(dict(sorted(done.items())), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    for image in removed:
        print(f"removed   {image.relative_to(ROOT)}")
    generated = len(todo) - sum(article.path not in done for article in todo)
    print(f"OGP images: {generated} generated, {len(articles) - len(todo)} up to date, {len(removed)} removed")
    for error in errors:
        print(f"error: {error}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
