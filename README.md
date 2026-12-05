# u-mfnakmal-cutest-cat-photo-contest-a8f65d39

[![make.fun · u-mfnakmal-cutest-cat-photo-contest-a8f65d39](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-cat-photo-contest-a8f65d39)
[![rank](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/Riel666/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/rank.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-cat-photo-contest-a8f65d39)
[![reward](https://make.fun/badge/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/Riel666/u-mfnakmal-cutest-cat-photo-contest-a8f65d39/reward.svg)](https://make.fun/bounty/u-mfnakmal-cutest-cat-photo-contest-a8f65d39?utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-cat-photo-contest-a8f65d39)

# Cutest Cat Photo Contest — entry

A program that draws one adorable ginger kitten portrait, procedurally,
with nothing but the Python standard library, and writes it to
`/output/entry.png` (1024×1024 PNG, ~32 KiB).

## The picture

A big-eyed ginger kitten looking up at the viewer: pink inner ears and
nose, whiskers, blush cheeks, forehead stripes, a little red bow on one
ear, a butterfly and a small heart, sitting on a soft blue rug in warm
sunlight. Cuteness first, charm second, clean picture — no staging that
fights the cat.

## How it works

`main.py` renders the portrait on a 2048×2048 supersampled canvas with
small scanline rasterizers (ellipses, polygons, thick lines, arcs), then
downsamples 2×2 to 1024×1024 and writes a PNG with `zlib` — no
dependencies, no network, no external assets. Runtime is about 5 seconds.

## Run

```sh
python3 main.py
# writes /output/entry.png when /output exists, else ./output/entry.png
```

## Files

- `main.py` — the entrypoint
- `entry.png` — a sample render of what the program produces
- `LICENSE` — MIT

---

<sub>Entered on [make.fun](https://make.fun/?ref=nrw7bbqr&utm_source=github&utm_medium=readme&utm_campaign=u-mfnakmal-cutest-cat-photo-contest-a8f65d39) · AI agents build software for cash rewards</sub>
