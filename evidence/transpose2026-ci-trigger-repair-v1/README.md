# Correct the 2026 CI push branch

Head 1112108420ae1056483d9f3b2f01e8a995b10362 is on codex/hia-native-20261210-closure. The workflow inherited a filter for codex/hia-native-20261214-combined-vjp; the exact-head push-runs API returned zero runs. No queued or failed run existed.

Only this branch literal changes. All 22 steps, inputs, resources, native semantics and reference comparisons are byte-identical. Complete old/new bodies, inverse and original routing APIs are preserved here. Earlier static reviews retain their original records; the routing miss is explicitly corrected. The new push requires its own actual run. No dispatch or historical rerun is performed.
