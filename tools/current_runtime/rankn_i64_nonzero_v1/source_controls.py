#!/usr/bin/env python3
"""Twenty complete HIA semantic source variants; identity/inverse checks only, no execution."""
from pathlib import Path
import hashlib,json,struct
MUTATIONS=json.loads(r'''[{"name":"dispatcher_opcode","function":"command","path":"after/command.hepta","before":"binary_opcode:u64 = const() {\"value\":159}","after":"binary_opcode:u64 = const() {\"value\":158}","count":1,"before_bytes":759,"before_sha256":"ea2aae218b60fc3e87d893b4b5c192324197fc344b6c5a5f5bc13d0450260629","after_bytes":759,"after_sha256":"6f653c2e401e3459029d9ee00fec7342233ceb95f59f3ea418f597e2d3833091"},{"name":"wire_version","function":"rankn_i64_nonzero_command","path":"added/rankn_i64_nonzero_command.hepta","before":"version_valid:bool = compare.eq(version,one)","after":"version_valid:bool = compare.ne(version,one)","count":1,"before_bytes":3001,"before_sha256":"9a67ddf4edaf27e596355806cc75efa50177a01ee8a4f932c5337199bf5e4d98","after_bytes":3001,"after_sha256":"293684ac5da4dbc2af1c2ea24f35fa8ce29c4d57e7a6ad5b49ea25b958b8a155"},{"name":"action","function":"rankn_i64_nonzero_command","path":"added/rankn_i64_nonzero_command.hepta","before":"action_valid:bool = compare.eq(action,one)","after":"action_valid:bool = compare.ne(action,one)","count":1,"before_bytes":3001,"before_sha256":"9a67ddf4edaf27e596355806cc75efa50177a01ee8a4f932c5337199bf5e4d98","after_bytes":3001,"after_sha256":"59ac526c3029caa982fec410b74e55701217f9fa9747de469ce1df5710d5aaff"},{"name":"reserved_fields_union","function":"rankn_i64_nonzero_command","path":"added/rankn_i64_nonzero_command.hepta","before":"all_reserved:u64 = bit.or(reserved32,reserved_tail)","after":"all_reserved:u64 = bit.and(reserved32,reserved_tail)","count":1,"before_bytes":3001,"before_sha256":"9a67ddf4edaf27e596355806cc75efa50177a01ee8a4f932c5337199bf5e4d98","after_bytes":3002,"after_sha256":"b69df97ca641e3f0282eb2d4564ca69228bdd9c6205a352fad9cd212c179638d"},{"name":"reserved_fields_valid","function":"rankn_i64_nonzero_command","path":"added/rankn_i64_nonzero_command.hepta","before":"fields_valid:bool = compare.eq(all_reserved,fi_zero)","after":"fields_valid:bool = compare.ne(all_reserved,fi_zero)","count":1,"before_bytes":3001,"before_sha256":"9a67ddf4edaf27e596355806cc75efa50177a01ee8a4f932c5337199bf5e4d98","after_bytes":3001,"after_sha256":"2fecc4ea4665062ec3f56cee06842c085ad2f596ad15a46663962c0cff885596"},{"name":"I64_noAD_admission","function":"rankn_i64_nonzero_tensor","path":"added/rankn_i64_nonzero_tensor.hepta","before":"admission_valid:bool = compare.ne(admitted,start_zero)","after":"admission_valid:bool = compare.eq(admitted,start_zero)","count":1,"before_bytes":4177,"before_sha256":"4323d3bdae02dd20adde88d5ee5244c58ea9d64667394d943495d290c3f267db","after_bytes":4177,"after_sha256":"1942192a99911f6ccb832f1cc51e1036a18c1b29c11f0bd27560cdc49c89648b"},{"name":"rank64_bound","function":"rankn_i64_nonzero_tensor","path":"added/rankn_i64_nonzero_tensor.hepta","before":"rank_limit:u64 = const() {\"value\":64}","after":"rank_limit:u64 = const() {\"value\":65}","count":1,"before_bytes":4177,"before_sha256":"4323d3bdae02dd20adde88d5ee5244c58ea9d64667394d943495d290c3f267db","after_bytes":4177,"after_sha256":"1481e4fc8030fd30fec3edde43e12cfda3d444303a2851894eab838dffd66d96"},{"name":"complete_first_pass_read_error","function":"rankn_i64_nonzero_count","path":"added/rankn_i64_nonzero_count.hepta","before":"read_ok:bool = compare.eq(read_error,re_zero)","after":"read_ok:bool = compare.ne(read_error,re_zero)","count":1,"before_bytes":1593,"before_sha256":"7aaf1b5d62edd931f8163a992e1b56e35e1c3ddf9199e252b6c473d4989cc41a","after_bytes":1593,"after_sha256":"9b3cc99003bd82e655beb23dcf5a6328a344f60b969906820d2546df65f8b961"},{"name":"first_pass_nonzero_predicate","function":"rankn_i64_nonzero_count","path":"added/rankn_i64_nonzero_count.hepta","before":"nonzero:bool = compare.ne(ac_value,ac_zero)","after":"nonzero:bool = compare.eq(ac_value,ac_zero)","count":1,"before_bytes":1593,"before_sha256":"7aaf1b5d62edd931f8163a992e1b56e35e1c3ddf9199e252b6c473d4989cc41a","after_bytes":1593,"after_sha256":"d425cbf4dc29f6d27e8e817d66ae8dda89ab22d4e9be314736c17d1d98084efa"},{"name":"first_pass_boolean_increment","function":"rankn_i64_nonzero_count","path":"added/rankn_i64_nonzero_count.hepta","before":"increment:u64 = select(nonzero,ac_one,ac_zero)","after":"increment:u64 = select(nonzero,ac_value,ac_zero)","count":1,"before_bytes":1593,"before_sha256":"7aaf1b5d62edd931f8163a992e1b56e35e1c3ddf9199e252b6c473d4989cc41a","after_bytes":1595,"after_sha256":"abf1e2abeb53306e889dbb4c69f7f4840f6aad99613e68049af2762a1f1b8974"},{"name":"second_pass_nonzero_predicate","function":"rankn_i64_nonzero_fill","path":"added/rankn_i64_nonzero_fill.hepta","before":"nonzero:bool = compare.ne(ld_value,ld_zero)","after":"nonzero:bool = compare.eq(ld_value,ld_zero)","count":1,"before_bytes":5270,"before_sha256":"d352394b0526f0e86abf9c8aee98cc2e8f0b96456929bd3f4742fecff8b63f0a","after_bytes":5270,"after_sha256":"76b2ce80a093e68154dd0233bf4c34dde34ce0c215834f8438e3650dc05899b7"},{"name":"output_I64_dtype","function":"rankn_i64_nonzero_tensor","path":"added/rankn_i64_nonzero_tensor.hepta","before":"dtype:u64 = const() {\"value\":2}","after":"dtype:u64 = const() {\"value\":4}","count":1,"before_bytes":4177,"before_sha256":"4323d3bdae02dd20adde88d5ee5244c58ea9d64667394d943495d290c3f267db","after_bytes":4177,"after_sha256":"d2909535becd87cc10e79afb20b1c8c809f4e52540cfe1eda7e16e168876977d"},{"name":"column_major_row_stride","function":"rankn_i64_nonzero_tensor","path":"added/rankn_i64_nonzero_tensor.hepta","before":"sh_one:u64 = const() {\"value\":1}","after":"sh_one:u64 = const() {\"value\":0}","count":1,"before_bytes":4177,"before_sha256":"4323d3bdae02dd20adde88d5ee5244c58ea9d64667394d943495d290c3f267db","after_bytes":4177,"after_sha256":"74d9b8a903ab37f6ee9334c0fb4d7a3c6d29ea27cc68d9d2f754625f4eb00576"},{"name":"column_major_column_stride","function":"rankn_i64_nonzero_tensor","path":"added/rankn_i64_nonzero_tensor.hepta","before":"call(sh_s,second_stride,sh_nnz) {\"function\":\"putw\"}","after":"call(sh_s,second_stride,sh_rank) {\"function\":\"putw\"}","count":1,"before_bytes":4177,"before_sha256":"4323d3bdae02dd20adde88d5ee5244c58ea9d64667394d943495d290c3f267db","after_bytes":4178,"after_sha256":"ec121d8ddcf89b8ab261dc87298c3299bb52aefe3c3e8baddd80300423cb31e4"},{"name":"fresh_independent_storage","function":"rankn_i64_nonzero_tensor","path":"added/rankn_i64_nonzero_tensor.hepta","before":"call(de_s,dtype,de_rank,elements,elements,de_zero,de_geo,de_hold,de_zero) {\"function\":\"rankn_make_descriptor\"}","after":"call(de_s,dtype,de_rank,elements,elements,de_zero,de_geo,de_hold,de_source) {\"function\":\"rankn_make_descriptor\"}","count":1,"before_bytes":4177,"before_sha256":"4323d3bdae02dd20adde88d5ee5244c58ea9d64667394d943495d290c3f267db","after_bytes":4179,"after_sha256":"980d810b72e00e7cdba35bc57b1a0946d37af60d167b2bfa9f5641b5eec683fe"},{"name":"coordinate_remainder","function":"rankn_i64_nonzero_fill","path":"added/rankn_i64_nonzero_fill.hepta","before":"coordinate:u64 = int.rem.checked(st_linear,st_extent)","after":"coordinate:u64 = int.div.checked(st_linear,st_extent)","count":1,"before_bytes":5270,"before_sha256":"d352394b0526f0e86abf9c8aee98cc2e8f0b96456929bd3f4742fecff8b63f0a","after_bytes":5270,"after_sha256":"8d7a66b51b7f4fe9a6d55f8287e1f474f49d4effdd2f1616342689e0dd724551"},{"name":"stride_aware_logical_store","function":"rankn_i64_nonzero_fill","path":"added/rankn_i64_nonzero_fill.hepta","before":"call(st_s,st_output,output_index,coordinate) {\"function\":\"rankn_i64_default_store\"}","after":"call(st_s,st_output,st_axis,coordinate) {\"function\":\"rankn_i64_default_store\"}","count":1,"before_bytes":5270,"before_sha256":"d352394b0526f0e86abf9c8aee98cc2e8f0b96456929bd3f4742fecff8b63f0a","after_bytes":5265,"after_sha256":"020cff25bba9b87aec684aafd588f1e7ce05a3555016460edcd742dfc61092a7"},{"name":"exact_two_pass_count","function":"rankn_i64_nonzero_fill","path":"added/rankn_i64_nonzero_fill.hepta","before":"exact_count:bool = compare.eq(fi_nnz,fi_row)","after":"exact_count:bool = compare.ne(fi_nnz,fi_row)","count":1,"before_bytes":5270,"before_sha256":"d352394b0526f0e86abf9c8aee98cc2e8f0b96456929bd3f4742fecff8b63f0a","after_bytes":5270,"after_sha256":"f398a1a3b37c71c059cef04eea7bb2e701213ba34cbeaa190cfccc050384ea4a"},{"name":"new_result_ownership","function":"rankn_i64_nonzero_command","path":"added/rankn_i64_nonzero_command.hepta","before":"call(co_s,result_node,co_startnode) {\"function\":\"rankn_created_result\"}","after":"call(co_s,co_source,co_startnode) {\"function\":\"rankn_created_result\"}","count":1,"before_bytes":3001,"before_sha256":"9a67ddf4edaf27e596355806cc75efa50177a01ee8a4f932c5337199bf5e4d98","after_bytes":2999,"after_sha256":"23174b80e5a5b1a224be1cc77be35a581d816206c7847df14b131d9b1ab03033"},{"name":"response_tag","function":"rankn_i64_nonzero_emit_response","path":"added/rankn_i64_nonzero_emit_response.hepta","before":"v6:u64 = const() {\"value\":159}","after":"v6:u64 = const() {\"value\":158}","count":1,"before_bytes":886,"before_sha256":"f5a8891231e52e1e1fd18467fcfeb74455f5a7a79d4cb17c2a94691fc53a9202","after_bytes":886,"after_sha256":"e3b7cf69bde8dd4e7af6fe38b789990c91909f8aa250a9bfa68d5b7ae5df8793"}]''')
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
  need(len(raw)==4723265 and sha(raw)==project.CONFIG["source_sha256"],"whole candidate source identity")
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
 report=dict(schema="heptatorch.nonzero159.source-semantic-controls.v1",status="PASS_20_COMPLETE_SOURCE_VARIANTS_40_IDENTITY_REFUSALS",variants=20,refusals=40,positive_controls=2,functions=1451,complete_parent_functions=1445,outcomes=outcomes,mutant_native_execution=False,mutant_HIA_execution=False,numerical_qualification_transferred=False)
 dump(out/"report.json",report)
 return report
