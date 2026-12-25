# Extract the original four NLL252 control sources

This is a source-only extraction tool for the fixed public Git source container at
`e0665e245d971ba0679c5ddbdf6fe70c8f0c3801`. It prepares the original PLAN,
worker, comparator and semantic lock for a later source review. It does not
execute any of them, run the old restoration or qualification entry, invoke
native code or Torch, or transfer the old 252-case result to a new image.

**Preparation status:** the program and frozen input are complete source
candidates. Python syntax/bytecode execution, decompression, fixtures and actual
extraction have not been run. The internal paths and hashes of the four controls
remain unknown until the fixed `QUALIFICATION_INDEX.json` is extracted. No
placeholder member identity is accepted by the tool.

## Fixed authorities and filesystem setup

The package checkout contains these exact new files:

- `continuation/main64_nll_public_api_component_v1/control-source-extraction-v1/extract_controls.py`
- `continuation/main64_nll_public_api_component_v1/control-source-extraction-v1/input.json`

A separate donor checkout contains the complete, unchanged 78-file directory:

`tools/current_runtime/ordinary_f32_nllloss_r46_v1/`

The input pins all 56 physical source shards, the original NAMESPACE,
SOURCE_BUNDLE, restorer and qualification verifier, and this extractor. It
records the fixed donor commit and Git trees. The program verifies file content
identities; it does not run Git or claim to query a live ref. The donor and
package roots may be the same prepared tree if all exact files are present.

The donor directory must have exactly the names in its original namespace
inventory, including NAMESPACE itself. The program completely reads the four
plain authorities and all 56 shards. Other original plain namespace files have
inventory/name checks only; their bodies are not needed to extract the pinned
container. This is not the old namespace verifier's full 78-body execution.

Inputs must be ordinary single-link files with the fixed modes. No symlink may
occur in an input path or its parents. The output must be a new directory
outside both checkout roots, with an existing direct parent directory.
The tool does not prepare a checkout, make network requests or change refs.

## CLI

Set the three named paths to actual prepared directories. These are invocation
instructions, not a record of an executed command.

```sh
python3 -I -B -S "$NLL_PACKAGE_ROOT/continuation/main64_nll_public_api_component_v1/control-source-extraction-v1/extract_controls.py" \
  --repository "$NLL_PACKAGE_ROOT" \
  --source-repository "$NLL_DONOR_ROOT" \
  --input "continuation/main64_nll_public_api_component_v1/control-source-extraction-v1/input.json" \
  --input-sha256 "37ba6e8b0cef38fc8261762d2b0b340b0c17bfb3ce9ac120668eb941681351a9" \
  --output "$NLL_CONTROL_OUTPUT"
```

The input SHA256 above is an external commitment to the complete frozen input.
The program checks its own full bytes against that input. The actual invocation
must have isolated mode, no site loading, no bytecode writes and assertions
enabled. Standard-library `lzma` support is required. There is no alternate
provider, download step or optional execution mode.

## Three streaming passes

The 56 JSON shard files total 38,901,178 bytes. Each contains `index`,
`decoded` and a base64 `data` string. Each is fully checked as a Git blob,
byte length and SHA256, then decoded as one bounded compressed chunk and checked
against its own decoded descriptor. The ordered chunks produce one
29,169,368-byte XZ spool with the exact original hash.

The XZ file has no member-to-compressed-offset index. All three passes therefore
stream its complete 358,070,821-byte JSON document. The tool does not retain that
document, join its chunks, or restore its 413,844,437 bytes of historical files.
It processes 1,074,212,463 decompressed stream bytes across three passes; this is
a work volume, not a memory-use or duration measurement.

1. The metadata pass retains the complete 8,182 file descriptors, metadata for
   all 4,319 content blobs, and bounded root metadata. It skips every blob
   `data` string without base64 decoding it. It resolves the exact descriptor
   for `QUALIFICATION_INDEX.json`.
2. The index pass decodes only that index member. It checks its entire raw
   identity and physical readback, then resolves the four original role
   descriptors and cross-checks them with the file table. The original
   worker/comparator commitments must agree.
3. The control pass decodes only those four role digests. It preserves the raw
   bytes, computes all three identities and rereads each complete selected
   member. Every other blob remains an uncollected JSON string token.

Every pass verifies compressed and decompressed hashes and lengths, one XZ EOF,
no trailing or concatenated stream, complete JSON grammar, duplicate keys,
metadata bounds, full file/blob membership and descriptor byte totals.
The full metadata projection must be identical across all three passes.

This authenticates the complete container bytes and the selected source
members. It deliberately does **not** decode and hash each historical evidence
member separately, and does not claim the old evidence-restoration or
qualification result.

## Bounds and source preservation

| Bound | Fixed value |
|---|---:|
| Encoded source shard | 699,206 B |
| Decoded compressed chunk | 524,288 B |
| Complete compressed spool | 29,169,368 B |
| XZ decoder memory limit | 128 MiB |
| Decompressed input chunk | 64 KiB |
| Retained metadata accounting / encoded metadata | 16 MiB |
| Metadata nodes | 262,144 |
| Metadata string | 1 MiB |
| Metadata nesting | 64 |
| Qualification index | 1 MiB |
| One selected control source | 16 MiB |
| Four selected control sources, including aliases | 32 MiB |

These are source-extraction transport bounds. They do not change the original
14 toolchain limits, a cold-build deadline or the NLL case population, and are
not measured Python heap/RSS bounds. Metadata has Python object overhead.
Selected source files and the private compressed spool use disk.

An exceeded bound fails explicitly. The tool never truncates a member, widens
a bound or substitutes a hash-only record. No reference/actual report, Owner
table, wire frame, historical log or qualification is selected.

PLAN and semantic-lock bodies are **not parsed or reserialized** by this tool.
All numeric lexemes, including I64 words and floating-point text, remain their
original bytes. Their case policy still requires the subsequent complete
control-source review before any new behavior execution.

## Outputs and completion

A successful invocation publishes exactly these six source/metadata files and
one final receipt:

- `SOURCE_METADATA.json`: complete file descriptors and blob metadata, with no
  blob data strings.
- `QUALIFICATION_INDEX.json`: original complete member bytes.
- `controls/PLAN.json`
- `controls/worker.py`
- `controls/comparator.py`
- `controls/CONTROL_SEMANTIC_LOCK.json`
- `EXTRACTION.json`: the final source-only receipt.

The four control filenames are fixed output aliases, not guessed original
member paths. Their original paths, modes and identities are recorded in the
receipt after resolving the actual index. Repeated content digests may share a
temporary work file, but every role/path binding is retained separately.

All current package and donor input bodies are freshly reread after extraction,
with stable physical-file snapshots. Output source files receive complete
readbacks. Private work files are removed before the success receipt is written.
The final stdout contains only the small status and receipt identity.

A consumer must require the final receipt, successful process completion and
the matching stdout receipt identity. A leftover file or partial output is not
a completed extraction. On error the program exits nonzero and emits a bounded
error summary; it never fabricates a success receipt or a qualification.

## Next binding boundary

The extracted controls must be fully reviewed with their declared dependencies.
Their original 252 ordered cases and comparison policy must be retained.
Any new authority/path succession needs an explicit complete forward/inverse.

The new 4403 SOURCE and a real new native image under the unchanged limits remain
execution prerequisites. Neither the old 4364 source count, old native/object
hashes, 252 passes, 92,314 frames nor 1,003 Owner reads become results for that
new image. This package creates no workflow and enables no CI trigger.
