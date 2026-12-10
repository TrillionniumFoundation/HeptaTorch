# Exact reference build and upstream target

The project inventory targets PyTorch commit
`31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457`. The official CPU wheel used by the
component and combined qualification reports identifies its build as
`d0f2af8b66b20da4baa50644c0cd3f887a2eae2e`. These are different Git commits.
The actual process reports must retain the wheel's build identity.

The repository already records their specific relationship in
[the oracle lock](../../../compatibility/pytorch-oracle-lock.json), whose complete
SHA256 is `ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944`.
This audit fetched both commit objects and both complete root trees again from
the upstream GitHub API and recomputed both Git tree object hashes from all
74 entries. The target is the direct child of the wheel build. Every root entry
except `pyproject.toml` has the same mode, object type and object identity. All
23 source subtrees, including `aten`, `c10`, `torch`, `tools`, `test` and
`third_party`, retain identical complete Git tree identities.

The release changes only Ruff configuration: four explanatory comment lines and
one Python 3.10 lint target line, with no deletion. The complete comparison,
upstream payloads and executable verification are retained in
[the alignment evidence](evidence/target-source-alignment-20261210/report.json).
The upstream objects are the [target commit](https://api.github.com/repos/pytorch/pytorch/git/commits/31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457),
[wheel build commit](https://api.github.com/repos/pytorch/pytorch/git/commits/d0f2af8b66b20da4baa50644c0cd3f887a2eae2e),
[target tree](https://api.github.com/repos/pytorch/pytorch/git/trees/156b7013e253ac50abaa4de8a4d2e6dd7acbbb56)
and [wheel source tree](https://api.github.com/repos/pytorch/pytorch/git/trees/408badfd8e01265470f4efedfe22fa547b128351).

This establishes the recorded source relationship for the exact locked wheel
SHA256 `0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3`
and the exact inventory commit. It grants no qualification to another build,
backend, ISA, dtype, layout or operation. It does not measure API-wide numerical
equivalence and does not replace the original eleven process provenance checks,
the complete wheel/member custody checks, actual native matrices or independent
physical readback. Those gates remain required in each real qualification.

The combined 1052 candidate must establish its own component, mixed-graph and
inherited-runtime results. Independent component passes and this source-linkage
audit do not close the project's full upstream target.
