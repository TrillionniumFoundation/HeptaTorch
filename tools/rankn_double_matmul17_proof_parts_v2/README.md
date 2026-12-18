# Complete original17 report proofs in bounded byte parts

This independent v2 profile changes the representation of preparation and window proofs. Each original UTF-8 proof is retained in full, hashed as a whole, and split into contiguous byte parts of at most 1,048,576 bytes. A proof can cross a UTF-8 character boundary; decoding and JSON validation happen only after complete ordered byte reconstruction and whole SHA256 verification.

The original relay at head 593699bd97af2295f22f1a794de76d5722d6644e failed in run 50324655176, job 155236248884. Its whole 79,666-byte log has SHA256 98adc82956be2a99f8002804d6317f655bc124d6d4568f99d42f2dd13a8edc3a. The failure was the original one-MiB whole-proof gate in finish_handoff. Its partial handoff artifact 17249655834 (13,142,833 bytes; SHA256 61e7060940be5e9fdc322ee23a643627658ce2be3cca176b8cc6b323e2c05c55) and diagnostics artifact 17249585940 (6,029,312 bytes; SHA256 e9a4fdfac915fe6a5d1b065fc1f63a7082928474842eb20fda4f9eb2a5d0c450) remain evidence of that failure. The old namespace and records are unchanged.

## Exact original data and predicates

The immutable target remains native17 run 50291728808, job 155123282862, head 116cd58bf11ff56512368cf1eb927b4e76f5fb91. Its original case15 expected error7 and actual error9 remain a failure. All seventeen original fixtures, original source pins, archive identities, original container readers, complete report-structure checks and host semantic validators are retained.

The prepare job still downloads the original ZIP once, verifies the complete ZIP/XZ/TAR and all 59,860 ordinary payloads, and validates the complete original report population. The ten original preparation proofs are neither projected nor reserialized. Their source bytes and physical identity are checked again after part creation. The original files use their unchanged byte-window path.

The new index records the full identity and exact ordered part list for each logical proof. Every part carries its exact offset, identity, path, binary stream role, original codec count and encoded length. Host admission rejects missing, extra, reordered, overlapping or differently bound parts. The host reconstructs all original proof bytes before running the existing preparation, source, ZIP, custody and report-structure predicates.

## Unchanged resource bounds

Each direct index or inventory remains at most 1 MiB. Each raw proof part remains at most 1 MiB and at most 1,400,000 base64 characters. A logical proof must fit the original 64 MiB selected-file limit; every proof part is additionally counted in the original 384-member and 192 MiB whole-handoff budgets. Complete preparation and window logs remain within the original 4 MiB encoded payload limit. Original file parts keep their 3 MiB encoded allocation per window.

The total current-window stream population and raw bytes are also checked against the same 384 and 192 MiB limits. The workflow retains at most 16 windows, parallelism3, 30-minute jobs, the original ZIP/TAR/XZ bounds, and contents/actions read permissions. No bound is increased. If all complete proofs still cannot fit the fixed total encoded window, this profile fails before emitting any binary payload.

## Execution status

This source change does not execute the native application, Torch, the original qualifier or archived code. Python/archive execution of this v2 profile is pending until its actual Actions receipt is independently received. Source derivation and generic codec controls are separate evidence. Application qualification remains HOLD.
