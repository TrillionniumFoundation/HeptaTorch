# E48 materializer: isolated profile and complete reader copies

This layer consumes the exact 31,627-byte profile from
a09bba87b7356dea6bbbda0c9048ad70c465fe36, SHA256
8e841c8885195b65ad7b7bb73879ae792015eb65ef8b1b087872c3a9e27fe607.
Its complete five-edit inverse restores the preserved 28,576-byte 36bf
profile. Only whole_pair_reader changes; the other 22 complete definitions
remain identical.

The six reader files come from f7472b0173545bbf411371a722de9e89475b5e7c,
with lock 11e889e1538a3f3e34d6cdf9f0cee0e6103cc37bde3a7c9a0d14083f8f8e16bc.
The materializer declares them explicitly in materializer_sources and
generated helper_inputs. Their presence does not depend on the incidental
Git-index copy pass.

## Physical origin and complete copies

The profile producer is still selected from the bound admission's complete
physical records. The selector checks the original seven physical fields,
the same full record in both admission maps, exact whole source bytes, the
integration copy, and the module's actual loaded location. It separately
validates all six original reader records and corresponding integration
copies, including hash, length, mode and single-link regular-file rules.
Both sides are read again after loading. No producer path or inode record
is rewritten.

The original complete admit_pair call and entire profile equality and
replay-hash predicate remain unchanged. Integration source-copy paths are
captured before selecting the external producer. The previous selector,
prepare file, generator, Generator bridge and 36bf profile are retained in
basis/isolated-profile-ae240; the earlier c1ec layer remains retained too.
The generic profile_interface.py is unchanged at 5,930 bytes, SHA256
6a82e533cf17a91e3c3e29a969f3f4cf94a08fda127c930ab2dddb014fde4476.

## Actual source-only checks

The complete existing derive_prepare_execution, derive_profile_interface
and derive_generator_bridge functions were executed. Their full outputs
match the frozen production files. The prepare output is 34,718 bytes,
SHA256 9521b8dc6b154a267f80d4c7605fc9b370d2502046bb7caf88d13a58b4de9b63.

All original 3 acceptance and 25 rejection cases remain. Fifteen added
cases reject missing reader copies and bad original or copied reader
records, bytes, modes, links and identities. The actual result is 3 accepted
source projections and 40 required rejections. All 28 source inputs stayed
physically unchanged. Only the profile Inputs reader and source selector
were called; no admission, pair or binding CLI was invoked.

Complete positional inverses recover all four previous ae240 production
files. The declared inventory retains all 500 original roles: 495 unchanged
rows, five explicit updates and 12 additions, giving 512. This task did not
execute that full physical deployment. The actual generator input
projection and its complete before/after bytes are recorded explicitly.

The first whole-layer report writer failed when it compared Python tuples
with JSON lists. Its full source, report and terminal observation are
preserved. The sole correction checks complete serialized bytes and
canonical JSON bytes. All source predicates stayed unchanged; the
corrected complete readback passed.

## Actual preparation interface

After the new integration tree and actual isolated-profile admission exist,
the unchanged CLI shape is:

    python -I -S -B tools/current_runtime/f64_factory3485_noalias_materializer_v1/prepare_execution.py \
      --admission ACTUAL_ADMISSION_JSON \
      --expected-admission-sha256 ACTUAL_WHOLE_ADMISSION_SHA256 \
      --expected-profile-sha256 8e841c8885195b65ad7b7bb73879ae792015eb65ef8b1b087872c3a9e27fe607 \
      --output NEW_SEPARATE_PREPARATION_DIRECTORY \
      --validation-source FIXED_COMPLETE_VALIDATION_DIRECTORY

This publication does not claim actual preparation of the original 206
files / 221 inputs, execution of all 33 gates, the 35 groups / 16,365 cases,
or the F64 1,124 cases / 1,175 sessions. Every original population,
reference, Owner, numerical, cleanup and resource predicate remains
required by its separately owned real execution.

The focused archive preserves every local source, source report, failed
writer report and filesystem-control artifact, including deliberate
symlinks/hardlinks and original metadata. Every ZIP payload, mode, type,
CRC and EOF is read back. Recorded old inodes are historical evidence, not
a qualification of a future extraction.
