# Fixed named-SGD comparison

`cases.py` declares 28 scenarios for each of float32 and float64: named lists,
generators and `Module.named_parameters()`, multiple groups, explicit names,
tuple precedence, duplicate/non-string names, constructor/add-group errors,
positional checkpoint loading, saved-name copying, current-name inheritance,
mixed loaded groups, failed-load atomicity, momentum restoration and exported
name-list aliasing. Both clients execute the same 56 cases.

`oracle.py` imports the complete unchanged upstream Optimizer and SGD modules
from revision `31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457` on the explicitly
identified existing `torch 2.10.0+cpu` backend. All 56 reference scenarios ran
successfully. `EXPECTED.json` retains their actual observations and provenance.
The plan, expectations, complete upstream files and original verification
dependencies were frozen before the first native case.

`run.py` verifies all 110 selected source/client files, the original fresh
64-compiler/one-link build, all native objects, the ELF, and the original 14
limits. Each case runs in its own native process. Parameter and momentum
arithmetic execute in HIA. Complete traces and all bound inputs are reread.
`qualify.py` independently rereads all case results and native transport files.

| Stage | Primary | Canonical |
| --- | ---: | ---: |
| Original baseline | 4 / 56 | 4 / 56 |
| Named-SGD increment | 56 / 56 | 56 / 56 |
| Original SGD regression | 26 / 26 | 26 / 26 |

The complete comparison ran 276 native processes and checked 12,892 frame
pairs. It preserves all six child process exits, including the two failing
baseline exits. No expected observation or scenario changed between stages.
These are captures with full frame readback, without an independent packet
replay. The unchanged original SGD regression has 26 cases per client.

The complete before/after source, upstream files, archive of every original
reference/native record and exact membership inventory are under
`tools/current_runtime/integrated_sgd_names_r54_v1/`. The comparison uses the
existing HIA image and its build provenance. Full SOURCE admission, the
original 3,043-case population, and the full optimizer/PyTorch compatibility
contract remain separate gates.
