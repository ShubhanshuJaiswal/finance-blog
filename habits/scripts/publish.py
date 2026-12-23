"""Publish habits/ posts and pages to the habits blog, reusing the finance blog's Blogger code.

Does nothing until habits/config.json has the blog's own blog_id, so posts can never land on another blog.
"""
import hashlib, json, os, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import publish_to_blogger as pb

FINANCE_ID = "1606679267071833560"
pb.POSTS, pb.ARCHIVE, pb.STATE = HERE / "posts", HERE / "archive", HERE / "published.json"
pb.RAW = "https://raw.githubusercontent.com/ShubhanshuJaiswal/finance-blog/main/habits/"
pb.STYLES = {k: v.replace("#d6127e", "#25a186").replace("#bfe3ee", "#e5f0ee").replace("#13242e", "#25a186").replace("#d9dccd", "#e5f0ee")
             for k, v in pb.STYLES.items()}  # the Blogger theme's colors


def pages(blog):
    state = HERE / "published_pages.json"
    done = json.loads(state.read_text()) if state.exists() else {}
    todo = []
    for f in sorted((HERE / "pages").glob("*.json")):
        title, body = json.loads(f.read_text())["title"], f.with_suffix(".html").read_text()
        digest = hashlib.sha256((title + body).encode()).hexdigest()
        if done.get(f.stem, {}).get("hash") != digest:
            todo.append((f.stem, title, body, digest))
    if not todo:
        return
    headers = {"Authorization": f"Bearer {pb.access_token()}", "Content-Type": "application/json"}
    base = f"https://www.googleapis.com/blogger/v3/blogs/{blog}/pages"
    for stem, title, body, digest in todo:
        data, old = json.dumps({"title": title, "content": body}).encode(), done.get(stem)
        r = pb.request(f"{base}/{old['id']}" if old else base, data, headers, "PATCH" if old else "POST")
        done[stem] = {"id": r["id"], "url": r.get("url", ""), "hash": digest}
        state.write_text(json.dumps(done, indent=2) + "\n")
        print(f"Page: {title} -> {r.get('url', '')}")


if __name__ == "__main__":
    blog = json.loads((HERE / "config.json").read_text())["blog_id"].strip()
    if not blog:
        print("No blog_id in habits/config.json yet: nothing published.")
        sys.exit(0)
    if blog == FINANCE_ID:
        sys.exit("habits/config.json holds the finance blog's id. Refusing to publish.")
    os.environ["BLOGGER_BLOG_ID"] = blog
    pb.main()
    pages(blog)
