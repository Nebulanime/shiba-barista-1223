# Shiba Barista Latte Art Sprint

[![make.fun bounty](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f.svg)](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f)
[![rank](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f/Nebulanime/shiba-barista-1223/rank.svg)](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f)
[![reward](https://make.fun/badge/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f/Nebulanime/shiba-barista-1223/reward.svg)](https://make.fun/bounty/u-anhtan7d123-shiba-barista-latte-art-sprint-ef81c17f)

A deterministic Pillow illustration of a very focused Shiba Inu barista —
teal apron and cap, tongue tip out in concentration, standing on a tiny
step stool behind the counter — pouring a thin stream of steamed milk from
an oversized steel pitcher into a big ceramic cup, finishing a white
rosetta-and-heart latte art pattern. Warm café interior: arched window,
Edison bulbs, shelf of jars and cups, chalkboard menu, croissant and
scattered coffee beans on the wooden counter.

## Usage

```sh
python3 main.py
```

Writes a 1024×1024 PNG to `/output/entry.png` (override the destination
with the `OUTPUT_PATH` environment variable for local testing). No network
access is needed: if Pillow is not installed, the script bootstraps it from
the vendored wheel in `vendor/`. Rendering is deterministic — fixed seeds
only, so repeated runs produce byte-identical output.
