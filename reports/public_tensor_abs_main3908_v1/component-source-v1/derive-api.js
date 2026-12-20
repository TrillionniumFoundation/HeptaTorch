function deriveAbsoluteValueAPI(parentAPI, parentProfile, U) {
  const profile = JSON.parse(parentProfile), edits = [];
  if (JSON.stringify(profile.autograd_contract.created_node_operations) !== "[0,1,3,5,7,25,6]" ||
      profile.negation_extension.request.join(",") !== "3,6" ||
      ["abs", "__abs__", "_abs"].some(name => parentAPI.includes("def " + name + "(")))
    throw Error("exact finalized neg parent required");
  profile.domain.abs = "public3 operation26; native F32 absolute value with unchanged shape; contiguous, zero storage offset enforced by HIA";
  profile.autograd_contract.ordinary_operations.push("abs");
  profile.autograd_contract.created_node_operations.push(54);
  profile.autograd_contract.metadata_dtype_origin = "F32-closed creation/add/sum/mul/relu/matmul/neg/abs/gradient domain, fixed by this source-owned profile; public13 itself has no dtype or graph-kind field";
  profile.absolute_value_extension = {
    schema: "heptatorch.public.tensor-main3908.abs-spec.v1",
    source_only: true,
    public_methods: ["Tensor.abs", "Tensor.__abs__"],
    request: [3, 26],
    created_graph_kind: 54,
    forward_dispatch: "half_sign_previous_unary -> opt_in_abs_f32 -> opt_in_word_abs_f32",
    backward_dispatch: "partial_apply_node -> leaky_relu_previous_apply_node -> opt_in_abs_f32_backward -> opt_in_abs_f32_gradient_word -> gadd",
    saved_input: "record_body kind54 -> saved_create; original parent node retain and Saved Storage/Version release remain unchanged",
    dtype: "F32",
    ranks: [0, 1, 2, 3, 4],
    geometry: {contiguous: true, storage_offset: 0, enforcement: "unchanged HIA", refusal_status: 7},
    forward_zero_rule: "both input zero signs produce positive zero",
    finite_backward_rule: "nonzero input contributes upstream with input sign; zero input contributes zero with upstream sign",
    signed_zero_comparison_unchanged: true,
    first_order_only: true,
    existing_methods_unchanged: true,
    existing_grad_cache_unchanged: true,
    abs_results_not_matmul_operands: true,
    abs_results_not_new_retain_grad_targets: true,
    Python_gradient_math: false,
    actual_native_executed: false,
    actual_reference_executed: false,
    actual_zero_point_reference_and_native_still_required: true
  };
  const profileRaw = JSON.stringify(profile, null, 2) + "\n";
  let raw = parentAPI;
  function edit(before, after, label) {
    const at = raw.indexOf(before);
    if (at < 0 || raw.indexOf(before, at + 1) >= 0) throw Error("unique abs API edit " + label);
    edits.push({label, offset: at, before, after});
    raw = raw.slice(0, at) + after + raw.slice(at + before.length);
  }
  edit("creation, add, sum, mul, relu, neg, legacy matmul and ordinary first-order autograd",
       "creation, add, sum, mul, relu, neg, abs, legacy matmul and ordinary first-order autograd",
       "declare finite absolute-value surface");
  edit("_SPEC = " + JSON.stringify(U.identity(parentProfile)),
       "_SPEC = " + JSON.stringify(U.identity(profileRaw)), "bind complete abs profile");
  const method = '    def abs(self):\n        """Apply native F32 absolute value to a contiguous, zero-offset Tensor."""\n        return self._live()._abs(self)\n\n';
  edit("    def matmul(self, other):", method + "    def matmul(self, other):", "add Tensor.abs");
  edit("    def __matmul__(self, other):",
       "    def __abs__(self):\n        return self.abs()\n\n    def __matmul__(self, other):",
       "add Python absolute-value operator");
  const runtime = '    def _abs(self, value):\n        with self._lock:\n            self._check_open()\n            self._drain_locked()\n            self._require_tensor(value)\n            record, = self._exchange_locked([(3, 26, value._handle)])\n            result = self._adopt_locked(record)\n            try:\n                self._metadata_locked(result)\n                return result\n            except BaseException as primary:\n                try:\n                    result.close()\n                except BaseException as cleanup:\n                    primary.add_note("abs metadata failure cleanup: " + type(cleanup).__name__ + ": " + str(cleanup))\n                raise\n\n';
  edit("    def _matmul(self, left, right):", runtime + "    def _matmul(self, left, right):",
       "one native abs operation with owned-result cleanup");
  let inverse = raw;
  for (const row of [...edits].reverse()) {
    if (inverse.slice(row.offset, row.offset + row.after.length) !== row.after) throw Error("abs API inverse span");
    inverse = inverse.slice(0, row.offset) + row.before + inverse.slice(row.offset + row.after.length);
  }
  if (inverse !== parentAPI) throw Error("whole abs API inverse");
  const profileBefore = JSON.parse(profileRaw);
  delete profileBefore.absolute_value_extension;
  delete profileBefore.domain.abs;
  profileBefore.autograd_contract.ordinary_operations.pop();
  profileBefore.autograd_contract.created_node_operations.pop();
  profileBefore.autograd_contract.metadata_dtype_origin = JSON.parse(parentProfile).autograd_contract.metadata_dtype_origin;
  if (JSON.stringify(profileBefore, null, 2) + "\n" !== parentProfile) throw Error("whole abs profile inverse");
  return {
    API: raw, profile: profileRaw, complete_edits: edits,
    complete_profile_before: parentProfile, complete_profile_after: profileRaw,
    parent_API: U.identity(parentAPI), current_API: U.identity(raw),
    parent_profile: U.identity(parentProfile), current_profile: U.identity(profileRaw),
    whole_API_inverse: true, whole_profile_inverse: true, source_only: true,
    Python_executed: false, native_executed: false, Torch_executed: false
  };
}