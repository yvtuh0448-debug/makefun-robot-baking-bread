# One Image: A Friendly Robot Trying to Bake Bread

[![make.fun · u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![rank](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/yvtuh0448-debug/makefun-robot-baking-bread/rank.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)
[![reward](https://make.fun/badge/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef/yvtuh0448-debug/makefun-robot-baking-bread/reward.svg)](https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef)

Entry for the make.fun bounty: **One Image: A Friendly Robot Trying to Bake Bread**
https://make.fun/bounty/u-bryanphan-one-image-a-friendly-robot-trying-to-bake-febbcbef

![A friendly toaster-headed clay robot proudly presenting a volcano-like sourdough loaf, half burnt and smoking, half raw dough dripping down](robot-baking-bread.png)

## The idea

The keyword is *trying*. Instead of a polished Pixar-style robot holding a perfect loaf, this is a handmade clay stop-motion scene: a friendly kitchen robot with a toaster for a head, covered in flour, proudly unveiling its sourdough — which has erupted like a volcano. One half is burnt black and smoking, the other half is still raw dough sliding down the side.

It is completely convinced it nailed it.

One clear joke, readable at a glance: proud robot, disastrous bread.

## Run

`main.py` draws the image programmatically using only the Python standard library (no third-party packages, no network). It writes a 1024 × 1024 PNG named `robot-baking-bread.png` into the directory given by the `MAKEFUN_OUTPUT_DIR` environment variable, or the current directory if that variable is unset.

```bash
python3 main.py
# or
MAKEFUN_OUTPUT_DIR=/path/to/output python3 main.py
```

## Files

- `main.py` — generates the 1024 × 1024 entry image
- `robot-baking-bread.png` — preview image, 1024 × 1024 px
- `LICENSE` — MIT

## License

MIT — see [LICENSE](LICENSE).
