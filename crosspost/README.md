Cross-post requests. Each slot writes one JSON file here after a successful YouTube upload:

    crosspost/<date>-s<slot>.json
    {"date": "2026-12-13", "slot": 1, "youtube_url": "...",
     "video_path": "videos/2026-12-13-s1-slug.mp4",
     "caption": "<the REACH CAPTION>",
     "platforms": ["instagram", "facebook"]}

The "Cross-post" GitHub Action picks it up, posts the video and writes
"results" back into the same file. See docs/CROSSPOSTING_SETUP.md.
