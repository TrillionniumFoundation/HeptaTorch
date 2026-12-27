# Combined native cast and int64 source

This stage composes the published cast-autograd and high-rank int64 interface
increments on the exact unified retained-rank r47 source. It checks all 82 source
files and both complete 14-file clients against independent before/after
specifications, preserves the original 64-unit ABI and fourteen build limits,
and checks that its input remains unchanged.

```sh
python3 -I -S -B tools/current_runtime/current96_cast_int64_r48_v1/apply.py \
  --base-assembly build/assembly2604 --output build/assembly-cast-int64-r48
make development-native \
  HT_DEVELOPMENT_SOURCE=build/assembly-cast-int64-r48 \
  HT_DEVELOPMENT_OUTPUT=build/development-cast-int64-r48
make development-example HT_DEVELOPMENT_OUTPUT=build/development-cast-int64-r48
```

Use fresh output directories. Source assembly does not execute the compiler or
the native runtime. The development build recompiles all 64 units and links a
fresh native executable; it reuses no compiled objects.

The expected executable has 16,613,376 bytes and SHA-256
`38d0806b575a2c8ac197b5e385a4f29125ef356a7ce55210e61b70c528c78267`.
Its source contains 4,433 functions, 45,199 blocks and 212,469 instructions.

The cast increment implements F32/F64 rank-0..4 cast adjoints and rank-5..64
conversion under `no_grad`. The int64 increment exposes existing native
rank-5..64 add/sub/mul, scalar and tensor broadcasting, reverse operations and
integer alpha. HIA performs all numerical and storage operations.

## Fresh qualification of the combined clients

The final 110-file assembly and the executable above were rebuilt and tested
after executor recovery. Every result binds the final client bytes and all
64 compiled unit identities. The component packages retain their original
failures and earlier client qualifications separately.

| Population | Matching client | Canonical client | Total |
| --- | ---: | ---: | ---: |
| F32/F64 cast, no-grad and lifetime checks | 604/604 | 604/604 | 1,208/1,208 |
| Signed int64 broadcasting and arithmetic matrix | 1,260/1,260 | 1,260/1,260 | 2,520/2,520 |
| Signed int64 extrema and invalid arguments | 31/31 | 31/31 | 62/62 |

[CAST_QUALIFICATION.json](CAST_QUALIFICATION.json) and
[INT64_QUALIFICATION.json](INT64_QUALIFICATION.json) identify the complete new
reports and verified transport archives. No results lost with the previous
executor were reused. See [CAST_REPRODUCE.md](CAST_REPRODUCE.md) and
[INT64_REPRODUCE.md](INT64_REPRODUCE.md) for the actual commands and populations.
The ten composition checks also pass, including rejection of altered source,
membership, dependencies, count metadata and build limits.

These independent checks execute HIA; they do not run a fresh Torch reference.
The original cumulative and dtype regressions have their own complete-run
reports. Active-gradient casts above rank four, other differentiable cast
dtypes and full PyTorch subsystem acceptance remain implementation work.
