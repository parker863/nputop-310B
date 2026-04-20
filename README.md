# nputop

`nvitop`-style TUI monitor for Ascend 310B boards.

## Run

```bash
python3 -m nputop
```

## Exit

Press `q` to quit.

## Board verification

```bash
python3 -m nputop
```

## Troubleshooting

- If `npu-smi` is unavailable on the current machine, the app keeps running and shows a collector warning until you run it on the Ascend board.
- If the terminal is too small, enlarge it to at least `60x16`.
