# Latest7f original cold compiler refusal

This package preserves the actual failure for source `11000d06719f6961d5d699b543d90e2094b69ce25b20a8eb4b3ac58c59302b0c`.

The original cold task ran once under an observed 600-second / 4-GiB user cgroup. It ended with exit code 1 after 268.4281284000026 seconds, without a timeout. The first 45 compilation processes returned 0. Compilation process 46, `f64_normalization_low_r46_v1`, returned 2 after 0.034910262998891994 seconds with complete empty stdout and stderr. No linker process ran and no new native image was created. Neither original 344-case client run was started.

## Complete preserved evidence

The 75 indexed original text files include the entire cold report, build record, rejected source unit, exact empty rejected object and stderr, all 17 operator files, the full readonly source-binding result, all cold controls and their whole inverses, the preceding readonly preflight, and both metadata materialization attempts. The first materialization failed on a list/dict control representation mismatch; its original failure remains preserved alongside the explicit V2 correction and successful attempt.

A separate read-only collector actually checked 244 original files totaling 77,617,916 bytes. It matched every one of the 46 original compiler input/output records, all 45 successful ELF object identities, the failed empty outputs, unchanged compiler and linker copies, and actual cgroup/launch/stream records. Its 9.011578679986997-second successful check verifies the failed record. It does not change the cold result.

The complete physical index identifies all source copies, raw object files, and original records retained on ai395. Those binary objects are not uploaded in this compact package. The rejected empty object is included exactly. Original timestamps, file identities, and all JSON record bytes are preserved without re-serialization.

## Record-only verification

Run:

```sh
python3 -I -S -B VERIFY_RECORDS.py
```

The default reader verifies every one of the 75 indexed file bodies, their SHA-256 and Git blob identities, the complete failed-process mapping, the actual original time/memory constraints, the preserved failure, and its read-only collection evidence. It fails if an indexed file is omitted or changed. It does not execute source predicates, a compiler, the linker, native tests, or historical tasks. It does not re-fetch the retained binary objects.

All original fourteen limits, compiler bytes, native worker populations, and numerical/Owner/replay comparisons remain unchanged. The new source passed its independent source-only gate; this package establishes that its first original cold build failed. A corrected source requires a fresh source gate and a fresh original cold build before numerical validation.
