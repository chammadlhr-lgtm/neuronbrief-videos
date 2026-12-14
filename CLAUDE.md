# Run rules for this repo (token efficiency)

These rules apply to every scheduled run here: the Neuron Brief Shorts slots, the weekly review and The Lantern Files. They only change HOW the work is done. The task prompt always wins on WHAT to do, on quality and on fact-checking: never skip a required check or step to save tokens.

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
