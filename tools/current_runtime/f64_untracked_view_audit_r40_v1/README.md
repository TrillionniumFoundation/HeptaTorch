# F64 untracked view audit repair

This capsule changes one call target in `f64_dtype_audit`. The old audit required a valid F64 view to have `requires_grad == 1`. A view created under `no_grad` from a tensor with `requires_grad == False` is a legitimate live object; the old audit rejected four independently frozen cases while their tensor observations and final public-handle revocation were correct.

The replacement calls `f64leafviewad_selected_v1` directly. This retains the complete `f64leafview_valid_v1` validation and the existing 256-element bound. The view validator checks the descriptor, supported flags, base identity, shared Storage and VersionCounter, retained root and version relation. No write, retain/release, data computation, error-code change, function addition or broader autograd execution admission is introduced.

## Exact source transition

- Parent: 3905 functions, 36 units; runtime 12788828 bytes, `0c00357a19c3e4bb4b36da6456d602ecab95a986cdabb375f9219c989cacee5c`.
- Target: the same counts; runtime 12788828 bytes, `e2cd6091d1a067e641b6e59b76ebf92859ddd6ca81ad0e15a04527c963e47da5`.
- Complete old/new function: 6633 bytes, `bd9ba4895dca163d59b7cd8afd6ef97b1dcfb3b80ff8e4b9a531479ba696b24d` to `3bfe1de2e35f52fa0fb177cf4270c25e1e8cf8b84510c535d086bd1c438ac655`.
- Only owning unit `scan3920v1_11` changes: one call target and the exact imported signature. The old unused import remains. All other 35 units and 3904 original function bodies remain byte-identical.
- Source count and actual compiled ELF external-call count are both 32768. All original 14 build limits remain fixed.

## Source-only reproduction

```sh
python3 -I -S -B apply.py --basis /absolute/parent --output /absolute/new-source
python3 -I -S -B apply.py --basis /absolute/new-source --output /absolute/restored-parent --reverse
```

The basis must contain `tools/current_runtime/source`, the pinned complete builder and stack inspector. Output roots must be absent. The carrier checks all source files, complete forward and reverse bytes, module dependencies, fixed limits and every input/output file's full bytes plus nine physical identity fields. It compiles or executes no native code. A combined source with other changes needs a separately bound build and numerical qualification.

## Actual finite validation

The independent build used the same compiler/linker identities and executed 36 compilations plus one link. The exact target image is 14716928 bytes, `0d73e2e887017a59f19530c2718ef537a0acc7744fefe38ab02f48ea243f9360`. The original 48-case observer and all expected fields were unchanged. Both prior Torch captures are complete 483078-byte observations with SHA256 `f834f8a70e1bf984c755d4f876b22f96b64692947baeb08975ee8608b9c7b3bd`.

All 48 lifetime/audit controls now pass; strict case equality improved from 19/48 to 23/48. Every semantic field in all 48 cases remains exactly equal to the preceding native baseline. There are still 25 semantic failures in this independent branch: 14 high-rank F64 view cases, eight stale-view `metadata().is_leaf` cases under `no_grad`, two complex `retains_grad` controls and one F32 no-grad view case. The complete original failures, 10037 frames/14179 commands and exact saved-frame replay remain preserved. This finite result is not whole-PyTorch parity, does not qualify a different joint runtime, and does not change the 17 global HOLD gates or `production_oracle_qualified=false`.

The earlier private diagnostic images only changed failure tags to locate the rejection; they are not this production candidate and are not included in its source transition.
