# ProgrammaticAd Hub

The whole of programmaticadhub.com in one repo. GitHub Actions rebuilds it every hour and GitHub Pages serves it.

| Address | What it is | Where it comes from |
| --- | --- | --- |
| `/` | Top news, grouped by story | `feeds.csv`, `hub/news.py` |
| `/latest/` | Every headline from the last 7 days | same |
| `/ctv/` | CTV advertising news | feeds marked `ctv` in `feeds.csv`, plus CTV headlines from the rest |
| `/ads-txt-tracker/` | Daily ads.txt changes at the sites Americans visit most | `publishers.csv`, `data/top_sites_us.csv`, `hub/tracker.py` |
| `/ctv/app-ads-txt/` | Daily app-ads.txt changes at companies with CTV apps | `ctv_publishers.csv`, `hub/tracker.py` |
| `/contact/` | Contact form | `hub/site.py` |

The directory and the tools (calculators, creative resizer, OpenRTB simulator, supply path inspector) are switched off for now. Their code is kept in `app/` and is not published.

- **Add or remove a news source:** edit `feeds.csv`. `weight` moves an outlet up or down. `filter` set to `ads` keeps only advertising stories.
- **Add or remove a publisher:** edit `publishers.csv` (websites) or `ctv_publishers.csv` (CTV).
- **Refresh the US site list:** Actions > Find top sites > Run workflow. It takes about 15 minutes.
- **Hourly timer:** the Cloudflare Worker `hub-timer` starts the update, because GitHub's own schedule is unreliable. Its secret `GITHUB_TOKEN` expires; renew it before then.
- **Sell the sponsor slot:** in `config.json`, set `"sponsor": {"name": "...", "text": "...", "url": "https://..."}`.
- **Weekly LinkedIn drafts:** `data/posts/`, one file per finished week.

## First publish (trial address)

1. **Settings > Pages**: set Source to **GitHub Actions**.
2. **Actions > Update and publish > Run workflow**.
3. Open https://whimsicalcoder.github.io/programmaticadhub/. This address is hidden from search engines.
4. In the run's log, look at the `python -m hub.site` step for feeds or publishers that could not be read, and fix or remove them.

## Move programmaticadhub.com here

1. **Settings > Pages > Custom domain**: enter `programmaticadhub.com`.
2. Where the domain's DNS is managed, note the current records first, then replace only the ones that point the website:
   - `A` records for `@`: `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153`
   - `CNAME` for `www`: `whimsicalcoder.github.io`
   - Leave `MX` and `TXT` records alone; they run email.
3. In `config.json`, set `site_url` to `https://programmaticadhub.com`. That push republishes the site for the new address.
4. When GitHub shows the certificate is ready, tick **Enforce HTTPS**.
5. Point `news.programmaticadhub.com` at the new home page, or leave it running until you are happy.

To go back, restore the DNS records you noted.

## Weekly email

Signups go to the Buttondown list named in `newsletter_action`. Two ways to send:

- **By hand, free up to 100 subscribers:** each Monday, paste the newest file from `data/posts/` into Buttondown and send.
- **Automatically:** turn on Buttondown's paid RSS-to-email add-on and give it `/ads-txt-tracker/feed.xml`, which gets one item per finished week.

## Run it locally

```
pip install -r requirements.txt
python -m hub.site            # or --offline to reuse saved data
```

## Buyer's take

Short comments on a few headlines. They live in `data/takes.json`, newest day shown on the front page for up to four days, all of them at `/buyers-take/`. Each entry has `date`, `source`, `title`, `url` and `take`. Only add a take after a person has read and approved it: whatever is in the file goes live. With no takes, the column and its menu link are hidden.

## DIRECT or not?

`python -m hub.direct ctv` compares the DIRECT lines of the CTV companies' app-ads.txt files with every SSP's sellers.json and saves `data/ctv/direct.json`. `hub/claims.py` turns that into `/direct-or-not/`. The hourly job starts the check once a week, on Monday. A check that reads far fewer files than the last one is not saved. `FAMILIES` in `hub/direct.py` lists companies with one owner: add to it when a sister company is reported as an intermediary. Never word a mismatch as fraud.

`"show_tracker": false` in `config.json` hides the links to the ads.txt tracker. The daily check goes on. Set it to `true` to bring the links back.
