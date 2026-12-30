# Actual full64 machine and stack verification of the new image

Actual job `1a2c7851230-49c7-23e95` passed the original complete 64-unit machine readback on the new `da4398c12638f56a623281585abf013936be246b71ede9f756c9043ccace264d` application. It exited 0 without a timeout, with full 739-byte stdout and empty stderr. The controller reports 3.521455580 seconds elapsed and 3.291266716 CPU seconds.

The actual process fully read all 110 source members and all 65 build products; recomputed every machine frame, all 64 call matrices and the whole longest-path stack proof; and checked every original build process record. The aggregate source remains 4,470 functions, 44,359 blocks and 211,317 instructions. Across the 64 separately compiled units there are 4,498 function instances, 44,506 blocks and 212,011 instructions. The imported-call census remains 26,477.

Maximum path remains 464,224 bytes; the exact required stack remains 468,320 bytes, including 4,096 bytes for helper/startup reserve. The new linker reserves 471,040 usable bytes with two guard pages. The original 14 limits, 16 MiB image ceiling and 8 MiB stack maximum remain unchanged. The verification runs within the original 600-second / 4 GiB / nice 19 envelope.

The original 23,945-byte machine controller and all four computational blocks are retained. The root independently replays all 78 accumulated whole-source edits and their inverse, the 17 immediate predecessor edits, all installer/request/launch inverse chains, and the unchanged original computational blocks. Actual installation job `1a2c783f825-49c7-23e6d` published exactly 12 verified controls under the original installation envelope; root reads the complete installation report and identical ready launch before running the machine verifier.

The new authority layer rechecks all 53 files and 15 inputs of the actual four-process linker build, the real executed builder with its single changed linker constant, both complete application images, and the exact four-immediate image relation. All 64 object records and the complete original stack record must remain identical to the previous build.

## Complete proof archive

All seven fixed-version original read responses are retained. Their 397,558-byte compressed proof has SHA-256 `6048e932f3c9210d9a720b43a6dfc903bb093966b10c2372d4ecaae9d0474cac`. The entire 3,910,758-byte decoded proof has SHA-256 `496adf9f8820222d52fa9c51205b5fc3d7a6b2340a23666e9ab470b924242f79`. Final original file information confirms the same version and full compressed identity.

`python3 -I -S -B tools/current_runtime/r54_page_stack_machine_v1/actual/proof-archive/VERIFY_MACHINE_PROOF.py` checks all original page texts and chunk hashes, continuous offsets/EOF/version, the complete single zlib stream, exact decoded bytes, strict UTF-8 and unique JSON keys. Its retained local run exits 0 in 0.162507704 seconds with 25,904 KiB maximum RSS. It verifies the archive; it does not execute native code or replace the actual machine algorithm run.

The next numerical gate must freshly execute the original731/1068 and resource populations, preserving the original 24 MiB address-space test. Complete SOURCE and whole-PyTorch acceptance remain separate.
