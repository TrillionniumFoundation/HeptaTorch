# NG3951 history effect sublemmas

This is a source-only successor to `descriptor_init_copy_ng3951_v1`. It discharges three of that packet's thirteen modular **effect** contracts under the same explicit descriptor/owner geometry assumptions: `history_accumulator_retain`, `history_accumulator_target`, and `history_retained_enabled`. Ten modular contracts and the global ownership, separation, validity, and NONSCAN induction remain open. It does not admit source33, original35, or any native numerical population.

## Whole-path checks

The checker traverses the complete compiled call graph from five history/read roots. It validates all blocks, including unreachable blocks, in 129 distinct non-error functions; all have whole typed SSA validation and an explicit pure-operation whitelist. Every call resolves by its actual unit-local namespace or unique export. No unresolved function is silently treated as pure. This check covers every path prefix; it does not enumerate selected commands or assume that observed owners cover unobserved execution.

`private_tensor` has a completely read-only 124-function closure. The target/enabled wrappers either remain read-only or invoke `terror`; the exact primitive proof checks that this function writes only the fixed status word. These conclusions retain the valid-buffer and error-header separation premises.

Two independent complete finite projections cover `node_retain` and `history_accumulator_retain`. Their only direct descriptor writes are the 8-byte word at offset 208, and the 8-byte words at offsets 600, 608 and 624 respectively. These intervals do not intersect kind `[40,48)`. The leaf retain call uses exactly the supplied leaf identity. Counter values or reference observations are not used as substitutes for proving the write addresses.

The original GuardVM source, its 4,096-step / 128-call-depth limits, all original test assertions, and every native resource limit remain unchanged. This separate source reader retains its own explicitly bounded finite projections. No new termination theorem or pointer-validity theorem is claimed.

## Actual source validation

The complete source is still projected `0613c882874d69b0fa83bc64a656a9805ba4eb4bf0abb9583af6735c90fab5c3` / full aggregate `7076f5fee64719658bf2f2f39ced8962a4fa249bb5e3a37ae01165e5500af235`, with all 31 compiler units, 3,775 unit-local definitions and 3,747 exact projected bodies.

The complete proof is 28,776,093 bytes / `676964fa55c8cfd095c7efc3f14a2b763931488e53fafe256d3afe5ee995c654`. Eight meaningful semantic mutations were rejected after deliberately bypassing identity locks: replacing a read delegate with a writer; hidden unreachable writers in two different roots; whole and partial kind-field overwrites; writing the error outside its status word; and a valid narrow wrapping operation that must not use 64-bit evaluation. The complete control report is 5,970 bytes / `f107637e8fe929e8bcd28f1a4876baef77460ab72d57f87c409c4b55522d26eb`.

A new combined run executed the unchanged proof and all eight controls, both with exit 0 and empty stderr. Both complete JSON results equal their frozen predecessors byte for byte. All 40 input files were re-read unchanged. Complete requests, stdout/stderr, source snapshots, original/mutated functions, reports and proof data are archived. The 84 original files use 41 deduplicated content objects; no original member is omitted.

## Reproduce

The 34 native **source** inputs are already fully published in the predecessor packet at fixed commit `3d0470d369929afdd8c743055a3e37a032dc8a51`. `dependency-lock.json` records every exact byte length, SHA and mode. Reuse the predecessor's verified restored source directory, or run its `verify.py` into a new directory. This dependency transfers source bytes only, never an old image's execution qualification.

```sh
python3 ../descriptor_init_copy_ng3951_v1/verify.py --output /absolute/new/descriptor-source
python3 verify.py --output /absolute/new/history-custody --basis /absolute/new/descriptor-source/restored/inputs/native
python3 run_complete.py --basis /absolute/new/descriptor-source/restored/inputs/native --output /absolute/new/history-proof
```

The verifier checks the entire current container, a single CRC64 XZ stream, all content objects and all 84 original members, then checks all 34 dependency files. `run_complete.py` starts only the two Python source checkers and checks complete proof/control SHA equality. Its new elapsed-time and physical-path records belong to the new run.
