# R47 owned cast graph source increment

## Actual results

The complete candidate is in [owned_cast_graph_saved_metadata_r47_v1](../tools/current_runtime/owned_cast_graph_saved_metadata_r47_v1/README.md). The [execution record](r47-owned-cast-graph-source.json) includes source/build identities, actual terminal records, complete native-run stdin and subsequent failure analysis. The default profile is unchanged.

| Gate | Actual result |
| --- | --- |
| Original static source, ABI, DAG and 14 limits | 64 units; 4,442 functions; 45,366 blocks; 214,407 instructions; 24,939 external calls |
| Original 64 compilation jobs and one link | Passed; 7 changed objects and 57 byte-identical objects |
| Independent full source materialization | Passed; all 82 source files and both complete 14-file clients |
| Original matching cast/autograd population | Exit 1: 99 matched; 2,944 mismatched; 5,686 field differences; 3,043 observed |
| Whole-case comparison with previous graph candidate | Cases 1, 19, 2179 and 2197 newly match; no previously matching case regressed |
| Full SOURCE admission and full PyTorch replacement | Open |

Native SHA-256: `da2d2848487efad4c059084ab7ca422e3b2ff2cd0b50539a2195712b8ef3bfb2`; 16,719,872 bytes. Qualification job `1a2b582264f-d253-38e8b`, nonce `285d2c7893630bb9c49facd79496f67a`, completed with a behavioral failure without timeout or cancellation. It retained all original cases, 24 batches, batch size 128, the 9,707-byte comparison tail and the 1,200-second/4-GiB budget. Read-only follow-up checked all 48 native child exits, 197,953 request/response frames and 12,783 Owner observations; all 24 terminal Owner/wire checks passed. These checks do not turn semantic differences into passes.

## Reconstructible source

This increment implements native graph classification, lease and external ownership handling, graph arity, leaf census, and saved size/stride/offset queries for supported AsStrided graph nodes. Its Python adapter exposes and caches native metadata without calculating tensor results.

The 46-file package is 2,547,087 bytes. Three archive parts preserve 130 logical members totaling 50,520,802 bytes: all source units, both clients, the pinned runtime and builder, complete original cold-build records, and three earlier precompiler control failures with their corrections. Review files contain whole bodies for 17 modified functions, three new helpers and all seven matching-client edits with complete inverses.

```sh
python3 -I -S -B tools/current_runtime/owned_cast_graph_saved_metadata_r47_v1/materialize.py --output /absolute/path/to/new-cast-source
```

Use a new output directory. The materializer verifies every archive member, all original limits, function replacements, client inverses and recorded cold-build metadata. It executes no compiler, native image or PyTorch. Independent materialization job `1a2b586f258-d253-38fa0` exited 0.

The package README was frozen before the subsequent 3,043-case run finished. This document supplies that later result. Later native qualification artifacts remain indexed by exact paths, sizes and hashes; the source archive does not contain that entire later request/Owner trace population.

## Remaining blockers

Four of the original 132 AsStrided cases now match, previously zero. All six action-4 requests actually reached in this population returned status 0 with the expected size, stride and explicit zero offset. Other AsStrided failures occur during source construction, conversion or backward.

The separate [58-case saved-parameter reference](r47-saved-parameter-reference.json) confirms further missing semantics: Permute and Transpose saved axes preserve the original unsigned 64-bit bit patterns, including negative arguments; AsStrided preserves omitted/None storage offset separately from its resolved tensor offset. Saved scalar/tuple values remain readable after backward and after output release while the graph node is held. These reference cases add no native qualification coverage.

Dtype/gradient admission, cast backward, saved raw axes, saved optional offset, graph lifetime and full long qualification remain active work. The native image has 57,344 bytes remaining under the unchanged 16-MiB limit. This candidate uses the recorded V5/V6 projection and does not inherit qualification from the complete current main/R48/R49 source or clients.
