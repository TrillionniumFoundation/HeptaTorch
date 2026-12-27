# Public high-rank int64 arithmetic

This increment exposes the existing native HIA `rankn_i64_default_command`
through both public clients. Rank-5 through rank-64 int64 tensors can use
`add`, `sub`, and `mul`, including tensor broadcasting, Python integer scalars,
reverse operators, and integer `alpha` for addition and subtraction. Rank-0
through rank-4 cases continue using the previous native command.

Four client files change: `_tensor.py` and `_functional_binary.py` in each of
the matching and canonical clients. Numeric work, broadcasting, allocation,
and signed integer overflow remain in HIA. All 82 source files and the native
executable remain byte-identical to the retained-rank r47 parent.

## Reproduce

Start from an independently assembled `current96-unified-retained-r47` source
tree. The assembler checks every input file against the pinned parent
specification; an input's self-written index is not used as evidence.

```bash
python3 -I -S -B tools/current_runtime/current96_int64_rankn_client_r48_v1/apply.py \
  --base-assembly build/assembly2604 --output build/assembly-int64-r48

python3 -I -S -B tests/current96_int64_rankn_r48_v1/run.py \
  --client build/assembly-int64-r48/canonical-client14 \
  --native build/cold2604/heptatorch \
  --native-sha256 2604a90da3417d92cb8eb4d0282c9e57dd11a68144587b8e588ba1ea82f1759d \
  --output build/int64-r48-canonical

python3 -I -S -B tests/current96_int64_rankn_r48_v1/boundaries.py \
  --client build/assembly-int64-r48/canonical-client14 \
  --native build/cold2604/heptatorch \
  --native-sha256 2604a90da3417d92cb8eb4d0282c9e57dd11a68144587b8e588ba1ea82f1759d \
  --output build/int64-r48-boundaries-canonical
```

Repeat the two qualifiers with `client14` and fresh output directories for
the matching client. Both scripts require the executable identity explicitly
and record native requests, responses, input identities, and case results.

## Executed validation

| Client and version | Arithmetic matrix | Separate boundary/error cases |
| --- | ---: | ---: |
| Canonical r47 baseline | 360 / 1,260 | Not part of the baseline run |
| Matching r47 baseline | 360 / 1,260 | Not part of the baseline run |
| Canonical r48 dispatch | 1,260 / 1,260 | 31 / 31 |
| Matching r48 dispatch | 1,260 / 1,260 | 31 / 31 |

Each original client rejects 900 cases that the existing native kernel can
execute. These failures are preserved as failures in the baseline records.
The fixed matrix covers ranks 0, 1, 4, 5, 6, 8, 16, and 64; dense, strided,
overlapping, empty, and transposed layouts; scalar and tensor broadcasting;
signed 64-bit wraparound; reverse operators; and nondefault integer alpha.
The separate review covers scalar `INT64_MIN`, `INT64_MAX`, zero, and one,
plus seven invalid scalar or alpha requests. Rejections must leave the input
bytes and metadata unchanged. Native ownership is checked after cleanup.

Expected values are computed from independent modular integer laws and
indexing. The qualifiers execute the native HIA process; they do not execute
PyTorch as an oracle or install a Python numerical backend in the clients.

`QUALIFICATION.json` records the six runs. `qualification/` contains their
complete result files, the assembled-file index, and all 852 native wire
files in a compressed archive with a checked member index. This verifies
the stated int64 interface increment; full subsystem acceptance remains
tracked separately by `make acceptance-status`.
