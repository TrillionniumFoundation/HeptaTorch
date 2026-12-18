# Complete portable failed160 data archive

This checkpoint completes the output delivery from `9ca9b10ae9cdfed1a02e65ede6e5d47322e59494`. All 43 fragments were posted and read back in full. Their complete gzip is 2,795,802 bytes with SHA-256 `ae80c5c5e9a5a4622d2fbbdec8175e130b1c59def2612a5cc2f1d79504aa44dc`.

The archive contains all 160 complete derived case gzip files, the exact original report gzip, the full data-reader report, the complete case index, and all four original failures: 164 files total. Both the archive producer and the standalone restorer completed with exit code 0 and independently compared every file byte and mode. The original result remains 156 recorded successes and four failures; this data archive grants no new runtime qualification.

From a checkout containing this directory, run the frozen standalone data restorer with an unused output path:

```sh
python3 -I -S -B restore_outputs.py --index portable-index.json --sha256 962d11db289341964dd39b4b60d52e07a275e875f055224e88bf3a39a8375674 --parts-root . --output /tmp/heptatorch-failed160-restored
```

`portable-index.json` binds every fragment and all 164 original artifact hashes and modes. The restorer performs no native, observer, or Torch execution. The restored `complete-native-report.json.gz` decompresses to exactly 90,748,439 original JSON bytes, SHA-256 `8df22a77f9fa392db933e42504419d67ec46c6e635a6abddb8cce49a79dca1ff`.
