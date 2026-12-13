# Cross-posting setup (Instagram Reels + Facebook Page)

Free, no Zapier. After every YouTube upload the slot writes `crosspost/<date>-s<slot>.json`;
the **Cross-post** GitHub Action (`.github/workflows/crosspost.yml`) posts the same MP4 to
Instagram Reels and your Facebook Page through Meta's Graph API and writes the links back into
that file. Until the three secrets below exist, the Action just marks each post
`skipped_no_credentials` — nothing breaks.

## One-time setup (about 30–45 minutes)

### 1. Accounts
1. Create an Instagram account for the channel (e.g. @neuronbrief) and switch it to a
   **Professional account** (Creator or Business): Instagram → Settings → Account type and tools.
2. Create a **Facebook Page** for Neuron Brief (facebook.com/pages/create).
3. Link them: Facebook Page → Settings → Linked accounts → Instagram → Connect.

### 2. Meta Business portfolio + app
1. Go to business.facebook.com and create a Business portfolio. Add your Page and your Instagram
   account to it (Settings → Accounts → Pages / Instagram accounts).
2. Go to developers.facebook.com → My Apps → **Create app** → use case "Other" → type **Business**
   → attach it to the Business portfolio. Development mode is fine: you are only posting to
   accounts you own, so no App Review is needed.
3. In the app dashboard add the products **Instagram** (Instagram API with Facebook Login) and
   **Facebook Login for Business**.

### 3. A token that never expires (System User)
1. business.facebook.com → Settings → Users → **System users** → Add → name "neuronbrief-poster",
   role **Admin**.
2. Click the system user → **Assign assets**: your Page (full control), your Instagram account
   (full control) and your app (full control).
3. Click **Generate new token** → pick your app → expiration **Never** → tick these permissions:
   `pages_show_list`, `pages_read_engagement`, `pages_manage_posts`, `instagram_basic`,
   `instagram_content_publish`, `business_management`. Copy the token.

### 4. Find your IDs
Open the Graph API Explorer (developers.facebook.com/tools/explorer), paste the token in
"Access Token" and run:

    me/accounts?fields=id,name,instagram_business_account

- `id` of your Page → **FB_PAGE_ID**
- `instagram_business_account.id` → **IG_USER_ID**

### 5. Add the secrets to GitHub
github.com/chammadlhr-lgtm/neuronbrief-videos → Settings → Secrets and variables → Actions →
**New repository secret**, three times:

| Name | Value |
|---|---|
| `META_ACCESS_TOKEN` | the system-user token |
| `IG_USER_ID` | the Instagram account ID |
| `FB_PAGE_ID` | the Page ID |

Never put the token in a file, chat or commit.

### 6. Test
GitHub → Actions → **Cross-post** → Run workflow → file
`crosspost/2026-12-12-s1.json`, tick **dry_run** → Run. Both platforms should show
`dry_run_ok` in that file. Then run it again without dry_run to really post that video
(only works while its MP4 is still in `videos/`, i.e. within 7 days).

## How it runs day to day
- Every slot writes a request file after its YouTube upload; the Action starts within seconds and
  takes about 1–5 minutes (Instagram has to process the video).
- Results land in the same file: `"status": "posted"` with the Reel link, or `"failed"` with
  Meta's error message. The daily summary reports them.
- A file already marked `posted` is never posted twice, unless you re-run it by hand.
- Limits: Instagram allows 50 API posts per 24 h; we use 3.

## Troubleshooting
- `OAuthException` / `(#10) permission` → the token is missing a permission or the system user
  isn't assigned to the Page / Instagram account (step 3).
- `The user is not an Instagram Business` → the Instagram account isn't Professional or isn't
  linked to the Page (step 1).
- `video URL returned 404` → the MP4 was already cleaned up (older than 7 days).
