# ProgrammaticAd Hub

The whole of programmaticadhub.com in one repo. GitHub Actions rebuilds it every two hours and GitHub Pages serves it.

| Address | What it is | Where it comes from |
| --- | --- | --- |
| `/` | Ad tech headlines, grouped by story | `feeds.csv`, `hub/news.py` |
| `/ads-txt-tracker/` | Daily ads.txt changes at large publishers | `publishers.csv`, `hub/tracker.py`, `hub/render.py` |
| `/directory/`, `/tools/...`, `/contact/` | The original site's pages | `app/` (React) |

- **Add or remove a news source:** edit `feeds.csv`. `weight` moves an outlet up or down. `filter` set to `ads` keeps only advertising stories.
- **Add or remove a publisher:** edit `publishers.csv`.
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

## Signups

`web3forms_key` sends each signup to the inbox behind that key. It does not keep a list or send the weekly email.
To automate that, use a newsletter service that can send from RSS, give it `/ads-txt-tracker/feed.xml`,
and put its form address in `newsletter_action`.

## Run it locally

```
pip install -r requirements.txt
cd app && npm ci && npm run build && cd ..
python -m hub.site            # or --offline to reuse saved data
```
