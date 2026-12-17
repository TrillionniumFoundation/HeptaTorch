# Original Generator link variants and capacity-aware ABI preparation

`build.py` uses the complete original Generator `request` and `stub`
functions without changing their bodies. It compiles the original probe,
links it with every production object through the 32 MiB runtime linker,
and creates the original reversed-object service with the existing
entropy-session linker. All original numerical and exit-code assertions
remain in the source package.

For each resulting image, the reader locates every complete original
object, resolves every declared global function, recomputes every rel32
relocation, and compares every relocated text byte. It also binds the
eight-QWORD entry argument packet, saved result pointer, sole `owners`
call site, and return-value load to the original source/object reader.

| Actual variant | Objects | Relocations | Global exports | SHA-256 |
| --- | ---: | ---: | ---: | --- |
| Original ABI probe | 55 | 25,745 | 2,843 | `2f68bf2ff9457e4e4eb9324dcb6e8d59caa2dbbebae34cd38e601c8623c8d8b1` |
| Reversed production objects | 54 | 25,737 | 2,842 | `b9c2471ff3c76d62940010a8f9d07a621299062ccb203b4adbc79a1478564893` |

The actual preparation preserved 12 native tool processes, including
both original capacity failures and the unchanged three-/four-parameter
ABI controls. The complete original Generator source package contains
62 payload files plus its embedded manifest, all checked byte for byte
and mode for mode. The base production image is independently fixed at
`adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15`.

```bash
python -I -S -B build.py \
  --cold /absolute/path/to/original-cold \
  --stack-build /absolute/path/to/restored-stack-build \
  --runtime-linker /absolute/path/to/stack-linker-runtime-image16 \
  --legacy-linker /absolute/path/to/stack-linker-legacy-session-image16 \
  --generator-source /absolute/path/to/original-generator131 \
  --abi-auditor /absolute/path/to/entry_abi_audit.py \
  --base-profile /absolute/path/to/base-family-profile.json \
  --output /absolute/path/to/new-variant-preparation
```

The first actual producer used an incorrect bundle schema label. Its
complete source and output remain in the actual evidence. The corrected
producer changes only that one label to the existing
`heptatorch.family-watchpoint.profile-bundle.v1` format, with a full source
inverse. The completed images and binding reports were preserved; no
native process was rerun for this JSON-format correction. Both unchanged
hardware-observer and independent-consumer profile readers accepted the
complete three-image bundle after its exact one-field JSON inverse.

These are real tool, object-binding, and ABI-control results. They do not
grant a Generator131 numerical result or the original35 suite result.
Those tests must execute with their original case populations and assertions,
and their original process/wire population must match the hardware trace.
