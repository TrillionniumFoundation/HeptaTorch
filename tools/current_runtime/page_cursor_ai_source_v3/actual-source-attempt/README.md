# Actual SOURCE v3 admission failure

The unique real job `1a2c21d0eb0-49c7-16bf2` exited 1 without timeout. Both complete streams are retained in the original MCP record: stdout 315 bytes and stderr 0 bytes. The full handoff, report, and complete artifact inventory were read back and verified.

The original supervisor requires `heptatorch-r47-c188-` + the exact stage name + `-followupv2.service`. Stage23 v3 retained the old stage name but changed the suffix to `followupv3.service`. The complete traceback shows that the original guard rejected this combination before receipt-directory creation, manager observation, or the inner SOURCE process. No model, compiler, native program, or full SOURCE qualification ran in this attempt.

The original report field `source_gate_executed: true` records the outer orchestration attempt. It must not be interpreted as successful launch of the inner SOURCE process; the root review records that boundary explicitly.

The correction preserves the original supervisor bytes and exact guard, uses a fresh valid stage name and corresponding unit, and adds direct preflight coverage of the original admission prefix. The prior preflight successes remain scoped to their actual tested paths.
