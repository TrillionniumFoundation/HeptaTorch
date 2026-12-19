# Fixed wide3870 exact BOM-census correction

The first cold-session receiver call g24:12 stopped on the first prepare log. Its full failure is preserved: one receiver entry, one start callback and zero compressed-stream decodes. Both START records and all 17 IO records are retained.

All nine original logs were read in full and their original hashes matched. Each starts with one U+FEFF on line 1, length 63 characters. Window 0 additionally has the two already-fixed BOM prefixes on lines 539 and 668. The old profile registered only those two payload lines, so its prepare-log expected census was empty.

## Exact change

The profile adds nine explicit initial-line records, each bound to the original job name, job ID, complete log identity, line, timestamp prefix and character length. The two original payload records are unchanged. One complete source-support expression now combines the initial-line row with the existing per-window payload rows; the exact equality check remains.

No log, timestamp, JSON payload, encoded stream, archive member, codec, file limit or qualification predicate is normalized or changed. The original receiver and stored-file reader remain byte-identical.

The executor has only one additional declaration edit: its output and session namespace become actual-50504367476-host-v2 and wide3870-original840-v2. All capture limits, callback bodies, START-before-decoder storage, unknown-IO handling and persistence logic are otherwise byte-identical. The original failed attempt remains in its own namespace.

## Review and actual execution

derive.js takes the four complete immutable inputs listed in Ready.complete_replay_inputs, plus the original identity/Git helpers. It reproduces all nine production files and the complete two code edits, global and coordinate inverses, profile-removal inverse and embedded source-input inverse.

The source derivation was executed. No extra codec controls, archive decode, CI, native program or numerical case was run.

Actual attempt 2 requires a separate root GO after the global decoder slot is released. Use the unchanged executeMain3870Original840Reviewed entry with this Ready, exact source reads, real remote output IO and a fresh v2 session. The original executor authorization constant is retained internally; it is not a new permission by itself.

Once the complete result is captured, only persist-captured-only may continue storage. Do not clear the v2 guard or decode again. Original run failure and window-2 finalization failure remain preserved, and any completed receipt establishes original bytes only; numerical qualification stays on HOLD.
