"""Publish confessions/ posts and pages to Confessions, Answered, reusing the finance blog's Blogger code.

Does nothing until confessions/config.json has the blog's own blog_id, so posts can never land on another blog.
"""
import hashlib, json, os, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import publish_to_blogger as pb

OTHER_IDS = {"1606679267071833560", "296424209531543397"}  # finance and habits blogs
pb.POSTS, pb.ARCHIVE, pb.STATE = HERE / "posts", HERE / "archive", HERE / "published.json"
pb.RAW = "https://raw.githubusercontent.com/ShubhanshuJaiswal/finance-blog/main/confessions/"
pb.STYLES = {k: v.replace("#729c0b", "#4a5578").replace("#eef4dc", "#eef0f6").replace("#212121", "#4a5578").replace("#d9dccd", "#eef0f6")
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
        print("No blog_id in confessions/config.json yet: nothing published.")
        sys.exit(0)
    if blog in OTHER_IDS:
        sys.exit("confessions/config.json holds another blog's id. Refusing to publish.")
    os.environ["BLOGGER_BLOG_ID"] = blog
    pb.main()
    pages(blog)
