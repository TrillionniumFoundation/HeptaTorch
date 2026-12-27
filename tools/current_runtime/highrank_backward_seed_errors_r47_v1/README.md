# High-rank backward seed errors

This package changes the matching client's Tensor.backward method after the native command rejects an explicit seed with status 2. For a high-rank float64 output, it reads the actual output and seed metadata and reports PyTorch's shape-mismatch or complex-seed dtype-mismatch RuntimeError. The original native rejection, warning order, later valid backward calls, HIA source, executable, canonical client and other 13 matching client files are preserved.

The implementation derives each message from metadata. It has no case-ID conditions, numerical fallback or error swallowing.

## Reproduce the source and verify the records

From a checkout containing the published parent package, run:

    python3 -I -S -B tools/current_runtime/highrank_backward_seed_errors_r47_v1/materialize.py --output /absolute/new/output

The output must be a new directory outside either package. The optional --parent-package argument selects the exact published owned_rankn_accumulator_export_r47_v1 directory. Its 57 files and its own 52-file dependency are verified before use.

The declared command has a 600-second outer budget and 4 GiB memory budget. It reconstructs all 82 source files and both complete 14-file client trees, verifies the full method transformation and inverse, reads every compressed record byte, and recomputes the original 3,043-case comparison. It executes no compiler, native binary or Torch.

## Actual result and limits

The original full native run used the unchanged 9b608102 image, original 1,200-second outer budget, 4 GiB memory budget, 30-second native request deadline and 10-second replay deadline.

| Measure | Frozen parent | This increment |
|---|---:|---:|
| Original cases | 3,043 | 3,043 |
| Matching observations | 159 | 163 |
| Remaining different observations | 2,884 | 2,880 |
| Different fields | 5,392 | 5,380 |

Exactly cases 2788, 2789, 2790 and 2791 newly match. Their 12 changed fields are the first backward exception's message, qualified type and type. All remaining 3,039 complete observations are byte-identical; no previous match regresses. The two subsequent valid backward calls in every target case remain fully compared.

The original native run retains exit 1 because other cases still differ. It completed all 24 batches, 48 clean native/replay processes, 231,159 frames and 12,957 complete Owner observations. A separate actual readback re-read all 17,015 artifacts (521,638,787 bytes), decoded each complete Owner image, checked all eight tables and live 84-word descriptors, verified terminal release and compared complete recorded requests/responses.

This is a four-case client exception-contract increment. It does not assert full PyTorch or SOURCE qualification.

## Evidence

The records archive preserves complete old and new observations and differences, the fixed reference observations and plan, original comparer, all seven actual job authorities, original failed preparations, all controller/request/launch inverses, full 82-plus-28 identities and client inverse, relevant original HIA and upstream Python contracts, and the complete host-artifact index.

Raw wire and Owner files remain at their recorded host paths and are indexed by their original identities. Those large raw files are not included in this package. The public command verifies their actual readback records and provenance; it does not perform a new native execution or claim a fresh replay.

The restored parent observations are verified against the original parent byte counts and SHA256 values. Later native observations are never substituted for that parent.
