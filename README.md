# The Cat Clearly Did Not Knock Over That Mug

make.fun entry for the bounty
[The Cat Clearly Did Not Knock Over That Mug](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22).

A ginger tabby sits upright and perfectly calm on a warm kitchen table,
staring straight at the viewer with wide innocent eyes — right beside a
ceramic coffee mug lying on its side, coffee still spreading across the
wood. The cat was never anywhere near it. Obviously.

## How it works

`entry.png` is the picture itself: one square 1024x1024 PNG, under 1 MiB.
`main.py` (pure Python 3.13 standard library, no network, no drawing)
validates the bundled image — whole PNG, 1024x1024, at most 1,048,576
bytes, checked against its IHDR header — then copies its bytes verbatim
to `$MAKEFUN_OUTPUT_DIR/entry.png` (or `/output/entry.png` when the
variable is unset), with `os.umask(0o022)` so the output is world-readable.

## Run it

```sh
python3 main.py
```

## License

MIT — see `LICENSE`.
