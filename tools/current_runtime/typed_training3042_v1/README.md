# Integrated typed training 3042

This checkout composer reconstructs the complete original 2971 runtime, then applies the 2970 F64 gradient ownership and layout repair, 52 Half/BFloat16 leaf-matmul functions, 11 Int64 rank-N matmul functions and the Int64 vector-matrix result Version repair. It preserves the 10 original partial-backward bodies and independently reconstructs the complete original and repaired 3033 sources before admitting the combined source.

Run `python -I -S -B tools/current_runtime/typed_training3042_v1/compose.py --output <new-output-directory>` from a checkout. The resulting source is 9,962,252 bytes with SHA256 `fc3cd722ee1bcb84b2650be93b47a557be0c5f747b4c46609dd8b9a749254f29`.

The complete source admission and two actual cold-build records are in `reports/typed_training3042_v1`. Both cold builds produced 57 units and 178 identical complete products. The native ELF SHA256 is `1e4d93a5b5e8f1dcdc7921abf9a5a30fa67f9ccd42d7411ea65dc806c143aa23`.

All four original partial-backward populations completed with process exit 0: 44 partial cases, 20 failure/retry cases, 44 atomic cases and 6 protocol controls. The retained process observations record 114 cases, 10,239 frames and 20,478 complete Owner endpoints. The atomic contract is separate from the 64 actual-reference comparisons. These successful observations do not supply an independent pure replay.

The cloud environment reset before the complete native products and raw 114-case records were archived. Complete source, cold-build reports and retained terminal observations remain available here; the missing raw capture remains open. The initial registered-entry check lost transport after composition started, so its terminal is unobserved. A new-directory recovery subsequently completed the shared entry's full source, partition and source-check stages with exit 0. `typed_training3042` is registered as an explicit profile; all previous profiles and the existing default are preserved. Use `python -I -S -B tools/current_runtime/rankn_current/build.py --profile typed_training3042 --output <new-output-directory> --check-only --repo-root .` to reproduce the source check. Its complete process and admission records are in `reports/typed_training3042_v1/recovery-entry`. Recovery must use a new directory, preserve this history and retain the replacement execution's complete outputs.

Qualification is exact-source and exact-image. The full PyTorch rewrite remains incomplete; declaration, derivative and subsystem closure counts are unchanged.
