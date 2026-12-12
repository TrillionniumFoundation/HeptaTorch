# Native execution of the checked rank-N iterator

This gate compiles and executes the unchanged `iterator.hepta`, plus the six
unchanged `getw`/memory-helper function bodies from the complete 1,317-function
parent. A small HIA `step`/`close` harness gives the function the native session
ABI. The numerical implementation and memory reads execute as Linux x86-64
machine code; Python builds requests and computes an independent, unbounded
integer reference.

The original **42,218 arithmetic cases** passed, with **8,307 successful offsets**
and **33,911 iterator refusals**. Another **29 protocol controls** cover malformed
headers, incomplete or unaligned geometry arrays, overflowing addresses,
immutable-array aliasing and rejection of excessive ranks before any array
read. All **42,247 native replies** preserve the complete echoed request geometry
on accepted packets. All **83 native processes** exited successfully and reached
both stdout and stderr EOF. An independent reader decoded all original raw
request/reply frames and checked the arithmetic again.

The complete actual records, including the original harness linker failure, are
in [`evidence/rankn-native-iterator-20261212`](../../../../evidence/rankn-native-iterator-20261212).

## Reproduce

Supply the fixed native tools documented by the 1,317 candidate. Their complete
SHA-256 values are checked by `build.py`. The output directories must be fresh.

```sh
python3 -I -S -B tools/current_runtime/tensor_rankn_iterator_v1/native/build.py \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --output /tmp/rankn-native-build

python3 -I -S -B tests/rankn_iterator_native/qualify.py \
  --build /tmp/rankn-native-build --output /tmp/rankn-native-results

python3 -I -S -B tests/rankn_iterator_native/replay.py \
  --directory /tmp/rankn-native-results
```

The build compiles one new object, checks its source-derived call graph and
decoded native stack frames, then invokes the native session linker. No
precompiled application object is reused. The actual image is
`26648772dd3ab9cb720cc89e70c32a415d66e5ea7188867ac351b8145af47457`.
The longest checked native stack path is 8,384 bytes plus the existing
4,096-byte startup/helper reserve.

## Harness protocol and scope

Inside the ordinary native session envelope, a request is eight little-endian
u64 words: `HNRANK01`, version 1, rank, logical index, available element capacity,
shape-array byte offset, stride-array byte offset, and total request length.
Geometry arrays contain u64 words. Requests are 64–4,096 bytes and aligned to
eight bytes. For ranks up to 64 the harness validates both complete geometry
arrays before invoking the helper. The helper itself rejects ranks above 64
before accessing either array.

The reply begins with `HNRRES01`, harness status, the helper's offset-plus-one
result, and original request length. Status 0 includes the complete unchanged
request after this 32-byte prefix; status 1 rejects the packet and status 2
rejects geometry bounds. A status-0 result of zero is the iterator's own
refusal, as documented by the original helper. The session Owner is returned
unchanged; the mandatory close entry drops it at EOF.

This standalone arithmetic gate does not qualify Tensor handles, actual
Storage capacity, dynamic geometry ownership, dtype semantics, Version,
autograd, or transaction rollback. Those remain requirements of the separate
Tensor integration. The gate adds no full PyTorch declaration or subsystem
closure credit.
