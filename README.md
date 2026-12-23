# finance-blog

Daily US personal-finance posts for **Finance in Everyday Life** (https://financeineverydaylife.blogspot.com/).

Each post is `posts/<slug>.html` (article body) plus `posts/<slug>.json` (title, topic, date, excerpt).
Pushing new posts runs `.github/workflows/publish.yml`, which sends any post not yet listed in
`published.json` to Blogger through the Blogger API v3 and records it there.

Secrets needed (Settings > Secrets and variables > Actions):
`BLOGGER_CLIENT_ID`, `BLOGGER_CLIENT_SECRET`, `BLOGGER_REFRESH_TOKEN`, `BLOGGER_BLOG_ID`.
