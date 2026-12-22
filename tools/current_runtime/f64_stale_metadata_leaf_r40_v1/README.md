# F64 stale-view metadata leaf status

This is an independent source capsule for the `0c00357a...` runtime and its exact 36-unit manifest. It is not a patch against arbitrary main. The source transformation changes two complete functions: ordinary `view_previous_typed_command` and inspection-frame `publicinspect_typed_body_v1`. Ten other complete functions move between units without body changes. Both support units remain byte-identical.

For F64 descriptors with exact creation flags 9 or 11, requires_grad 1, and a recorded shared version different from the current version, metadata leaf word 2 preserves physical fields while marking autograd leaf metadata invalid. Other words and payload lengths stay unchanged: ordinary mode 0 returns 32 bytes; inspection mode 2 returns 40 bytes. The paired `_tensor.py` and `_rankn.py` decoders retain the exact frozen RuntimeError. The wire change requires those paired decoders; old boolean-only decoder qualification does not transfer.

## Source-only use

```sh
python3 -I -S -B apply.py --basis /absolute/exact/parent --output /absolute/new/forward
python3 -I -S -B apply.py --basis /absolute/new/forward --output /absolute/new/reverse --reverse
```

The output parent must already exist and the output root must be absent. INPUTS.json binds the complete execution closure. Each operation checks the complete runtime, every source unit, all fourteen original builder limits, both full-function literal directions, and all input and output bytes plus nine physical fields. Layout carriers preserve exact import envelopes, complete function order, support namespaces, and unused imports. The source operation executes no compiler, linker, native image, or Torch.

## Actual finite evidence

The separate v4 cold build executed 36 compiler processes and one linker. The complete runtime has 3905 functions, 40070 blocks, 179658 instructions and 3916 global exports. Both source and actual ELF counts are 32767 external calls.

The unchanged 48-case matrix was actually rerun with the paired frontend: 27 strict passes and 21 retained failures. Eight original metadata_is_leaf fields now match the original Torch error exactly. Every other semantic field equals the preserved baseline. Saved-frame replay reproduces all observations byte-for-byte. Lifetime passes remain 44/48 because this independent predecessor excludes the separately published four-case untracked-view audit repair.

A separate actual 12-session protocol run checks both real frame routes, 120 reserved-operand refusals, 16 gradient-enabled stale refusals, complete audits and public-handle revocation. Its saved-frame replay is identical. It reuses the v4 image with zero fresh compiler processes.

The first metadata candidate changed only the inspection-frame body and had no effect on ordinary low-rank metadata; its failure remains retained. The v3 launch identity was unobserved and explicitly fenced. Historical execution and process quiescence were not inferred from missing files. The independently named v4 execution has its own authoritative terminal status and complete logs.

The original 48 plan, observations, references and comparison rules are unchanged. The fourteen high-rank F64 cases, two complex retains_grad cases, one F32 fill case, and four separate audit failures remain in this branch. This capsule does not claim those gaps are closed. No results transfer to the current joint image, query4 branch, history branch or different frontend. production_oracle_qualified remains false; all seventeen global gates remain HOLD.
