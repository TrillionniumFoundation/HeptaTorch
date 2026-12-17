# Dedicated HIA linker for exact short-output caller entries

The existing image16 linker admits the four-byte entry name `step`. The separately compiled short-output callers request the 25-byte names `coexist60028_short32_step` and `coexist60028_short63_step`. The original image16 HIA source therefore rejects either caller in `f0.b20`, before object parsing. This package provides a separate linker whose entry gate admits exactly those two names.

The original image16 source is regenerated from its complete fixed parent. Two literal changes in `f0` select a 25-byte entry and call the new `f44` guard. The guard checks the complete name using the unchanged `f12` reader. All 43 other image16 functions remain byte-identical. The dedicated source has 45 functions and SHA256 `7557190f9a29646f91b031a862cfaaf65b746748b142d296020ba6c33875d617`.

The input, image, workspace and stack bounds remain 32 MiB, 16 MiB, 32 MiB and 8 MiB. All object, relocation, ABI, module and stack checks following the original name gate remain intact. The existing production linker, original Owner implementation and 44 production compilation units retain their original source identities.

## Complete source checks

```sh
python3.12 -I -S -B tools/current_runtime/linker_short_entry_v1/check.py --output /fresh/source-check
node tools/current_runtime/linker_short_entry_v1/guard-controls-run.cjs --source /fresh/source-check/linker.hepta --output /fresh/guard-controls.json
```

The Python step checks complete fixed files, actual Python syntax, the whole HIA derivation, both source inverses and every input's physical identity before and after derivation. The Node step runs the same complete source controller used in the independent review: both allowed names, 12,750 one-byte mutations, 164 entry-length controls, buffer/offset/width bounds and complete guard/reader branch coverage. Its default actual request list is empty. Optional `--request` inputs are whole files read and checked before and after the controls.

## Native discovery and integration

`build.py --discovery` retains the existing explicit unpinned discovery mechanism. The workflow builds this dedicated tool twice in separate fresh output directories, retains the complete native files and reports, and checks the whole executable bytes for equality. A new exact native identity must be locked and all relevant short-caller consumers updated together before application acceptance. The old linker's identity cannot be substituted for the dedicated tool.

The current source package establishes the fixed derivation and finite source controls. Native discovery, short-caller application execution and the full PyTorch acceptance gates remain separate required results.
