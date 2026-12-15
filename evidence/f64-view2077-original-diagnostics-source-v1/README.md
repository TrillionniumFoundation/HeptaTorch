# Recover the original failed F64 packet records

The [new GET-only workflow](../../.github/workflows/f64-view2077-original-diagnostics.yml) is bound to original run 49486911778, job 152343781186, attempt 1, head 015ec39204ee4882778745b58077711e5be5c94a and artifact 16856214237. It reads the exact 788,981,579-byte ZIP with SHA256 4a3f33538b10b4c32cd503a479a884df8a26c36bb8d97137c3e460c37f225455.

The whole ZIP, manifest and inner TAR are verified before selecting the complete packet-controls subtree, the whole 5,353,762-byte native report, original manifest and checksums. Requests, responses, Owner payloads, maps, finish and failure observation are mandatory; selection includes all matching Owner files rather than only a hand-picked failing frame.

Only three fixed metadata GET paths and the fixed artifact download are allowed. Authorization is not forwarded to storage redirects. The job has contents/read and actions/read permissions. It performs no SOURCE, cold build, ELF, Torch or original-job rerun.

## Whole source and ROOT execution

Seven production files are retained in the [master](master.json) and [whole source review](whole-review.json). The original 21,748-byte bounded ZIP/PAX reader is unchanged. Eleven controller edits invert to the complete original controller; 19 original definitions remain unchanged.

ROOT restored all seven exact sources and the unchanged 11,146-byte checker into a fresh directory, then actually ran it. It exited 0. The complete 5,573-byte result is byte-identical to the original result: four Python compile checks, two shell syntax checks, full 6,311,087-byte synthetic transport, 132 log frames, seven-byte short reads and six rejection cases. These synthetic data do not stand in for original run evidence. [ROOT actual SDK and API-schema binding](root-source-review.json), [checker](check_static.py), [inputs](check-inputs.json) and [result](static-result.json) are preserved.

ROOT also fetched the exact original attempt-one REST jobs response and verified the real job head, identity, terminal failure and step11. The earlier normalized connector job omitted some REST fields; no field was invented.

Selected evidence is streamed into a lossless bounded XZ carrier and independently decoded before publication. At most 8 MiB of compressed carrier enters the log. A larger carrier is explicitly artifact-only. A separate artifact always retains the complete carrier and receipt. The unchanged limits are 512 MiB address space, 900 CPU seconds and 1,200 wall seconds; the workflow limit is 30 minutes.

## Causal scope

The [complete causal source review](causal-source-review.json) shows opcode125 is an existing conv_bias_forward command. The former unknown-opcode test premise is obsolete. ROOT compared all 57 supplied whole-function occurrences against the complete frozen2077 aggregate; [that binding](root-causal-binding.json) is preserved.

The proposed suffix999 replacement is an unexecuted draft in the causal review. Its partial source route reaches status4 only under explicit valid-root and clear-error assumptions. Neither the actual response status of the original125 packet nor its complete Owner rollback has been inferred. Both remain pending the original records. The original failing test and job remain failed, and the defined-but-malformed125 contract stays separate.

Default 800 / 15 and full contracts 0 / 2,590, 0 / 688, 0 / 17 remain unchanged.
