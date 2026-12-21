function deriveScalarBroadcastRuntime(I,U,G){
 const checks=[],edits=[];function need(x,label){checks.push({label,pass:!!x});if(!x)throw Error(label);}
 const id=raw=>({blob_sha:G(raw,U),...U.identity(raw)});
 need(JSON.stringify(id(I.before))===JSON.stringify(I.before_identity),"complete public before identity");
 let after=I.before;
 function edit(before,replacement,label){
  const at=after.indexOf(before);need(at>=0&&after.indexOf(before,at+before.length)<0,label+": unique");
  edits.push({label,offset:at,before,after:replacement});
  after=after.slice(0,at)+replacement+after.slice(at+before.length);
 }
 const marker='_MSE_REDUCTIONS_COMPONENT = {"bytes":190322,"sha256":"16e36a344b04e536e30e1634767669c7a55e803863446177b72cff875613b039"}\n';
 edit(marker,marker+"_MSE_SCALAR_BROADCAST_COMPONENT = "+JSON.stringify({bytes:I.component.bytes,sha256:I.component.sha256})+"\n","exact new functional component pin");
 edit('    def _mse_reduction(self, value, target, reduction):\n',I.helper+'    def _mse_reduction(self, value, target, reduction):\n',"scalar-only geometry/profile/warning helper");
 edit('            wire_mode = {"none": 0, "sum": 2}[reduction]\n',
      '            mse_shape, mse_count, scalar_broadcast = self._mse_scalar_geometry(left, right)\n            wire_mode = {"none": 0, "sum": 2}[reduction]\n',"none/sum guarded geometry before native exchange");
 edit('                shape = left["shape"] if reduction == "none" else ()\n                count = left["numel"] if reduction == "none" else 1\n',
      '                shape = mse_shape if reduction == "none" else ()\n                count = mse_count if reduction == "none" else 1\n',"none result geometry uses scalar broadcast target");
 edit('                    and left["shape"] == right["shape"]\n                    and left["numel"] == right["numel"],\n                    "native F64 MSE binds both complete same-shape operands")\n',
      '                    and ((left["shape"] == right["shape"]\n                          and left["numel"] == right["numel"])\n                         or (scalar_broadcast and\n                             ((not left["shape"]) or (not right["shape"])))),\n                    "native F64 MSE binds exact-shape or admitted scalar-broadcast operands")\n',"none/sum complete operand domain postcondition");
 edit('                        "F64 MSE requires this image\'s exact admitted sum profile")\n            record, = self._exchange_locked([(16, value._handle, target._handle)])\n',
      '                        "F64 MSE requires this image\'s exact admitted sum profile")\n                unused_shape, unused_count, scalar_broadcast = self._mse_scalar_geometry(left, right)\n            record, = self._exchange_locked([(16, value._handle, target._handle)])\n',"mean guarded scalar geometry leaves F32 branch untouched");
 edit('                        and left["shape"] == right["shape"]\n                        and left["numel"] == right["numel"],\n                        "native F64 MSE binds both complete same-shape operands")\n',
      '                        and ((left["shape"] == right["shape"]\n                              and left["numel"] == right["numel"])\n                             or (scalar_broadcast and\n                                 ((not left["shape"]) or (not right["shape"])))),\n                        "native F64 MSE binds exact-shape or admitted scalar-broadcast operands")\n',"mean complete operand domain postcondition");
 let inverse=after;
 for(const e of edits.slice().reverse()){need(inverse.slice(e.offset,e.offset+e.after.length)===e.after,e.label+": exact reverse boundary");inverse=inverse.slice(0,e.offset)+e.before+inverse.slice(e.offset+e.after.length);}
 need(inverse===I.before,"whole immutable parent restored");
 need(after.includes('_SPEC = {"bytes":17622,"sha256":"241e776e82eb6ed032f8910d2825f3fbc5ecd58660270f918caecbfeab76c5a2"}'),"inherited immutable loader remains explicitly pending integration");
 for(const preserved of [
  'record, = self._exchange_locked([(16, value._handle, target._handle)])',
  '(60121, 1, 1, value._handle, target._handle, wire_mode, 0, 0)',
  'self._postcondition(left_after == left and right_after == right,',
  'result._training_f64_graph = expected_grad',
  'primary.add_note("MSE wrapper cleanup also failed: " + repr(cleanup))',
  'primary.add_note("MSE reduction wrapper cleanup also failed: " + repr(cleanup))'
 ])need(after.split(preserved).length===I.before.split(preserved).length,"preserved occurrence "+preserved);
 const section=/^    (?:def |@)|^class |^def /gm;
 function sections(raw){const matches=[...raw.matchAll(section)];return matches.map((m,i)=>({start:m.index,text:raw.slice(m.index,i+1<matches.length?matches[i+1].index:raw.length)}));}
 const beforeSections=sections(I.before),afterSections=sections(after),changed=[];
 for(const s of beforeSections){
  const header=s.text.split("\n")[0],candidates=afterSections.filter(t=>t.text.split("\n")[0]===header);
  if(candidates.length===1&&s.text!==candidates[0].text)changed.push(header);
 }
 return {schema:"heptatorch.f64-mse-scalar-broadcast.public-component.v1",status:"CANDIDATE_NOT_INSTALLABLE_PENDING_NEW_IMAGE_BINDINGS",before_identity:I.before_identity,after_identity:id(after),before:I.before,after,edits,checks,changed_section_headers:changed,new_method:"Runtime._mse_scalar_geometry",
  image_integration:{source_publication:null,candidate_source:null,source_contract:null,native_contract:null,source_spec:null,installation:null,actual_native_qualification:null,old_image_qualification_transferred:false,inherited_loader_is_parent_beforeimage:true,new_broadcast_guard_cannot_pass_under_unchanged_parent_spec:true},
  preserved:{nn_module:I.nn,public_opcodes:[16,60121],same_Owner:true,F32_mean_body:true,complete_source_metadata:true,independent_Storage_and_zero_Version:true,poison_and_primary_cleanup:true},
  required_profile:{schema:"heptatorch.f64-mse.scalar-broadcast-profile.v1",source:null,function_component:{bytes:I.component.bytes,sha256:I.component.sha256},profile_id:"x86-avx2-f64-mse-scalar-broadcast-ilp4-serial-v1",effective_sum_lanes:4,reference_threads:1,dtype_code:4,dtype_width:8,ranks:[0,1,2,3,4],contiguous:true,max_numel:16777216,opcodes:{mean:16,none_sum:60121},node_kind:63292,node_modes:{mean:0,none:1,sum:2},scalar_gradient:"direct-expanded-MSE-gradient-then-fixed-sum",public_wire_lane_argument:false},
  warning:{category:"UserWarning",message:"exact fixed Torch functional.mse_loss differing-size warning",native_warning_scope:"only newly admitted unequal scalar pairs",source:I.functional},
  qualification:false,CPython_executed:false,native_executed:false};
}
