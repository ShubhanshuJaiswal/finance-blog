# SEO checklist for every post

Audience: US readers searching Google for personal-finance answers.

## 1. Keyword research (free)
- After picking the day's angle, list 6-10 candidate search phrases and check them in ONE call to
  Uplika `research_google_keywords` (country "US", max 30). It is free; never call it per keyword.
- Pick a **primary keyword**: real monthly searches (ideally 1,000+), clearly matching the post.
  Prefer evergreen "how to / what is / best way" phrases over news phrases nobody searches
  (example: "fed rate hike credit cards" = 10/month; "how to pay off credit card debt" = 8,100/month).
- Pick 3-5 **secondary keywords** from the results/ideas.

## 2. On-page rules
- Title (50-70 characters): starts with or contains the primary keyword, natural sentence case,
  includes the year when timely. No clickbait, no excess punctuation.
- Primary keyword in: the first sentence of the lede, at least one h2, the image alt (the title),
  and naturally 3-5 times in the body. Never stuff keywords.
- Secondary keywords in h2/h3 headings and body where they fit naturally.
- End the body with `<h2>Frequently asked questions</h2>` and 3-4 `<h3>question</h3><p>answer</p>`
  pairs written as people search them ("Is a balance transfer credit card worth it in 2026?").
  Answers: 1-3 sentences, plain text inside a single <p>. Place it before the takeaway div.
- 2+ outbound links to authoritative sources (IRS, Fed, CFPB, SSA, FDIC, major outlets).

## 3. Post .json fields
```
"labels": ["3-5 specific category labels, e.g. Credit cards", "Debt payoff"],
"seo": {
  "keyword": "primary keyword",
  "keywords": ["secondary 1", "secondary 2", "secondary 3"],
  "description": "140-160 characters, includes the primary keyword, says what the reader gets",
  "url_slug": "primary keyword plus 1-3 words, lowercase, no stop-word padding"
}
```

## 4. What the publisher does automatically
- Creates the Blogger post with `url_slug` first, so the URL is short and keyword-rich.
- Adds topic + labels as Blogger labels, cover and chart images with alt text,
  a "Keep reading" block linking up to 3 earlier posts (same topic first),
  and FAQPage structured data (JSON-LD). Blogger itself adds the BlogPosting data.

## 5. Search description (the owner pastes it by hand)
The publisher cannot set Blogger's Search Description field. So the final summary to the owner of
every run must end with this block, ready to copy:
- the post's Blogspot link
- the exact `seo.description` text on its own line (140-155 characters)
- "Paste into Blogger > Posts > this post > Post settings > Search Description > Update"

## 6. Pictures
Drawn by scripts/make_images.py in the blog theme's green (#729c0b). Covers carry no title: the theme prints it below and
crops the picture. `cover.stat` (the post's best number) and a short `stat_label` appear beside a topic icon.
To redraw a picture that is already published, add `"image_version": "-v2"` (then -v3...) to the post's .json.

## 7. US only (owner, 2026-12-23)
Every post, title, example, figure, source and keyword is for US readers: dollars, US law, IRS/Fed/SEC/FDIC sources, US products,
American spelling. No India-specific topics. Link only to US-focused posts.

## 8. Topics competitors cover (US searches/month)
From competitor sitemaps, checked with US search volumes on 2026-12-24. Cover the topic in our own words: never copy a competitor's text, titles or structure.
Sites read: NerdWallet, Ramsey Solutions, The Penny Hoarder, Get Rich Slowly, Money Under 30 and others. When the day's news angle has under
1,000 searches, write one of these instead and tick it with the date:
- [ ] debt snowball method (18,100), with a worked payoff table
- [ ] dollar cost averaging (18,100)
- [ ] how to build credit (14,800)
- [ ] overdraft fee: how to get one refunded (14,800)
- [ ] how to improve your credit score (8,100)
- [ ] pay yourself first (2,900)
- [ ] how much emergency fund should I have (2,900)
- [ ] debt avalanche vs snowball (1,600): only if clearly different from the snowball post
- [ ] index funds for beginners (1,000)
Already covered: 50 30 20 rule (40,500, the $5,000 budget post), how much life insurance do i need (6,600, term life post).
