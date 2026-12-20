function deriveNegationAPI(parentAPI,parentProfile,U){
  const rows=[],profile=JSON.parse(parentProfile);
  if(JSON.stringify(profile.autograd_contract.created_node_operations)!=="[0,1,3,5,7,25]")throw Error("exact old createdops");
  profile.domain.neg="public3 operation6; native F32 sign-bit negation with unchanged shape";
  profile.autograd_contract.ordinary_operations.push("neg");
  profile.autograd_contract.created_node_operations.push(6);
  profile.autograd_contract.metadata_dtype_origin="F32-closed creation/add/sum/mul/relu/matmul/neg/gradient domain, fixed by this source-owned profile; public13 itself has no dtype or graph-kind field";
  profile.negation_extension={schema:"heptatorch.public.tensor-main3908.neg-spec.v1",source_only:true,public_methods:["Tensor.neg","Tensor.__neg__"],request:[3,6],forward_dispatch:"trans64_2448_previous_unary -> native_f32_negative_preserve",backward_dispatch:"partial_apply_node_gradient -> back_unary -> negf -> gadd",dtype:"F32",ranks:[0,1,2,3,4],signed_zero_bits_preserved:true,first_order_only:true,existing_methods_unchanged:true,existing_grad_cache_unchanged:true,neg_results_not_matmul_operands:true,neg_results_not_new_retain_grad_targets:true,actual_native_executed:false,actual_reference_executed:false};
  const profileRaw=JSON.stringify(profile,null,2)+"\n";
  let raw=parentAPI;
  function edit(before,after,label){const at=raw.indexOf(before);if(at<0||raw.indexOf(before,at+1)>=0)throw Error("unique API edit "+label);rows.push({label,offset:at,before,after});raw=raw.slice(0,at)+after+raw.slice(at+before.length);}
  edit("creation, add, sum, mul, relu, legacy matmul and ordinary first-order autograd","creation, add, sum, mul, relu, neg, legacy matmul and ordinary first-order autograd","declare finite neg surface");
  edit("_SPEC = "+JSON.stringify(U.identity(parentProfile)),"_SPEC = "+JSON.stringify(U.identity(profileRaw)),"complete new profile identity");
  const publicMethod='    def neg(self):\n        """Negate through native F32 operation6, preserving shape and zero signs."""\n        return self._live()._neg(self)\n\n';
  edit("    def matmul(self, other):",publicMethod+"    def matmul(self, other):","add Tensor.neg");
  edit("    def __matmul__(self, other):",'    def __neg__(self):\n        return self.neg()\n\n    def __matmul__(self, other):',"add unary negative operator");
  const method='    def _neg(self, value):\n        with self._lock:\n            self._check_open()\n            self._drain_locked()\n            self._require_tensor(value)\n            record, = self._exchange_locked([(3, 6, value._handle)])\n            result = self._adopt_locked(record)\n            try:\n                self._metadata_locked(result)\n                return result\n            except BaseException as primary:\n                try:\n                    result.close()\n                except BaseException as cleanup:\n                    primary.add_note("neg metadata failure cleanup: " + type(cleanup).__name__ + ": " + str(cleanup))\n                raise\n\n';
  edit("    def _matmul(self, left, right):",method+"    def _matmul(self, left, right):","add one native neg operation with owned-result cleanup");
  let inverse=raw;for(const row of [...rows].reverse()){if(inverse.slice(row.offset,row.offset+row.after.length)!==row.after)throw Error("API inverse");inverse=inverse.slice(0,row.offset)+row.before+inverse.slice(row.offset+row.after.length);}if(inverse!==parentAPI)throw Error("whole API inverse");
  return {API:raw,profile:profileRaw,complete_edits:rows,parent_API:U.identity(parentAPI),current_API:U.identity(raw),parent_profile:U.identity(parentProfile),current_profile:U.identity(profileRaw),whole_API_inverse:true,source_only:true};
}
