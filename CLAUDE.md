# Run rules for this repo

These rules apply to every scheduled run here: the Neuron Brief Shorts slots, the weekly review and The Lantern Files.
- "Growth rules" below were set by the owner on 14 Dec 2026. Where they differ from a task prompt, they win.
- "Token efficiency" rules only change HOW the work is done. The task prompt always wins on quality and fact-checking: never skip a required check or step to save tokens.

# Growth rules (owner, 14 Dec 2026)

## Priority
The Lantern Files is the main channel (long videos are the realistic way to earn: from 1 Feb 2027 new channels need 8,000 watch hours, and Shorts ads need 10M Shorts views every 90 days). Give Lantern episodes the most care: research, script quality, thumbnail and title. Neuron Brief is secondary.

## Neuron Brief: one Short a day
- Only slot 1 is active (slots 2 and 3 are switched off to stay inside the Zapier free plan). Slot 1 plans and makes ONLY its own package plus the backup; do not write packages for slots 2 and 3.
- Slot 1 also does the slot-3 jobs: the cleanup of videos/ older than 7 days (after its own successful upload) and the daily summary notification.
- Length: as long as the story needs, 60 to 135 words (about 25 to 55 s). Do not pad to reach 45 s.
- First-second test: before rendering, look at frame 0 as if the sound is off. A viewer must get what is surprising or at stake in one second. If not, put the most striking fact or number on the cover and fix it.
- Hit rule: baseline = median views of the channel's last 20 Shorts that are at least 48 h old. A hit = a Short with at least 3x the baseline. In slot 1, check the Shorts posted 2 to 6 days ago; for a new hit (not yet in strategy.json "hits"), add it to "hits" (video_id, format, topic type, date) and set "overrides" so the next 5 days use that hit's format, and pick topics of the same kind with a new twist. Commit strategy.json.
- After a run of 5 or more Shorts in a row under half the baseline: change the kind of topic or hook, not the posting time.
- Checkpoint (weekly review): if the channel has 30 or more Shorts and no hit at all, say so clearly in the report and recommend a new idea or format for the owner to decide.

## The Lantern Files
- Streak rule: when an episode at least 48 h old gets at least 3x the channel's median views per day, choose its category for the next 3 new episodes (new cases, same kind of mystery), unless the task prompt's launch step still applies. Record it in lantern/data/strategy.md.
- Same format every time: one clear case per episode, the case name first in the title, a curiosity line, and a thumbnail that reads at phone size.

## Zapier budget (replaces the "Used" and "Projected" lines in the task prompts)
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
