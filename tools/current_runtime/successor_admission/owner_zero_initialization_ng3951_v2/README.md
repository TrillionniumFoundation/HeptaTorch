# NG3951 zero-initialization: fresh source and byte binding

The verifier was reconstructed after the executor reset and actually rerun in a new directory. It returned `PASS_PINNED_ZERO_INITIALIZATION_CONTRACT_BINDING`, with zero stderr. All 27,058 object text bytes and four allocation call sites were checked. All four full semantic source mutations were rejected. The 584,728-byte complete proof has SHA-256 `6401ae6221bfeeeffc8bc000671bc30d2cd75f0770d2aae633d9b0367f6c1745`.

The complete 43-member archive preserves 1,877,281 original bytes, including nine upstream sources, five restored native/build inputs, complete new objdump records, all executed source and full input ledgers, all mutation sources, new complete proof, capture scripts and four complete SDK responses. One native capture attempt rejected atime-sensitive stat equality; its original SDK is preserved separately from the corrected capture. That error was in input capture, not allocator semantics.

The XZ transport is 213,412 bytes with SHA-256 `2209329381d78b538575bf0d712b0760313ed6155db1811d90efd4530e0ac6c4`. Its exact raw tar is 1,914,880 bytes with SHA-256 `ac1035827fefe87070d85524603c764229011b18fbf8e9435deaba7ea87669da`. The reader verifies complete encoded and raw parts, the tar and every member before recreating the original modes. Recovered physical identities are new.

Run from the complete published namespace:

    python3 -I -S -B recover.py --output /absolute/fresh-originals --evidence-output /absolute/fresh-evidence --replay

The replay compares the entire regenerated proof with the archived one. Both output roots must be absent. The standalone `verify.py` is also published for review; its operational inputs and objdump record are restored under `fresh-originals/zero`.

The loss of old raw results and physical ledgers remains recorded in `release_callers_ng3951_v1/recovery_loss_v1`. The new pass does not retroactively restore those old objects or execution identities. It binds an explicit pinned zero-allocation contract to source and existing object bytes; Linux mmap, x86 instruction semantics and the existing compiler qualification remain stated dependencies. No native compiler/application run, whole owner induction, Source33 admission or default-runtime promotion is claimed.
