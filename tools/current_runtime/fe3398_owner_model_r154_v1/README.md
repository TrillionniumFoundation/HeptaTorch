# Original FE source admission on the fixed 3398 source

This package preserves the original FE observer's complete source checks and
executes them on the 11,133,315-byte source
8773b0a310d93b889d211ac871583e132dc277cfba90f57913161d573ce5204d.
It changes source identity, source length, function population, and dependency
pins in the two FE adapters. Every guard implementation, partition budget,
original contract, support unit, and arithmetic-control program remains byte
identical. The complete historical and immediate-predecessor inverses are
included, rather than replacing the old proofs with summaries.

## Actual evidence

The original route API, still named actual3397_fe_domain for compatibility,
returned the complete current-source proof: all 99 selected functions
(97 aggregate and two linked leaves), 1,172 guard cases, 1,604 completed leaves,
and 1,460 accounted original combinations. Unfinished and discarded branches
are both zero. The original 88 unchanged selected aggregate bodies and nine
admitted wrappers remain required.

The first outer verification process exited 1 after that original proof had
returned. Its additional report-equality assertion incorrectly required the
old f64binaryad_node_valid body hash in 720 current-source evidence records.
That process, its unchanged verifier, and its entire output and failure are
preserved. The original FE predicates did not fail.

The subsequent readback_and_controls.py executed once and exited 0. It read
both complete reports and both complete sources, located all 720 matching
actual_body_sha256 fields, and checked each against its real whole source
body. Mapping only those identity fields in a comparison view makes every
remaining original evidence field, guard decision, path, and return equal.
Neither actual report nor any runtime body was rewritten or substituted.
The full list of 720 paths is included.

The same completed readback executed the original arithmetic program without
edits: all 16 unsigned boundary cases and 12 rejected domains passed. It did
not rerun the FE source proof, a native program, or Torch.

## Complete report and restoration

The current proof is 100,930,197 bytes with SHA-256
56a1f9baa3147fcdad58365128a20f86fea51af35493ddf5bf769b309422afbc.
Its complete lossless archive is under
reports/fe3398_owner_model_r154_v1/portable-proof-v1.
The manifest describes all 13 fragments, the complete gzip, and the raw report.
archive_proof.py restored the entire report and compared every raw byte
against the unchanged original. The full roundtrip report and process
terminal are included.

From a checkout, create an empty actual-v1 directory inside this package and
restore the report with:

    python -I -B archive_proof.py restore \
      ../../../reports/fe3398_owner_model_r154_v1/portable-proof-v1 \
      actual-v1/complete-source-proof.json

Run readback_and_controls.py from this package to produce a new readback-v1.
That destination must not already exist. The complete source archives,
original report archive, contracts, helper code, and original source inverses
needed by that reader are already in inputs. Historical prepare scripts
retain their original physical paths as provenance; they need not be rerun
to consume this complete capsule.

The first execution's complete 41-file input snapshot was frozen in local
immutable Git commit d298cd6f497120aec0d8ca65a6943d143dfec8a9 and every blob was
read back before execution. The local commit and all tree-object bytes are
included with the complete file contents. Remote publication followed actual
execution; local-freeze.json deliberately retains that chronological fact.
The interrupted preparation's actual exit 137 is also retained. Its replacement
uses bounded streaming compression and was separately frozen and executed.

## Scope retained

This is conditional source admission for the original two complete FE packets.
The original family and valid Owner/descriptor domain remain explicit
preconditions. This package does not prove interior-frame family invariance.
The current executable must still satisfy the original numeric, all-eight-table
Owner, 84-word promotion-tombstone, and complete cold-object/link predicates.
No original35 qualification, native FE result, division3399 result, or claim of
a complete PyTorch rewrite is transferred from this source proof.
