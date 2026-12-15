# Reproducible 2096 layout and typed-chain CI

The dedicated `hia-layout-chain2096.yml` workflow selects the exact combined
2096-function source `b73ee91d5ca1c5a4ad96b64f0967b2ac86eed3659998c2ba7d67b76c7b44ce54`
and ELF `d0ca69536121550b79bb9745757c9324e00ce00925448053f127b9269603f9c4`.
A changed candidate requires an explicitly reviewed profile and a new run.

## Build and input provenance

One compiler and one 32 MiB input linker are freshly bootstrapped from pinned
Hepta commit `f33d8da316de8fdf27b504371f1a5310997ff548`. Each independent source
chain reconstructs exact HIA2019, recovers exact typed-chain2077 using original
constructors, adds unchanged expand225 helpers to form2088, then adds repeat226
to form2096. Only the two final 2096 applications are compiled; intermediate
applications are not compiled. The two complete native builds have separate
source/object directories and share the freshly bootstrapped tool inputs.
The complete cold reader compares all 120 raw artifacts across their 38 units,
including actual compiler/linker streams, and rejects shared artifact inodes.

`preflight.py --output NEW.json` runs before bootstrap. It checks every bootstrap
package-manifest input, the full 2077 source lock, required primary-source JSON,
the original qualification source package and all historical reference inputs
through the unchanged reader. It also verifies the original replay source
inverse. The sparse checkout explicitly restores the small lossless text fixture
`historical-reference/private-copy-manifest.json.gz` after excluding other
historical archives. No historical native executable or Owner archive is used.

## Fresh layout reference

The actual reference environment resolves the complete dependency graph for
the fixed official Torch 2.15 CPU wheel and fixed NumPy wheel. The existing
`tools/strict_private_reference_v1/dependencies.py` freezes every dependency's
URL, version and SHA before installation. The complete explicit wheel list is
installed, then `pip check` and actual private Torch/NumPy import verification
run. Dependency verification repeats after all tests. The oracle gate separately
checks the full official Torch wheel and all 12,567 immutable installed members
before and after execution.

Fresh independent collectors execute all 2,676 expand cases and all 2,004
recovered repeat/tile cases. Both native comparisons use the same second 2096
ELF and retain complete raw data, metadata, Version, Storage/Owner, refusal,
mutation and lifetime predicates. Fixed expand cases, repeat controls and all
36 expand-to-repeat integration cases also execute. Model-only references are
not selected. Reference processes use private Python `-I -B`; pure readers,
builders and native coordinators use `-I -S -B`.

## Historical typed-chain regression

On that same current ELF, the restored wrapper executes all 44 original native
children: 26 supported lifetimes, four native domain refusals and 14 native
controls. Their complete reference contains all 30 original Torch rows from
Actions run 49476072020. The four native domain refusals are not represented as
matching Torch rejections. This stage runs native code now and reads historical
Torch observations; it does not run a fresh chain reference Torch process.

The entire current raw capture is replayed through the original numerical,
Owner, lifetime, event and population predicates. Replay must reproduce 44
children, 736 frames, 2,554 Owner observations and 688 checkpoints. Historical
paths/metadata and current file identities remain explicitly distinct.

`final.py --directory EVIDENCE --output NEW.json` requires every gate, exact
source/ELF identities, unchanged preflight inputs, both cold builds, fresh layout
references, all historical-reference native children and full capture replay.
Success is `PASS_LAYOUT2096_FRESH_LAYOUT_DIFFERENTIAL_AND_HISTORICAL_CHAIN_REGRESSION`.
General autograd, complete original2019 regression, whole-PyTorch qualification
and complete rewrite remain false.

The PAX evidence archive retains original streams, source admissions, build
artifacts, dependency plans, reference observations, Owner captures, replay
outputs and partial failures. Uploading an archive does not turn a failed gate
into a pass. Local syntax/structural checks do not claim that this GitHub workflow
has completed.
