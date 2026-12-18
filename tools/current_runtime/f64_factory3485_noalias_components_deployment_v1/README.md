# Complete E48 admission-component deployment

This package deploys the complete source components used by the E48 cold-pair
and numerical admission path. All 209 files, totalling 6,170,795 bytes, were
read in full from their individually fixed Git commits and compared with the
complete deployment archive. The manifest records every original commit,
file length, SHA256, Git blob and installed mode.

The population includes all 26 profile files, 12 canonical-reader files,
24 alias-free source-producer files, 77 complete source-consumer files,
66 complete cold-consumer files, the three original canonical dependencies
and the original frozen input registry. The full canonical source remains
2,664,217 bytes; it is included without truncation or substitution.

## Actual execution

An isolated local deployment and the actual desktop deployment both exited
successfully. The desktop operation `1a28a2670b4-774e-5ef3` retained its unique
request identity, fixed CPython 3.12.16, 300-second outer limit, 1 GiB memory
limit and one CPU. Its complete terminal records contain 632 stdout bytes,
zero stderr bytes, both EOFs and no truncation or timeout.

The actual component repository is
`/tmp/heptatorch-noalias-original35-components-c10d-v1/repository`.
Its original manifest is the sibling `components-manifest.json`:
80,560 bytes, SHA256
`45f49dbcb3731be1bb8c432268694e634b00cf34e65780932cc07413d6b9ec4f`.
The complete original desktop `deployment.json` is 239,778 bytes with SHA256
`a7ccc8622f96ae64cadfac9152e23beff5a5e03b198c3bc768413618e9d79bcc`.
It contains the actual single-link physical identity of every deployed file.
Every file was read in full again after deployment. Receipt integers and all
original report bytes are preserved exactly.

## Complete archive

The archive contains all 209 original files and the complete manifest. Its
size is 1,475,883 bytes and SHA256 is
`89638d51001ac6ded401c8df78ad841a39b4e05d8b4b8ecfc64f480de37a9a97`.
Its ordered parts and every retained original record are indexed under
`reports/f64_factory3485_noalias_components_deployment_v1/actual-v1/index.json`.
Reassemble a split record by concatenating its listed payload files in order,
then verify its complete length and SHA256 before use. ZIP members retain
their original full bytes and explicit ordinary-file modes.

The first preparation attempt correctly refused to place this archive in a
1 MiB standard-input transport. The same archive was transferred with the
existing chunked upload API, which checked the complete size and SHA256
before publishing it. The failed preparation and the bounded upload records
are retained. Three read-only report chunks encountered an SSH transport
error; their retries used the same original file version, and the complete
reassembled report matched the original execution's digest.

## Admission boundary

Deployment runs no compiler, native HIA image, Torch import, cold-pair
admission or numerical test. It creates no cold receipts or profile result.
The actual two independent cold builds, their original complete pair reader,
the E48 materializer and the original numerical populations remain separate
required steps. The materializer must explicitly accept these fixed source
components and the actual cold artifacts before numerical execution.

`deploy.py` accepts an existing complete archive, its expected SHA256, the
complete manifest's expected SHA256, its own expected SHA256 and a new target
directory. It rejects an existing target. Deployment never rewrites any
original component source or source receipt.
