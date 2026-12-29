"""Publish gaming/ posts and pages to Cheats and Patches, reusing the finance blog's Blogger code.

Does nothing until gaming/config.json has the blog's own blog_id, so posts can never land on another blog.
"""
import datetime, hashlib, json, os, pathlib, sys, urllib.parse

HERE = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import publish_to_blogger as pb

OTHER_IDS = {"1606679267071833560", "296424209531543397", "1414076415014295029", "3001778460951866345"}  # his other blogs
pb.POSTS, pb.ARCHIVE, pb.STATE = HERE / "posts", HERE / "archive", HERE / "published.json"
pb.RAW = "https://raw.githubusercontent.com/ShubhanshuJaiswal/finance-blog/main/gaming/"
pb.BYLINE = ""
pb.STYLES = {k: v.replace("#729c0b", "#6d28d9").replace("#eef4dc", "#f1ecfb").replace("#212121", "#6d28d9").replace("#d9dccd", "#f1ecfb")
             for k, v in pb.STYLES.items()}  # the Blogger theme's colors


def scheduled(blog):
    """Queue posts whose json has a future "publish_at" (ISO time with offset): Blogger puts them live at that minute.
    A post whose time has passed is left to pb.main(), which publishes it at once."""
    done = json.loads(pb.STATE.read_text()) if pb.STATE.exists() else {}
    now = datetime.datetime.now(datetime.timezone.utc)
    base, headers = f"https://www.googleapis.com/blogger/v3/blogs/{blog}/posts", None
    auth = lambda: {"Authorization": f"Bearer {pb.access_token()}", "Content-Type": "application/json"}
    save = lambda: pb.STATE.write_text(json.dumps(done, indent=2) + "\n")
    for stem, rec in done.items():  # fill in the address of posts that had none while they were waiting
        if rec.get("url") or rec.get("draft"):
            continue
        headers = headers or auth()
        rec["url"] = pb.request(f"{base}/{rec['id']}?view=ADMIN", headers=headers).get("url", "")
        save()
    for f in sorted(pb.POSTS.glob("*.json")):
        meta, stem = json.loads(f.read_text()), f.stem
        if not meta.get("publish_at") or (stem in done and not done[stem].get("draft")):
            continue
        when = datetime.datetime.fromisoformat(meta["publish_at"])
        if when <= now + datetime.timedelta(minutes=2) and stem not in done:
            continue
        headers = headers or auth()
        body = pb.build(meta, stem, done)
        if stem not in done:
            seo = meta.get("seo", {})
            draft = pb.request(f"{base}/?isDraft=true", json.dumps({"kind": "blogger#post", "content": body, "labels": pb.labels(meta),
                               "title": seo.get("url_slug") or seo.get("keyword") or meta["title"]}).encode(), headers)
            done[stem] = {"id": draft["id"], "url": "", "hash": "", "draft": True}
            save()  # a failure below is retried on this draft, never posted twice
        q = "?publishDate=" + urllib.parse.quote(when.isoformat(timespec="seconds")) if when > now else ""
        r = pb.request(f"{base}/{done[stem]['id']}/publish{q}", b"", headers, "POST")
        digest = hashlib.sha256((meta["title"] + body).encode()).hexdigest()
        done[stem] = {"id": r["id"], "url": r.get("url", ""), "hash": digest, "publish_at": meta["publish_at"]}
        save()
        pb.request(f"{base}/{r['id']}", json.dumps({"title": meta["title"]}).encode(), headers, "PATCH")
        print(f"Scheduled: {meta['title']} -> {r.get('status')} {meta['publish_at']} {r.get('url', '')}")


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
        print("No blog_id in gaming/config.json yet: nothing published.")
        sys.exit(0)
    if blog in OTHER_IDS:
        sys.exit("gaming/config.json holds another blog's id. Refusing to publish.")
    os.environ["BLOGGER_BLOG_ID"] = blog
    scheduled(blog)
    pb.main()
    pages(blog)
