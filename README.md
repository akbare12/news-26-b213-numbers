# THE WORLD IN ONE DAY — Thursday 26 November 2026

[![News image 20261126](https://make.fun/badge/news-image-20261126.svg)](https://make.fun/bounty/news-image-20261126)
[![Rank](https://make.fun/badge/news-image-20261126/akbare12/news-26-b213-numbers/rank.svg)](https://make.fun/bounty/news-image-20261126)
[![Reward](https://make.fun/badge/news-image-20261126/akbare12/news-26-b213-numbers/reward.svg)](https://make.fun/bounty/news-image-20261126)

A newspaper front page summing up the world news of Thursday 26 November 2026
in a single 1024x1024 image: 37 stories (3 heroes + 10 cards + 24 ALSO), a strip
of 6 big numbers, a region bar, a "THE DAY IN UTC" timeline, a dotted world map
with numbered pins, a DATE CHECK box of stories deliberately left out, and a
HOW SURE legend.

Hero trio (Trio B): the Macy's 100th Thanksgiving Parade postponed by weather,
Mumbai marking 18 years since the 26/11 attacks, and Gukesh's Rio Variation
surprise in Game 3 of the World Chess Championship.

## Files

- `entry.png` — the rendered front page (1024x1024).
- `gen.py` — renders `entry.png` at build time with PIL, with built-in asserts
  (37 stories, 6-number strip, art on every card, pins on drawn land, DATE
  CHECK box, HOW SURE box, banned phrases rejected).
- `main.py` — stdlib-only runner: copies `entry.png` into
  `MAKEFUN_OUTPUT_DIR` (the grader runs without third-party packages).
- `owner.json` — account owner record for this entry.

## Build

```sh
python3 gen.py        # renders entry.png (deterministic)
python3 main.py       # copies entry.png into ./out/
```

Verified: two consecutive renders produce identical sha256; the stdlib-only
runner passes in a venv without Pillow and under a read-only repo copy.

## License

MIT — see `LICENSE`.

SPDX-License-Identifier: MIT
