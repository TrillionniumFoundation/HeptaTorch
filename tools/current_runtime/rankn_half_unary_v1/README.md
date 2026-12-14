# Native F16/BF16 unary operations on complete1660

This successor adds CPU rank-N `neg`, `abs` and `sign` for F16 and BF16 to the
complete1646 HIA source. The implementation is explicit HIA in `added/`;
Python composes and verifies source bytes and drives tests. The resulting
Linux x86-64 ELF performs the tensor operations without Torch or Python.

## Actual acceptance

The fixed actual Torch reference and this native image agree on all eleven
output snapshot fields for **1,136 recipes / 3,408 calls / 958,440 values**.
Both dtypes cover all 65,536 encodings through both contiguous vector execution
and a stride-two scalar path. Other recipes cover rank 0–64, transposes,
overlap, zero strides, channels-last layouts, offset storage, vector boundaries,
high-rank coalescing, huge empty shapes and empty width-order boundaries.

Two independently compiled standard cold builds each compile 31 objects and
produce the same 6,647,808-byte ELF. The unchanged complete cold-pair reader
verifies 100 identical files and 32 separate compiler/linker process records.

The matrix has 71 native children, 8,023 frames and 7,952 complete Owner
observations. Full retained-wire and physical replay consumes every frame and
Owner. Separate controls pass 76 refused transactions, 30 retained-view calls,
and six actual allocation failures followed by six smaller same-process
recoveries. Their four native children, 210 frames and 238 Owner observations
also pass complete replay.

See [the exact test qualification](../../../tests/rankn_half_unary_v1/README.md)
for references, process receipts, failure retention and reproduction.

## Native semantics

| Request | Input and output dtype | Actions |
| --- | --- | --- |
| 181 | F16, code 5 | 1 neg; 2 abs; 3 sign |
| 182 | BF16, code 6 | 1 neg; 2 abs; 3 sign |

Requests use version 1, one source handle and four zero reserved words.
Results have independent Tensor, Storage and Version objects, zero offset and
version, the original dtype, and the output layout observed from fixed Torch.
Sources and prior outputs remain unchanged. Genuine retained-view inputs are
accepted after their public root is released; outputs survive input release.
Malformed requests, wrong dtype, stale handles and late transaction failures
preserve the original whole-Owner rollback checks.

Signed zero and NaN payload handling follows the fixed **Torch 2.15.0+cpu,
AVX2, one-thread** reference. For neg/abs, the vector prefix preserves NaN
payloads while the scalar path quiets F16 NaNs and canonicalizes BF16 NaNs.
The HIA implementation computes the coalesced inner span and 32-element
vector-prefix boundary from geometry; it does not call a host numeric library.
Sign returns zero for zeros and NaNs and the appropriate signed unit for every
other input. This precise bit behavior is scoped to the pinned CPU reference;
it is not a claim about other architectures' NaN payload choices.

## Whole-source relationship

Fourteen functions are appended. Only the outer dispatcher is replaced; its
entire old body is retained as a fallback. The other **1,645 complete parent
functions are byte-identical**. Removing the declared append and restoring the
dispatcher reproduces every byte of the fixed 1646 parent.

The store, command, allocation and result plumbing specialize complete
existing unary functions to two-byte storage and the existing half-dtype
admission/layout helpers. The new explicit HIA functions implement vector-span
selection, scalar-tail selection and the two dtype-specific value rules.
`derive.py` verifies every declared transformation; `compose.py` checks the
complete function population, unique SSA definitions and whole parent inverse.

| Artifact | SHA-256 |
| --- | --- |
| Complete source | `6734abfe57f487bcb6df5cdfdfea1df794d1a9c647fe0d4c20745c40c4d30904` |
| Native ELF | `a8c0a92dd6e472e925248fbfb247ede389af9886fc74dccd586bb27cc2403a3b` |
| Profile | `c24404ba440e37ff574dbe69b6b27cd46728cd0efcb1b23e6904f2cdad052e55` |
| Manifest | `f6baa00eb16bf25c24d344e7670c6194ed6a5112ec6c62d9c951a7b592df8046` |
| Complete1646 parent | `ea0df12e3cbebaaa08dd2ab016f2ee8d99cac01664e6538a466547f47ef3e4bc` |

## Build and scope

From the repository root, use the exact native compiler and linker pinned by
`build.py`; run it twice into two new output directories.

```sh
python3 -I -S -B tools/current_runtime/rankn_half_unary_v1/build.py \
  --output /absolute/new/cold1 --compiler /absolute/stack-module-compiler \
  --linker /absolute/stack-linker-session
```

The default command reconstructs the entire source ancestry. The optional
`--parent` must name the exact complete1646 aggregate; it cannot substitute
another parent. `--check-only` performs the source/partition checks and grants
no native runtime qualification.

These two new opcodes are limited to CPU, same-dtype, rank at most 64, and
no-autograd inputs. Mixed promotion, out/in-place variants, accelerator
behavior and complete public PyTorch contracts remain separate work. The
parent image's other runtime qualifications are not transferred to 1660.
Canonical800, default integrated1409 and the existing 23-profile registry are
unchanged; this candidate currently uses its standalone build entry point.
