# Original rebase observations and V4/V5 lifecycle evidence

This increment preserves the original reference observations and the complete selected V4/V5 runs used to diagnose historical-node lifecycle failures. It contains 2,204 regular files and 393 directories from 47 explicitly listed source roots, with 120,526,909 original file bytes. Every selected member is included. The archive was actually restored into a fresh directory, and every restored file and directory was checked against the original bytes and modes.

## Recorded results

The unchanged V5 qualification groups produced the following results. A matching observation alone is not a passing lifecycle qualification.

| Original group | Complete passing cases | Lifecycle checks | Byte-for-byte native replay |
| --- | ---: | ---: | ---: |
| Mixed gradients | 16/16 | 16/16 | 16/16 |
| Owning-root rebase | 4/4 | 4/4 | 4/4 |
| Original Node identity population | 16/20 | 20/20 | 20/20 |
| Untracked value edges | 24/32 | 24/32 | 32/32 |
| Lazy rebase | 0/2 | 0/2 | 2/2 |
| Owning-root deep/repeated rebase | 0/4 | 0/4 | 4/4 |

All 32 value-edge portable observations and both lazy-rebase portable observations matched their frozen PyTorch references. The remaining failures in those groups were status 9 from the final lifecycle audit. The repeated-rebase population stopped at the second in-place fill with status 9 and did not complete its six original backward rounds. The original Node population retains its four hidden-base construction differences; the separate owning-root population does not rewrite those original expectations.

The archive also retains the earlier V3/V4 failures, both hidden-base and owning-root PyTorch references, retains-grad observations, source binding records, all native requests and responses, terminal records, and the full read-only owner snapshots. Archive verification does not change any recorded numerical or lifecycle outcome.

## Concrete failure localization

The original lazy-rebase session was replayed through 178 native request frames without inserting native commands or writing process memory. It retained 355 complete descriptor snapshots and 28 compressed complete owner snapshots, with every response identical to the original session. At frame 106, the successful view query changed descriptor 4's stored epoch at offset 632 from 0 to 9 and its cached version at offset 656 from 0 to 1; the global clock advanced from 8 to 9. All eight owner inventories remained unchanged.

An older multiplication consumer, descriptor 5, had birth epoch 5 and had captured its right parent's epoch 4 in offset 168. The original `graph_audit` read the parent's current epoch 9 and rejected the edge because 9 is not earlier than 5. The stored creation-time edge remained 4 < 5. These files preserve the actual state used to justify the subsequent narrow epoch-order repair; they do not contain a claimed passing repair.

## Restoring the selected evidence

`INDEX.json` pins the archive and complete manifest. `ARCHIVE-MANIFEST.json` records every member and the exact selected roots. `ARCHIVE.py` is the producer, `RESTORE.py` is the standard-library-only restore entry, and `VERIFICATION.json` records the actual restore and comparison. The original raw files remain on the producer host.

```sh
python3 -I -S -B artifacts/current_runtime/rankn_rebase_history_r43_v1/v4-v5-complete/RESTORE.py \
  --archive "$(pwd)/artifacts/current_runtime/rankn_rebase_history_r43_v1/v4-v5-complete/evidence.tar.xz" \
  --output /absolute/path/to/new-rebase-evidence
```

The archive is 890,176 bytes with SHA-256 `15a2e412058168ad69809b119c8859afaabfd257d8f6697f4aa6719931bec05d`. The complete manifest is 1,440,561 bytes with SHA-256 `e4b76ad7944fec366da869d66b9b9a66aeb214c11c19db77b76d36d19841a51e`.

V3, V4 and V5 native images, complete runtime sources, manifests and cold-build reports are explicitly pinned external inputs in the manifest. They are outside these selected evidence roots and are not supplied by this archive. Restoring the archive reproduces the saved evidence; it does not rebuild a runtime or execute a new qualification. The full source admission population, original compatibility gates and default runtime promotion remain separate open work.
