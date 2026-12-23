# The Lantern Files

Long-form (about 30 minute) faceless mystery documentaries, English, US/global audience.

- `episodes/NN-slug.txt`: episode scripts (format documented at the top of build.py). Each has a CATEGORY line.
- `build.py episodes/X.txt`: narrates with free local Kokoro (voice am_michael), renders 1920x1080 24 fps scenes, burns captions, writes `out/<slug>/` with `<slug>.mp4`, `thumbnail.jpg`, `description.txt`, `captions.srt`, `meta.json`.
- `setup.sh`: installs dependencies and downloads the voice model.
- `videos/`: finished MP4s waiting to be uploaded (deleted 7 days after upload).
- `data/log.csv`: one row per uploaded episode.

## Voice and pictures (23 Dec 2026)
- Narrator rotates per episode (`VOICE_POOL` in build.py) with suspense pacing; `VOICE:` header overrides.
- `art/<slug>.jpg`: story picture used behind the thumbnail text (credit in `art/<slug>.credit.txt`).
- `[image: art/<slug>/<n>.jpg | caption | credit]`: a real picture scene in the video; credits go into the description.
