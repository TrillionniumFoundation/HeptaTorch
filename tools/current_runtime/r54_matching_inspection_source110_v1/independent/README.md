# Independent review of the SOURCE110 materializer

The exact 39823-byte materializer in ledger `da2825ed22bd4c48c2ad152269a65a49d8c25fe2` has no identified materialization blocker in this review. The 24 supplied artifacts and five original dependencies were read in full from immutable Git objects, then independently matched to the local review inputs.

A frozen local verifier successfully reproduced the complete pure derivation under the original NoEffects guard: 113 complete original input identities, 226 ordered reads, 110 source members, exactly one changed matching-client tensor, 109 unchanged members, 43 Python syntax rows, all 120 frozen output payloads and all ten complete metadata outputs. The full 162425-byte derivation proof was reproduced byte for byte. No H process or remote publication was attempted.

The three prepared indexes were independently replayed forward and backward against their complete original and new JSON byte strings. The launch inverse was fully decoded with fixed length/SHA and strict zlib EOF/no-tail checks; its complete original 378119-byte and current 526150-byte endpoints were recovered. The only changed launch leaves are args, stdin and idempotency_key. Original host, executable, cwd, environment, nice 19, 35-second outer bound and 256 MiB memory limit remain fixed. The materializer retains the 15 CPU / 30 alarm limits.

## Transaction review

The complete derivation and expected payload pin checks occur before staging creation. Both target and staging are exact fresh fixed names. Files use exclusive creation, single-link checks, complete readback and fsync. After writing, the implementation rereads all original inputs, verifies the original closed directory, compares every staging file and closed membership, fsyncs the directories, and publishes with Linux renameat2 RENAME_NOREPLACE. Failure retains staging; the implementation does not delete or overwrite the existing target.

The ten named original installer helpers remain exact source text. The new body is unchanged except for the three frozen constant assignments inserted before its main guard. The complete additive source relation is valid and is accurately described as a new implementation, rather than an unchanged original installer.

## Qualification boundaries

The output indexes use explicit prepared-input schemas and the continuation remains ready=false. SOURCE, effects gate, machine binding, original32, factory and original3043 fields remain null. The original SOURCE 180 seconds / 2 GiB, original32 900 CPU / 1200 alarm / 1210 outer / 2 GiB, and original3043 3043 cases / 24 batches / 48 children and existing time/memory limits remain intact. This review grants no native, SOURCE or original32 result and does not overwrite any prior actual evidence.
