# The Lantern Files on Facebook + Instagram: free posting setup

Until 31 Dec 2026 the teaser Reels go out through Zapier (1 task per post). From
1 Jan 2027 they go out free through Meta's own API, using the **Cross-post** GitHub Action
(`.github/workflows/crosspost.yml`). For that, the Action needs one access token. This is a
one-time setup of about 30 minutes, done on a computer.

Already known (no need to look them up):
- Facebook Page "The Lantern Files": `1498592036676531`
- Instagram @thelanternfile: `17841452765916551`

## 1. Business portfolio
1. Go to **business.facebook.com** and create a Business portfolio (or open the one you have).
2. Settings → Accounts → **Pages** → Add → your Page "The Lantern Files".
3. Settings → Accounts → **Instagram accounts** → Add → @thelanternfile.

## 2. A Meta app
1. Go to **developers.facebook.com** → My Apps → **Create app**.
2. Use case **Other** → type **Business** → connect it to the portfolio from step 1.
3. In the app dashboard, add the products **Instagram** (API setup with Facebook Login) and
   **Facebook Login for Business**. Leave the app in Development mode: you only post to your
   own accounts, so no App Review is needed.

## 3. A token that never expires
1. business.facebook.com → Settings → Users → **System users** → Add.
   Name: `lantern-poster`, role **Admin**.
2. Click it → **Assign assets**: the Page (full control), the Instagram account (full control)
   and the app (full control).
3. **Generate new token** → choose your app → expiration **Never** → tick:
   `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`,
   `instagram_basic`, `instagram_content_publish`, `business_management`.
4. Copy the token. Never paste it in a chat, file or commit.

## 4. Put the token in GitHub
github.com/chammadlhr-lgtm/neuronbrief-videos → Settings → Secrets and variables → Actions →
**New repository secret**:
- Name: `LANTERN_META_ACCESS_TOKEN`
- Value: the token

That's all. Then tell Claude "Lantern Meta token added", and the next run tests it with a
dry run before posting.

## How it runs
- The Lantern daily run writes `crosspost/lantern-<date>.json` (`"account": "lantern"`) on
  teaser days. The Action posts the Reel to Instagram and the Facebook Page within a few
  minutes and writes the links back into that file.
- Without the secret the Action marks the request `skipped_no_credentials`; nothing breaks.

## Troubleshooting
- `(#10)` / `OAuthException` → the system user is missing an asset or a permission (step 3).
- `not an Instagram Business` → @thelanternfile must be a **Business** account linked to the Page.
- `video URL returned 404` → the teaser file was removed from `lantern/teasers/`.
