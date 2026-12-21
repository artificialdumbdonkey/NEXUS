import html
import os
import re
from pathlib import Path
import shutil

STORIES_DIR = Path("stories")
DIST_DIR = Path("dist")
ARTICLES_DIR = DIST_DIR / "articles"

CATEGORIES = ["FANTASY", "FANFIC", "FICTION", "NONFICTION/RANTS"]


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", text.strip().lower()).strip("-")
    return slug or "article"


def parse_filename(path: Path):
    stem = path.stem
    if "_" in stem:
        prefix, rest = stem.split("_", 1)
        upper_prefix = prefix.upper()
        # Allow NONFICTION-RANTS in filename to map to NONFICTION/RANTS
        mapped = "NONFICTION/RANTS" if upper_prefix in ("NONFICTION-RANTS", "NONFICTION_RANTS") else upper_prefix
        if mapped in CATEGORIES and rest.strip():
            return mapped, rest.replace("-", " ").strip()
    return "FICTION", stem.replace("-", " ").strip()


def build():
    if DIST_DIR.exists():
        shutil.rmtree(DIST_DIR)
    ARTICLES_DIR.mkdir(parents=True, exist_ok=True)
    STORIES_DIR.mkdir(parents=True, exist_ok=True)

    articles = []
    txt_files = sorted(STORIES_DIR.glob("*.txt"))

    for txt_path in txt_files:
        category, title = parse_filename(txt_path)
        raw_text = txt_path.read_text(encoding="utf-8").strip()
        article_slug = slugify(f"{category}-{title}")
        article_rel_path = f"articles/{article_slug}.html"
        article_out_path = DIST_DIR / article_rel_path

        escaped_title = html.escape(title)
        escaped_category = html.escape(category)
        escaped_body = html.escape(raw_text).replace("\n", "<br>\n")

        article_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{escaped_title} - NEXUS</title>
</head>
<body>
<p><tt><a href="../index.html"><button type="button">&lt;- Back</button></a> | Category: {escaped_category}</tt></p>
<h1><tt>{escaped_title}</tt></h1>
<p><tt>{escaped_body}</tt></p>
<p><tt><a href="../index.html"><button type="button">&lt;- Back to NEXUS</button></a></tt></p>
</body>
</html>
"""
        article_out_path.write_text(article_html, encoding="utf-8")
        articles.append({
            "title": title,
            "category": category,
            "href": article_rel_path,
        })

    # Featured section (uses newest/last added article if any exist, otherwise placeholder)
    if articles:
        featured = articles[-1]
        featured_html = (
            f'<p><tt><i>{html.escape(featured["title"])}</i> • • • </tt>'
            f'<a href="{html.escape(featured["href"])}"><button type="button">test</button></a></p>'
        )
    else:
        featured_html = '<p><tt><i>DDL STORIES</i> • • • </tt><button type="button">test</button></p>'

    # Categories <details> sections
    details_blocks = []
    for cat in CATEGORIES:
        cat_articles = [a for a in articles if a["category"] == cat]
        lines = [
            "<details>",
            f"<summary><tt>{html.escape(cat)}</tt></summary>",
        ]
        if cat_articles:
            for art in cat_articles:
                lines.append(
                    f'<p><tt>{html.escape(art["title"])}  • • • </tt>'
                    f'<a href="{html.escape(art["href"])}"><button type="button">Press here</button></a></p>'
                )
        else:
            lines.append('<p><tt>DOODLELAND  • • • </tt><button type="button">Press here</button></p>')
        lines.append("</details>")
        details_blocks.append("\n".join(lines))

    index_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>NEXUS</title>
</head>
<body>
<h1><tt>WELCOME TO NEXUS</tt></h1>

<p><tt>Nexus is a publishing network. Submit your article requests using </tt><button type="button">CLICK HERE</button><tt> There is a featured article every week! Keep in mind there is minimum word count to prevent stubs.</tt></p>

<h2><tt><i>featured</i></tt></h2>
{featured_html}

<h2><tt><i>all currently available articles</i></tt></h2>
{chr(10).join(details_blocks)}

</body>
</html>
"""
    (DIST_DIR / "index.html").write_text(index_html, encoding="utf-8")
    print(f"Built {len(articles)} article(s) into {DIST_DIR}/")


if __name__ == "__main__":
    build()
