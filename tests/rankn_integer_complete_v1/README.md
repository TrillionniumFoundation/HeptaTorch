# Frozen I64 kernels on the complete 1646-function runtime

The original I64 unary and bitwise populations have been executed again on
the same complete HIA image used by the floating and half suites. This increment
changes only explicit test admission and records; it does not change HIA code.

| Original population | Inputs | Requested operations | Frames | Native children | Retained Owner observations |
| --- | ---: | ---: | ---: | ---: | ---: |
| neg / abs / sign / bitwise_not | 1,295 | 5,180 | 4,006 | 43 | 455 |
| and / or / xor | 2,559 | 7,677 | 8,109 | 82 | 1,345 |
| Total | 3,854 | 12,857 | 12,115 | 125 | 1,800 |

The counts preserve original expected-error cases. Both original independent
replayers consume all retained frames and Owner data, derive the original
470 refused transactions, and check the original numerical and layout results.
Their structural samples cover 80 unary cases and 172 bitwise cases, with
12 additional bitwise view lifetimes. This does not claim a physical structural
snapshot for every matrix case.

All original protocol and resource controls execute. The unary gate observes
four real allocation failures and four recoveries under its original 48 MiB
address limit. The bitwise gate observes three failures and recoveries under
its original 56 MiB limit, along with eight late-failure transactions,
three positive local-reference chains and retained aliases.

## Exact source and build admission

The selected profile is `float_half_complete1646`:

- HIA source: `ea0df12e3cbebaaa08dd2ab016f2ee8d99cac01664e6538a466547f47ef3e4bc`.
- Native ELF: `a0ee517eae37f1c896462472d37ddb1b4e4a7f9c9133ef3b364c48f4c72c94f9`.
- All 1,646 functions and 31 actual compiled objects are checked by the existing
  complete build reader, including full compiler/linker streams and stack bounds.

The unary controller delegates only its build binder. The bitwise controller
has exactly two explicit build-admission substitutions: binder selection and
the function census. The adapter proves the complete byte inverse to the
frozen original controller. Original numerical, error, lifetime, resource,
case-count and replay predicates are unchanged. The raw original and executed
controller files are retained with each native run.

## New actual reference collection

The unchanged original reference producers ran in a separate fixed Torch
installation under one exclusive lock. The complete official wheel and all
12,567 immutable installed members, their modes, and 8,399 copied Python/support
files were verified before and after both collections. Original producer
reports and stream records remain intact; the additional whole-installation
receipt is fixed by its complete SHA256.

`references.json` fixes every retained reference file. `reference.py` can
collect a new reference population, but a new collection requires its own
explicit manifest and qualification; its process-dependent report identity
cannot be substituted for the retained collection.

## Reproduction

Use Python with `-I -S -B` for these drivers. `run.py` accepts
`--component unary` or `--component bitwise`, plus `--binary`,
`--build-report`, `--reference` and a fresh `--output` directory.
Add `--replay /absolute/path/to/native-run` to read the original records
without launching HIA or Torch; in this mode `--output` is a fresh JSON file.

The exact reference collection is under
`/home/qq/heptatorch-work/20261213-b0926bb42477/references/integer-complete1646-r1`.
Native execution and replay originals are under
`/home/qq/heptatorch-work/20261213-b0926bb42477/acceptance/integer-complete1646-r1`.
Small original reports and the combined qualification are in `reports/`;
full raw frames, references and compressed Owner data remain in those retained
execution directories.

This qualification covers the stated finite CPU I64 populations, original
errors and resource controls. It does not confer full original35/F64,
autograd, accelerator or whole-PyTorch acceptance.
