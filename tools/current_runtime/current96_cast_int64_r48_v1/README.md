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

The published component packages retain their own actual qualification records
and original failures. Combined-client qualification must identify the exact
final source, both clients and native executable. High-rank active-gradient
casts, other differentiable cast dtypes and full PyTorch subsystem acceptance
remain separate implementation work.
