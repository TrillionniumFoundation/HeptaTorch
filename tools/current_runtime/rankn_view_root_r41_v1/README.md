# HIA retained-root view descriptor repair

This increment restores the retained root identifier in `to_strided_view` against the qualified V25r2 source. The final F64-specific overwrite at descriptor byte offset 64 wrote the newly created view identifier over the root identifier already established by the guarded constructor. The [unchanged V25r2 baseline](evidence/original-f64-v25r2-baseline-summary.json) records 285/1,175 passing sessions. Removing that overwrite fixes all 889 occurrences of the descriptor mismatch found by the unchanged original F64 observers.

## Source change and native product

The package replaces one complete HIA function, adds no functions, and preserves the other 3,964 complete bodies. The tracked-constructor early return, all earlier constructor blocks, function ABI, original 42 module owners, module dependency graph, and all 14 compiler/linker limits remain unchanged. The change removes seven HIA instructions and three external call sites.

| Product | Bytes | SHA-256 |
| --- | ---: | --- |
| V25r2 basis runtime | 13,117,584 | `243b65c551def304e8de563097a2d5dea13277b2bca1b0dcad0b8a878cd76d41` |
| Repaired runtime | 13,116,878 | `9895a14325a580929cc72416e346b2d9899af3a06f5003c170bc2cce1beb8324` |
| Repaired manifest | 7,983 | `b2cbedf5f26275ab28222dae3fc163ff6d177eb47cb17f4b400a26997ee969c5` |
| Cold native executable | 15,040,512 | `d50f69524d9217e791082347bc155174f070a09e04dd69a1806aa95f8b79017a` |

The repaired source contains 3,965 functions, 183,488 instructions and 32,084 external call sites. The exact forward transform and its reverse each reproduce all 46 source/tool files byte for byte. A fresh build ran 42 compiler processes and one linker process, reused no objects, and returned success. The encompassing static/cold wrapper verified the bytes and nine identity fields of all 108 accepted inputs after completion.

Source and build evidence is in [source-generation.json](evidence/source-generation.json), [apply-forward.json](evidence/apply-forward.json), [apply-reverse.json](evidence/apply-reverse.json), [cold-build.json](evidence/cold-build.json), and [static-cold-wrapper.json](evidence/static-cold-wrapper.json). Complete before/after function bodies and the reversible package are included here.

## Original F64 regression result

The unchanged original F64 population executed all **1,175 native sessions** against this exact image. **1,174 sessions passed** their original expectations. All 1,124 tensor cases in the frozen suite, the 44 owner-fault cases, and the three allocation controls passed. The run observed 55,508 native frames and 391,712 checks with strict Torch reference custody and unchanged accepted inputs. An independent replay of every session's original raw files reproduced all 1,175 observation dictionaries exactly.

The remaining original `packet-controls` session stops at its historical expectation that direct Half/BF16 views must be refused. Those inputs now execute through an existing extension. The original request, assertion, failure, and raw response are preserved. Subsequent protocol expectations require explicit compatibility review and positive observations before this original gate can be declared passed. The full original 35-group/default-promotion qualification remains open.

The [evidence index](evidence/original-f64-root64-results-index.json), [summary](evidence/original-f64-root64-summary.json), [exact protocol failure](evidence/original-f64-root64-protocol-failure.json), and [independent local readback](evidence/original-f64-root64-root-review.json) identify the complete compressed original reports, all-session replay, exact packet-control evidence, authoritative process receipts, and the location of any separately retained raw archive. Counts above describe this repaired image and this original population. They do not replace the independent V25r2 qualification or promote the default runtime.

## Reproduce the exact source and cold build

First obtain the complete V25r2 source through [its documented public entry](../rankn_error_grad_r41_v2/PUBLIC_ENTRY.md). Set the following variables to disjoint absolute paths; the output directories must be absent:

```bash
python3.12 -I -S -B tools/current_runtime/rankn_view_root_r41_v1/apply.py \
  --basis "$HT_V25_BASIS" --output "$HT_ROOT64_SOURCE"

python3.12 -I -S -B tools/current_runtime/rankn_view_root_r41_v1/apply.py \
  --basis "$HT_ROOT64_SOURCE" --output "$HT_ROOT64_RESTORED" --reverse

python3.12 -I -S -B "$HT_ROOT64_SOURCE/tools/current_runtime/build.py" \
  --manifest "$HT_ROOT64_SOURCE/tools/current_runtime/source/manifest.json" \
  --source-root "$HT_ROOT64_SOURCE/tools/current_runtime/source" \
  --compiler "$HT_REPO/build/pinned-tools/stack-module-compiler" \
  --linker "$HT_REPO/build/pinned-tools/stack-linker-session" \
  --output "$HT_ROOT64_NATIVE"
```

`generate.py` independently composes this same delta from the checked complete before/after function bodies and produces the six-file static transform plus its input index. It validates all old signatures, unique ownership, whole-function inverse, SSA, module dependencies, and the unchanged limits before writing a candidate. Static transformation and cold construction make no runtime qualification claim on their own.
