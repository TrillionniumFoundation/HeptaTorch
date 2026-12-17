# Combined HIA runtime through the unified build

The explicit `combined2806` profile builds the fixed combined source containing
the F64 and rank-N matrix kernels, the low-rank Half/BFloat16 leaf support,
the Half/BFloat16 matrix kernels, and the empty-gradient version correction.

From the repository root:

```sh
make rankn-runtime RANKN_PROFILE=combined2806 \
  RANKN_COMPILER=/absolute/path/to/stack-module-compiler \
  RANKN_LINKER=/absolute/path/to/image16-stack-linker-session \
  RANKN_OUTPUT=/absolute/path/to/new-combined2806-build
```

The ordinary Python entry point is equivalent:

```sh
python3 -I -S -B tools/current_runtime/rankn_current/build.py \
  --profile combined2806 \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/image16-stack-linker-session \
  --output /absolute/path/to/new-combined2806-build
```

| Fixed input or result | SHA-256 |
| --- | --- |
| Compiler | `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` |
| Image16 linker | `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68` |
| Complete 9,324,076-byte HIA source | `5b8fba1a1f17792e0964a1223b1e0a17868946026704b4a50baeceaa4048057e` |
| Complete partition manifest | `832536c064f2022e3884dd1a9fe957269824df0bb7da680f1468ccbc33749c87` |
| Native executable | `94dd3682562b496905272314393f7e11ade119b237a7007139c08e5a173d79ac` |

The profile uses the existing sixty readable source parts to reconstruct the
complete 2,774-function parent. It then executes the unchanged original parent
composer and the unchanged combined composer in two real isolated Python
processes. Their complete source reports, exact arguments, process receipts and
both output streams are retained.

The combined composer checks all five source increments, reverses every change
back to the entire original parent, checks the eight changed original functions
and 32 additions, and validates the complete call graph and call arities. The
unified entry then uses the existing partitioner and Image16 builder for all
54 compilation units. All inputs are in this repository, apart from the two
explicitly supplied and fully pinned compiler executables.

Source controls use the existing test entry without changing its predicates:

```sh
python3 -I -S -B tests/rankn_current/check_profiles.py \
  --profile combined2806 --output /absolute/path/to/new-profile-controls
```

Actual fresh execution passed the original source controls and two ordinary
CLI cold builds. All 169 complete products in the two builds were byte
identical, including the expected native executable. The original controls
rejected a changed parent dispatch body, changed profile, wrong native tool,
unknown profile and existing output directory.

The complete execution report is preserved at
[reports/unified_combined2806_v1/execution/report.json](../../../reports/unified_combined2806_v1/execution/report.json).
It reports build qualification only. Numerical qualification remains attached
to the separately preserved executions of the exact source and executable.
This entry does not declare complete PyTorch compatibility or change the
default profile. The prior 24 profiles and the `integrated1409` default retain
their complete original mappings and all existing builder function bodies.
