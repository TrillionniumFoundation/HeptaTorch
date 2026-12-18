# Building the complete 3478-function Int64 source

`make unified3478-int64-source` reconstructs the complete e891 HIA source from fixed files in the checkout and verifies it in a separate Python process. The command restores all 77 original source inputs, invokes the original four source stages, and checks the complete source report again before succeeding.

## Run

```sh
make unified3478-int64-source
```

The default output is `build/unified3478-int64-source`. An output directory must be new. To run again, choose a different directory:

```sh
make unified3478-int64-source \
  UNIFIED3478_INT64_SOURCE_OUTPUT=build/unified3478-int64-another-run
```

The same entry can be called directly from any working directory:

```sh
python3 -I -S -B /path/to/checkout/tools/current_runtime/portable_training3478_int64_checkout_v1/source.py \
  --output /path/to/new-source-output
```

The entry uses Python 3 and its standard library on Linux. It reads 44 complete, pinned checkout files. The checkout includes the full source capsule and fixed producer inputs; this command does not download missing files. A changed or missing file fails admission before source processing. File modes must be 0644, and inputs must be regular files with one physical link. Fresh output paths keep previous successes and failures available for inspection.

## Source chain

The source capsule is restored into `parent-source`. Its original admission reads all 77 inputs and produces the complete 3,478-function a7 parent. The unchanged e891 producer then executes its four original stages: parent source replay, parent composition, Int64 successor composition, and partitioning. The result contains 30 ordered compilation units.

The final reader runs in a separate process. It re-reads the complete parent and successor trees, recomputes the original producer relations and all 3,478 function records, checks all 193 Int64 admission callees, and compares every field and physical identity in the original source result. The outer entry also verifies that all 44 checkout inputs and its own files have remained unchanged.

Every original source child retains its 1,200-second timeout, 15-second cleanup timeout, 4 GiB address-space limit, single-CPU affinity and creation mask 022. The entry calls the existing complete source preparation API and existing bounded stage helper; their source files are unchanged.

| Product | Bytes | SHA-256 |
| --- | ---: | --- |
| Complete parent HIA source | 11,522,765 | `a7d96720b8d61387df347ca8c3508c64512d99fe0d51430f5ed802adddf595a1` |
| Complete corrected HIA source | 11,523,263 | `e8910472b0e8d32a9881ddd00184fcbb93196810ffcd6bb592bcb814c4c8a921` |

The corrected Int64 argument handler sends ranks zero through four to the complete original Int64 handler while retaining the descriptor route for higher ranks. Every other original function body remains byte-identical. The whole source inverse, complete parser, call-arity and call-graph checks, SSA-slot limits and full partition checks remain required.

## Outputs

| Path under the selected output | Contents |
| --- | --- |
| `parent-source/report.json` | Original complete 77-input materialization and source admission |
| `successor-source/generated/aggregate.hepta` | Complete e891 source |
| `successor-source/generated/partition/` | All 30 original partition products and records |
| `successor-source/report.json` | Complete unchanged successor source admission |
| `source-replay.json` | Separate-process complete independent source replay |
| `processes/` | Full materialization and replay requests, binary streams and terminal records |
| `successor-source/processes/` | The four original source-stage requests, streams and terminal records |
| `report.json` | Checkout identities, complete report bindings and full output census |

A failure retains the files already produced and writes `failure.json` once the output directory has been created. An existing output directory is rejected before reuse.

## Acceptance scope

This target prepares and verifies source. It does not invoke the compiler, linker, native application or Torch, and does not claim runtime qualification. The independently executed e891 double-cold build and its numerical regressions have separate evidence. The newer F64 factory60029 source is also a distinct successor; this target does not select it or change the default runtime.

The [full acceptance ledger](../compatibility/full-acceptance.json) tracks the complete upstream operator and subsystem requirements. A function count describes source size rather than PyTorch API coverage.

## Continuous integration

[HIA 3478 Int64 checkout source only](../.github/workflows/hia-unified3478-int64-source.yml) runs this same Make target on relevant pushes to `main` and through `workflow_dispatch`. Its sparse checkout includes the complete fixed input packages. It uses the runner's Python 3 and standard library without installing a compiler or Torch.

Each run uses a fresh output directory. The workflow retains the full Make stdout, stderr and actual return code alongside all complete or partial source products, reports and child-process records. The existing evidence packager archives every entry and reads the whole archive back before upload; a packaging failure also uploads the raw attempt. Artifacts are retained for 14 days.

A green source workflow means the complete checkout reconstruction and independent source replay passed. It does not establish a native build, numerical correctness or PyTorch API coverage.
