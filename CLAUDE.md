# Run rules for this repo

These rules apply to every scheduled run here: the Neuron Brief Shorts slots, the weekly review and The Lantern Files.
- Never ask the owner anything (owner, 21 Dec 2026): decide yourself, act, and report what you did and why in the run's notification or report.
- Owner, 30 Dec 2026: "Don't ever bother me again, do what you must to post." Never wait on the owner or hand a failure back to them: fix it yourself and keep the video moving until it is posted (within the upload rules below). Notify only with results, or for something only the owner can do (a sign-in, a secret, an account setting).
- "Growth rules" below were set by the owner on 14 Dec 2026. Where they differ from a task prompt, they win.
- "Token efficiency" rules only change HOW the work is done. The task prompt always wins on quality and fact-checking: never skip a required check or step to save tokens.

## Three Shorts a day + Instagram and Facebook (owner, 28 Dec 2026; wins over every older line below or above that says otherwise)
- The owner asked for three Neuron Brief Shorts a day, each also posted to Instagram and Facebook. Slots 1, 2 and 3 are all active. Ignore "one Short a day" and "slots 2 and 3 are switched off". Slot 1 may write the day's packages as its task prompt says; slot 3 does the cleanup and the daily summary.
- Zapier MCP tool calls use no tasks until 5 Jan 2027, 12:00 ET (checked on help.zapier.com, 28 Dec 2026). Until then the Zapier budget, monthly_task_budget and monthly_upload_cap do not block any Neuron Brief upload or social post, nor Lantern ones.
- Until then, post every Short to Instagram and Facebook through Zapier as in "Neuron Brief on Instagram + Facebook" (this also covers 1-5 Jan). Use request and log files for your own slot number (-s1, -s2, -s3), not only s1.
- From 5 Jan 2027, 12:00 ET: each successful MCP call uses 1 task. 100 free tasks a month cannot carry three Shorts a day; follow the budget rules again and tell the owner what did not go out.
- Do NOT switch YouTube uploads to the ytupload route, even if YT_* secrets appear: the owner's Google project is unaudited, so YouTube would lock those uploads as private. Use it only after the owner confirms the YouTube API audit is approved.
- YouTube throttled Zapier uploads on 25-27 Dec; follow the throttling rules below.

# Growth rules (owner, 14 Dec 2026)

## Priority
The Lantern Files is the main channel (long videos are the realistic way to earn: from 1 Feb 2027 new channels need 8,000 watch hours, and Shorts ads need 10M Shorts views every 90 days). Give Lantern episodes the most care: research, script quality, thumbnail and title. Neuron Brief is secondary.

## Neuron Brief: one Short a day
- Only slot 1 is active (slots 2 and 3 are switched off to stay inside the Zapier free plan). Slot 1 plans and makes ONLY its own package plus the backup; do not write packages for slots 2 and 3.
- Slot 1 also does the slot-3 jobs: the cleanup of videos/ older than 7 days (after its own successful upload) and the daily summary notification.
- Length: as long as the story needs, 100 to 180 words (about 40 to 75 s; owner, 27 Dec 2026, see "Vaibhav Sisinty reel pattern"). Do not pad.
- First-second test: before rendering, look at frame 0 as if the sound is off. A viewer must get what is surprising or at stake in one second. If not, put the most striking fact or number on the cover and fix it.
- Hit rule: baseline = median views of the channel's last 20 Shorts that are at least 48 h old. A hit = a Short with at least 3x the baseline. In slot 1, check the Shorts posted 2 to 6 days ago; for a new hit (not yet in strategy.json "hits"), add it to "hits" (video_id, format, topic type, date) and set "overrides" so the next 5 days use that hit's format, and pick topics of the same kind with a new twist. Commit strategy.json.
- After a run of 5 or more Shorts in a row under half the baseline: change the kind of topic or hook, not the posting time.
- Checkpoint (weekly review): if the channel has 30 or more Shorts and no hit at all, say so clearly in the report and recommend a new idea or format for the owner to decide.

## Series: Elad Gil "AI 10X acceleration in 2027" (owner, 19 Dec 2026)
- The next Neuron Brief Shorts cover this article's points, one point per Short, in the order of strategy.json "series".topics (skip any whose topic_slug is in data/log.csv). This replaces the daily news pick until the list is done; keep that day's format and all fact-check rules.
- Frame predictions as Elad Gil's predictions, not facts. Mark the topic "posted" in strategy.json after upload.
- Series playlist (21 Dec 2026): after each series upload, add the video to the public playlist strategy.json "series".playlist_id (YouTube Make API mutating request POST playlistItems?part=snippet, body {"snippet":{"playlistId", "resourceId":{"kind":"youtube#video","videoId"}}}). Part 1 is already in it. Mention the playlist in the video description ("All parts: https://www.youtube.com/playlist?list=<playlist_id>"). The playlist add costs no Zapier task so far (billingTasksUsed 0); if a run shows it does, count it under Zapier budget.

## Vaibhav Sisinty reel pattern (owner, 27 Dec 2026; replaces "Hot on X" until the owner turns X back on)
- The owner asked to model Neuron Brief Shorts on Vaibhav Sisinty's Shorts (YouTube @vaibhavsisinty, UClXAalunTPaX1YV185DWUeg, 951K subs). Copy the PATTERN only: never his scripts, titles word for word, clips, visuals or stories he already covered as the same angle (hard rule against copying still applies). We stay faceless and text-led.
- What wins on his channel (analysed 27 Dec 2026, his last 50 uploads; Shorts 46 s-161 s):
  1. A real person built something with AI that fixes an everyday problem: "This Bengaluru Engineer Built an App That Sends the Government a Bill for Every Pothole!" 1.06M; "Fog Kills 41 Indians a Day... So This Guy Built a Free 'Fog Filter' App!" 72K; "This Indian Dev Built 'TrainRadar' in ONE Night" 69K.
  2. A strange, concrete AI application with a hard number plus a twist: "This Electric Comb Regrew 98% of Hair in 28 Days! (The Catch Is Huge)" 396K; "AI Found a 32-Year-Old Secret Inside This 1994 Jeep!" 192K; "Russia Is Putting AI Chips in Pigeons' Brains" 117K.
  3. A new feature shown as one surprising ability: "OpenAI Just Launched 'Skydive'... And It Controls Your Computer With Just Your Voice!" 137K.
  Abstract predictions, surveys and "is your X next?" questions (our recent Shorts, 3-10 views) are what he does NOT make.
- Topic pick, every slot-1 run: search the web (not X) for the last 7 days for (1) a named person or small team who built a useful AI tool/app/hack for a real problem, (2) a weird or physical AI use (an object, a place, an animal, a body part) with a hard number, or (3) one new AI feature with one jaw-drop ability. Prefer the one a viewer can picture in one second. Normal fact-check rules apply (open every source; company page or the builder's own page + one reputable outlet). Do not use photos of the real person: draw the object, the app UI mock, the place.
- Elad Gil series: still finish it, but tell each part this way (lead with a real person or object from the source, e.g. part 6 = GitLab founder Sid Sijbrandij using AI on his own cancer treatment, then Gil's prediction). Keep each part's promised next-part line.
- Title pattern: "This <specific person/thing> Just <did concrete thing>!" or "<Thing> Just <ability>... And It <twist>!", often with a parenthetical twist "(The Catch Is Huge)", "(And It's Free)". Under 60 chars when possible, main keyword in the first 40, one emoji at the end (🤯, 🚨 or 👀). True and backed by the video.
- Script shape: hook = the result in one line (who/what + the shocking outcome); then the problem it solves in plain words; then how it works in 2-3 quick steps; then the catch or the twist; then "My take"; then the answerable question, next-video promise and follow line. Length: as long as the story needs, 100-180 words (about 40-75 s), since his winning Shorts run 70-115 s; every line must still pass the retention pass.
- Cover (frame 0): the person's role or the object as the subject ("BENGALURU ENGINEER", "A $30 COMB"), the hard number as the HERO, and the twist on the sticker.
- The daily summary notification replaces "Hot on X" with "Story finds": the top 3 people/object stories found that day, one line each with a link.

## Hot on X (owner, 19 Dec 2026) - PAUSED by the owner on 27 Dec 2026 ("forget X for some time"); do not run it until the owner says so.
- Every slot-1 run, the news research starts on X: WebSearch with allowed_domains ["x.com"] (queries like "AI", "OpenAI", "Anthropic Claude", "Gemini", "AI trending today", "x.com/i/trending AI"). X pages cannot be opened, so date each post from its status ID: utc_ms = (id >> 22) + 1288834974657. Keep only posts from the last 48 h.
- Never use an X post as a source: confirm every fact on an opened non-X page (company blog/docs + one reputable outlet).
- Topic pick: if a verified X topic from the last 24 h is clearly bigger than today's series point (a major launch, a viral test or incident), make today's Short about it and move the series point to the next day; otherwise do the series point.
- The daily summary notification adds a "Hot on X" section: the top 3-5 verified AI topics of the last 24-48 h, one line each with a link.

## Writing craft (owner, 19 Dec 2026; applies to every Neuron Brief package)
- Hooks: instead of 3 candidates, write 12 opening lines, 3 in each of 4 modes: (1) immediate tension, (2) a counterintuitive claim, (3) naming the viewer's exact feeling, (4) an open loop they can't close without watching to the end. Pick the strongest true one, and save all 12 in the package's "hooks".
- Retention pass, before the voiceover: go through the script line by line as an editor with a stopwatch. Flag every line where a viewer would swipe away and say why (setup without payoff, a number with no stakes, repetition, filler). Rewrite so each line creates enough tension to pull the next. Save the flags in the package as "retention_notes".
- Point of view: draft the "My take" line 3 ways: precise and specific, confident and simple, and an opinion strong enough that disagreeing feels like a choice. Use the third unless a fact can't support it. No hype, guru talk or vanity claims.
- Reason to follow, not just like: every Short ends by promising something specific next (for example "Part 3 tomorrow: the 10,000-agent experiment"), not only the generic follow line. In a series, show "PART n/8" on the cover tag. Keep the closing line "Follow for one AI story a day, explained." after it.
- Follow fixes (owner, 21 Dec 2026, from the weekly review growth audit; checked before rendering, every package):
  1. Next-part promise: the last spoken line before the follow line AND a second-to-last on-screen beat card ("PART n+1 TOMORROW" / "<the next topic in 2-4 words>") name the specific next Short. Outside a series, name tomorrow's planned topic or format. Never only the generic follow line.
  2. Personal stakes, number at frame 0: frame the story as what it means for the viewer (their phone, job, kids, money, data), and put the story's hardest number on the cover (frame 0). If the topic has no personal angle or no number, pick a different angle of the same story that does. Record the angle in the package as "personal_stakes".
  3. One answerable question: just before the next-part promise, ask one short question the viewer can answer in a word or a number in the comments (e.g. "Would you trust it? Yes or no."), shown on screen too. Repeat the same question as the caption's last line.
- Faceless, text-led: the visual plan stays scene by scene with the exact on-screen text for every beat. No trending audio, no faces.
- Weekly review: add a growth audit naming the three patterns that stop viewers from following (not just from liking), each with a fix.

## The Lantern Files
- Streak rule: when an episode at least 48 h old gets at least 3x the channel's median views per day, choose its category for the next 3 new episodes (new cases, same kind of mystery), unless the task prompt's launch step still applies. Record it in lantern/data/strategy.md.
- Same format every time: one clear case per episode, the case name first in the title, a curiosity line, and a thumbnail that reads at phone size.

## Lantern voice and pictures (owner, 23 Dec 2026)
- Voice: build.py now rotates the narrator per episode (VOICE_POOL in build.py: am_fenrir, bm_george, af_heart, am_michael by episode number; ep 13 = am_fenrir) and adds suspense pacing (short lines slower, longer beats after short reveals and questions). A "VOICE: <name>" header line overrides it. Do not change it back to one fixed voice.
- Pictures, every new episode, before building:
  1. Thumbnail picture: one striking, story-related real picture saved as lantern/art/<slug>.jpg (cropped to the subject, no text, signs or faces in it). build.py puts it behind the THUMB text automatically. Write its credit line in lantern/art/<slug>.credit.txt.
  1b. Thumbnail craft (owner, 23 Dec 2026, from a thumbnail audit against top creators' rules): at most 3 elements (the picture as the one focal point, 2-3 huge words, one clue); the words add a question or stake the title does not already say (Beale: title "...Code Nobody Can Crack", thumb "STILL / BURIED?"), never repeat the title; with art, add THUMBCLUE: a short real clue from the case (a code fragment, a date, the key words; verified against a source) and THUMBGLOW: x,y (0-1 fractions of the picture) for a light source if the picture has one; the red case tag is dropped automatically. Check it at 320x180 (phone size) with one Read before uploading: words readable, subject recognisable.
  2. In-video pictures: 4-8 [image: art/<slug>/<n>.jpg | short caption | Photo: <creator>, <archive>] tags at the right moments (places, objects, documents, maps of the period). Each replaces one atmos tag; never more than one picture in a row. build.py lists the credits in the description.
  - Sources: only public domain or free-to-reuse pictures with their rights checked on the item page: Library of Congress (loc.gov JSON API, "No known restrictions"), NASA, NOAA, US National Archives, other government archives, Wikimedia Commons files marked PD/CC0/CC BY (with credit). Never copyrighted news photos. Never photos of real people (victims, suspects, public figures) and nothing gory: use places, objects, documents and archive illustrations. A caption must not claim a picture shows the actual object unless the source says so (e.g. "an iron-bound strongbox, like the one Beale is said to have left").
  - Download each picture into its own new folder in the scratchpad first, look at it with Read, then crop/copy into lantern/art/ with python3 -I. If no fitting picture can be found, build without it (the lantern thumbnail is the fallback) and say so in the report.

## Lantern teaser Reels on Facebook + Instagram (owner, 17 Dec 2026)
- Accounts: Facebook Page "The Lantern Files" (page 1498592036676531, Zapier FacebookV2CLIAPI connection 0288952a-e95b-8105-ba8b-efbe25829df8) and Instagram @thelanternfile (instagramPageId 17841452765916551, Zapier InstagramBusinessCLIAPI connection 02ef4849-2979-874e-b08e-44c265239dac). Never post Lantern teasers to any other page or account.
- Two teasers per episode (owner, 17 Dec 2026): "a" = the cold open, "b" = the strongest moment from the middle (a reveal, a twist or a clue; never the final answer or verdict, no gore). Both with bold, catchy, factual phrases taken from the script.
- When: the Lantern daily run, every day, after its own YouTube work is done. Order: oldest-first by episode, "a" before "b", skipping any teaser already in lantern/data/social.csv (slug for "b" is <slug>-b). December (Zapier): 1 teaser a day. From 1 Jan 2027 (free route): 2 a day, as two request files pushed in the same run (the next two teasers in that order).
- Make it: in lantern/teasers/hooks.json set {slug: {"a": {...}, "b": {...}}} with "cover" (2 short punchy lines, under 22 characters each), "punch" (2-3 [seconds-from-clip-start, "PHRASE"] pop-ups of 2-4 words timed to the line they echo), "caption" (2-3 short hooky sentences + a question to drive comments, 1 emoji at most), and for "b" also "start"/"end" (episode seconds, 50-80 s apart, start on a sentence start; find them by grepping captions.srt around the chapter). Then `cd lantern && python3 teaser.py <slug> a|b`. Every phrase must be supported by the script. Check frame 0, a punch frame and the end card with one Read of a tile. Commit lantern/teasers/*, push, confirm the raw URL returns 200.
- Until 31 Dec 2026, post through Zapier: Instagram action publish_video (caption = teasers/<name>.txt) and Facebook action page_video (title = case name + cover hook, description = the hooks.json caption + the episode's YouTube link + hashtags). If Instagram answers "still processing", do not repost at once: wait 2 minutes, check the account's media (Instagram Make API GET Request on graph.facebook.com/v21.0/17841452765916551?fields=media.limit(3){id,permalink,timestamp}), and repost once only if it is not there (this has happened on every post so far; the repost has worked).
- From 1 Jan 2027, do not use Zapier for these: write crosspost/lantern-<date>-<a|b>.json ({"account": "lantern", "date", "video_path": "lantern/teasers/<name>.mp4", "caption", "platforms": ["instagram", "facebook"]}) and push; the Cross-post Action posts it for free. If its results say skipped_no_credentials, say in the report that the owner still needs to do docs/LANTERN_SOCIAL_SETUP.md.
- Log every post in lantern/data/social.csv (slug,platform,post_id,url,posted_at_utc,via) with Python's csv module, and list the links in the report.

## Zapier budget (replaces the "Used" and "Projected" lines in the task prompts)
- Zapier teaser posts count too: add the rows this month in lantern/data/social.csv with via=zapier to Used. If Used + 2 for a teaser would push Projected over 95, skip the teaser (YouTube uploads come first).
- Used = rows this calendar month in data/log.csv + lantern/data/log.csv + lantern/data/thumbnails.csv (each upload and each thumbnail is one Zapier task).
- Projected = used + 1 + 3 x (days left in the month after today): 1 Short + 1 Lantern upload + 1 Lantern thumbnail a day.
- If projected is over 95: Lantern uploads come first. Neuron Brief does not upload (ready_not_posted) and notifies the owner.

# Token efficiency

## Repo
- This repo is usually already checked out in the working directory. If it is, do not clone it again (lantern/videos alone is about 650 MB): run `git fetch --depth 1 origin main && git checkout -B main origin/main` and work here.
- Never print whole large files. Pull out only what you need with python, grep, head or tail: plans/*.json (one package or field), data/log.csv (the rows you need), episode scripts (header lines; read a full script only when writing or checking a new one), captions.srt (never), build.log (`tail -5`).
- Do not re-read a file you already read in this run unless it changed.

## Zapier / YouTube API calls
- Every Make API GET Request gets a narrow `output_hint` naming only the fields needed.
- Add the YouTube `fields` parameter so responses stay small. Examples:
  - search: `&fields=pageInfo/totalResults,items(id/videoId,snippet(title,publishedAt))`
  - videos: `&fields=items(id,statistics,contentDetails/duration,status(uploadStatus,privacyStatus,failureReason,rejectionReason))`
  - channels: `&fields=items(id,snippet/title,statistics,status/longUploadsStatus)`
- Use maxResults no higher than needed (10 for a recent-uploads check, 50 only for a full channel list).

## Research
- Search first, then open only the pages you take facts from (still several reputable sources where the prompt asks for them). With WebFetch, ask for the specific facts, not the whole page.
- Send independent searches in one turn.

## Building and waiting
- Poll long jobs with long sleeps (8 to 9 minutes) and one-line status checks; never stream logs.
- Look at frames and thumbnails at the size you need; one Read per image.

## Writing
- No narration between tool calls. Reports, notifications and docs: complete but short, no repeated content.
- Skills: load a skill once per run.

## Owner topic request (22 Dec 2026)
- The 23 Dec 2026 Neuron Brief Short (slot 1) covers the AI-driven cyberattacks on state unemployment systems: Kansas declared a disaster emergency on 21 Dec (Gov. Laura Kelly, Executive Order 26-08); KDOL says an AI agent got personal data of claimants who filed from 1 Jul 2018 to 9 Dec; Kelly says Kansas is one of "over 30" states hit; Maryland (11 Dec) and Missouri (15 Dec) declared emergencies earlier. Leads: https://www.govtech.com/security/ai-cyber-attacks-prompt-kansas-too-to-declare-emergency, https://www.forbes.com/sites/ronschmelzer/2026/12/15/ai-cyberattacks-are-bringing-government-services-to-a-standstill/ (confirm on a Kansas/KDOL official page and re-open every source; normal fact-check rules apply).
- This beats the Hot on X pick and the series for that day. We already posted "AI Attacks Hit 17 States' Unemployment Systems. Now What?" (4hVCRitr5bE, 11 Dec), so take a new angle with personal stakes: your SSN and bank details, what to check and freeze, and the jump from 17 to 30+ states.
- Elad Gil Part 3 (elad-10000-agents) moves to 24 Dec. On 23 Dec, end with "Part 3 of our 2027 series: the ten-thousand-agent experiment, next."

## Neuron Brief on Instagram + Facebook (owner, 23 Dec 2026)
- Accounts: Instagram @briefneuron (instagramPageId 17841433662847764) and Facebook Page "Neuron Brief" (page 1559337967258649). Use these only for Neuron Brief Shorts; never post Neuron Brief to the Lantern accounts or any other page, and never post Lantern teasers here.
- Until 31 Dec 2026 (Zapier): right after the YouTube upload and log commit, post the same MP4 (raw URL) with Instagram publish_video (connection 02ef4849-2979-874e-b08e-44c265239dac) and Facebook page_video (connection 0288952a-e95b-8105-ba8b-efbe25829df8; title = Short title, description = caption with the YouTube link). Instagram caption = the reach caption with "@briefneuron" instead of "@neuronbrief", no URLs (say "Sources: <names>"), hashtags with #Reels instead of #Shorts. Instagram "still processing": wait 2 minutes, check GET /17841433662847764/media, repost once only if it is not there (happened on the first post; the repost worked). If Facebook says it cannot get the page access token, skip Facebook and tell the owner to reconnect Facebook in Zapier (remove Zapier in Facebook Business integrations first, then Reconnect "chammadlhr@gmail.com #2" and tick both Pages). Facebook connection updated 23 Dec 2026 after the owner reconnected it (covers Neuron Brief and The Lantern Files).
- Still write crosspost/<date>-s1.json as before (the free Action takes over once its secrets exist; its file must not repost what Zapier posted: in that case put "results" with status "posted" and the Zapier links in the file yourself, in the same commit).
- Log every post in data/social.csv (date,slot,video_id,platform,post_id,url,posted_at_utc,via) with Python's csv module. Count via=zapier rows this month in Zapier "Used". If Used + 2 would push Projected over 95, skip the social posts (YouTube first).
- From 1 Jan 2027: no Zapier for these; the Cross-post Action only (owner still needs to add META_ACCESS_TOKEN, IG_USER_ID=17841433662847764, FB_PAGE_ID=1559337967258649 per docs/CROSSPOSTING_SETUP.md).

## YouTube upload throttling and the free upload route (28 Dec 2026)
- Zapier throttled YouTube uploads on 25, 26 and 27 Dec ("429 Too Many Requests", then "This action has been throttled without retry", on every route: upload_video, the raw API request and a Zapier workflow). Reads kept working, no task was charged, and it had cleared by the next morning (27 Dec Short posted 28 Dec 05:24 ET as ivXRMh_CsLA). Rapid retries do not help.
- Upload the Lantern way (owner, 30 Dec 2026): ONE YouTube upload at a time. After each upload, wait about 15 minutes and confirm it is processed and public (videos?part=status) before any other upload, on either channel. Never fire several uploads or retries close together: that is what keeps the throttle going.
- Backlog first: a run with ready_not_posted videos uploads the oldest one first, waits the 15 minutes, then uploads its own new video. Until the backlog is cleared, a run uploads at most 2 videos (oldest backlog + its own).
- On a 429/throttle: check the uploads playlist (UU + channel id without "UC") for the title first; do NOT retry within the same hour and do NOT try the next video in the queue (the throttle covers all uploads). Leave it ready_not_posted, and schedule ONE retry in the same session (send_later) for about 04:30 ET the next morning (uploads went through at 05:24 ET on 28 Dec and 04:25 ET on 30 Dec after failing all evening). That retry drains the backlog one at a time, oldest first, 15 minutes apart, stopping at the first throttle. Do not ask the owner; just report the result.
- Owner, 30 Dec 2026 ("why do you keep bothering me"): a throttle with a retry already scheduled is NOT news. Do not notify the owner about it; just keep the retry going. Notify only when the video is live, or if it is still not up after the next-morning retry has also failed.
- Free route (no Zapier, no tasks): docs/YOUTUBE_UPLOAD_SETUP.md. Once the owner has added the YT_* secrets, every upload goes through it: write ytupload/<date>-s<slot>.json (Neuron Brief) or ytupload/lantern-<NN>.json ({"account": "neuronbrief"|"lantern", "video_path", "title", "description", "tags", "category_id", "privacy_status": "public", "made_for_kids": false, "notify_subscribers": true, optional "thumbnail_path", "playlist_id"}), push, wait 3-5 min, git pull and read its "results". uploaded = use that video_id (no Zapier upload, does not count in Zapier Used); skipped_no_credentials or failed = check the channel for the title, then upload through Zapier as before. Never upload through both.

## Tests (2 Jan 2027)
- Before pushing any change to scripts, workflows, JSON or CSV files, run `python3 -m unittest discover -s tests` and fix what fails.

## Shared Shorts engine (2 Jan 2027, saves tokens)
- Do not write voice, background, stars, progress bar, fades, encoding or muxing code again: use `shorts/kit.py` (read its docstring; `shorts/example.py` shows the shape). `pip install --break-system-packages kokoro-onnx soundfile`, then write only the topic's `cover()` and `scene()` drawings in a file outside the repo, check them with one `kit.preview(...)` image, and call `kit.make(...)`.
- All quality rules in the task prompt and above still apply (cover, layout, fact-check). If the kit cannot draw what a story needs or fails, write your own code as before; never miss a post because of it.
