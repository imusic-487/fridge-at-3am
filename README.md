# One Image: The Fridge at 3 A.M.

![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)
![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/imusic-487/fridge-at-3am/rank.svg)
![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/imusic-487/fridge-at-3am/reward.svg)

Entry for the [make.fun bounty "One Image: The Fridge at 3 A.M."](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d).

## The image

`main.py` (Python 3.13, standard library only) draws a 1024x1024 PNG of
the inside of a fridge at 3 a.m., where the food is living its secret night
life:

- **The leftovers hold a meeting** around a plate table on the middle shelf,
  a noodle cup chairing it with a tiny agenda paper in front of it.
- **The milk stands guard** on the floor, stern-faced, flashlight aimed at
  the meeting.
- **The cake pretends it was never touched**, peeking out from behind a jar
  with two nervous eyes.
- **The pickles play poker** — a jar of pickles with cards and chips on the
  fridge floor.
- A wall clock reads 3:00 under the warm glow of the fridge bulb.

One frame, no words carrying the joke — the food tells the story itself.

## Run it

```sh
python3 main.py
```

Writes `entry.png` to `$MAKEFUN_OUTPUT_DIR` (or `/output` if unset).
Deterministic: repeated runs are byte-identical. No network, no external
assets — everything is drawn in code.
