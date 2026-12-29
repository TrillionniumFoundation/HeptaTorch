# Native SGD lifecycle and closure regression

`run.py` runs 26 fixed cases against one explicitly selected complete protocol
client and one exact HIA executable. Each of the thirteen cases is repeated with
F32 and F64 parameters. No tensor arithmetic runs in the test harness; expected
dyadic values are fixed independently.

The cases cover:

- Closure execution from enabled and disabled caller modes, one invocation,
  returned loss identity, actual native backward and parameter updates.
- Mode restoration and unchanged parameters after an ordinary exception or a
  custom `BaseException` raised by the closure.
- Five native updates with a hidden gradient, an independently retained gradient,
  or one gradient shared by two parameters.
- Both gradient-clearing modes, repeated zeroing with a shared gradient, and
  repeated operations when gradients are absent.
- A real native transaction whose second update receives an invalid handle;
  both parameter values and versions must roll back, and temporary gradient
  references must remain balanced.

Storage lifetime checks create a native weak reference before publishing the
gradient to parameters. After all parameter bindings and caller-owned references
are removed, a weak lock must fail with native status 6. The complete eight-word
Storage record must simultaneously show zero strong obligations and a released
payload. This detects a leaked opcode-91 reference even when the ordinary native
owner-consistency audit still succeeds.

```sh
python3 -I -S -B tests/python_sgd_lifecycle_r52_v1/run.py \
  --client /absolute/complete-client \
  --binary /absolute/native/heptatorch \
  --expected-sha256 05ecd9764ade57fccade230ff378d6a9b9430b09993a2300c5b5bd57a33b7310 \
  --output /absolute/fresh-results \
  --label r51-canonical-sgd-successor
```

Run the same command and cases with each original client to preserve its actual
failure population. `report.json` pins all fourteen client files, the runner and
the native executable. Every case retains full transport streams; the reader
checks every indexed frame and terminal EOF. Original and corrected results
remain distinct. These finite F32/F64 cases do not close a complete PyTorch
optimizer or frontend contract.

## Actual R51 executions

All runs use the same freshly cold-built image shown above and the identical
26-case plan. The source and executable identities are inside each report.

| Client | Passed cases | Complete frame pairs | Record |
| --- | ---: | ---: | --- |
| Original canonical | 5/26 | 958 | [Original failures](evidence/canonical-before-v1.json) |
| Original matching | 20/26 | 1,480 | [Original failures](evidence/matching-before-v1.json) |
| Canonical reference/closure repair, old F64 route | 20/26 | 1,164 | [Preserved six route failures](evidence/canonical-after-v1.json) |
| Matching closure successor | 26/26 | 1,745 | [Completed run](evidence/matching-after-v1.json) |
| Canonical complete R51 successor | 26/26 | 1,341 | [Completed run](evidence/canonical-after-v2.json) |

The canonical failures distinguish a leaked native gradient reference, missing
closure gradient mode, and a stale F64 command. The first successor fixes the
first two; its remaining six failures are actual native status-7 refusals from
the old F64 route. The complete R51 overlay uses 61130, as the matching client
already did. The default binding keeps its existing profile's command.

The [complete archive](evidence/COMPLETE_RECORDS.tar.xz) retains all 130 native
processes, 6,688 frame pairs, complete executed clients and the cold-build records.
The [member manifest](evidence/MANIFEST.json) pins every byte. Run the separate
reader to recheck all members, all frames and terminal records, and to bind the
recorded Storage words and expiration decisions directly to raw native replies:

```sh
python3 -I -S -B tests/python_sgd_lifecycle_r52_v1/readback.py
```
