# Explicit default CPU controller for complete SOURCE execution

The third current c8fd SOURCE attempt failed before either Query or Core was forked: its strict `source_cgroup` reader found no `cpu.max` at the actual transient unit. That failure is retained. The Owner relation had already passed its separate complete preflight.

`SOURCE_SUPERVISOR_CPU_WEIGHT.v1.py` adds one `--property=CPUWeight=100` argv item to the complete original supervisor. The 18,375-byte original supervisor, 4,251-byte entry, 180-second SOURCE runtime, 2-GiB memory cap, Nice=0, unlimited CPU quota, supervision, cleanup and all source predicates remain recorded in the complete inverse. This derivative will be a distinct control alongside the original supervisor in the next SOURCE stage.

The actual diagnostic job `1a2c3c25aba-49c7-1a564` completed with exit 0, no timeout, 330 stdout bytes, empty stderr, both EOF and durable output. All three newly owned transient units were executed sequentially and were collected afterward. The host reported systemd 259. The explicit-weight unit observed `cpu.weight=100`, `cpu.max=max 100000`, memory.max=2147483648, RuntimeMaxUSec=3min, Nice=0 and CPUQuotaPerSecUSec=infinity. Every existing ancestor cpu.max also had an unlimited quota. No global slice configuration was changed.

The plain and CPUAccounting-only comparison units also had cpu.max during this diagnostic. The original missing-file state was therefore **not reproduced** here, and this record makes no isolated causal comparison claim. The purpose of the next launch change is to explicitly request the CPU controller on the owned service while retaining its default weight and all original strict resource readers. The complete SOURCE rerun must still confirm its actual resource state.

The [official systemd resource-control documentation](https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html) describes CPUWeight as a CPU-controller activation setting, with 100 as the kernel default weight; CPUQuota is a separate property. Effective host behavior is recorded in the full report rather than inferred from the documentation.

The complete probe, request, actual argv, all three before/after unit records, all controller files and ancestor observations, original MCP process texts, and independently checked whole supervisor inverse are included. The probe used 15 CPU seconds, a 90-second alarm, a 100-second outer timeout and 512 MiB. It did not execute SOURCE, any model, any compiler or any native tensor case. Complete R54 SOURCE admission remains pending.
