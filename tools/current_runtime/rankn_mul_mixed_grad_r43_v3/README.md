# V31 v3 mixed-gradient and Node-query HIA source

This complete reversible source producer extends the V30 candidate with mixed tracked/untracked F64 multiplication, exact accounting of untracked operands retained by graph edges, native rank-N Node inspection and tracked high-rank as_strided construction provenance.

The source contains 3,970 functions across 43 compilation units and 184,045 instructions. It uses 32,245 external-call slots, leaving 523 under the existing 32,768 limit. All fourteen original limits are retained. The complete runtime is 13,168,672 bytes, SHA256 f232c0f82d900eb6ef0ecdb0c21f5d9ca2303950cd03313bdb4b63272cc396cf; its manifest is 00c514742f7616799b4d21ee4558eacfe82288437618a4f454858ae4e18f6524.

The native image is 15,089,664 bytes, SHA256 f851e01d1508bf37bb8e8de5ee52bc491103c9e39a85a6b14f75af9e1d088c61. Its original cold build ran all 43 compilations and one link. A separate review checked the complete objects, process streams and product identities. The archive retains all 137 cold files, including original build.json, source units, objects, linker request, native image and stderr streams.

## Exact source entry

INPUTS.json binds the six complete producer inputs. apply.py validates the fixed V30 basis, the original tools, every source body, both whole manifests, source layout, unchanged bodies, signatures and the fourteen limits. It creates a fresh output and verifies the complete aggregate inverse.

After restoring the public evidence archive:

    python3 -I -S -B tools/current_runtime/rankn_mul_mixed_grad_r43_v3/apply.py \
      --basis /absolute/restored/basis --output /absolute/new-v31-source

    python3 -I -S -B tools/current_runtime/rankn_mul_mixed_grad_r43_v3/apply.py \
      --basis /absolute/new-v31-source --output /absolute/new-v30-inverse --reverse

Both directions reproduce all 47 source/tool files byte for byte. The public Mul ABI qualification entry repeats these transformations against the archived source and then executes the actual native ABI population. Its archive also contains the complete V30 basis and both build tools.

## Observed behavior and open work

The mixed-tracking sixteen-case population passes. The public Mul ABI population passes all sixteen old/new client cases and their exact wire/lifetime checks. The source explicitly preserves the original query provenance refusal: construction initializes the tracked F64 as_strided provenance; a fresh unknown kind-44 provenance is not accepted by a query fallback.

The same image retains the original value/edge32 result of 24/32, Node20 result of 16/20 and independent owning-root4 result of 2/4. Their complete raw records are archived alongside successes. Later epoch and retained-hook repairs use distinct source and image identities. This package does not inherit their results.

The full source33/original35 admission, default-runtime promotion and complete PyTorch subsystem contracts remain open. The release is an explicit native candidate with the source and actual observations described here.

See ../public_grad_fn_r43_v1/mul5/README.md for the single archive restoration and actual execution command.
