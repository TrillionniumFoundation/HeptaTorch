# Complete layout object failure recovery

Recovery [run49971943363](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49971943363) completed successfully. Original object [run49963279322](https://github.com/TrillionniumFoundation/HeptaTorch/actions/runs/49963279322) remains failed.

The complete original artifact was read with all archive, source, member, checksum and EOF gates. The saved comparison and a fresh pure replay reproduce the same 36 mismatches with zero field differences. The full 120,530-byte official job log, all45 original JSON records, and the complete 1,144,147-byte mismatch stream are retained here.

## Actual differences

| Population | Complete actual observation |
| --- | --- |
| Five memory-format bindings, pickle protocols0–3 | Twenty requests raise in the reference and return in the candidate. |
| The same five bindings, protocols-1/4/5 | Fifteen requests return in both implementations, with different complete serialized bytes. |
| Returned-object identity relationships | The candidate has125 records and the reference105. The extra20 are exactly the erroneous pickle successes. Removing only those rows from a separate diagnostic copy makes all remaining105 relationships equal in their original order. |
| Other object requests | All6,738 remaining requests compare equally. |

The root independently decoded all six base64/zlib fragments from its own complete official log, checked the compressed SHA-256, complete raw SHA-256, Adler32 and EOF, and revalidated every complete original mismatch row and all2,408 retained seven-word callback records. The original comparator and every saved mismatch remain unchanged.

The complete reference population has7,043 rows:6,773 object requests and270 factory rows. Factory rows retain their original separate qualification scope. Recovery provides the actual evidence for a subsequent serialization repair; it grants no new object, declaration, derivative or subsystem acceptance.

See [root-actual-data-readback.json](root-actual-data-readback.json), [identity-causal-review.json](identity-causal-review.json), [complete-original-mismatches.jsonl](complete-original-mismatches.jsonl) and [hosted-data-verifier-sources.json](hosted-data-verifier-sources.json).
