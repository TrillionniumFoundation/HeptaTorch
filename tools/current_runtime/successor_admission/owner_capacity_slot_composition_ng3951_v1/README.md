# NG3951 capacity success to zeroed slot birth

This packet composes the actual complete HIA storage_capacity function with the previously established complete slot-availability, slot-birth and handle-lookup source equations. It preserves the full producer and independent-review directories, native unit population, complete proof outputs, all typed source mutations, process streams, and physical input ledgers.

For a valid stable owner, family 1 through 8 and 4 <= slots <= 65536, a normal capacity result of 1 implies that the actual same-family availability query returned 1. The whole successful capacity path is readonly. The birth theorem then supplies a positive handle, the matching row, and zero bytes 16 through 63 if relevant family bytes remain unchanged before the subsequent slot allocation.

The source argument uses all entry paths and the actual b16 and b19 cuts. An unavailable continuing family requests exactly 2*S, with S < 65536. Each b16 growth edge preserves that slot request. The only final success requires NOT(requested_slots > old_slots OR candidate_capacity > old_capacity), which contradicts 2*S > S. The 26-doubling termination argument retains its admitted old-capacity/increment premise; it is not inferred from an arbitrary aligned header. All original source projection and GuardVM bounds remain unchanged.

The full proof is 1107883 bytes, SHA-256 733ef31f230150991a8040f4d1f54a21dc4fc9d476533b82d39d2e7ae2925b8d. The full controls document is 467841 bytes, SHA-256 f6062c4cf236794a03dad2850d8549d66ac71bb71058d40c1f4eddff3d7291b1. Twelve typed capacity mutations, 22 typed slot mutations and two distinct effect controls pass. The independent 45-input replay reproduced both full documents byte for byte with exit 0 and zero stderr.

Run python3 -I -S -B verify.py --output /absolute/fresh/path --replay to recover all complete originals and execute the unchanged full proof and controls. The reader verifies exact transport bytes, modes, complete archive population, projector inverse edits, process terminal records, complete output equality and physical input stability.

Caller composition still must establish all intervening frames, actual valid owner geometry, byte separation, exclusive mutation, and normal reached bounds. Constructor pairing, all 3216 protected write sites and error transaction handling are separate obligations. Qualification remains HOLD; this source proof does not execute a native tensor workload, qualify source33, or promote NG3951/default.

