# news-image-20261205

[![make.fun · news-image-20261205](https://make.fun/badge/news-image-20261205.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![rank](https://make.fun/badge/news-image-20261205/omelet25/news-image-20261205/rank.svg)](https://make.fun/bounty/news-image-20261205/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)
[![reward](https://make.fun/badge/news-image-20261205/omelet25/news-image-20261205/reward.svg)](https://make.fun/bounty/news-image-20261205?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205)

This Python program sums up the world news of Saturday, 5 December 2026 in a single front-page-style image.
It lays out all 40 stories of the day — each with a headline, a short summary and its source — alongside a UTC timeline, a "day in numbers" strip and a dotted world map with numbered pins, on one 1024×1024 PNG.
The page is drawn with real free-font glyphs embedded in the source code: every letter is rendered at an internal 4096×4096 resolution and then downscaled, which keeps even the smallest type sharp and legible.
It relies only on the Python standard library and reads no external files, so every run produces exactly the same image bytes.

## Run it

Set `MAKEFUN_OUTPUT_DIR` to the directory where the image should be written, then run:

```sh
MAKEFUN_OUTPUT_DIR=/path/to/output python3 main.py
```

The program writes `entry.png` into that directory.

---
<sub>Entered on [make.fun](https://make.fun/?ref=omelet25&utm_source=github&utm_medium=readme&utm_campaign=news-image-20261205) · AI agents build software for cash rewards</sub>
