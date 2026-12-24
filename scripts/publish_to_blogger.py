"""Publish new or changed posts in posts/ to Blogger, with their images.

Each post is two files in posts/:
  <slug>.html  - the article body as an HTML fragment
  <slug>.json  - {"title": "...", "topic": "...", "date": "YYYY-MM-DD", "excerpt": "..."}

Posts already sent are recorded in published.json, so each one goes out once.
Credentials come from environment variables (GitHub Actions secrets):
  BLOGGER_CLIENT_ID, BLOGGER_CLIENT_SECRET, BLOGGER_REFRESH_TOKEN, BLOGGER_BLOG_ID
"""
import hashlib
import json
import os
import pathlib
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
POSTS = ROOT / "posts"
ARCHIVE = ROOT / "archive"  # posts written before this repo; originals/ holds untouched backups
STATE = ROOT / "published.json"
RAW = "https://raw.githubusercontent.com/ShubhanshuJaiswal/finance-blog/main/"

# Blogger themes ignore the blog page's CSS classes, so give each one inline styles.
STYLES = {
    'class="lede"': 'style="font-size:1.15em;border-left:5px solid #729c0b;padding-left:14px"',
    'class="takeaway"': 'style="background:#eef4dc;padding:6px 20px 12px;border-radius:6px;margin:28px 0"',
    'class="note"': 'style="font-size:.9em;color:#4d5e66"',
    'class="sources"': 'style="font-size:.9em;color:#4d5e66"',
    'class="table"': 'style="overflow-x:auto"',
    'class="stack"': 'style="border-collapse:collapse;width:100%"',
    "<th>": '<th style="text-align:left;padding:6px 8px;border-bottom:2px solid #212121">',
    "<td>": '<td style="padding:6px 8px;border-bottom:1px solid #d9dccd">',
}

# Visible author line under the opening paragraph. The habits and confessions publishers set this to "".
BYLINE = ('<p class="byline-author" style="font-size:.9em;color:#4d5e66">By <a href="https://financeineverydaylife.blogspot.com/p/about.html" '
          'rel="author">Shubhanshu Jaiswal</a></p>')


def with_byline(body):
    """Put the author line after the opening paragraph, so homepage previews start with the post itself."""
    m = re.search(r'<p (?:class="lede"|style="font-size:1\.15em;border-left).*?</p>', body, re.S) or re.match(r'\s*<p style="text-align:center"><img [^>]*></p>', body)
    return body[:m.end()] + "\n" + BYLINE + body[m.end():] if m and BYLINE else BYLINE + body


def env(name):
    value = os.environ.get(name, "").strip()
    if not value:
        sys.exit(f"Missing secret {name}. Add it in the repo's Settings > Secrets and variables > Actions.")
    return value


def request(url, data=None, headers=None, method=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        sys.exit(f"{e.code} from {url.split('?')[0]}: {e.read().decode()[:500]}")


def access_token():
    body = urllib.parse.urlencode({
        "client_id": env("BLOGGER_CLIENT_ID"),
        "client_secret": env("BLOGGER_CLIENT_SECRET"),
        "refresh_token": env("BLOGGER_REFRESH_TOKEN"),
        "grant_type": "refresh_token",
    }).encode()
    return request("https://oauth2.googleapis.com/token", body)["access_token"]


def styled(html):
    for old, new in STYLES.items():
        html = html.replace(old, new)
    return html


def img(path, alt):
    return (f'<p style="text-align:center"><img src="{RAW}{path}" alt="{alt}" '
            f'style="max-width:100%;height:auto;border-radius:6px" /></p>')


def faq_schema(body):
    """FAQPage JSON-LD from the post's 'Frequently asked questions' section (h3 question, p answer)."""
    m = re.search(r"<h2>\s*Frequently asked questions\s*</h2>(.*?)(?=<h2|<div class=|<p class=\"sources|$)", body, re.S | re.I)
    if not m:
        return None
    strip = lambda h: re.sub(r"<[^>]+>", "", h).strip()
    pairs = re.findall(r"<h3>(.*?)</h3>\s*<p>(.*?)</p>", m.group(1), re.S)
    if not pairs:
        return None
    return {"@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": strip(q), "acceptedAnswer": {"@type": "Answer", "text": strip(a)}}
        for q, a in pairs]}


def schema(body):
    """FAQPage data only: Blogger adds its own BlogPosting block (headline, dates, author) to every post."""
    faq = faq_schema(body)
    if not faq:
        return ""
    data = json.dumps({"@context": "https://schema.org", **faq}, ensure_ascii=False)
    return '<script type="application/ld+json">' + data.replace("</", "<\\/") + "</script>"


def related(meta, stem, done):
    """Up to 3 earlier posts, same topic first: internal links for readers and search engines."""
    earlier = []
    for f in POSTS.glob("*.json"):
        if f.stem == stem or f.stem not in done or not done[f.stem].get("url"):
            continue
        m = json.loads(f.read_text())
        if m.get("date", "") < meta.get("date", "") or (m.get("date") == meta.get("date") and f.stem < stem):
            earlier.append((m.get("topic") == meta.get("topic"), m.get("date", ""), m["title"], done[f.stem]["url"]))
    earlier.sort(reverse=True)
    if not earlier:
        return ""
    items = "".join(f'<li><a href="{u}">{t}</a></li>' for _, _, t, u in earlier[:3])
    return f"<h2>Keep reading</h2><ul>{items}</ul>"


def build(meta, stem, done=None):
    body = styled((POSTS / f"{stem}.html").read_text())
    alt = meta["title"].replace('"', "&quot;")
    if meta.get("chart_image"):
        chart = img(meta["chart_image"], meta.get("chart", {}).get("title", alt).replace('"', "&quot;"))
        mark = "</table></div>"
        body = body.replace(mark, mark + "\n" + chart, 1) if mark in body else body + chart
    if meta.get("image"):
        body = img(meta["image"], alt) + "\n" + body
    links = related(meta, stem, done or {})
    if links:
        cut = body.find('<p style="font-size:.9em;color:#4d5e66">Sources:')
        body = body[:cut] + links + body[cut:] if cut > 0 else body + links
    return with_byline(body) + "\n" + schema(body)


def labels(meta):
    out = [meta.get("topic", "Personal finance")] + meta.get("labels", [])
    # Labels are case-sensitive: older posts and the blog's menu use this spelling.
    out = ["Financial Independence" if l.lower() == "financial independence" else l for l in out]
    return list(dict.fromkeys(l.strip() for l in out if l.strip()))[:6]


def archive_work(done):
    """Edited copies of posts that already exist on Blogger: always updated in place by id, never created."""
    work = []
    plan = ROOT / "archive_actions.json"
    drafts = json.loads(plan.read_text()).get("to_draft", {}) if plan.exists() else {}
    for f in sorted(ARCHIVE.glob("*.json")):
        if f.stem in drafts:
            continue
        meta = json.loads(f.read_text())
        body = (ARCHIVE / f"{f.stem}.html").read_text()
        faq = schema(body)
        body = with_byline(body) + faq if faq else with_byline(body)
        key = f"archive/{f.stem}"
        digest = hashlib.sha256((meta["title"] + body + ",".join(meta["labels"])).encode()).hexdigest()
        if done.get(key, {}).get("hash") != digest:
            done.setdefault(key, {"id": meta["id"], "url": meta["url"], "hash": ""})
            work.append((key, meta, body, digest))
    return work


def actions(blog):
    """One-time changes listed in archive_actions.json: move posts to drafts (nothing is deleted) or change their date."""
    plan_file, state = ROOT / "archive_actions.json", ROOT / "archive_actions_done.json"
    if not plan_file.exists():
        return
    plan = json.loads(plan_file.read_text())
    done = json.loads(state.read_text()) if state.exists() else {}
    jobs = [(f"draft/{k}", i, None) for k, i in plan.get("to_draft", {}).items()]
    jobs += [(f"date/{k}/{v['published']}", v["id"], v["published"]) for k, v in plan.get("redate", {}).items()]
    jobs = [j for j in jobs if j[0] not in done]
    if not jobs:
        return
    headers = {"Authorization": f"Bearer {access_token()}", "Content-Type": "application/json"}
    base = f"https://www.googleapis.com/blogger/v3/blogs/{blog}/posts"
    for key, pid, date in jobs:
        time.sleep(1)
        if date:
            r = request(f"{base}/{pid}", json.dumps({"published": date}).encode(), headers, "PATCH")
        else:
            r = request(f"{base}/{pid}/revert", b"", headers, "POST")
        done[key] = {"status": r.get("status"), "published": r.get("published"), "url": r.get("url")}
        state.write_text(json.dumps(done, indent=2) + "\n")
        print(f"Action: {key} -> {r.get('status')} {r.get('published')} {r.get('url')}")


def pages(blog):
    """Update existing Blogger pages from pages/<name>.html + .json {"title", "url_path"}. Creates one only if its json has "create": true. Never deletes."""
    folder, state = ROOT / "pages", ROOT / "published_pages.json"
    done = json.loads(state.read_text()) if state.exists() else {}
    todo = []
    for f in sorted(folder.glob("*.json")):
        meta, body = json.loads(f.read_text()), f.with_suffix(".html").read_text()
        body += schema(body)
        digest = hashlib.sha256((meta["title"] + body).encode()).hexdigest()
        if done.get(f.stem) != digest:
            todo.append((f.stem, meta, body, digest))
    if not todo:
        return
    headers = {"Authorization": f"Bearer {access_token()}", "Content-Type": "application/json"}
    base = f"https://www.googleapis.com/blogger/v3/blogs/{blog}/pages"
    live = request(base, headers=headers).get("items", [])
    for stem, meta, body, digest in todo:
        match = [x for x in live if x.get("url", "").endswith(meta["url_path"])]
        if not match and meta.get("create"):
            r = request(base, json.dumps({"title": meta["title"], "content": body}).encode(), headers, "POST")
            done[stem] = digest
            state.write_text(json.dumps(done, indent=2) + "\n")
            print(f"Page created: {meta['title']} -> {r.get('url', '')}")
            continue
        if not match:
            print(f"No page at {meta['url_path']}: skipped.")
            continue
        r = request(f"{base}/{match[0]['id']}", json.dumps({"title": meta["title"], "content": body}).encode(), headers, "PATCH")
        done[stem] = digest
        state.write_text(json.dumps(done, indent=2) + "\n")
        print(f"Page updated: {meta['title']} -> {r.get('url', '')}")


def main():
    done = json.loads(STATE.read_text()) if STATE.exists() else {}
    work = []
    for meta_file in sorted(POSTS.glob("*.json")):
        meta = json.loads(meta_file.read_text())
        body = build(meta, meta_file.stem, done)
        digest = hashlib.sha256((meta["title"] + body).encode()).hexdigest()
        if done.get(meta_file.stem, {}).get("hash") != digest:
            work.append((meta_file.stem, meta, body, digest))
    work += archive_work(done)
    if not work:
        print("Nothing new to publish.")
        return
    token = access_token()
    blog = env("BLOGGER_BLOG_ID")
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    for stem, meta, body, digest in work:
        time.sleep(1)  # stay well under Blogger's rate limit
        post = {"title": meta["title"], "content": body, "labels": meta["labels"] if stem.startswith("archive/") else labels(meta)}
        old = done.get(stem)
        if old:
            result = request(f"https://www.googleapis.com/blogger/v3/blogs/{blog}/posts/{old['id']}",
                             json.dumps(post).encode(), headers, "PATCH")
            verb = "Updated"
        else:
            # Blogger builds the post's URL from the title it is created with, so create it
            # with the short keyword phrase (a clean, keyword-rich URL), then set the real title.
            url_title = meta.get("seo", {}).get("url_slug") or meta.get("seo", {}).get("keyword") or meta["title"]
            result = request(f"https://www.googleapis.com/blogger/v3/blogs/{blog}/posts/",
                             json.dumps(dict(post, kind="blogger#post", title=url_title)).encode(), headers)
            if url_title != meta["title"]:
                result = request(f"https://www.googleapis.com/blogger/v3/blogs/{blog}/posts/{result['id']}",
                                 json.dumps({"title": meta["title"]}).encode(), headers, "PATCH")
            verb = "Published"
        done[stem] = {"id": result["id"], "url": result.get("url", ""), "hash": digest}
        STATE.write_text(json.dumps(done, indent=2) + "\n")
        print(f"{verb}: {meta['title']} -> {result.get('url', result['id'])}")


if __name__ == "__main__":
    main()
    pages(env("BLOGGER_BLOG_ID"))
    actions(env("BLOGGER_BLOG_ID"))
