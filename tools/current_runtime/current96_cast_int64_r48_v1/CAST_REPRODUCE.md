# Fresh cast qualification after executor recovery

The recovered runner executes the four already published cast qualifiers. It
does not copy the results lost with the previous executor. Its source is a new,
parameterized implementation; it is not presented as a byte-for-byte recovery
of the former runner.

Before execution it verifies all 82 source files and both complete 14-file
clients against this composition's specification and assembly index, checks
the native image identity, and records the native build's unit binding. It
checks those identities again after the four gates and records the exact final
client files in each new `ACTUAL_AUTHORITY.json`.

Run from the repository root, using a newly built matching native image:

```sh
python3 -I -S -B tools/current_runtime/current96_cast_int64_r48_v1/review_composition_recovered.py \
  --base-assembly build/assembly2604 \
  --composition-package tools/current_runtime/current96_cast_int64_r48_v1 \
  --output build/cast-composition-review-r48

python3 -I -S -B tools/current_runtime/current96_cast_int64_r48_v1/qualify_cast_clients_recovered.py \
  --assembly build/assembly-cast-int64-r48 --native build/cold-cast-int64-r48/heptatorch \
  --client matching --output build/final-cast-matching-r48

python3 -I -S -B tools/current_runtime/current96_cast_int64_r48_v1/qualify_cast_clients_recovered.py \
  --assembly build/assembly-cast-int64-r48 --native build/cold-cast-int64-r48/heptatorch \
  --client canonical --output build/final-cast-canonical-r48

python3 -I -S -B tools/current_runtime/current96_cast_int64_r48_v1/archive_cast_evidence.py \
  --matching-run build/final-cast-matching-r48 \
  --canonical-run build/final-cast-canonical-r48 \
  --review-run build/cast-composition-review-r48
```

All output directories must be fresh. The assembly and native arguments may
point to another complete assembly and cold build with exactly the same
specified identities. Run the two clients sequentially when memory is limited.

The four gates are 272 low-rank cast/adjoint cases, 280 high-rank no-grad cases,
four conversion-contract cases, and 48 independent mode/version/lifetime
cases: 604 per client. The composition review checks a valid assembly and nine
isolated refusals: modified, missing, extra or symlinked input; an existing or
aliased input-overlapping output; a modified pinned dependency; and independent
count and limit metadata tampering. It never mutates the real input assembly
or the real dependency files.

The archiver streams all 7,248 transport files into gzip, verifies every member
against the complete hash index, and retains the original reports and unit
binding. Only successful new executions can produce `CAST_QUALIFICATION.json`.
The cast-only qualification remains the evidence of its original clients;
the new composition results identify the clients that also contain the I64
dispatch changes.

These gates do not implement active-gradient casting above rank four, execute
the missing original 3,043-case private cast matrix, or qualify full PyTorch
compatibility.
