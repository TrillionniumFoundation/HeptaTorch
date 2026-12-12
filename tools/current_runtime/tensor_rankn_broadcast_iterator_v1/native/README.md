# Checked broadcast offsets in native HIA

This builds and executes the unchanged `rankn_checked_broadcast_offset` body,
SHA-256 `04047061b832daac0ba0f048d0204bc2e14b5da23ed850de8acef011926b2aaa`.
All six memory helpers are extracted byte for byte from the fixed complete
1317 parent. A small HIA `step`/`close` transport validates complete geometry
ranges before calling the helper. The resulting nine-function module uses the
existing compiler and session linker; no HIA interpreter runs the tests.

All **109,076 original arithmetic cases** passed native execution, with
**16,839 successful offsets and 92,237 arithmetic refusals**. Another **43
protocol controls** check framing, all three geometry arrays, overlapping
read-only arrays and early rank/capacity refusal. All 214 native processes
exited 0, with both output streams at EOF and empty stderr. Every accepted
packet echoes its complete original geometry unchanged.

The separate reader independently decodes and recomputes every **109,119**
original request/reply pair, reading **54,247,105** raw transport bytes. The
complete evidence archive was then restored into a fresh directory and the
same independent replay passed again.

## Reproduce

Use the fixed tools described in the [Tensor build](../../rankn_tensor_v1/README.md).
The builder requires their exact SHA-256 identities and retains the original
120-second tool timeout, object/image size bounds and stack reserve.

```sh
python3.12 -I -S -B tools/current_runtime/tensor_rankn_broadcast_iterator_v1/native/build.py \
  --compiler /absolute/path/to/stack-module-compiler \
  --linker /absolute/path/to/stack-linker-session \
  --output /absolute/new-broadcast-build

python3.12 -I -S -B tests/rankn_broadcast_iterator_native/qualify.py \
  --build /absolute/new-broadcast-build --output /absolute/new-broadcast-native

python3.12 -I -S -B tests/rankn_broadcast_iterator_native/replay.py \
  --directory /absolute/new-broadcast-native
```

The builder is a declared derivation of the already published linear-iterator
builder. `build-derivation.json` records all replacements and both source
identities. The original parent helpers and broadcast iterator are unchanged.

## Scope

This is an arithmetic helper qualification. It does not validate Tensor
handles, data Storage, Version, geometry ownership, autograd or general
broadcast operators. Those callers still have to validate the complete
geometry and actual capacity before calling this helper. Empty iterations
must skip element addressing. An arithmetic refusal is encoded as zero;
successful offsets are encoded as offset plus one.

The harness has an 80-byte header and at most 4,096 request bytes. It validates
three aligned, complete geometry arrays. The helper's own outer refusal for
rank above 64, input rank above output rank or zero capacity is checked before
using the supplied geometry pointers. Such requests can be echoed safely
because the complete packet itself remains bounded.

See the [full native evidence](../../../../evidence/rankn-broadcast-native-20261212/README.md).
