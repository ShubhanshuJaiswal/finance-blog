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
import sys
import urllib.error
import urllib.parse
import urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
POSTS = ROOT / "posts"
STATE = ROOT / "published.json"
RAW = "https://raw.githubusercontent.com/ShubhanshuJaiswal/finance-blog/main/"

# Blogger themes ignore the blog page's CSS classes, so give each one inline styles.
STYLES = {
    'class="lede"': 'style="font-size:1.15em;border-left:5px solid #d6127e;padding-left:14px"',
    'class="takeaway"': 'style="background:#bfe3ee;padding:6px 20px 12px;border-radius:6px;margin:28px 0"',
    'class="note"': 'style="font-size:.9em;color:#4d5e66"',
    'class="sources"': 'style="font-size:.9em;color:#4d5e66"',
    'class="table"': 'style="overflow-x:auto"',
    'class="stack"': 'style="border-collapse:collapse;width:100%"',
    "<th>": '<th style="text-align:left;padding:6px 8px;border-bottom:2px solid #13242e">',
    "<td>": '<td style="padding:6px 8px;border-bottom:1px solid #d9dccd">',
}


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


def build(meta, stem):
    body = styled((POSTS / f"{stem}.html").read_text())
    alt = meta["title"].replace('"', "&quot;")
    if meta.get("chart_image"):
        chart = img(meta["chart_image"], meta.get("chart", {}).get("title", alt).replace('"', "&quot;"))
        mark = "</table></div>"
        body = body.replace(mark, mark + "\n" + chart, 1) if mark in body else body + chart
    if meta.get("image"):
        body = img(meta["image"], alt) + "\n" + body
    return body


def main():
    done = json.loads(STATE.read_text()) if STATE.exists() else {}
    work = []
    for meta_file in sorted(POSTS.glob("*.json")):
        meta = json.loads(meta_file.read_text())
        body = build(meta, meta_file.stem)
        digest = hashlib.sha256((meta["title"] + body).encode()).hexdigest()
        if done.get(meta_file.stem, {}).get("hash") != digest:
            work.append((meta_file.stem, meta, body, digest))
    if not work:
        print("Nothing new to publish.")
        return
    token = access_token()
    blog = env("BLOGGER_BLOG_ID")
    headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
    for stem, meta, body, digest in work:
        post = {"title": meta["title"], "content": body, "labels": [meta.get("topic", "Personal finance")]}
        old = done.get(stem)
        if old:
            result = request(f"https://www.googleapis.com/blogger/v3/blogs/{blog}/posts/{old['id']}",
                             json.dumps(post).encode(), headers, "PATCH")
            verb = "Updated"
        else:
            result = request(f"https://www.googleapis.com/blogger/v3/blogs/{blog}/posts/",
                             json.dumps(dict(post, kind="blogger#post")).encode(), headers)
            verb = "Published"
        done[stem] = {"id": result["id"], "url": result.get("url", ""), "hash": digest}
        STATE.write_text(json.dumps(done, indent=2) + "\n")
        print(f"{verb}: {meta['title']} -> {result.get('url', result['id'])}")


if __name__ == "__main__":
    main()
