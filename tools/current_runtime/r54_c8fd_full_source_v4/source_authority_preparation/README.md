# SOURCE receipt verifier with the exact CPUWeight argument

This is an isolated SOURCE authority candidate. It adds the single literal `--property=CPUWeight=100` to the complete systemd argument vector expected by the original 13,211-byte receipt verifier. The 13,238-byte derived verifier still compares the entire recorded launch vector and retains every request, observation, cgroup, quota, memory, terminal, and cleanup predicate.

The SOURCE binder must load this derived module only for the new SOURCE call, whose frozen expected task kind is `source`, timeout is 180 seconds, and memory limit is 2 GiB. Every original 65-build and native318 receipt call must continue loading the complete original OPERATOR_RECORDS.py recorded in CALLSITE_CONTRACT.json. This delivery does not modify either caller or an actual receipt.

The original verifier and complete whole-file forward/reverse derivation are included. The actual launch is never projected, rewritten, or stripped of CPUWeight. The full observed argv must match the new exact vector. The original 4,251-byte observer is unchanged. No new CPU quota or global slice mutation is introduced.

This delivery is prepared source and a static byte-level review. It has not been materialized, AST checked, or used to accept a new SOURCE execution. Genuine successful SOURCE records and subsequent full binder verification remain required. No native, SOURCE, PyTorch-wide, or registry qualification is transferred.
