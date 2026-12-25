# AvgPool rank-word sharing: isolated owner19 increment

This package preserves a five-site HIA rewrite in
`avgpool2d_options_r46_v1` and the two existing standalone compiler products.
It is a local source and recorded-object replay package.

| Recorded measurement | Original owner19 | Changed owner19 | Difference |
| --- | ---: | ---: | ---: |
| Executable ELF sections | 462,784 B | 462,404 B | -380 B |
| Complete relocatable object | 569,848 B | 569,880 B | +32 B |
| External relocations | 787 | 787 | 0 |
| Unit signatures | 223 | 224 | +1 |
| Unit HIA instructions | 4,871 | 4,854 | -17 |

The original target symbol is 26,058 B; its replacement is 25,337 B.
The new private helper is 341 B. These are actual standalone owner19 object
measurements. No linked executable was produced for this increment. A linked
image reduction, whole-runtime stack result, full 65-product cold build, or
numerical/Owner/replay qualification is not inferred from these numbers.
The separately running final4402 source chain was not changed.

## Local replay

Run with Python 3, assertions enabled, and a new output directory outside
this package:

```sh
python3 -I -B -S replay_local_static.py --output /tmp/avgpool-rank-word-review
```

The runner checks every member against `LOCK.json`, including UTF8 bytes,
SHA-256 and Git blob identity. It loads the original source parser, transform
and independent symbolic verifier, reconstructs the complete changed owner19
source, then reverses it to the complete original source.

All 43 original typed blocks are checked with the helper expanded. Every
opaque read, write, checked operation, error, floating operation and return or
branch argument retains its original order and symbolic value. The helper's
three arguments and both read results range over their complete domains.
Each rank read is independent; it is not cached from validation. The two b26
sequences stay on their original sides of the configuration writes.

The original entry calls `valid_f32`; the unchanged rank gate permits the
established rank3/rank4 routes. Each helper call preserves the checked input's
descriptor origin and success-branch dominance. Exact guard definitions and
all three original caller bodies are included. Unchanged geometry and other
opaque callees are not executed or newly qualified.

The runner decodes the two existing ELF objects, checks their complete hashes,
and independently sums executable sections, reads target/helper symbols and
counts relocations. It runs no compiler, linker, native runtime, Torch,
source admission or parent restore. Object payloads are data-only UTF8
zlib/base64 containers.

## Scope and preserved history

Five sequences in four original blocks are replaced by one same-owner helper.
The other 39 blocks, all original signatures and ordinals, imports, original
export order and all other owner19 functions are unchanged. The helper is
appended to the definition/export list. All fourteen resource limits remain.

The completed full-tree proof related frozen4396 and actual common4392 via
complete 82-source/14-client inverses. Original hashes remain in
`evidence/PROVENANCE.json`; this local package does not restore those trees.

The first measurement attempt stopped at the audit hook before either
compiler launched. Its failed record remains. The corrected controller permits
only two anonymous FIFO stdin-write openings inside the two compiler windows.
Ordinary-file FD writes and writes outside the isolated output stay rejected.
Both controllers, the five-splice controller inverse and eight-field request
inverse are checked without executing the controllers.

The earlier intake serialization failure, unrelated rejected configuration-loop
candidates and independent JavaScript ELF-comparison representation mistake
are recorded with their evidence identities. The last compared object-key
insertion order; its correction checks the exact key set and values while
preserving symbol order. None changed HIA or caused another compile.

Operator paths and job nonces in metadata use explicit public aliases.
Original content hashes and complete private projection inverses are retained
in the publication receipt. HIA, transform, independent verifier, parser and
ELF bytes remain unchanged. This is static source and object evidence.
