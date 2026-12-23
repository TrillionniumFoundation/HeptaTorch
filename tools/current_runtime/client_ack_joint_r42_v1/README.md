# Client acknowledgement validation on the qualified joint HIA runtime

This increment combines the three complete client changes from [c108e139509d7580ef2eb7476f38ad8cc175415d](https://github.com/TrillionniumFoundation/HeptaTorch/commit/c108e139509d7580ef2eb7476f38ad8cc175415d) with the qualified f68 source and native image published in [b48aed85c39f88602128dd7eaa8f29fbf544a155](https://github.com/TrillionniumFoundation/HeptaTorch/commit/b48aed85c39f88602128dd7eaa8f29fbf544a155). The gradient setter, zero_grad(set_to_none=False), and retain_grad now require a successful native response to carry value 1 and an empty payload. Native errors propagate directly.

Only client/heptatorch/_tensor.py and its CLIENT_INPUTS.json index change in the exact 60 file source set. The other 12 client modules, every other method in _tensor.py, the existing owned-reference getter, partial58 behavior, all 46 native source files, and the f68 native image remain byte-identical. This is a client integration increment; no native rebuild is claimed for it.

## Apply the complete source increment

The basis is the exact 60 file f68 source set listed in component/CONTRACT.json. Its prior native component is available at ../f64_gradfill_version_joint_r41_v1/. The component verifies the complete file membership, all input and output byte hashes, whole-method and whole-module inverses, and nine physical input identity fields.

```sh
python3 -I -S -B component/apply.py \
  --basis /absolute/path/to/exact-f68-source60 \
  --output /absolute/path/to/new-ack-source60 \
  --report /absolute/path/to/ack-forward.json \
  --inputs-sha256 d921d918d2ebb30c012fc52f4d87fc0cf1c223a7dea73232ec663f575756d8da
```

The output and report paths must be fresh, and the report must be outside the output source directory. Add --reverse and use the exact acknowledgement source60 as the basis to restore the original f68 source60. Both directions were actually executed; every output byte matched the independently qualified sources. See reports/portable-forward.json and reports/portable-reverse.json.

| Bound object | Complete SHA-256 |
| --- | --- |
| Original whole _tensor.py, 88,737 bytes | a971bbcbf4b040f6d66f6adeafbfe18006f80429b6b34b574bfc724051bc008c |
| Qualified whole _tensor.py, 89,189 bytes | 96f66d1da824872739d1c97bfc14fc50d773f13db5814aac34792841c664414a |
| Unchanged native runtime source | 6a88bb4e2a51fa70df88b5d13f1b10513663717cfa0d9dbbb7f161f487c4764f |
| Unchanged actual f68 native image | f68be5d10693db10ade1a778251d710a6e8efbf787c23021f1628f6c4e270863 |

## Actual results and their scope

| Population | Observed result |
| --- | --- |
| Original native tests | 9 passed, 286 complete request/response frames |
| Cumulative focused cases | 154 passed |
| Additional focused cases | 192 passed |
| Original numerical cases | 2,130 passed, 358,756 compared fields, 2,134 native sessions |
| Original protocol cases | 14 passed |
| Independent owned-reference observations | 6 passed: F32/F64, ranks 2/5/64, 12 native sessions including wire/owner replay |
| Release acknowledgement negative controls | 7 passed; these are Python control tests and earn no native execution credit |
| Original unchanged mock test methods | 17 passed, 1 error preserved |
| Separate mock with one explicit owned-reference correction | 18 passed; other 17 methods and all 20 malformed-acknowledgement subtests unchanged |
| Source application | All 60 files forward and reverse passed |

The original external cached-gradient mock omits the release acknowledgement required by the existing rank-N owned-reference getter. That original error is retained in history/original-merged18.stderr, alongside the earlier malformed-acknowledgement failures. All 20 malformed-acknowledgement subtests are fixed by the three production methods.

Six real native observations show opcode91 acquiring an additional public reference. The exact existing release path restores every owner byte: opcode41 for the ordinary rank-2 path and opcode147 for the rank-N path. The complete 84-word descriptors and all eight ownership tables were observed. The separately labelled mock correction supplies that release acknowledgement and checks both commands; it does not change production code or erase the original error.

## Evidence and reproducibility

SOURCE_PROOF.json and bindings/ contain the complete method/module/source inverses. component/ contains the exact executable source transformation and both whole client modules. controls/ retains original tests, the explicitly derived mock, original passive journal observer, complete controllers and their frozen requests. reports/ contains all qualified phase reports and both source-application reports. HANDOFF.json records the exact source, image, input snapshots, durable execution jobs and retained failure history.

The evidence archive contains all archived native9 journals, all six owned-reference observations and replays, and the seven release-control outputs. Its complete manifest records every member and source identity; the base64 transport is decoded to a tar.xz archive. The archive was fully decoded and all members compared byte-for-byte before publication. Runtime source and toolchain basis directories are explicit external inputs to the original recorded controllers. The thin source component itself is relocatable through its exact --basis contract.

The independently developed no-grad self-multiplication increment is still qualified separately. This commit does not close the original full35/default gate, the 2,590 schema or 688 derivative denominator, all 17 subsystems, or the full PyTorch rewrite.
