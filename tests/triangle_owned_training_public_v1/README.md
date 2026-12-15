# Actual public F32 SGD step over genuine backward training

This gate executes the new F32 public `OwnedSGDStep.step()` inside all 48 frozen
triangular training trajectories. It preserves the complete original native
execution, Tensor/optimizer observations, full-Owner checks, transaction
rollbacks and final reclamation predicates. All gradients are created by real
triangular backward, then consumed directly by the native owned optimizer.

The actual native run and complete pure replay both pass:

| Check | Observed result |
| --- | --- |
| Frozen actual trajectories | 48, with the original population digest unchanged |
| Public successful calls and Python `None` results | 432 / 432, matching every actual PyTorch return |
| Genuine backward / parameter updates | 192 / 192 |
| No-gradient optimizer steps | 240 |
| Separate native stale-optimizer error controls | 48, all retaining native status 1 |
| Recorded transport / whole Owner / rollback observations | 7,494 / 4,560 / 480 |
| Complete native files consumed by pure replay | 6,321 |
| Complete logical Owner bytes replayed | 3,187,549,440 |

The native adapter passes each actual `Session.exchange()` response directly
to the frontend. The pure adapter passes the complete original response body
read from the retained transport stream. Neither adapter reconstructs or
synthesizes the response payload. The native request is required to be byte
identical to the original frozen gate's request. Full original native and
replay source hashes are pinned before loading.

The original `report.json` deliberately retains its low-level mode-0 return
scope. The additional `public-entry-report.json` qualifies Python `None` and
binds that original report, the complete actual reference, all producer files
and `public-events.jsonl`. Native transaction errors are recorded separately
from PyTorch optimizer exceptions.

## Run

```sh
python3 -I -S -B tests/triangle_owned_training_public_v1/run.py --mode native --runtime COMMON_ELF --build-report COMMON_PAIRED_REPORT --reference ACTUAL48 --output PUBLIC_NATIVE
python3 -I -S -B tests/triangle_owned_training_public_v1/run.py --mode replay --native PUBLIC_NATIVE --runtime COMMON_ELF --build-report COMMON_PAIRED_REPORT --reference ACTUAL48 --output PUBLIC_REPLAY
python3 -I -S -B tests/triangle_owned_training_public_v1/negative.py --native PUBLIC_NATIVE --runtime COMMON_ELF --build-report COMMON_PAIRED_REPORT --reference ACTUAL48 --output PUBLIC_CONTROL
```

The integrity control copies all original files, changes the first
`returned_none` claim from true to false, and explicitly rebinds that event
file's hash in the copied public report. All 6,319 other files remain unchanged.
The original 48-case numerical and full-Owner pure gate passes, then the public
reader rejects the changed claim against the complete original native response
bytes. All original files remain byte-identical.

The [combined training48 qualification](../../reports/triangle_owned_training2322_v1/README.md)
retains complete report identities and the independent reference CI. The scope
is finite non-overlapping F32 trajectories, ranks two through four, with momentum
0 or 0.5. Other optimizer and whole-PyTorch contracts retain their own gates.
