# Complete main F32 source recovery

This package restores the exact source export from run 51719462207, job 159882360813, attempt 1. The actual workflow checkout was f0dc745fa8b2272b9428511b178cd140c402b747; the separately fixed main source commit was e452f2518b743c202ee12d4f073f7a7b7aef8cf6, tree 812474713a9790fc6c65ba281f5e9c7dbc5655cb.

The retained export contains 149 distinct physical source parts and the original export manifest: 150 published Git objects in all. The 157 part uses reconstruct 96 complete logical files, totaling 31,675,941 bytes.

## Two separate domains

- parent82 is the exact original parent source tree selected from candidate/bitmap-cfg/inverse82. Its own historical client subset remains part of that tree.
- client14 is the separate actual current client exported from candidate/bitmap-cfg/client14. It is never substituted for the historical subset or combined into its path namespace.

The complete source has 4,374 runtime functions, 44,666 blocks, 208,074 assigned instructions, 64 source units, and 24,053 source external calls. The 64-unit count already equals the unchanged builder limit. A current86 union must resolve function differences and module placement explicitly; this recovery does not create a union.

## Run and complete readback

Use actual CPython 3.12, isolated and with site disabled. OUTPUT must be fresh and outside REPOSITORY.

```sh
python3.12 -I -S -B continuation/main_f32_actual_source_recovery_v1/recover_source.py --mode run --repository REPOSITORY --input REPOSITORY/continuation/main_f32_actual_source_recovery_v1/input.json --input-sha256 c724f503218b7e90a1ee672c79f4269dd16fa3b51a70efd1f9d63182d7c576c2 --output OUTPUT
python3.12 -I -S -B continuation/main_f32_actual_source_recovery_v1/recover_source.py --mode read --repository REPOSITORY --input REPOSITORY/continuation/main_f32_actual_source_recovery_v1/input.json --input-sha256 c724f503218b7e90a1ee672c79f4269dd16fa3b51a70efd1f9d63182d7c576c2 --output OUTPUT
```

The reader checks every complete part, rejoins every complete logical file, compares all three identities, verifies exact domain path sets, and compares the original full SOURCE index. It writes 96 source files and REPORT.json. It calls the complete original builder's check_sources without editing any parser, ABI, dependency, coverage, or 14-limit guard, and compiles all 14 current Python modules as SOURCE. Independent read repeats the complete checks and requires the entire report bytes and value to agree.

The original export manifest, source report, stopped readback, capture, and SOURCE index are retained byte for byte. Large nanosecond stat integers keep their original lexemes; the Python reader uses exact integer JSON decoding. Their producer paths and stat facts are historical. Newly materialized paths and physical facts are recorded separately.

## Evidence boundary

The original job passed SOURCE recovery and its recorded nine inverses. The hosted review independently rejoined the entire export and checked all complete module bodies, ABI imports, and the DAG. It made no new log or artifact request.

The new Python recovery program has not run under CPython here. Its run/read entry is prepared for an actual later execution. No compiler, linker, HIA process, or Torch process was executed by this review. Original SOURCE success does not grant new native, numerical, or compatibility qualification. The original nine-inverse controls remain complete fixed historical evidence and are not described as reexecuted by this recovery entry.

The original main and current86 producers and profile inputs remain unchanged. No refs were written.
