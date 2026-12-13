# One Image: The Cat Is Innocent

[![make.fun bounty](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![rank](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/miuoas47-gif/makefun-cat-innocent-20261213/rank.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c)
[![reward](https://make.fun/badge/u-ikancesi-one-image-the-cat-is-innocent-12088b7c/miuoas47-gif/makefun-cat-innocent-20261213/reward.svg)](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c)

An entry for the [make.fun](https://make.fun) bounty
[One Image: The Cat Is Innocent](https://make.fun/bounty/u-ikancesi-one-image-the-cat-is-innocent-12088b7c).

A large orange cat sits in perfect, halo-wearing serenity — eyes closed,
paws placed neatly side by side — beside an empty birdcage with its door
swung wide open. The one incriminating clue: an enormous turquoise parrot
feather still stuck between its ears (and a smaller one caught in its
whiskers). No caption; the gag reads from the image alone, even at
thumbnail size. The bird, presumably, is fine. The cat has no comment.

## Run

```sh
python3 main.py
```

Writes one 1024×1024 PNG to `$MAKEFUN_OUTPUT_DIR/entry.png`
(or `/output/entry.png` when the variable is unset). Standard library
only — the picture is drawn pixel by pixel, supersampled 2× and
box-downscaled for clean edges — no network, no arguments, and the
output is byte-identical across runs.

## License

MIT — see [LICENSE](LICENSE).
