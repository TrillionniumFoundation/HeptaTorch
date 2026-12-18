# Actual CPython source validation for the fixed 3424 aggregate

GitHub Actions run [50327432791](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/50327432791), job 155245926983, completed successfully at source commit `c5bc57e7899fb8042b5326f9e1acfa76d446209e`.

The runner used CPython 3.12 to compose the entire 11,231,517-byte HIA aggregate `a0eb42f72a0534fd5b64c8a8adc5b3618e5b21db13a100de6f03d66e9a121d94`, execute the original block, SSA, call and declaration checks, retain the expected original 65-unit refusal under the unchanged 64-object limit, and validate the packed 62-unit representation with the independent original source checker. The recorded aggregate contains 3,424 core functions, 37,355 blocks and 158,241 instructions. All original source, compiler, linker and stack budgets remain fixed.

The root received the complete job log and independently reconstructed all 20 original proof streams from all 49 ordered encoded chunks. Every chunk hash, whole compressed hash, zlib end, checksum, original length and original SHA-256 was checked. The separate complete data reader passed 393 checks across the exported composition, complete input identities, 65 original unit records, 62 accepted unit records, four complete process outputs and source reports. The original reports under `original/` retain their exact bytes, including the expected refusal stderr.

The official metadata and upload record agree on artifact 17249685747, 15,505,886 bytes, ZIP SHA-256 `884cc6bd4f340276aa561dd6652e0eaf13a1abb773fdc8db38caf7ae17fd7422`. The root recovered proof bytes from the complete log; it did not download this ZIP. The job log and official metadata are included for that distinction.

The two JavaScript reader functions are data-only replay programs. Instantiate the identity and zlib helper bodies with `new Function(text)()`, pass the complete saved log/API evidence to the transport reader, and then pass the resulting complete file map to the semantic reader. Full root execution identities and timings are in `root-execution.json`.

## Qualification

This is actual Python source validation of the fixed a0eb 3424 aggregate. The compiler, linker, HIA native executable and Torch were not executed by this source job. Their separate queued workflows retain their own requirements. This result does not qualify the newer 3434 aggregate or establish a complete PyTorch replacement.
