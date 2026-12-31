# Exact R53 ScalarType qualification profile

This entry qualifies these two complete native declarations for one fixed R53 source and native image:

- `can_cast(ScalarType from_, ScalarType to) -> bool`
- `promote_types(ScalarType type1, ScalarType type2) -> ScalarType`

The source contains 4,463 functions. Its full SHA-256 is
`cd7bd2193731d36c090addab7d71fdd62619a1e1f0e2cbed31eb5400c7e85d63`.
The 16,764,928-byte native image is
`b7c2cf460eacb4fdfdcc75809bb54c5baf2a268bb0eba57a14f989700c9818b6`.
The original 16 MiB image limit, all fourteen builder limits, 64 object files,
and both fresh 65-process cold builds remain part of admission.

## Actual result and boundary

The isolated production profile passed the unchanged acceptance checker with
**2 / 2,590 native declarations qualified**, **0 / 688 derivative declarations**,
and **17 open subsystem gates**. Its whole-project status remains `HOLD`.

The production run completed all 25 admission-framework tests, checked that
Make expands to the one reviewed R53 command, executed both registered
contract callbacks, and independently executed both callbacks again through
`tools/check_acceptance.py`. The successful production run is
`1a2c1cc1d01-49c7-15d75`, with 133.322942407 seconds reported wall time.
The earlier isolated Make failure omitted ten existing Make includes; its
record is retained. The repair supplies all ten original files without
changing them or removing any Make target.

The repository's default canonical runtime is not replaced. These claims
apply to the exact R53 profile above. A different source or image must pass
its own complete evidence admission. The separate full SOURCE admission is
not conferred by these two native-contract results.

## Reproduce the explicit profile

Provide the five complete files listed in `PROFILE.json` in an evidence
directory. The materializer checks their complete source-owned hashes. It
restores the canonical source and adds only the actual native-image identity
and the 64 actual object identities to the physical manifest. No HIA source
bytes change.

From a repository containing this reviewed entry and registry:

```sh
python3 -I -S -B tools/current_runtime/puretype_contract_r53_v1/materialize.py \
  --evidence /absolute/path/to/evidence \
  --output /absolute/path/to/fresh-r53-profile

make r53-puretype-contract \
  HT_R53_PURETYPE_ROOT=/absolute/path/to/fresh-r53-profile

python3 -I -S -B tools/current_runtime/puretype_contract_r53_v1/activate_profile.py \
  --root /absolute/path/to/fresh-r53-profile \
  --output /absolute/path/to/fresh-r53-profile/accounting-r53

python3 -I -S -B tools/check_acceptance.py \
  --root /absolute/path/to/fresh-r53-profile
```

Creation steps require fresh output locations. The final command performs
read-only re-admission of the installed claims. The profile's original
2,590 declarations, 688 derivative declarations, all subsystem obligations,
and scope provenance are retained in `SCOPE_INPUTS.json`. Activation changes
only the two native rows and the corresponding parity count. The complete
before/after metadata is saved in
`accounting-r53/COMPLETE_SCOPE_METADATA_INVERSE.json`.

## What the verifier checks

The source-owned factory is loaded from the fixed sibling verifier module.
Evidence selects no executable module. The generic descriptor-based
admission and final custody checks retain their original code.

Each callback checks the complete 48 by 48 domain of both operators: 4,608
matrix observations. It preserves all 1,697 reference exception texts,
checks the original fixed-wheel provenance and source bridge, and replays
4,961 complete frames with 9,922 Owner endpoints. The 108 repeated-semantic,
117 protocol, 12 framing, and four foreign-family controls remain intact.

Both complete cold builds are bound to all 110 source/client files and all
70 original compiler inputs. The verifier decodes every object, checks all
26,478 relocations, independently compares all 8,330 stack paths, and
reconstructs every byte of the linked image. The actual maximum path is
465,440 bytes; required stack including the original 4,096-byte reserve is
469,536 bytes.

The direct contract gate also runs the eight original refusal controls for
wrong contract kind/name, changed image, missing reference, changed execution
bytes, and truncated build/reference/Owner archives. A small PASS summary
does not replace the complete archived evidence or these callbacks.

The complete original observation and 17,213,350-byte contract-predicate
report are retained in the exact fifteen-member actual-evidence transport.
The production profile separately retains its installed scope files,
claims, metadata inverse, complete child streams, and acceptance result.
