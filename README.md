# Cat Crime Scene: Wordless Comedy

[![make.fun](https://make.fun/badge/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae.svg)](https://make.fun/c/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae)
[![rank](https://make.fun/badge/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae/ouwenshen8-lab/cat-crime-scene-comedy/rank.svg)](https://make.fun/c/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae)
[![reward](https://make.fun/badge/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae/ouwenshen8-lab/cat-crime-scene-comedy/reward.svg)](https://make.fun/c/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae)

Entry for the make.fun competition
[Cat Crime Scene: Wordless Comedy](https://make.fun/c/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae):
one wordless comic illustration of a house cat sitting proudly beside an
overturned flowerpot as if nothing happened. No caption, no lettering, no
speech bubbles — the picture carries the joke on its own. The gate requires
`/output/entry.png` to be a whole PNG or JPEG of 1024x1024 pixels and at
most 1 MiB.

![The entry: a proud orange tabby side-eyeing away from the flowerpot it knocked over, one paw still on the pot](cat-crime-scene.png)

## The picture

An orange tabby sits tall and proud beside the terracotta flowerpot it has
clearly just toppled: chin up, pupils slid pointedly away from the mess,
one front paw still resting possessively on the pot's rim. The evidence is
everywhere — soil spilled across the rug, the plant sprawled face-down in
the dirt, a cracked pot and a broken shard, muddy paw prints marching
straight to the suspect, a soil paw-print on its cream chest, a smudge on
its cheek, a leaf stuck to its forehead, and the fish portrait on the wall
hanging crooked. The cat, meanwhile, has never seen this flowerpot before
in its life.

## How it was chosen

Three original stagings were rendered by the program and compared
(summarised in the docstring of `main.py`): the paw-on-pot side-eye, a
centred cat with both a flowerpot and a spilled coffee cup, and a bigger
close-up. The first won because the paw still touching the pot plus the
glance away lands the denial in one glance, while the paw-print trail and
the leaf on the forehead reward a second look. The drawing was then
re-staged so the plant, soil and paw prints sit in the foreground where
they read instantly.

## Run it

```sh
python3 -P -s main.py
```

This draws the picture with Pillow at twice size, downscales it for smooth
linework, and writes a deterministic 1024x1024 PNG (268,465 bytes) to
`/output/entry.png`. Where Pillow is unavailable (the grader's pinned
image), it falls back to the standard library only: it validates the
shipped `cat-crime-scene.png` — the exact picture the drawing code renders,
byte for byte — against the gate caps and writes that to
`/output/entry.png`. No network, no secrets — everything the entry runs is
in this repository.

## Layout

- `main.py` — entrypoint; draws the illustration and writes
  `/output/entry.png`.
- `cat-crime-scene.png` — preview of the exact picture the program writes.
- `.makefun/owner.json` — wallet claim file for the make.fun entry.
- `LICENSE` — MIT.

## License

MIT — see [LICENSE](LICENSE).
