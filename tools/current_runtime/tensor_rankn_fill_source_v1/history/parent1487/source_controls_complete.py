#!/usr/bin/env python3
"""Inactive where1487 promotion source-identity controls; full parser diagnostics, no semantic mutant execution."""
from pathlib import Path
import hashlib,json,struct
MUTATIONS=json.loads(r'''[{"name":"promotion-dispatch-disabled","function":"rankn_where_tensor","path":"after/rankn_where_tensor.hepta","before":"  branch v12 allocate(same_dtype_s,same_dtype_condition,same_dtype_self,same_dtype_other,same_dtype_encoded_dtype) promote_dtype(same_dtype_s,same_dtype_condition,same_dtype_self,same_dtype_other)\n","after":"  branch v12 allocate(same_dtype_s,same_dtype_condition,same_dtype_self,same_dtype_other,same_dtype_encoded_dtype) shape_error(same_dtype_s)\n","count":1,"before_bytes":11315,"before_sha256":"e818903902ed19ee2009d724f4d97cadbf291ecbebbb22487e93a5aa985a42a9","after_bytes":11259,"after_sha256":"93100a12d84aa8cf3346b61a88d522db648b015d736177266d0b56767e9abfba"},{"name":"self-dtype-context-lost","function":"rankn_where_tensor","path":"after/rankn_where_tensor.hepta","before":"  v53:u64 = call(context_s,context_self) {\"function\":\"tensor_dtype\"}\n","after":"  v53:u64 = const() {\"value\":0}\n","count":1,"before_bytes":11315,"before_sha256":"e818903902ed19ee2009d724f4d97cadbf291ecbebbb22487e93a5aa985a42a9","after_bytes":11278,"after_sha256":"a5a27c7932cbb63213cf9dd6908e67dfefc1ecf1c6b078dd0264b36167a5bc77"},{"name":"other-dtype-context-lost","function":"rankn_where_tensor","path":"after/rankn_where_tensor.hepta","before":"  v60:u64 = call(context_s,context_other) {\"function\":\"tensor_dtype\"}\n","after":"  v60:u64 = const() {\"value\":0}\n","count":1,"before_bytes":11315,"before_sha256":"e818903902ed19ee2009d724f4d97cadbf291ecbebbb22487e93a5aa985a42a9","after_bytes":11277,"after_sha256":"9f346188e4c00708c218cbe7321363b60f5c4d92b61d82f5ed2fc741bbf279d8"},{"name":"self-cache-output-width","function":"rankn_where_tensor","path":"after/rankn_where_tensor.hepta","before":"  v121:u64 = const() {\"value\":56}\n","after":"  v121:u64 = const() {\"value\":16}\n","count":1,"before_bytes":11315,"before_sha256":"e818903902ed19ee2009d724f4d97cadbf291ecbebbb22487e93a5aa985a42a9","after_bytes":11315,"after_sha256":"06509c653d707909c2621911dae1fa484ef00bccb248d95b286c816788a25a63"},{"name":"other-cache-output-width","function":"rankn_where_tensor","path":"after/rankn_where_tensor.hepta","before":"  v131:u64 = const() {\"value\":176}\n","after":"  v131:u64 = const() {\"value\":16}\n","count":1,"before_bytes":11315,"before_sha256":"e818903902ed19ee2009d724f4d97cadbf291ecbebbb22487e93a5aa985a42a9","after_bytes":11314,"after_sha256":"a126a60d2ec929fc153fd1d0c70796ae042f55063e1412c0b123f179ca516a8b"},{"name":"selected-address-output-width","function":"rankn_where_fill","path":"after/rankn_where_fill.hepta","before":"  v65:u64 = int.mul.wrap(v64,source_width)\n","after":"  v65:u64 = int.mul.wrap(v64,v59)\n","count":1,"before_bytes":5761,"before_sha256":"0fecaea44fc7df5399fab9b3df042f5eeab4b6f8671b9ac288801049e3d38a81","after_bytes":5752,"after_sha256":"1063a62ad0f1c2be157dcc61f2e96a45119d641835b28f40f977ece64aaf5a32"},{"name":"selected-load-output-width","function":"rankn_where_fill","path":"after/rankn_where_fill.hepta","before":"  source_word:u64 = call(load_s,v66,source_width) {\"function\":\"typed_load\"}\n","after":"  source_word:u64 = call(load_s,v66,v59) {\"function\":\"typed_load\"}\n","count":1,"before_bytes":5761,"before_sha256":"0fecaea44fc7df5399fab9b3df042f5eeab4b6f8671b9ac288801049e3d38a81","after_bytes":5752,"after_sha256":"b7fe7a12dd0356fd8aca38aa036afd8d4e8d778d6068bb082878e499e85c7a2a"},{"name":"selected-conversion-bypassed","function":"rankn_where_fill","path":"after/rankn_where_fill.hepta","before":"  v67:u64 = call(source_word,source_dtype,target_dtype,unused_half_nan) {\"function\":\"half_mul_cast\"}\n","after":"  v67:u64 = int.add.wrap(source_word,unused_half_nan)\n","count":1,"before_bytes":5761,"before_sha256":"0fecaea44fc7df5399fab9b3df042f5eeab4b6f8671b9ac288801049e3d38a81","after_bytes":5714,"after_sha256":"daf1a8460f1b3cbcedae65f0359897a6ef46b8cf6d63d729717dfd55fb55270d"},{"name":"weak-scalar-result-guard-disabled","function":"rankn_where_promoted_dtype","path":"added/rankn_where_promoted_dtype.hepta","before":"  w_exact:bool = compare.eq(w_result,w_target)\n","after":"  w_exact:bool = compare.eq(w_target,w_target)\n","count":1,"before_bytes":3725,"before_sha256":"5b3eb428c8dff61ff4ca8f6f76aad17d3633e80bf659edd164d7a6c1ab458d2d","after_bytes":3725,"after_sha256":"50530c53e1bd95909446e3f5f45126aeb77314a9cf8a9ee0d61e13eb1f8c3e59"},{"name":"integer-pair-guard-disabled","function":"rankn_where_promoted_dtype","path":"added/rankn_where_promoted_dtype.hepta","before":"  branch i_pair choose(i_s,i_left,i_right,i_left_dtype,i_target) rejected()\n","after":"  branch i_left_f32 choose(i_s,i_left,i_right,i_left_dtype,i_target) rejected()\n","count":1,"before_bytes":3725,"before_sha256":"5b3eb428c8dff61ff4ca8f6f76aad17d3633e80bf659edd164d7a6c1ab458d2d","after_bytes":3729,"after_sha256":"27575e0169b5d6c0883dbce46bf4bc1fbc9fe90b9f19dd12e8a04a6d63970854"},{"name":"converted-nonempty-reversed","function":"rankn_where_promoted_dtype","path":"added/rankn_where_promoted_dtype.hepta","before":"  ch_nonempty:bool = compare.ne(ch_count,ch_zero)\n","after":"  ch_nonempty:bool = compare.eq(ch_count,ch_zero)\n","count":1,"before_bytes":3725,"before_sha256":"5b3eb428c8dff61ff4ca8f6f76aad17d3633e80bf659edd164d7a6c1ab458d2d","after_bytes":3725,"after_sha256":"7894f35816f2a0838e3c9381374e22e4200e211c37f5d3f3636aca1f130b6bda"},{"name":"converted-dense-guard-disabled","function":"rankn_where_promoted_dtype","path":"added/rankn_where_promoted_dtype.hepta","before":"  de_valid:bool = compare.eq(de_dense,de_one)\n","after":"  de_valid:bool = compare.eq(de_dense,de_dense)\n","count":1,"before_bytes":3725,"before_sha256":"5b3eb428c8dff61ff4ca8f6f76aad17d3633e80bf659edd164d7a6c1ab458d2d","after_bytes":3727,"after_sha256":"a69a42090d587183d94557e2dcf72e8bd200fe26dee0d0ca051f836c17be79df"},{"name":"converted-stride-bound-disabled","function":"rankn_where_promoted_dtype","path":"added/rankn_where_promoted_dtype.hepta","before":"  st_limit:u64 = const() {\"value\":1152921504606846975}\n","after":"  st_limit:u64 = const() {\"value\":18446744073709551615}\n","count":1,"before_bytes":3725,"before_sha256":"5b3eb428c8dff61ff4ca8f6f76aad17d3633e80bf659edd164d7a6c1ab458d2d","after_bytes":3726,"after_sha256":"5cdcce0fb4c595e396c497d247b5a4adad2d46e48fc4ad0427a14c8b5365037c"},{"name":"encoded-result-dtype-lost","function":"rankn_where_promoted_dtype","path":"added/rankn_where_promoted_dtype.hepta","before":"  ac_one:u64 = const() {\"value\":1}\n","after":"  ac_one:u64 = const() {\"value\":0}\n","count":1,"before_bytes":3725,"before_sha256":"5b3eb428c8dff61ff4ca8f6f76aad17d3633e80bf659edd164d7a6c1ab458d2d","after_bytes":3725,"after_sha256":"8e93587507df3a7286f90044dc06630c468fe49effedd6399e99b771eac41f8c"},{"name":"integer-double-rounding-route","function":"integer_i64_to_f32","path":"origins/integer_i64_to_f32.hepta","before":"fn integer_i64_to_f32(v0:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:u64)\n  v1:u64 = const() {\"value\":63}\n  v2:u64 = int.shr.checked(v0,v1)\n  v3:u64 = const() {\"value\":31}\n  v4:u64 = int.shl.checked(v2,v3)\n  v5:u64 = const() {\"value\":0}\n  v6:bool = compare.ne(v4,v5)\n  v7:u64 = int.sub.wrap(v5,v0)\n  v8:u64 = select(v6,v7,v0)\n  v9:bool = compare.eq(v8,v5)\n  branch v9 b1() b2(v4,v8)\nblock b1()\n  v16:u64 = const() {\"value\":0}\n  ret(v16)\nblock b2(v14:u64,v15:u64)\n  v17:u64 = const() {\"value\":0}\n  jump b3(v14,v15,v17,v15)\nblock b3(v19:u64,v20:u64,v21:u64,v22:u64)\n  v23:u64 = const() {\"value\":1}\n  v24:bool = compare.gt(v22,v23)\n  branch v24 b4(v19,v20,v21,v22) b5(v19,v20,v21)\nblock b4(v26:u64,v27:u64,v28:u64,v29:u64)\n  v35:u64 = const() {\"value\":1}\n  v36:u64 = int.shr.checked(v29,v35)\n  v37:u64 = int.add.wrap(v28,v35)\n  jump b3(v26,v27,v37,v36)\nblock b5(v31:u64,v32:u64,v33:u64)\n  v38:u64 = const() {\"value\":23}\n  v39:bool = compare.le(v33,v38)\n  branch v39 b6(v31,v32,v33) b7(v31,v32,v33)\nblock b6(v41:u64,v42:u64,v43:u64)\n  v50:u64 = const() {\"value\":23}\n  v51:u64 = int.sub.wrap(v50,v43)\n  v52:u64 = int.shl.checked(v42,v51)\n  jump b11(v41,v43,v52)\nblock b7(v46:u64,v47:u64,v48:u64)\n  v53:u64 = const() {\"value\":23}\n  v54:u64 = int.sub.wrap(v48,v53)\n  v55:u64 = int.shr.checked(v47,v54)\n  v56:u64 = const() {\"value\":1}\n  v57:u64 = int.shl.checked(v56,v54)\n  v58:u64 = int.sub.wrap(v57,v56)\n  v59:u64 = bit.and(v47,v58)\n  v60:u64 = int.sub.wrap(v54,v56)\n  v61:u64 = int.shl.checked(v56,v60)\n  v62:bool = compare.gt(v59,v61)\n  v63:bool = compare.eq(v59,v61)\n  v64:u64 = bit.and(v55,v56)\n  v65:u64 = const() {\"value\":0}\n  v66:bool = compare.ne(v64,v65)\n  v67:bool = bool.and(v63,v66)\n  v68:bool = bool.or(v62,v67)\n  v69:u64 = int.add.wrap(v55,v56)\n  v70:u64 = select(v68,v69,v55)\n  v71:u64 = const() {\"value\":16777216}\n  v72:bool = compare.eq(v70,v71)\n  branch v72 b8(v46,v48,v70) b11(v46,v48,v70)\nblock b8(v74:u64,v76:u64,v79:u64)\n  v91:u64 = const() {\"value\":1}\n  v92:u64 = int.shr.checked(v79,v91)\n  v93:u64 = int.add.wrap(v76,v91)\n  jump b11(v74,v93,v92)\nblock b11(v104:u64,v106:u64,v108:u64)\n  v109:u64 = const() {\"value\":127}\n  v110:u64 = int.add.wrap(v106,v109)\n  v111:u64 = const() {\"value\":23}\n  v112:u64 = int.shl.checked(v110,v111)\n  v113:u64 = bit.or(v104,v112)\n  v114:u64 = const() {\"value\":8388607}\n  v115:u64 = bit.and(v108,v114)\n  v116:u64 = bit.or(v113,v115)\n  ret(v116)\nend\n","after":"fn integer_i64_to_f32(v0:u64) -> (u64) effects(read,write,trap) entry(b0)\nblock b0(v0:u64)\n  double_word:u64 = call(v0) {\"function\":\"integer_i64_to_f64\"}\n  float_word:u64 = call(double_word) {\"function\":\"wrapped_f64_to_f32\"}\n  ret(float_word)\nend\n","count":1,"before_bytes":2414,"before_sha256":"18615702688c9f8d6f2a8a347696ecb003936696f45adffe73e687f83554350e","after_bytes":247,"after_sha256":"4d0da1f449d26e48de2d066e01b7373e7e1cb860660de048bea87622fc33df19"}]''')
def need(value,message):
 if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def diagnostic_encode(value):
 kind=type(value)
 if value is None:return ["none"]
 if kind is bool:return ["bool",value]
 if kind is int:return ["int",str(value)]
 if kind is float:return ["float",struct.pack(">d",value).hex()]
 if kind is str:return ["str",value]
 if kind is bytes:return ["bytes",value.hex()]
 if kind is bytearray:return ["bytearray",bytes(value).hex()]
 if kind in(list,tuple):return ["list"if kind is list else"tuple",[diagnostic_encode(x)for x in value]]
 if kind in(set,frozenset):
  items=[diagnostic_encode(x)for x in value]
  items.sort(key=lambda x:json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False))
  return ["set"if kind is set else"frozenset",items]
 if kind is dict:return ["dict",[[diagnostic_encode(k),diagnostic_encode(v)]for k,v in value.items()]]
 raise TypeError("unhandled actual parser diagnostic type "+kind.__name__)
def diagnostic_decode(value):
 need(type(value)is list and value and type(value[0])is str,"typed diagnostic record")
 tag=value[0]
 if tag=="none":
  need(len(value)==1,"none shape");return None
 need(len(value)==2,"typed diagnostic pair");data=value[1]
 if tag=="bool":need(type(data)is bool,"bool type");return data
 if tag=="int":
  need(type(data)is str,"int string");number=int(data);need(str(number)==data,"canonical integer");return number
 if tag=="float":
  need(type(data)is str and len(data)==16,"float64 exact bits");raw=bytes.fromhex(data);need(raw.hex()==data,"float hex");return struct.unpack(">d",raw)[0]
 if tag=="str":need(type(data)is str,"string type");return data
 if tag in("bytes","bytearray"):
  need(type(data)is str,"binary hex string");raw=bytes.fromhex(data);need(raw.hex()==data,"canonical binary hex");return raw if tag=="bytes"else bytearray(raw)
 if tag in("list","tuple","set","frozenset"):
  need(type(data)is list,"container array");items=[diagnostic_decode(x)for x in data]
  if tag=="list":return items
  if tag=="tuple":return tuple(items)
  result=set(items)if tag=="set"else frozenset(items);need(len(result)==len(items),"complete unique set items");return result
 if tag=="dict":
  need(type(data)is list,"mapping pairs");out={}
  for pair in data:
   need(type(pair)is list and len(pair)==2,"mapping entry")
   key=diagnostic_decode(pair[0]);need(key not in out,"no duplicate mapping key");out[key]=diagnostic_decode(pair[1])
  return out
 raise ValueError("unknown diagnostic tag")
def complete_diagnostic_roundtrip(original):
 encoded=diagnostic_encode(original)
 transported=json.loads(json.dumps(encoded,sort_keys=True,allow_nan=False))
 restored=diagnostic_decode(transported)
 need(type(restored)is type(original)and restored==original,"entire actual parser diagnostic equality")
 need(diagnostic_encode(restored)==encoded,"all nested types and complete values preserved")
 return encoded
def run(project,inputs,parent_proof,candidate,out,builder,write,dump):
 original=project.functions(candidate)
 expected_names=set(project.functions(inputs[project.PARENT]))|set(project.CONFIG["added"])
 need(set(original)==expected_names and len(original)==1487,"complete baseline function set")
 expected={name:dict(bytes=len(body),sha256=sha(body))for name,body in original.items()}
 def manifest_identity(raw):
  functions=project.functions(raw)
  need(set(functions)==set(expected),"complete function names")
  need(all(len(functions[name])==row["bytes"]and sha(functions[name])==row["sha256"]for name,row in expected.items()),"complete function manifest identity")
  need(len(raw)==4873464 and sha(raw)==project.CONFIG["source_sha256"],"whole candidate source identity")
  return True
 need(project._recover(candidate,inputs)==inputs[project.PARENT],"positive entire1486 inverse")
 need(manifest_identity(candidate),"positive whole function manifest")
 outcomes=[]
 for ordinal,item in enumerate(MUTATIONS):
  before=inputs[project.HERE/item["path"]]
  need(original[item["function"]]==before and len(before)==item["before_bytes"]and sha(before)==item["before_sha256"],"entire original mutation body")
  old=item["before"].encode();new=item["after"].encode()
  need(item["count"]==1 and before.count(old)==1 and old!=new,"one exact semantic edit")
  after=before.replace(old,new,1)
  need(len(after)==item["after_bytes"]and sha(after)==item["after_sha256"],"whole mutated function SHA")
  need(after.count(new)==1 and after.replace(new,old,1)==before,"full mutation body inverse")
  need(candidate.count(before)==1,"one complete function")
  altered=candidate.replace(before,after,1)
  need(altered!=candidate and altered.count(after)==1 and altered.replace(after,before,1)==candidate,"complete candidate inverse")
  parsed=builder.parse_source(altered);need(parsed["functions"]==1487,"actual fixed parser complete mutated source")
  encoded_parser=complete_diagnostic_roundtrip(parsed)
  rejected=[]
  for label,operation in(("entire_parent_inverse",lambda:project._recover(altered,inputs)),("complete_function_manifest",lambda:manifest_identity(altered))):
   try:operation()
   except ValueError as exc:rejected.append(dict(gate=label,error=str(exc)))
   else:raise ValueError("mutation accepted by "+label+": "+item["name"])
  need(len(rejected)==2,"two actual source refusals")
  directory=out/("%02d-%s"%(ordinal,item["name"]))
  write(directory/"before.hepta",before);write(directory/"after.hepta",after);write(directory/"aggregate.hepta",altered)
  row=dict(ordinal=ordinal,name=item["name"],function=item["function"],complete_before_sha256=sha(before),complete_after_sha256=sha(after),candidate_bytes=len(altered),candidate_sha256=sha(altered),whole_inverse=True,parser=encoded_parser,parser_encoding="typed-python-diagnostic.v1",parser_whole_roundtrip=True,refusals=rejected,native_executed=False,HIA_executed=False)
  dump(directory/"report.json",row);outcomes.append(row)
 need(len(outcomes)==15 and sum(len(x["refusals"])for x in outcomes)==30,"all15 own whole-body variants/30 identity refusals")
 report=dict(schema="heptatorch.where1487.source-identity-controls.v1",status="PASS_15_COMPLETE_SOURCE_VARIANTS_30_IDENTITY_REFUSALS",variants=15,refusals=30,positive_controls=2,functions=1487,complete_parent_functions=1486,outcomes=outcomes,mutant_native_execution=False,mutant_HIA_execution=False,numerical_qualification_transferred=False)
 dump(out/"report.json",report)
 return report
