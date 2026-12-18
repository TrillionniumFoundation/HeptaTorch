# Isolated-pair profile executor derivation

This package retains the complete original executor and archive sources from
`64803cc86a8dca1f608c4bf80bfa6bb31ffb21ce` and the original 209-file component
manifest. `derive.py` constructs a separately named executor only after it
receives the entire actual fresh deployment and integration manifests.

The function is:

```python
files, proof = derive(
    basis, original_manifest_raw, manifest_raw, deployment_raw,
    integration_manifest_raw, profile_raw, reader_files,
)
```

`basis` maps `execute.py` and `preserve.py` to their entire original bytes.
Every `*_raw` argument and `profile_raw` is a complete byte string.
`reader_files` maps each relative filename in the complete isolated reader
package to its entire bytes. The returned `files` contains `execute.py`,
`preserve.py` and `inputs.json`. The returned proof includes every exact
source edit and the complete reverse transformation to both retained originals.

## Input and execution boundaries

The new manifest must contain every original component, with only
`f64_factory3485_noalias_profile_v1/profile.py` replaced, plus every actual
file in the separately owned isolated reader. Other original component records
remain equal, including their complete byte, Git, SHA256 and mode identities.

The actual deployment must use the explicit component-subset schema. Its
complete integration manifest is a separate, physically bound original file.
Each component's full record must equal its record in that integration
manifest. Complete file counts, byte sums, census and source identity are
checked. A component subset is never described as the entire repository.

The generated executor reads and binds both manifests and the actual
deployment receipt. Every component retains the original complete byte,
Git-blob and physical-identity checks. The integration-manifest original is
included in the original before/after input comparison.

The existing complete E48 build/source predicates, exact CPython selection,
source inverse, original runner, 1,200-second deadline, 15-second cleanup,
4 GiB address-space ceiling and single CPU selection remain unchanged.
The new result uses an explicit isolated-pair schema and status. The archive
reader accepts its exact success or failure status while preserving the
original complete collection and full-member archive checks.

## Current scope

This publication contains the reviewed source derivation and its complete
original bases. Python compilation of the derivation succeeded. Independent
interface review matched the actual source-owned integration/subset contracts.
The input validation also checks each declared deployed Git blob SHA.

No deployment data was invented to generate a runnable executor. The final
executor and lock will be produced from the actual fresh deployment originals.
This source preparation has not executed a pair, admitted a cold profile,
materialized the original 206 inputs, run the 33 source gates, or run native
or Torch numerical validation. It grants no numerical qualification.
