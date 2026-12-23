# Refresh queue: older posts to rewrite for US readers

One per run (two runs a week), top to bottom. Tick a post ([x] + date) once it is live. Web addresses never change.

- [ ] how-to-choose-credit-card-for-your-needs
- [ ] choose-best-checking-account
- [ ] basics-of-federal-income-tax (use the 2027 brackets and standard deduction)
- [ ] what-is-cryptocurrency-and-bitcoin-and
- [ ] how-to-build-side-income
- [ ] teach-finance-to-kids
- [ ] term-insurance-vs-whole-life-insurance
- [ ] how-to-start-investing-in-nasdaq
- [ ] financial-planning-for-21-year-old
- [ ] basic-taxation-in-america
- [ ] why-bitcoin-is-above-21k-again (evergreen: what moves the Bitcoin price)
- [ ] how-does-one-protect-ones-wealth
- [ ] how-much-will-1-bitcoin-be-worth-in (evergreen: how to read Bitcoin price predictions; no forecasts of our own)
- [ ] why-did-bitcoin-value-drop-drastically (evergreen: why crypto crashes happen and how to limit the damage)
- [ ] what-cryptocurrencies-should-you-buy (evergreen: questions to ask before buying any crypto; name no picks)
- [ ] why-is-dogecoin-becoming-more-popular (evergreen: what meme coins are and their risks)
- [ ] understand-these-three-points-to-save (evergreen: money habits that hold up in any economy)
- [ ] how-to-fight-recession (evergreen: how to prepare your own money for a recession)
- [ ] the-next-big-thing-in-stock (evergreen: how to judge a hot stock trend; no picks)
- [ ] road-to-follow-your-passion (evergreen: how to afford a career change)
- [ ] finance-expectations-vs-reality
- [ ] will-investment-ever-rule-world (evergreen: why investing matters for ordinary households)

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
