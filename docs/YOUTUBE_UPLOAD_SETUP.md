# Free YouTube uploads without Zapier (one-time setup, about 15 minutes)

Why: Zapier's free plan throttles YouTube uploads ("429 Too Many Requests" / "This action has been throttled
without retry": 25, 26 and 27 Dec 2026) and every upload costs one of the 100 monthly tasks. With this setup a
scheduled run pushes `ytupload/<name>.json` and the "YouTube upload" GitHub Action uploads the MP4 straight to
YouTube with Google's free API (10,000 quota units a day; one upload = 1,600, so up to 6 a day across both channels).
Until the secrets exist, the Action writes `skipped_no_credentials` and the runs keep using Zapier.

## 1. Google Cloud project (once)
1. Open https://console.cloud.google.com/ signed in as the Google account that owns both channels. Create a project, e.g. "channel-uploads".
2. APIs & Services > Library > "YouTube Data API v3" > Enable.
3. APIs & Services > OAuth consent screen: User type External; app name "Channel uploads"; your email as support and developer contact. Scopes: none needed here. Test users: add your Gmail.
4. **Publish the app** (OAuth consent screen > Publish app > In production). Without this, Google expires the refresh token after 7 days. Google will not review it for personal use; you just see an "unverified app" warning when you sign in (click Advanced > Go to ...).
5. APIs & Services > Credentials > Create credentials > OAuth client ID > Application type **Desktop app**. Copy the Client ID and Client secret.

## 2. Get one refresh token per channel (on your computer, needs Python 3)
```
git clone https://github.com/chammadlhr-lgtm/neuronbrief-videos --depth 1 --filter=blob:none --sparse
cd neuronbrief-videos && git sparse-checkout set tools
python3 tools/yt_get_refresh_token.py <CLIENT_ID> <CLIENT_SECRET>
```
Sign in, choose the **Neuron Brief** channel when Google asks which account/channel, allow access, copy the printed token.
Run it again and choose **The Lantern Files** for the second token.

## 3. GitHub secrets
Repo > Settings > Secrets and variables > Actions > New repository secret:
- `YT_CLIENT_ID`, `YT_CLIENT_SECRET`
- `YT_REFRESH_TOKEN_NB` (Neuron Brief token), `YT_REFRESH_TOKEN_LANTERN` (Lantern token)

## 4. Check it
Actions > "YouTube upload" > Run workflow, file `ytupload/test-dry-run.json`, tick dry_run. The file's results
should say `dry_run_ok` with the right channel name. Nothing is uploaded.

The Action checks the channel title before every upload (a Neuron Brief token can never post to Lantern),
never uploads a request twice, and also sets the thumbnail and playlist when the request names them.
