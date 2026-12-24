import hashlib,json,re
TARGET="dtype_original_clone";CANON="native_f32_silu_inplace_save_v1";GET_OLD="r43_local_getw_scan3920v1_19";GET_NEW="r43_local_getw_silu_inplace_f32_forward_v1";CALLER="f64mmad2806_previous_clone"
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def clone_transform(D):
 assert set(D)=={TARGET,CANON,GET_OLD,GET_NEW,CALLER}
 old=D[TARGET];canonical=D[CANON];a=D[GET_OLD];b=D[GET_NEW];caller=D[CALLER]
 assert a.count(("fn "+GET_OLD+"(").encode())==1
 assert a.replace(("fn "+GET_OLD+"(").encode(),("fn "+GET_NEW+"(").encode(),1)==b
 mapped=old.replace(("fn "+TARGET+"(").encode(),("fn "+CANON+"(").encode(),1).replace(('{"function":"'+GET_OLD+'"}').encode(),('{"function":"'+GET_NEW+'"}').encode())
 assert mapped==canonical
 exact_caller=b'fn f64mmad2806_previous_clone(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:mutbuf,v1:u64)\n  v2:u64 = call(v0,v1) {"function":"valid"}\n  v3:u64 = const() {"value":0}\n  v4:bool = compare.eq(v2,v3)\n  branch v4 b1(v0) b2(v0,v1)\nblock b1(v5:mutbuf)\n  v9:u64 = const() {"value":0}\n  ret(v9)\nblock b2(v7:mutbuf,v8:u64)\n  v10:u64 = call(v7,v8) {"function":"tensor_dtype"}\n  v11:u64 = const() {"value":0}\n  v12:bool = compare.eq(v10,v11)\n  branch v12 b3(v7,v8) b4(v7,v8)\nblock b3(v13:mutbuf,v14:u64)\n  v17:u64 = call(v13,v14) {"function":"dtype_original_clone"}\n  ret(v17)\nblock b4(v15:mutbuf,v16:u64)\n  v18:u64 = call(v15,v16) {"function":"typed_clone"}\n  ret(v18)\nend\n'
 assert caller==exact_caller
 first=old.split(b"\n",1)[0]+b"\n"
 new=first+b'block b0(v0:mutbuf,v1:u64)\n  delegated:u64 = call(v0,v1) {"function":"native_f32_silu_inplace_save_v1"}\n  ret(delegated)\nend\n'
 assert first==canonical.split(b"\n",1)[0].replace(("fn "+CANON+"(").encode(),("fn "+TARGET+"(").encode())+b"\n"
 inverse=canonical.replace(("fn "+CANON+"(").encode(),("fn "+TARGET+"(").encode(),1).replace(('{"function":"'+GET_NEW+'"}').encode(),('{"function":"'+GET_OLD+'"}').encode())
 assert inverse==old
 proof=dict(status="PASS_COMPLETE_F32_ONLY_CLONE_WHOLE_DELEGATE_AND_GETW_BODY_INVERSE",before=pin(old),after=pin(new),canonical=pin(canonical),complete_getw_before=pin(a),complete_getw_canonical=pin(b),complete_dtype_caller=pin(caller),unique_caller_required=CALLER,F32_dominating_condition="valid!=0 and tensor_dtype==0; unchanged other branch calls typed_clone",non_target_dispatcher_whole_unchanged=True,old_function_header_whole_unchanged=True,whole_canonical_name_and_getw_call_only_inverse=True,getw_body_function_name_only_inverse=True,all_integer_read_write_trap_FP_calls_order_and_CFG_preserved=True,opaque_whole_canonical_body=canonical.decode(),complete_alias_before=a.decode(),complete_alias_after=b.decode(),complete_caller=caller.decode(),behavior_qualified=False,no_native_or_Torch_executed=True)
 return {TARGET:new},{},proof
