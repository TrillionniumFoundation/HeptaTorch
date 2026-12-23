# Cumulative HIA tracked-view external seeds

The V23 public entry completes all **32 supervised phases** on one cold-built native image. Six frozen external-gradient cases improve from **0/6 on V22 to 6/6 on V23**, including exact binary64 values, retained-gradient identities, cleanup and complete native wire replay.

## Native behavior

An external F64 gradient may be a tracked nonleaf strided view. Its parent may already have been released, or its retained gradient may already exist. Backward consumes the seed's logical values and preserves its graph and gradient bindings; subsequent backward through that seed remains valid.

Three literal edits to `r41_rankn_external_seed_valid` remove a redundant leaf-only restriction after complete descriptor validation. Dtype, ranks 5–64, public ownership, live Version, zero external scratch, actual seed layout, target shape and logical finite-value checks remain. All other 3,963 complete function bodies and all 42 placements are unchanged. See [source scope](SOURCE_SCOPE.md) and [source generation](evidence/source-preflight.json).

The source has 3,964 functions and 183,362 instructions. The native image uses 32,063 external calls, leaving 705 within the unchanged 32,768 limit. All fourteen original compiler and linker limits remain in force.

## Complete reproduction

Run from the repository root with Python 3.12 and an absent output directory:

```sh
make native-view-seed-reproduce
python3 build/rankn-view-seed-r41/python.py build/rankn-view-seed-r41/example.py
```

`HT_VIEW_SEED_OUTPUT` selects the fresh directory. `HT_VIEW_SEED_PYTHON` selects Python; optional `HT_VIEW_SEED_COMPILER` and `HT_VIEW_SEED_LINKER` must be supplied together. The default restores exact tools from repository inputs. `HT_VIEW_SEED_TIMEOUT` defaults to 1800 seconds and `HT_VIEW_SEED_SUPERVISOR_CHILDREN` to `native`.

The entry restores the source, checks five complete 46-file inverses and the paired frontend inverse, cold-compiles all 42 units and links once. Every population below runs on the same image before the public example and original launcher controls.

| Population | Actual result |
|---|---:|
| Tracked-view external seeds | 6/6; lifetime 6/6; wire replay 6/6 |
| Original F64 views / multiview | 32/32 and 8/8 |
| Independent F64 / reductions / self-multiply | 16/16, 6/6 and 16/16 |
| Original complex cases | 184/184 |
| Tracked-leaf / high-axis seeds | 6/6 and 14/14 |
| Historical numerical / protocol controls | 2130/2130 and 14/14 |
| Historical numerical fields | 358756 |
| Public example / launcher checks | PASS and 6/6 |

The original six-case seed-domain observer retains **4 PASS / 2 FAIL** and unchanged expectations. Separate actual-PyTorch references verify the two newly admitted positive geometries. Frozen tracked-view resources retain their original source history; cumulative product identities are in [QUALIFICATION.json](QUALIFICATION.json).

## Products and evidence

| Product | SHA-256 |
|---|---|
| Runtime, 13104918 bytes | `b52c71bf16f637d6d6f61227baa7b12ec5cb9d8ca703c97db3428519d91862ae` |
| Manifest, 7983 bytes | `764daff596c99c92bc15bdb0808bc284073cc2c82c119545337a799a6901db48` |
| Image, 15028224 bytes | `d296a83d02a74b4d2bee424e1e274b7dfab0c48f54853763116e6ca56692b9e0` |

[The complete Make report](evidence/complete-entry.json) records all 32 phases. Read-only postchecks rehashed all 2,802 accepted inputs with nine identity fields, all 43 cold-process streams and 194,354 historical raw frames. Historical readback also verified 12,986 products, 25 tree memberships and 2,134 transports. The supervisor's complete original source remains unchanged.

The failed V22 baseline, successful V23 result and pair remain in `evidence/view-seed6-*.json`. Independent cold/legacy and F64 raw archives are published with receipts. `complete-entry-small-products.tar.gz` preserves 242 original reports, requests, process streams and small products. The fresh full entry's complete case-raw directory remains on the execution host for separate archival publication.

The CI sparse checkout covers all 535 recorded repository inputs in 39 patterns. Hosted execution has its own result. Full PyTorch acceptance remains **HOLD** under all seventeen original subsystem gates; the default runtime retains its existing entry.
