# Combined owned typed SGD successor

This source composer joins the independently retained momentum-view 2262 and
maximize 2267 branches over their exact common owned-SGD 2260 parent. It
rebuilds both complete branch aggregates from their declared inputs before
combining the eight disjoint changed function bodies and nine added functions.

The 2269-function result has passed its source admission and a 41-unit native
cold build. The actual-Torch 168-case momentum and 96-case maximize gates on
this exact combined ELF are **PENDING** at this checkpoint. Earlier branch
results are not transferred. Global canonical current800 and default
integrated1409 selection are unchanged; typed-training2210 and this successor
retain separately named scopes.

## Reproduce source composition

```sh
python -I -S -B tools/current_runtime/typed_owned_sgd_combined_v1/compose.py \
  --parent /absolute/path/to/typed-owned2260/aggregate.hepta \
  --output /absolute/path/to/fresh-combined-source
```

The composer requires both sibling packages:
`typed_owned_momentum_view_v1` and `typed_owned_sgd_maximize_v1`.
It emits `aggregate.hepta` and `source-admission.json`, with all transitive
`input_files` and both original branch source-admission records.

| Complete aggregate | SHA-256 |
| --- | --- |
| Common parent 2260 | `f2e8090e6bc1ca5fe3ef21f9bae708970acc9ea2a08a919f539f0742458394ae` |
| Momentum-view branch 2262 | `7f39914d484b0e27b6a30785af3016f0961477cf53fa1207532fcc6ed52cb524` |
| Maximize branch 2267 | `52894fa1048c5e544893c8b436f67ea235b7c68e696da315376d69814f6d41da` |
| Combined 2269 | `184a9f2dca5a07c1d460b1caf53c24eff8679903fddcec64e6d1712f622f2839` |
| Cold-built combined ELF | `57fe4026215d8a24b922610c697a07c1e6396948adea6fdd783570284d29c126` |

The compiler and explicitly named `linker_image16_v1` build reader remain the
same as for the two branches. This is an actual complete cold build, not a
relabeling or execution of either older ELF.

## Three complete inverse proofs

The composer checks every parent function, each branch's full function order,
all direct call targets and the new functions' SSA/block signatures. It then
recovers, byte for byte, the entire common 2260 parent and each complete
2262/2267 branch from the combined source. All 2252 common-parent functions
outside the eight declared replacements remain byte-identical. All eight
replacement bodies and all nine additions are exactly their admitted branch
bodies. No numerical merge code or new protocol opcode is introduced.

| Branch | Changed parent functions |
| --- | --- |
| Genuine momentum view | `tosgd_momentum_layout`, `tosgd_momentum_valid`, `rankn_views_base_private`, `rankn_views_admit` |
| Maximize | `tosgd_word_valid`, `tosgd_config`, `tosgd_defaults`, `tosgd_occurrence` |

The view branch preserves the original opcode 159 genuine-view operations,
root retention/release and complete audit. Its owned momentum roots account
for both optimizer and retained-view references. The existing opcode 147
storage-alias contract is unchanged. An identity permutation can represent
the declared identity-view observation; this does not claim a general new
`as_strided` frontend.

The maximize branch preserves the original false path, materializes a typed
negative gradient for true, and then uses the inherited momentum and parameter
update kernels. Temporary tensors are released on success. Both branches
preserve `ua_family`, the 220/221 gradient-binding machinery and the complete
old optimizer-kind-0/1/2 functions.

The combination retains all scoped parent restrictions: Half/BFloat16, dense
offset-zero rank 5 through 64, bounded element counts, the declared F32
learning-rate/momentum domain, dampening and weight decay zero, and Nesterov
false. None gradients and genuinely bound empty gradients remain distinct.
Numerical, metadata, Version, ownership, rollback and resource acceptance must
be collected on this combined image before broader integration claims.

