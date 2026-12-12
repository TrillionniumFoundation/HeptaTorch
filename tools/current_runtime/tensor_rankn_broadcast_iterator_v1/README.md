# Checked rank-N broadcast HIA iterator

The unchanged helper has now also passed [actual native execution and complete
independent replay](native/README.md): all 109,076 original arithmetic cases,
43 packet controls and 109,119 retained frames. The model result below remains
its original separate record; Tensor/operator integration is still a distinct gate.

`rankn_checked_broadcast_offset(ctx, output_rank, output_shape_base, input_rank, input_shape_base, input_stride_base, output_linear_index, available_elements)` returns a relative input element offset plus one, or zero for refusal. It aligns input axes with output axes from the right. An input axis of size one contributes zero; every other input axis must match its corresponding output extent. Missing leading input axes also contribute zero. Scalar input and output ranks are supported.

The helper accepts ranks 0 through 64 and nonnegative u64 words. It rejects incompatible shapes, an input rank above the output rank, zero capacity, empty output iteration, an out-of-range output logical index, and a relative offset outside the supplied capacity. Division before multiplication bounds each contribution and the total offset. It never computes a potentially overflowing logical-size product.

The caller must already validate all three complete geometry arrays, their live ownership and accessible lengths; the dtype, shape/stride domain and byte alignment; and the actual Storage capacity after subtracting a validated input base element offset. Geometry pointer additions must be in those validated ranges. `available_elements` cannot come directly from an unchecked request. Skip this helper for an empty iteration and handle zero before subtracting one. This arithmetic helper does not validate Tensor handles, geometry holds, Version, transaction rollback or frame output size.

Actual model job 1a268275ce7-10ced-b73b passed all 109,076 independent arithmetic cases: 16,839 successful offsets and 92,237 refusals. It detected all 15 actual HIA semantic mutations. The complete original integer interpreter and run AST are unchanged; the independent Python reference computes unbounded suffix products and forward coordinates. All 747,114 geometry reads stayed within their modeled arrays and no state writes occurred. This is an arithmetic model result. Native integration and complete Tensor ownership qualification remain separate requirements.

The archive contains every individual model result and mutant, all model input bytes, the unchanged interpreter, and the complete frozen 1317 aggregate supplying getw. It also preserves the whole original linear model controller, original packet controller and both complete derivations. Each derivation is reversed to recover every original controller byte. The standalone restore tool restores the selected originals under their relative paths with their original modes. Canonical 800 and the full upstream target remain unchanged.
