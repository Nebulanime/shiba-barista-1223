# One Perfect Rosetta, Coming Right Up

[![make.fun bounty](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f.svg)](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f)
[![rank](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f/Nebulanime/shiba-barista-1223/rank.svg)](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f)
[![reward](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f/Nebulanime/shiba-barista-1223/reward.svg)](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f)

A chubby orange-and-cream Shiba Inu takes the morning shift at a warm
little cafe. Standing on a step stool behind the counter in a teal
apron and cap, tongue out in concentration, the tiny barista pours a
thin arcing stream of milk from a steel pitcher into an oversized cup —
and the rosetta latte art blooming on the coffee surface faces you.

Around the pour: Edison bulbs glowing overhead, bunting strung across
the wall, an arched window with a striped awning, shelves of blank
cups, an espresso machine mid-trickle, a croissant on a plate, a jar of
coffee beans, a cream paw print on the cup, and steam curling up from
the finished cup — one wisp even forms a tiny heart. The whole
scene is drawn with code — no text, no labels, just shapes, light, and
one very focused dog.

## How it is made

`main.py` is a single deterministic Pillow program (seeded, so every
run produces the identical image):

- Drawn at 2048x2048 and downsampled to 1024x1024 with LANCZOS for
  clean, bold edges that stay readable at thumbnail size.
- Layered depth — cafe background, the Shiba midground, and the cup,
  pitcher, and counter props in the foreground.
- Gradient wall, soft Gaussian-blur glows and shadows, lit and shaded
  sides on the fur, apron, and ceramic, seeded paper grain, and a
  gentle blurred vignette.
- Warm cream / teal / coffee-brown palette throughout.
- If Pillow is not installed, the script unpacks the bundled
  `vendor/pillow-*.whl` into a temp directory and uses that instead.

## Run

```bash
python3 main.py
```

This writes a 1024x1024 PNG (under 1 MiB) to `/output/entry.png`,
creating the directory if needed. Set `OUTPUT_PATH` to write somewhere
else:

```bash
OUTPUT_PATH=./entry.png python3 main.py
```

Requires Python 3 and Pillow (or the bundled vendor wheel).
