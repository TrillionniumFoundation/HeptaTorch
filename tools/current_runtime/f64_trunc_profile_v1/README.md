# Explicit F64 trunc compatibility profile

This module selects the `compatible-preserve` F64 trunc bit behavior through
native HIA. It preserves a signaling NaN's sign, payload and signaling bit.
The selection is explicit at composition time; the resulting executable does
not inspect a Python environment or call Torch.

The complete existing rounding and legacy repair packages remain unchanged.
Without this composition step, their existing source stays byte-identical.

## Why the selection is explicit

With the same three SHA-pinned Torch 2.15.0+cpu package members and ATen AVX2
selection, actual F64 trunc results differed between observed hosts. The
development Intel Xeon Platinum 8573C quieted signaling NaNs by default;
setting `MKL_CBWR=COMPATIBLE` before importing Torch preserved them on that
same host. Two jobs within one hosted workflow also produced different
behaviors, so an operating-system label does not determine the bit contract.

Fresh compatible observations match all 2,004 recorded output snapshots from
the hosted job that preserved signaling NaNs. That is observed fixture
evidence. Intel's [CNR reproducibility conditions](https://www.intel.com/content/www/us/en/docs/onemkl/developer-reference-c/2025-0/reproducibility-conditions.html)
exclude a general guarantee of identical NaN bits. This module therefore makes
no universal claim for every CPU, MKL dispatch or input population.

## Source and wire contract

No wire layout changes. The profile changes only these two scalar entries:

| Entry | Selected path | Complete retained parent alias |
| --- | --- | --- |
| `rankn_f64_unary_value` | Action 4, F64 trunc through opcode 170 | `f64_trunc_profile_previous_rankn_value` |
| `opt_in_round_f64_word` | Operation 19, legacy F64 trunc through opcode 3 | `f64_trunc_profile_previous_legacy_word` |

Both paths call the unchanged historical `rankn_rounding_f64_word` body.
Every other action delegates to the exact retained parent body. F32 kernels,
F64 floor/ceil, neg/abs/sign, dispatch, geometry, allocation, ownership and
autograd bodies are unchanged. The legacy frac route is also checked against
fresh actual Torch results because it shares the scalar rounding helper.

The composer accepts either the original legacy scalar body or the complete
later quieting repair, with fixed complete-body hashes. Two retained aliases
add exactly two functions. The whole source inverse restores the supplied
parent byte-for-byte, including non-function content.

```sh
python3 -I -S -B tools/current_runtime/f64_trunc_profile_v1/compose.py \
  --parent build/extensions2431/aggregate.hepta \
  --profile compatible-preserve \
  --output build/compatible2433
```

The default parent SHA is
`dc258cc425df77e2a85122d61dd75effc034ec8f6b7ce1867ee2e7d8ec942f4d`.
For another fully known cumulative parent, pass its complete
`--expected-parent-sha256`. Compose this profile last: its two retained aliases
form the suffix checked by the exact inverse.

| Parent | Profile source | Functions | Evidence |
| --- | --- | ---: | --- |
| Combined 2035 | `d2cf30aaabf3a84788e986f56bfbb513ce4d1e4e83202f41a770d03c5d17ae16` | 2,037 | Complete source inverse |
| Combined 2431 | `81cecfcff474d965a04c7bd8e7d464f16e09cceaedec4c3d536c4c28ccd1c608` | 2,433 | Complete source inverse and fresh native qualification |

The qualified 44-object native ELF is
`4691a7ccef61dca101c861e793ad810ff54f5a0713d724f221b2a4cf1ff0bb68`.
All three complete suites passed on that same executable. See the
[profile gate](../../../tests/f64_trunc_profile_v1/README.md) for commands,
counts, exact reference identities and limitations.
