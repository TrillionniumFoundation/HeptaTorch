# Arithmetic Node12: bounded native grad_fn source layer

This package adds native query5 names for the frozen float32/float64 add, multiply, no-argument sum, negation, ReLU and sigmoid population. It preserves the existing transpose, permute, as_strided and clone query semantics. It also allows the validated query5 None result for the two untracked complex leaf controls.

The source parent is the complete q6 v2 output from `tools/current_runtime/physical_metadata_query6_r40_v1/apply.py`: runtime `5fd64d922afe5b6b44b89f807c0db58775a10636cf070e5d14561385d660906f`, manifest `0070dad703913841736e095b6b7c7143443fa8e435f41f87b6b893184861e505`. Its own contract fixes the preceding query5 source chain. The target runtime is `d9e37c41c2a1a289bda91c031a0cded68802b066505ba15f51b2b6dae3294bea`, manifest `cab7b0305b5095e71750da94af31962b30b003705b1d46a358ecdf019f2bf397`.

## Exact source reconstruction

Use an absent output directory. The basis is a repository root containing `tools/current_runtime/source`, the fixed builder and stack inspector. The package requires unoptimized isolated Python.

```sh
python3 -I -S -B tools/current_runtime/gradfn_arithmetic12_source_r40_v1/apply.py \
  --basis /absolute/q6-source-root \
  --output /absolute/new-node12-source-root \
  --inputs-sha256 ddd4c5c68bb4f99407f859005fe0f2343d95e4276256b9b034645571a584f31e

python3 -I -S -B tools/current_runtime/gradfn_arithmetic12_source_r40_v1/apply.py \
  --basis /absolute/new-node12-source-root \
  --output /absolute/new-q6-inverse-root \
  --inputs-sha256 ddd4c5c68bb4f99407f859005fe0f2343d95e4276256b9b034645571a584f31e --reverse
```

The executable reads a closed, pinned source payload. It reconstructs all 45 source/helper files, verifies all 3,941 complete core functions and the complete scoped call graph, preserves both support units, and checks the original fourteen limits. Only `publicinspect_typed_body_v1` and `complex_command_refusal_v1` change. The other 3,939 bodies, all 41 unit placements, original import prefixes and function order are identical. There are no added external calls. Both actual cold builds have 32,768 external relocations, so available relocation capacity is zero.

This apply command starts no compiler, native runtime or Torch process. Its source proof does not transfer any earlier numerical qualification.

## Native origin and ABI

Query5 uses the same 48-byte ABI1 payload: native node, birth incarnation, effective epoch, recorded kind and opaque provenance. Its existing validation, stale-view errors, None contract, positive identity requirements, old held Node snapshots and weak Python identity cache remain in place.

| Enum | Native source evidence | Public Node name |
|---|---|---|
| 5 | recorded kind1 | AddBackward0 |
| 6 | recorded kind3 | MulBackward0 |
| 7 | recorded kind7, or F64 kind18 with creation flags184 exactly2 | SumBackward0 |
| 8 | recorded kind6 | NegBackward0 |
| 9 | recorded kind5 | ReluBackward0 |
| 10 | recorded kind14 | SigmoidBackward0 |

The F64 all-dimension reduction creator writes its axis mask at176 and creation flags at184. Query5 reads184 for kind18 through its existing metadata loop; no additional call is introduced. Explicit dimension/empty tuple/keepdim overload distinctions were not captured by Node12 and are not qualified by this package. Other unsupported nonleaf kinds still return the existing error.

## Actual bounded evidence

Two independent Torch captures used the unchanged frozen12 plan and observer, and produced the same 34,801 result bytes, SHA256 `f0e57cd6664c7584e9fd423cfe8f1f972289be35d70c6060cb071f2ea73b3029`. Each run fully observed the 12,567 installed members and nine physical identity fields before and after. The original pip-install receipt is still unadmitted, no official wheel archive was read in these captures, and the production oracle gate remains HOLD.

On target image `8f2cedd0ccc0ba50d188deaa60d8e209d7651beff557aa0a408a750578bfb5a9`:

- Frozen Node12: 12/12 cases, 2,184 strict fields, 912 frames and 924 commands.
- Original boundary24: 24 returned, no setup errors; both complex leaf results are None.
- ROOT's unchanged original40: 40/40, 18,522 fields, 8,646 frames and 8,714 commands.
- ROOT's unchanged context/provenance28: 28/28, 13,550 fields, 6,508 frames and 6,556 commands.
- All these reported lifecycle audits and complete saved-wire observations passed.
- Two cold builds each ran 42 real compiler/linker processes. All45 complete product size/SHA256 entries match; each cold independently checked full products, invocation receipts, complete output membership and nine physical fields.

The initial v1 result is preserved: the boundary matrix returned23/24 and the frozen12 comparison passed11/12. Its remaining F64 sum query was rejected because that real creator used kind18 rather than the legacy kind7. The exact corrective source delta and failed observations are included.

The package includes source, fixtures, complete result rows and compact receipts. The full preserved native trace trees and the installation member inventories remain at the report-bound run paths; this is not a complete public scientific archive of every raw trace. The matching 13-file Python client and the97 decoder controls are published separately by ROOT. No original population, reference value, observer event or tolerance was modified. All17 full-rewrite gates remain HOLD, and no default runtime is promoted.
