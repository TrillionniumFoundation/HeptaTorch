# Wire 167 overlap seeded VJP — inactive 1565 source review

## Artifact and scope
This is a new HIA implementation on the exact 1556 parent. The complete parent is Git 66dbebbfdcc9249ba9813c2ebf12c90fda391f65 (5,097,111 bytes, SHA256 447d9539edfb72349f3a8ed7f7c800881f844628f99ef4760b023b45bfbba4f7). The candidate is actual Git 6822fa96610d656705f99d36300dda49eb098e34 (5,119,652 bytes, SHA256 7fcb99d05c0a9349a0208e5c8b83741a1347e23d0f39644b8e138cf55bf76d2d). Both complete texts were fetched and independently rehashed after the local environment became unavailable.

Nine functions are appended. Only the existing command dispatcher is replaced. Its entire previous body is retained under rankn_overlap_view_vjp_previous_command. All 1,555 other original function bodies, including wire 166, remain byte-identical. Complete forward/inverse records are in whole-derivation.json. The operation closure excluding previous-command delegation is 143 symbols (141 aggregate bodies, two external rounding helpers); the full delegated closure is 1,315 symbols (1,312 aggregate bodies and three support symbols). These are separate counts.

No formal SOURCE, compiler, cold build, fixed-wheel measurement, native qualification, independent numerical replay, or allocation-failure qualification has run for this candidate. They remain UNBOUND. This packet does not transfer qualifications from 1555/1556 or earlier operators.

## Explicit two-branch numerical contract
Wire 167 retains the conservative nonoverlap branch and adds repeated-address accumulation.

1. When the unchanged rankn_typed_view_vjp_nonoverlap returns 1, the new fill calls the entire original wire-166 raw-copy fill. Selected raw words, including NaN payloads and signed zero, are preserved. A finite-word check is deliberately not imposed on this branch.
2. Otherwise, the output starts with positive-zero words. Each contribution is read in C logical view order, added to its current destination, narrowed to the destination dtype, and written immediately. Every seed and every intermediate result in this branch must be finite. Nonfinite input or overflow is this implementation's explicit status-2 domain refusal; it is not claimed to be a PyTorch refusal.

The supported dtypes are F32 (0), F64 (4), Half (5), and BF16 (6). F64 uses the existing complete add64 HIA implementation. F32 uses addf. Half/BF16 widen exactly to F32, run addf, then use the existing round_f16/round_bf16 chain on every contribution. No host-language arithmetic replaces these HIA calls. Upstream CPU one-dimensional index_add uses scalar_t operator+= in index order; the pinned Half/BF16 headers narrow on every operator+=. Finite multiplication by alpha=1 preserves the seed value. Exceptional arithmetic beyond the declared branch domain is not inferred.

The original admission checks remain: direct differentiable view of a strict contiguous leaf base, public state validity, same dtype, base and view ranks 5..64, nonempty bounded counts, same-shaped noAD seed, valid storage span, and independent seed Storage and Version identity. Base and view counts are each at most 262144; the original storage-capacity bounds also remain. The new view predicate allows positive strides on non-singleton axes. Singleton-axis strides are ignored. Zero-stride view reductions, overlapping bases, empty results, multi-edge accumulation, .grad accumulation, and higher-order autograd are outside this wire. Seed layout may itself be strided, overlapping, or zero-strided when admitted by the unchanged descriptor and checked-offset rules.

## Address mapping and output geometry
Let d = (view.byte_storage_offset - base.byte_storage_offset)/dtype_width. Admission proves aligned offsets, d >= 0, d < base_numel, and full view extent <= base_numel-d-1. For each logical coordinate c, the output index is d + sum(c_i*view_stride_i). Seed addressing is independently computed from its own shape, strides, offset and available storage. Checked offset helpers execute before each data access. This supports view_numel > base_numel and unequal positive strides that collide.

The complete base-gradient storage is zeroed before filling; positions that receive no contribution remain positive zero. The output is a fresh noAD contiguous tensor with the base shape. This normalized export's metadata is distinct from upstream raw as_strided gradient metadata, especially singleton-axis strides and view relationships. A future fixed reference must retain both raw gradient and a standardized contiguous gradient, compare numerical words to the declared export, and separately check its own metadata and ownership.

## Classification equivalence on the admitted domain
The fixed as_strided_backward first removes singleton axes, then calls _maybe_overlapping_memory. Non-singleton zero strides would be reduced before this call and are explicitly excluded here.

For each remaining axis i let n_i>1 and s_i>0. The upstream code sorts axes by stride and returns maybe-overlap when s_i <= the extent of earlier axes. The unchanged HIA predicate:
- rejects equal strides between any two non-singleton axes;
- for each axis i forms P_i = sum over s_j<s_i of (n_j-1)*s_j;
- requires s_i > P_i.

Equal strides necessarily make the second tied upstream axis fail because the first contributes at least that stride; tie ordering cannot change the answer. With distinct strides, P_i is exactly the upstream sorted prefix extent. Both implementations ignore singleton axes, and both accept the all-singleton case.

The HIA predicate's additional 262144 extent guard cannot cause an extra rejection inside this wire's admitted domain: the earlier complete view_span check proves the sum of all non-singleton extents is <= base_numel-d-1 <= 262143; every positive subset sum is smaller. Thus classification agrees even on genuinely nonoverlapping geometries that this conservative algorithm classifies as overlapping.

Concrete example: sizes [2,3], strides [3,2] enumerate six distinct addresses [0,2,4,3,5,7], yet both classifiers choose accumulation. Both then start at +0 and add a -0 contribution, rather than claiming a raw-copy -0 result. The accompanying classifier examples also contain the transposed form, equal strides, unequal colliding strides, equality/strict-greater prefix boundaries, rank-64 singleton padding, and an all-singleton geometry. Their static JS execution is a geometry check only, not an HIA/Torch observation.

## Errors and Owner transaction boundary
The wire record is [167,1,1,view_handle,base_handle,seed_handle,0,0]. Bad fixed-header fields use status 7. Public handle validation and its original error mappings are unchanged; metadata/domain failures use status 2; existing allocation failures retain their original status; unexpected internal fill failure becomes status 9. The full relevant functions are included rather than inferring all errors from one code.

View/base lookup uses the 1555 read-only lookup; it does not call refresh. Seed lookup remains the strict noAD lookup. Input fields are never intentionally mutated by the new numerical path.

rankn_overlap_view_vjp_tensor is an internal mutbuf function. It does not independently undo an allocated output when a late contribution fails. Whole-Owner atomicity comes from the exact original public step -> tensor_step -> step_impl -> make_trial path. The original state is retained while a separate trial is evaluated. On ordinary refusal the trial Owner is dropped and the original Owner is returned. The special semantic-error commit path requires the original single wire142 request and cannot admit this wire167 or a mixed late-malformed request. Full original owners.hepta and the complete relevant aggregate functions are included.

Actual late-failure rollback still requires the complete original request/response, exact original returned Owner identity, and every byte of before/after Owner. The intended new model checks include late overflow after partial writes and a valid 167 request followed by malformed 167 in the same transaction. None of the unavailable records is credited here as proof.

## Available and unavailable local evidence
The original typed-SSA tool result is preserved verbatim in local-ssa-original-sdk.json: actual exit 0, chunk 01e537, report identity 5939 bytes / c5e0a92573b7111d426dcbb21a60e5544b0cc5ccada7ab32dff6833f8ed22f5a. Its full report body is not currently recoverable and is not reconstructed as an original result.

The original model run observed one F32 case-00 PASS before a later case-04 record write encountered ENOSPC. Case-00's record identity was 47528 bytes / 6f1ee77a8b296bff08265a793b528a78b8cd79b388c7205cfa678bf1e6cedb99; its full record and seven referenced Owner CAS files were copied and checked before the environment disconnected. Those bodies are not currently in a verified durable Git capsule, so this review grants no model qualification from that progress message. The later dispatched local session 20244 has no observed terminal/output and remains UNKNOWN. Neither it nor an earlier reported UNKNOWN session is repeated.

The current recovered-text verifier checks complete hashes, all new bodies, parent order, full forward/inverse, complete clone endpoints, original support bytes and both closure counts. It runs only string/hash logic in V8. The classifier checker uses exact BigInt geometry only. A packaging check initially looked for make_trial in the aggregate, then correctly bound it from the original owners.hepta; the failed setup record is retained.

## Remaining concrete qualification work
Recover the already-dispatched local model outputs if possible, without silently replaying an unknown session. Finish the independent reference recipes and observation framework with raw and normalized gradient observations. Include signed zeros, subnormals, per-write ties, overflow/domain refusals, differing shapes sharing an address set, axis permutations, singleton boundaries, and seed-strided/seed-overlapping reads. Preserve the existing attempted cases and histories when making an explicit successor recipe set.

The formal SOURCE must bind the entire parent, new nine bodies, unchanged Owner/arithmetic support, fixed parser and all controls. Own cold must bind its actual SOURCE output. Native and independent pure replay must bind that new ELF, exact original frames, all input snapshots, output 17 fields, Version, Storage/geometry ownership, release, and complete trial rollback. All execution requests await exact root review; this packet contains no H request.

## Identity staging
The code leaf files depend only on frozen parent/upstream/support bytes. Their manifest is computed after their contents. The review records leaf and aggregate identities without embedding the review's own SHA into its inputs. Original runtime identities, actual source/build outputs, and their closures are separate later records. No SOURCE/runtime value is fabricated to close a self-referential hash cycle.

