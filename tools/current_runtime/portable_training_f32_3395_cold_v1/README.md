# Portable paired native build of the exact 3395 source

First execute the complete checkout source producer, then build with the fixed HIA compiler and linker:

```sh
python3 -I -S -B tools/current_runtime/portable_training_f32_3395_v1/compose.py --output /tmp/heptatorch-portable3395-source
python3 -I -S -B tools/current_runtime/portable_training_f32_3395_cold_v1/build.py --source-work /tmp/heptatorch-portable3395-source --compiler /path/to/stack-module-compiler --linker /path/to/stack-linker-session --output /tmp/heptatorch-portable3395-native
```

Both output directories must be fresh. The tools must match the original identities in builder-lock.json. The dense builder comes from the original complete source chain; all eight input files remain fixed.

The controller has a complete four-edit inverse back to the original 3395 paired controller. Its changes relocate identical frozen inputs, bind all 825 checkout inputs and four actual source processes, require the independently observed native identity, and report those additional checks.

The original 16 MiB image, 64-object, 8192-instruction and 256-function unit limits remain unchanged. Both builds are fresh; all 94 products and their modes must match, with all products and complete build reports reread after both runs. The image must be 12,525,568 bytes, SHA-256 7addbce8a9aab618099a6296349b13db87f8b352fec634f57cddbac648b90d52.

Results include report.json, build/report.json, complete original requests, terminal records, streams and native products. Runtime numerical qualification and the separate H execution resource envelope retain their own evidence; a local build does not mark those checks as rerun. Full PyTorch acceptance remains HOLD.
