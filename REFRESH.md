# Refresh queue: older posts to rewrite for US readers

One per run (two runs a week), top to bottom. Tick a post ([x] + date) once it is live. Web addresses never change.

All 22 posts were handled on 2026-12-24 after the blog audit.

- [x] how-to-choose-credit-card-for-your-needs (rewritten 2026-12-24)
- [x] choose-best-checking-account (rewritten 2026-12-24)
- [x] basics-of-federal-income-tax (rewritten 2026-12-24)
- [x] what-is-cryptocurrency-and-bitcoin-and (rewritten 2026-12-24)
- [x] how-to-build-side-income (rewritten 2026-12-24)
- [x] teach-finance-to-kids (rewritten 2026-12-24)
- [x] term-insurance-vs-whole-life-insurance (rewritten 2026-12-24)
- [x] how-to-start-investing-in-nasdaq (rewritten 2026-12-24)
- [x] financial-planning-for-21-year-old (rewritten 2026-12-24)
- [x] how-does-one-protect-ones-wealth (rewritten 2026-12-24)
- [x] how-to-fight-recession (rewritten 2026-12-24)
- [x] why-bitcoin-is-above-21k-again (moved to drafts 2026-12-24)
- [x] how-much-will-1-bitcoin-be-worth-in (moved to drafts 2026-12-24)
- [x] what-cryptocurrencies-should-you-buy (moved to drafts 2026-12-24)
- [x] why-did-bitcoin-value-drop-drastically (moved to drafts 2026-12-24)
- [x] why-is-dogecoin-becoming-more-popular (moved to drafts 2026-12-24)
- [x] the-next-big-thing-in-stock (moved to drafts 2026-12-24)
- [x] will-investment-ever-rule-world (moved to drafts 2026-12-24)
- [x] finance-expectations-vs-reality (moved to drafts 2026-12-24)
- [x] road-to-follow-your-passion (moved to drafts 2026-12-24)
- [x] understand-these-three-points-to-save (moved to drafts 2026-12-24)
- [x] basic-taxation-in-america (moved to drafts 2026-12-24; merged into basics-of-federal-income-tax)

## How to refresh one post
1. Originals are backed up in `archive/originals/`. Rewrite `archive/<slug>.html` in full: 500-900 words, same structure as
   `archive/what-is-etf.html` and `archive/taxation-on-crypto-investment.html` (cover image, lede, table or worked example, h2/h3
   sections, FAQ, bottom line, Keep reading, sources). The archive files hold finished HTML with inline styles: write with the
   short classes from SEO.md, then pass the body through `styled()` in scripts/publish_to_blogger.py.
2. Update `archive/<slug>.json`: keep `id` and `url`; set `title` (primary keyword first), `topic`, 3-5 `labels`, `cover`.
   Run `python3 -B scripts/make_images.py archive/<slug>.json`, look at the picture, and put it at the top of the HTML using
   `img(meta["image"], title)` from the same script. No old photos.
3. In `archive_actions.json` > `redate`, add `"<slug>": {"id": "...", "published": "<today>T01:00:00-08:00"}` (use -07:00 in US
   daylight saving time; five minutes apart for the second post). Never change `to_draft` or existing entries.
4. If the title changed, update the link text for that post in other archive files' "Keep reading" lists.
