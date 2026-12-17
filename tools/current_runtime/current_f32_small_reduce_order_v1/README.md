# Bounded F32 scalar-row reduction order

This isolated source successor targets exact current3204 (10443083 bytes, SHA256 95ccc5bd6c428d155d4e8034ecb0a670a896078c14a435dc9d75ce1fde586188). It changes only the complete `reduce` and `reduce_axis` bodies and appends one helper. The selected domain is a valid F32 tensor of rank one and 5, 6 or 7 elements. Every other rank/count uses the complete original loop.

The fixed PyTorch commit is d0f2af8b66b20da4baa50644c0cd3f887a2eae2e. Its AVX2 floating sum dispatch has eight F32 lanes. The one-row reduction is smaller than both vector paths and the 32,768 element parallel threshold; both scalar branches use the same four-partial row_sum. This is a particular implementation order, not a general algebraic or cross-device promise. Mean follows the original sum result with the original F32 count division.

For words 4b800000, cb800000, 3f800000, 00000000, 3f800000, the original serial sum is 40000000 (2) and the scalar-row order gives 3f800000 (1). The respective means are 3ecccccd and 3e4ccccd. The new helper mirrors the initial zero additions, upper zero levels, tail, partial merge and final zero accumulation using the unchanged original HIA addf. Data reads remain logical indices 0 through count-1 through the original tget, including legal strides and storage offsets.

Run the physical source gate with a separately recovered exact full3204 source:

```sh
python3 -I -S -B tools/current_runtime/current_f32_small_reduce_order_v1/compose.py --parent /absolute/path/current3204.hepta --output /absolute/fresh/output
```

The gate verifies all package files, exact whole parent and target bodies, three whole-source transactions and independent global/positional inverses, all 3,202 unchanged bodies, the original complete production parser and original SSA/call-DAG checkers. It also checks exact affected instruction/argument/result/effect types and verifies all 19 CodeType fields of every actual imported original helper. It retains original parent, whole successor and complete admission report with full readbacks.

Source-model evidence is separately scoped. The interpreted full parent was the committed 60-part 2,876-function source (9,389,554 bytes, SHA256 66b5d07bdb2cb62f62792309db95ba9d0e7d2a0cef1437fa8347beb4b1c85c95). The models use its real init_state and HTORCH03 entry with complete request/response bytes; there are no HIA function hooks. They do not substitute for executing the current3204 aggregate or the real native image. The full current3204 aggregate was not available during authoring, so no successor whole SHA is invented. The constructor computes it from the actual supplied parent.

Qualification remains HOLD. No Python source gate, HIA compiler, native ELF or Torch was executed during authoring. Existing current3204 and earlier finite qualifications are not transferred. Full original native/partition/object/stack/runtime gates remain required. NaN payload behavior and other floating layouts/ranks remain outside this bounded claim.
