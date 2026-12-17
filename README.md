# Trophy Loaf — Robot Bake

![make.fun](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef.svg)
![rank](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/berkahmuse/robotbake0711-berkahmuse-2/rank.svg)
![reward](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/berkahmuse/robotbake0711-berkahmuse-2/reward.svg)

Entry for the make.fun bounty [One Image: A Friendly Robot Trying to Bake Bread](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef).

A tiny mint kitchen robot in a flour-dusted apron hoists a tray overhead like a trophy. On it sits a huge sourdough loaf, one end squashed flat and the other ballooned high, tilted at a proud angle with a pale scoring slash. Morning kitchen, bunting, sparkle stars.

## Run

```bash
python3 main.py            # writes /output/entry.png (1024x1024)
OUTPUT_DIR=. python3 main.py   # local test override
```

Pure procedural Pillow drawing, supersampled 2x and downscaled with LANCZOS.
Deterministic: repeated runs produce byte-identical PNGs. No network, no assets.
