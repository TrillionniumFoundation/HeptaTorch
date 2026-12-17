# Floating logical_not_ with existing gradient state

This inactive successor removes the two explicit requires_grad refusals from the
four-dtype logical_not_ forward body. It changes one complete HIA function. The
existing address validation, overlap policy, version preflight, physical write loop,
and shared Version increment are preserved byte for byte. Tensor graph fields are
left intact. Dtypes are F32, F64, F16, and BF16. Opcode 60028/action 1 remains the
public entry; floating bitwise_not_ retains its existing dtype rejection.

## Actual source verification

Desktop job `1a2838fd812-774e-1863` completed with exit 0, 2,130 stdout bytes,
empty stderr, both EOFs and durable complete logs. It regenerated the entire
original 2,788-function parent through all seven original ancestor aggregates,
restored every parent byte through the exact inverse, checked all 89 complete
inputs before and after, and rejected all four changed-source controls even when
the candidate aggregate hash was rebound. All 2,787 other functions are unchanged.

- Parent: 9,143,942 bytes,
  `fdf7008c06db3fb06f2342570721dafa473e23d8d7ff81d7de5e97760b47fa5b`.
- Candidate: 9,143,371 bytes,
  `c532fc9227d24e823c919991cfc90987540f92f28e16f6f47e42caad3d20024c`.
- Complete lock: 5,974 bytes,
  `a8e8ca96949013be2bd932f1a13625b526844f6d4134554f5ad7619ba8a2264d`.
- Complete desktop source report: 3,284,525 bytes,
  `e5444cab68f65b6042e1e81c44e3a99ee83c0f6691de95a7fdfa0b95b5fd5a68`,
  retained at `/tmp/HeptaTorch-inplace-logical-float-grad2788-source-v2/source-admission.json`.
  The committed admission summary does not replace this full report.

The 62,879-byte existing-leaf-body evidence reads the actual complete parent,
captures all five leaf validator/enable/command bodies and five complete caller
bodies, and verifies all five historical candidates against actual current bytes.
The captured dispatcher includes the explicit opcode 202 leaf route.

The first source request, job `1a2838062d2-774e-16e6`, was launch-unknown.
The official operator fenced its future launch before the independent source
attempt. Its historical execution remains unknown. The original request was not
replayed; the new attempt records unchanged earlier scope and any byte-identical
source reuse. Original MCP response text is retained without a large-integer
parse/serialization roundtrip.

## Actual complete cold build

Fresh desktop job `1a28396e952-774e-18f3` completed with exit 0, 257 stdout
bytes, empty stderr, both EOFs and durable complete logs. All 53 application units
were freshly compiled; all 54 compiler/linker processes started and exited 0 with
both EOFs and empty stderr. No object was reused, and all 61 complete build inputs
remained unchanged.

The actual ELF is 10,559,488 bytes with SHA256
`4734f39acb2d07bdc1b1bfc268a26b3f3686a95fcd1b3d41d40c21bd9a7911a2`.
The original 81,339-byte inner build report has SHA256
`fe0ac6a7a49cc7e4237b9c77055821b9c026cc6f1284baa26898afbbfb5773b7`;
the original 11,761-byte outer report has SHA256
`763db6b7d92898f9af16246789d5c05975a807d2303b12a81f8e0cdd2458b821`.
Both complete original reports are committed here. The maximum measured stack
path is 309,168 bytes; the required budget is 313,264 including the unchanged
4,096-byte reserve.

Output is `/tmp/HeptaTorch-inplace-logical-float-grad2788-native-v2`.
The first cold request `1a283935fca-774e-18bc` was launch-unknown and officially
future-fenced before this separate attempt. Historical execution remains unknown;
its original request and output scope were not reused. The raw operator responses
are retained without numeric roundtrips. The outer report's 132.94-second interval
excludes the earlier composition stage and is not an end-to-end duration.

## Remaining execution requirements

The completed source and cold-build results grant no backward qualification.
Full original build admission, actual floating native observations, graph
construction, saved-Version refusal, constant-derivative backward, and all
Owner/rollback/reclamation checks remain required. The separate 48-recipe actual
Torch capture supplies reference behavior; a pure model cannot replace execution
of this candidate. Full PyTorch completion remains open.
