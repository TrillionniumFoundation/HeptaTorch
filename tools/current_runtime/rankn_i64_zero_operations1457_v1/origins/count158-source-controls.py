#!/usr/bin/env python3
"""Twenty complete HIA semantic source variants; identity/inverse checks only, no execution."""
from pathlib import Path
import hashlib,json,struct
MUTATIONS=json.loads(r'''[{"name":"dispatcher_opcode","function":"command","path":"after/command.hepta","before":"binary_opcode:u64 = const() {\"value\":158}","after":"binary_opcode:u64 = const() {\"value\":159}","count":1,"before_bytes":771,"before_sha256":"86799170adf05d1b4ca8249aaec2d3cd90afd7c4b9311922216bcf879965cf8a","after_bytes":771,"after_sha256":"d2debbd2306901c00799604a03a89d8cd75409a03448c2b32a067da371736c13"},{"name":"wire_version","function":"rankn_i64_count_nonzero_command","path":"added/rankn_i64_count_nonzero_command.hepta","before":"version_valid:bool = compare.eq(version,one)","after":"version_valid:bool = compare.ne(version,one)","count":1,"before_bytes":5871,"before_sha256":"86f18c9958c1770e7df0e6bab3e74880a338928a553dc01d663219c41a052000","after_bytes":5871,"after_sha256":"971e9f5c940a393b6b16a39239f3eecf6132840a5fa912e38de4700c0f62e461"},{"name":"action","function":"rankn_i64_count_nonzero_command","path":"added/rankn_i64_count_nonzero_command.hepta","before":"action_valid:bool = compare.eq(action,one)","after":"action_valid:bool = compare.ne(action,one)","count":1,"before_bytes":5871,"before_sha256":"86f18c9958c1770e7df0e6bab3e74880a338928a553dc01d663219c41a052000","after_bytes":5871,"after_sha256":"3b678fde776df58d0869eb81f24c593ce4b659bd213d4d1d4f2cdedbc6f45eb7"},{"name":"mode_and_empty_axis","function":"rankn_i64_count_nonzero_command","path":"added/rankn_i64_count_nonzero_command.hepta","before":"none_valid:bool = bool.and(mode_none,no_axes)","after":"none_valid:bool = bool.or(mode_none,no_axes)","count":1,"before_bytes":5871,"before_sha256":"86f18c9958c1770e7df0e6bab3e74880a338928a553dc01d663219c41a052000","after_bytes":5870,"after_sha256":"29830becd29161dcffa546d9f010bb1607bf28e2ec3b163f03c0dff4d9e65d05"},{"name":"reserved_word","function":"rankn_i64_count_nonzero_command","path":"added/rankn_i64_count_nonzero_command.hepta","before":"reserved_valid:bool = compare.eq(reserved,fi_zero)","after":"reserved_valid:bool = compare.ne(reserved,fi_zero)","count":1,"before_bytes":5871,"before_sha256":"86f18c9958c1770e7df0e6bab3e74880a338928a553dc01d663219c41a052000","after_bytes":5871,"after_sha256":"3c41f89108f34cfdea6e442b0f6b5a437b7b183d62af9281faa51343c987a1ad"},{"name":"axis_count_bound","function":"rankn_i64_count_nonzero_command","path":"added/rankn_i64_count_nonzero_command.hepta","before":"maximum:u64 = const() {\"value\":64}","after":"maximum:u64 = const() {\"value\":65}","count":1,"before_bytes":5871,"before_sha256":"86f18c9958c1770e7df0e6bab3e74880a338928a553dc01d663219c41a052000","after_bytes":5871,"after_sha256":"33adfaed9f471c85c36f1eeb54af4e8db0d64bf66bca04e2bf8c0d4242066ecf"},{"name":"zero_payload_offset","function":"rankn_i64_count_nonzero_command","path":"added/rankn_i64_count_nonzero_command.hepta","before":"absent_offset:bool = compare.eq(np_offset,np_zero)","after":"absent_offset:bool = compare.ne(np_offset,np_zero)","count":1,"before_bytes":5871,"before_sha256":"86f18c9958c1770e7df0e6bab3e74880a338928a553dc01d663219c41a052000","after_bytes":5871,"after_sha256":"da3b554d0834f4732cabf154141cbadbaad4f8f4f9848c1b80a9f5d568cddfb5"},{"name":"payload_floor","function":"rankn_i64_count_nonzero_command","path":"added/rankn_i64_count_nonzero_command.hepta","before":"call(pa_r,pa_offset,length,pa_floor) {\"function\":\"rankn_wire_range\"}","after":"call(pa_r,pa_offset,length,pa_offset) {\"function\":\"rankn_wire_range\"}","count":1,"before_bytes":5871,"before_sha256":"86f18c9958c1770e7df0e6bab3e74880a338928a553dc01d663219c41a052000","after_bytes":5872,"after_sha256":"5a4b96af9b8da7278d42f296580327ffdc61e7464b103c88fc4bbf2484c6d948"},{"name":"I64_noAD_admission","function":"rankn_i64_count_nonzero_command","path":"added/rankn_i64_count_nonzero_command.hepta","before":"dtype_valid:bool = compare.ne(admitted,ad_zero)","after":"dtype_valid:bool = compare.eq(admitted,ad_zero)","count":1,"before_bytes":5871,"before_sha256":"86f18c9958c1770e7df0e6bab3e74880a338928a553dc01d663219c41a052000","after_bytes":5871,"after_sha256":"c20bdb3414502919f14f55024bf10b3e15be639142668a984f7ff51fa0de4dc3"},{"name":"complete_axes","function":"rankn_i64_count_nonzero_command","path":"added/rankn_i64_count_nonzero_command.hepta","before":"call(ma_r,ma_s,rank,ma_offset,ma_count) {\"function\":\"rankn_i64_dims_mask\"}","after":"call(ma_r,ma_s,rank,ma_offset,ma_mode) {\"function\":\"rankn_i64_dims_mask\"}","count":1,"before_bytes":5871,"before_sha256":"86f18c9958c1770e7df0e6bab3e74880a338928a553dc01d663219c41a052000","after_bytes":5870,"after_sha256":"a7c68f74241866fa1615e0f40b3d7f65c1912a6f16ba2634b733ecd5553d2c7f"},{"name":"response_tag","function":"rankn_i64_count_nonzero_emit_response","path":"added/rankn_i64_count_nonzero_emit_response.hepta","before":"v6:u64 = const() {\"value\":158}","after":"v6:u64 = const() {\"value\":157}","count":1,"before_bytes":892,"before_sha256":"d2b6d9903c2bef0036ec3ad46575e31e43760b74391b640b4e81dc980384fdc7","after_bytes":892,"after_sha256":"b4c4a6f61c66558239ffb5e4af6f54cbead952f0a615e2c034ebb36ed6a0f73c"},{"name":"new_result_ownership","function":"rankn_i64_count_nonzero_command","path":"added/rankn_i64_count_nonzero_command.hepta","before":"call(rd_s,result_node,rd_startnode) {\"function\":\"rankn_created_result\"}","after":"call(rd_s,rd_source,rd_startnode) {\"function\":\"rankn_created_result\"}","count":1,"before_bytes":5871,"before_sha256":"86f18c9958c1770e7df0e6bab3e74880a338928a553dc01d663219c41a052000","after_bytes":5869,"after_sha256":"d5a3e97c46cb71387562c55a8aa28223e957c2c68e07f1944281be24e47a8399"},{"name":"output_dtype","function":"rankn_i64_count_nonzero_tensor","path":"added/rankn_i64_count_nonzero_tensor.hepta","before":"dtype:u64 = const() {\"value\":2}","after":"dtype:u64 = const() {\"value\":4}","count":1,"before_bytes":5174,"before_sha256":"1f47fce1289363d2aa7c289df4437997f46626a63d645e168e37c90f8ab5f74f","after_bytes":5174,"after_sha256":"2119134075c1273a68b7c6a0752bc3ac48edc4684c9925e2bdcd80a385d8beb9"},{"name":"direct_count_not_value_copy","function":"rankn_i64_count_nonzero_tensor","path":"added/rankn_i64_count_nonzero_tensor.hepta","before":"{\"function\":\"rankn_i64_count_nonzero_fill\"}","after":"{\"function\":\"rankn_i64_dims_fill\"}","count":1,"before_bytes":5174,"before_sha256":"1f47fce1289363d2aa7c289df4437997f46626a63d645e168e37c90f8ab5f74f","after_bytes":5165,"after_sha256":"fcbfbd932a5129140c91dcd629f359ca5f01bfeaa1bfa505682165e0f9e3f380"},{"name":"private_action_guard","function":"rankn_i64_count_nonzero_fill","path":"added/rankn_i64_count_nonzero_fill.hepta","before":"action_ok:bool = compare.eq(action,one)","after":"action_ok:bool = compare.ne(action,one)","count":1,"before_bytes":12622,"before_sha256":"05194ec85b78520e4984e565f2774d2da4e844f13f931b993548b26f64ae4f5e","after_bytes":12622,"after_sha256":"388d18ba86c82dd9e0002c94d8167beea0036fc55ccdb2ca3edb48a32ad58ae7"},{"name":"canonical_output","function":"rankn_i64_count_nonzero_fill","path":"added/rankn_i64_count_nonzero_fill.hepta","before":"canonical:bool = compare.eq(stride,od_step)","after":"canonical:bool = compare.ne(stride,od_step)","count":1,"before_bytes":12622,"before_sha256":"05194ec85b78520e4984e565f2774d2da4e844f13f931b993548b26f64ae4f5e","after_bytes":12622,"after_sha256":"dbe536444d013a1fd8474c117f036c024c3f510e4d3f0dbdc288f8fc2f9d2bba"},{"name":"independent_Storage","function":"rankn_i64_count_nonzero_fill","path":"added/rankn_i64_count_nonzero_fill.hepta","before":"independent:bool = compare.ne(source_storage,output_storage)","after":"independent:bool = compare.eq(source_storage,output_storage)","count":1,"before_bytes":12622,"before_sha256":"05194ec85b78520e4984e565f2774d2da4e844f13f931b993548b26f64ae4f5e","after_bytes":12622,"after_sha256":"27839f514ceb4b1051f5736d3ca3cb369ab324c4f7b380d498cfe055a4b1fabe"},{"name":"nonzero_predicate","function":"rankn_i64_count_nonzero_fill","path":"added/rankn_i64_count_nonzero_fill.hepta","before":"nonzero:bool = compare.ne(word,ac_zero)","after":"nonzero:bool = compare.eq(word,ac_zero)","count":1,"before_bytes":12622,"before_sha256":"05194ec85b78520e4984e565f2774d2da4e844f13f931b993548b26f64ae4f5e","after_bytes":12622,"after_sha256":"f317ff6e665a71eb8f38c210fd76006612f52d3f22c7052a12fbcf6124e46d2d"},{"name":"boolean_increment","function":"rankn_i64_count_nonzero_fill","path":"added/rankn_i64_count_nonzero_fill.hepta","before":"increment:u64 = select(nonzero,ac_one,ac_zero)","after":"increment:u64 = select(nonzero,word,ac_zero)","count":1,"before_bytes":12622,"before_sha256":"05194ec85b78520e4984e565f2774d2da4e844f13f931b993548b26f64ae4f5e","after_bytes":12620,"after_sha256":"579414c26689f4464041044b4baabd2ad4412382643d4d07bc898c4b70740087"},{"name":"zero_initialized_reduction","function":"rankn_i64_count_nonzero_fill","path":"added/rankn_i64_count_nonzero_fill.hepta","before":"zs_zero:u64 = const() {\"value\":0}","after":"zs_zero:u64 = const() {\"value\":1}","count":1,"before_bytes":12622,"before_sha256":"05194ec85b78520e4984e565f2774d2da4e844f13f931b993548b26f64ae4f5e","after_bytes":12622,"after_sha256":"4daffa78814e7e95a8579ba8fbe910ae18bb46b5bfd85734b706e919fe229738"}]''')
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
 need(set(original)==expected_names and len(original)==1451,"complete baseline function set")
 expected={name:dict(bytes=len(body),sha256=sha(body))for name,body in original.items()}
 def manifest_identity(raw):
  functions=project.functions(raw)
  need(set(functions)==set(expected),"complete function names")
  need(all(len(functions[name])==row["bytes"]and sha(functions[name])==row["sha256"]for name,row in expected.items()),"complete function manifest identity")
  need(len(raw)==4735518 and sha(raw)==project.CONFIG["source_sha256"],"whole candidate source identity")
  return True
 need(project._recover(candidate,inputs)==inputs[project.PARENT],"positive entire1445 inverse")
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
  parsed=builder.parse_source(altered);need(parsed["functions"]==1451,"actual fixed parser complete mutated source")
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
 need(len(outcomes)==20 and sum(len(x["refusals"])for x in outcomes)==40,"original20/40 source denominator")
 report=dict(schema="heptatorch.count158.source-semantic-controls.v1",status="PASS_20_COMPLETE_SOURCE_VARIANTS_40_IDENTITY_REFUSALS",variants=20,refusals=40,positive_controls=2,functions=1451,complete_parent_functions=1445,outcomes=outcomes,mutant_native_execution=False,mutant_HIA_execution=False,numerical_qualification_transferred=False)
 dump(out/"report.json",report)
 return report
