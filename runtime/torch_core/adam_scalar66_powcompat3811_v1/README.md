# 3811-function optimizer power compatibility integration

This source package adds the nine already generated all-HIA `powcompat_*` cores to the exact verified 3802-function parent. The only changed parent function is `adam_scalar65_config`: two calls to `pow192_power` become `powcompat_power`, and two calls to `pow192_round` become `powcompat_round`. All other 3,801 parent functions are byte unchanged. Public protocol versions, validation, 128-byte scratch preflight, parameter kernels, allocation and version behavior are unchanged.

Complete source: 12,464,498 bytes, SHA-256 `73eefbf346434958dedcac19cb06f910058551d9321be9d5d761b194edcdd859`.

Parent: 12,314,385 bytes, SHA-256 `056985dd75734f12732987b90566c7fb8db2381f30de54e4581847da57467ec9`.

The nine complete core bodies match the upstream standalone source byte for byte. Every reachable shared arithmetic dependency also matches both that standalone source and the parent. All of those dependencies are HIA functions. The integrated source passed grammar, SSA slot checks, every call arity, the complete changed-function inverse, and a whole-parent inverse. The highest SSA slot remains 1,504.

This package contains all 36 source input/output and preparation files, including the complete parent, complete result, complete upstream standalone source, every changed/new body, original configuration function, and actual source-check logs. Large complete files are in the verified archive; smaller files also have plaintext copies for review. The build wrapper keeps the original compiler/linker and original hard limits, adding explicit checks for 31 units and 66 complete products. Build and numerical execution evidence are separate follow-up artifacts.

The initial preparation script admitted an exported standalone unit with the aggregate parser mode and was rejected before producing source output. The complete first script remains present. The corrected script changes only that parser invocation to `unit=True`; the inverse and original observed rejection are recorded. No HIA function was edited to bypass this preparation check.

Use `restore.py --verify-only --report <fresh-path>` to verify every encoded part, the whole archive, all 36 complete files and their modes. To restore, replace `--verify-only` with `--output <fresh-directory>`.

The original 14-field and 35-case gates and complete PyTorch rewrite qualification remain HOLD. This source package grants no new numerical qualification.
