# Explicit current110 ScalarType qualification profile

This profile qualifies `can_cast(ScalarType from_, ScalarType to) -> bool`
and `promote_types(ScalarType type1, ScalarType type2) -> ScalarType` for the
exact canonical current110 image. It uses the existing admission engine,
immutable Snapshot, final byte custody and acceptance accounting.

The profile is selected explicitly as `current110-scalartype`. Omitting
`--profile` retains the original R53 selection and its two registry entries.

## Complete frozen inputs

| Role | Original run | Artifact | ZIP bytes |
| --- | --- | --- | ---: |
| First independent cold build | 52901716347 | 18303779201 | 73,749,709 |
| Second independent cold build | 52918443892 | 18312311335 | 79,945,722 |
| Native ScalarType observation | 52939468252 | 18319448807 | 34,318,526 |

The observation is from commit `678cc0012729111dfd42278304b4b1a4f1b8e88c`.
The native image is 16,756,736 bytes with SHA-256
`8f898d43946becbf2f8b0627621cc6d36c3e29645ff16cca84411cf52e0f263d`.
All archive identities, control sources and actual CI resource observations
are fixed in `tools/acceptance_verifiers/puretype48_current110_v1.py`.

Materialization restores six evidence roles: native image, both complete
cold builds, complete execution report, original reference archive and
complete actual observation archive. The reference is the same
11,629,329-byte original archive used by R53; exchanging identical reference
bytes remains valid.

## Execute the production chain

Use fresh output directories and all three Python isolation flags.

```sh
python3 -I -S -B tools/current_runtime/puretype_contract_current110_v1/materialize.py \
  --build-first /path/to/cold-52901716347.zip \
  --build-second /path/to/cold-52918443892.zip \
  --observation /path/to/scalartype-52939468252.zip \
  --output /path/to/current110-profile

python3 -I -S -B tools/current_runtime/puretype_contract_current110_v1/run.py \
  --root /path/to/current110-profile \
  --output /path/to/current110-profile/qualification-current110

python3 -I -S -B tools/current_runtime/puretype_contract_current110_v1/activate_profile.py \
  --root /path/to/current110-profile \
  --qualification qualification-current110 \
  --output /path/to/current110-profile/accounting-current110

python3 -I -S -B tools/check_acceptance.py \
  --root /path/to/current110-profile \
  --profile current110-scalartype
```

`materialize.py` restores exact original bytes and adds the observed native
and 64 object identities to the isolated source manifest. `run.py` invokes
the registered complete verifier for both declarations through the unchanged
`admit` function. `activate_profile.py` updates only those two declaration
rows and their parity count in the original scope, then executes the same
`check(root, profile="current110-scalartype")` entry.

The verifier independently rechecks both complete 64-object/65-process cold
builds, every ELF relocation and image byte, both complete stack algorithms,
the page-stack source relation, all 4,608 matrix observations, 16,554 reference
records, 1,697 exception texts, 4,961 raw frames and 9,922 Owner endpoints.
It retains 50 family refusals, 108 repeated-semantic controls, 117 protocol
controls, 12 framing controls and four foreign controls.

The formal native observation retains the original 1,500-second child
deadline, 1,800-second outer service deadline, aggregate 4 GiB MemoryMax,
nice 19 and no added CPU quota. Its isolated qualification contains
251,353,655 source/evidence bytes, below the unchanged 256 MiB admission
ceiling.

## Scope and future source changes

A successful selected profile counts two native declarations out of 2,590,
zero derivatives out of 688 and zero closed subsystem gates out of 17. Its
whole-project status remains `HOLD`. Installation does not change the default
repository source manifest or its qualification counts.

Claims cannot choose a verifier import path or add a profile selector.
Unknown profiles, another profile's source or image, another actual capture
and another profile's claim envelope must be rejected through the same
admission and accounting path. A new runtime or observation identity requires
a new source-reviewed binding.

Complete source inverses and actual regression records are under
`tests/current110_scalartype/profile_integration/`. The complete native CI
capture is under `tests/current110_scalartype/actual_run52939468252/`.
