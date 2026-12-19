# Complete large-step Adam before/after execution

The frozen sixteen-case public F64 step plan was executed on both complete paired HIA images. Each run contains 128 cycles, 3,136 snapshots, 37,632 exact field checks, 12,632 saved native frames and 6,896 F64 word observations. The 3,802-function baseline has 187 `logical_hex` field differences; the 3,811-function platform-power candidate has zero differences against the same fixed PyTorch report.

The real public state fill preserves its held scalar identity and advances the Version once. The following actual optimizer update reaches step 3,845,639,951. The two new fill controls and all three original controls reject altered inputs. Both complete pure readers record zero process launches and zero Torch imports. The baseline comparison exit of 1 is retained as a completed numerical failure.

`archive-index.json` binds every part of the 24,700,209-byte gzip archive (`d610fe1a7994eb441ddd0a4b76b39b020510e6feab677fd1a703715dd48754b8`). It contains all 597 original files and all directly bound inputs: both whole sources, paired native products, the complete fixed reference, observers, raw traffic, actual process streams and complete strict reports. All 270 unique blobs and 352,182,412 original bytes were streamed and independently verified; the gzip CRC and EOF were consumed. `independent-restoration.json` records a separate successful restoration of every file and mode using the shipped reader.

Restore from a checkout with these adjacent parts:

```sh
python3 -I -S -B restore.py --output /tmp/heptatorch-large-step-evidence
```

Use a new output directory. Restored original absolute paths appear under its `files/` directory. `comparison.json`, both full strict reports and both process summaries are also published directly. The source-only freeze preceded native execution at commit `219d042250ea75c8e1b04ea0575b8b553ddfe372`. The original whole-runtime 14-field/35-suite gates and complete PyTorch rewrite remain separate.
