# Complete HIA training source through the unified build

The `clone_view2774` profile builds the exact HIA source used by the native
100-case clone/view chain and 28-case mixed-layout executions. The full source
is stored as 60 ordered, readable `.hepta` files. Building requires this checkout
and the two fixed native tools; it does not require a separately retained
ancestor directory, a Python tensor implementation, or a precompiled application.

From the repository root:

```sh
make rankn-runtime RANKN_PROFILE=clone_view2774 \
  RANKN_COMPILER=/absolute/path/to/stack-module-compiler \
  RANKN_LINKER=/absolute/path/to/image16-stack-linker-session \
  RANKN_OUTPUT=/absolute/path/to/new-clone-view-build
```

| Input or output | SHA-256 |
| --- | --- |
| Native compiler | `b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f` |
| Image16 native linker | `63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68` |
| Complete HIA source, 9,195,082 bytes | `2a58b7e5394e099c45f157e5f653d542652082e539e4be7433a3b070a27516d8` |
| Complete partition manifest | `793dc8ca574ff5efe401799e7c17ec7dc2a7a4de5385c490ae4dd9692724c762` |
| Native executable | `669f3b39b9f904d38fc01f445054775892145e9e2407433b692cb12270c73b73` |

The composer verifies all source parts, reconstructs the exact 2,748-function
parent from the original aliases, and reruns the unchanged original composer.
The resulting source must match every byte of the snapshot. All original whole
parent inversion, native call graph, branch reachability, call arity and
read-only validator checks execute. The existing partitioner and Image16
builder then compile all 53 units and link a new executable. The original
compiler, stack, object, source and process checks remain active.

Source-only validation uses the same entry point:

```sh
make rankn-source RANKN_PROFILE=clone_view2774 \
  RANKN_OUTPUT=/absolute/path/to/new-source-check
python3 -I -S -B tests/rankn_current/check_profiles.py \
  --profile clone_view2774 --output /absolute/path/to/new-profile-controls
```

The profile controls also reject a changed native dispatch body, changed profile,
unknown profile, wrong tool and existing output. Omitting `--profile` from the
test command continues to test all registered profiles.

The [actual numerical records](../../../reports/typed_clone_view_r47/README.md)
describe the finite Half/BFloat16 scope: rank 5 through 64, alternating clone and
direct-view chains, retained gradients, empty and supported overlapping views,
and bounded nonoverlapping dense clone bases. The builder reports build status
only. Complete PyTorch declarations, broader autograd, backend and full runtime
promotion gates remain separately tracked. The existing 23 explicit profiles
and `integrated1409` default retain their original identities.
