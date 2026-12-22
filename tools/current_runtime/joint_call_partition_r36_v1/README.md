# Reproduce the recorded whole-function call partition

This source entry reconstructs the exact 31-unit partition used as the parent
of the GELU oneDNN F32 source capsule. Its input is the complete source restored
by the public Joint3892 developer entry. It applies all 62 recorded moves,
recomputes every gain, preserves all 3,847 original HIA function bodies, and
compares the entire resulting manifest and each unit with the recorded result.

## Public source chain

Run from the repository root with Python 3.12 or later. Each output directory
must be new:

```sh
python3 -I -S -B tools/current_runtime/joint3892_developer_v1/materialize.py \
  --output /absolute/new/joint3892-development

python3 -I -S -B tools/current_runtime/joint_call_partition_r36_v1/apply.py \
  --parent /absolute/new/joint3892-development/source \
  --output /absolute/new/joint3892-partition

python3 -I -S -B tools/current_runtime/gelu_onednn_f32_source_v3/apply.py \
  --parent /absolute/new/joint3892-partition/candidate \
  --output /absolute/new/gelu-qualified-source
```

The first command reads the public `abs_softplus_logsigmoid_joint_v1`
scientific packet. That extractor supports `--packet PATH` for a separate
checkout and `--archive PATH` for an existing original compressed archive;
it checks their fixed identities. The second and third commands need only
the restored source and their respective checked-in capsules.

The public parent was inspected at commit
`556f56573f1c5e5cce032de99b023b146b35cd4c`.
This capsule retains the original generator and its execution report under
`provenance/`. Reproduction uses the saved move sequence, so it is independent
of the original generator's time-limited placement search.

## Exact transformation

The original manifest is 6,609 bytes with SHA-256
`8d263e03c241d21e0653b1fb243bd2cf92a3a77e6f3f5cbe5358d987189b5c6e`.
The reproduced manifest is 6,646 bytes with SHA-256
`d688ecbf8c537a06ef415b3432087127a8b692e07201975e9c49ba5498b1b3fc`.

The whole 12,524,923-byte runtime remains
`d6ef8b87520105966c4745358956ac2eea9886f7e4094ef20343428562072dbc`.
The original builder, stack inspector, two support units, and all fourteen
resource limits retain their exact identities.

The 62 accepted moves contain 107 events involving 104 function names.
Exactly 103 functions change their final unit: one returns to its original
unit. Emission therefore preserves the original order of every function whose
final unit is its original unit, then appends incoming functions in name order.
Imports are regenerated from complete bodies and sorted by name.

Every move must preserve the original dependency ordering and module limits.
The entry recomputes the recorded source call count from 32,707 to 32,418.
This is a source reconstruction check; native ELF counting and cold build
evidence remain separate records.

After writing the fresh candidate, the unchanged builder checks all 31 units.
The entry uses the resulting bodies to recover the complete original bytes of
all 29 core units, including their old header/import prefixes. Each comparison
is byte exact. Nine physical fields and whole-byte identities are checked for
every retained input and output binding.

## Outputs and scope

`candidate/` contains the source checkout expected by later source capsules.
`report.json` contains all 35 output file identities, all 29 whole-unit
inverse comparisons, the exact limits, and the execution's input bindings.

No compiler, native runtime, Torch process, or placement search is started.
The public entry closes the source-parent dependency for the qualified GELU
capsule. Its checks do not promote the default runtime, source33, original35,
or any of the seventeen full PyTorch contract gates.
