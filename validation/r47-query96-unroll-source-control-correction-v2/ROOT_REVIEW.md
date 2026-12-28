# Original builder counts for the same one-reader HIA candidate

V1's original parser reported 8,030 parent-unit instructions and 8,095 candidate-unit instructions. The earlier component observation recorded 8,021 and 8,086. The combined assertion stopped SOURCE even though signatures, blocks, complete body and the unchanged 8,192 instruction limit were satisfied.

V2 changes two exact controller spans: it explicitly checks the real original-builder counts, the +65 delta and 97 remaining instruction slots, and separately preserves the historical component observations. It does not rewrite the original SPEC, transform, HIA body, 202-case/five-mutant model or any prior result. The old control remains in the V1 package committed in 2cc8b4183210bd8c63bc1b790bf11d2b691d441b.

The ten files here form a minimal delta over that full V1 package. COMPLETE_CORRECTION.json contains the whole old/new content of all four changed controls, both 128-file identity maps and complete inverse recovery. The other 124 controls, original SOURCE and SOURCE runner are identical. The preparation controller adds an explicit complete correction check before materializing V2. Its runner and 180-second/2-GiB profile are unchanged. Root independently checked both controller inverses, all 123 fixed-input bindings, the 127-member manifest and the seven metadata-only request changes.

Actual SOURCE, cold and native qualification require separate records. The V1 failure remains preserved; this statistical correction does not itself grant qualification.
