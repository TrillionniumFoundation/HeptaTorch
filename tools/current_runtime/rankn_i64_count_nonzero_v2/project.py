#!/usr/bin/env python3
"""Complete count_nonzero158 composition and exact1445 inverse; source identity only."""
from pathlib import Path
import hashlib,json,re,stat,sys
HERE=Path(__file__).resolve().parent
PARENT_DIRECTORY=HERE.parent/"rankn_i64_dims_singleton_copy1445_v1"
CONFIG=json.loads(r'''{"parent_path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1445-draft-v1/source-v1/aggregate.hepta","parent_bytes":4707552,"parent_sha256":"a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08","parent_functions":1445,"parent_project_sha256":"558291721faf16e7a3624dd7f79f44bd96c4aa53406cd263cf456fde1d6d4707","parent_contract_sha256":"94a714904b340c4013b9b1e7246b6d30fe50632a9eb665db07f3de8b5afe8853","functions":1451,"source_bytes":4735518,"changed":["command"],"added":["rankn_i64_count_nonzero_command","rankn_i64_count_nonzero_emit_response","rankn_i64_count_nonzero_output_index","rankn_i64_count_nonzero_tensor","rankn_i64_count_nonzero_fill","rankn_i64_count_nonzero_previous_command"],"atoms":{"before/command.hepta":"edf6a2c77217382e41437ec7e6eac06ee9837d1f3a4dd7af4ad3e74cb0f2eba5","after/command.hepta":"86799170adf05d1b4ca8249aaec2d3cd90afd7c4b9311922216bcf879965cf8a","added/rankn_i64_count_nonzero_command.hepta":"86f18c9958c1770e7df0e6bab3e74880a338928a553dc01d663219c41a052000","added/rankn_i64_count_nonzero_emit_response.hepta":"d2b6d9903c2bef0036ec3ad46575e31e43760b74391b640b4e81dc980384fdc7","added/rankn_i64_count_nonzero_output_index.hepta":"26b086d669435d8a5a5901209d25ed18c07a2814f486a49228ae4a49be36d15d","added/rankn_i64_count_nonzero_tensor.hepta":"1f47fce1289363d2aa7c289df4437997f46626a63d645e168e37c90f8ab5f74f","added/rankn_i64_count_nonzero_fill.hepta":"05194ec85b78520e4984e565f2774d2da4e844f13f931b993548b26f64ae4f5e","added/rankn_i64_count_nonzero_previous_command.hepta":"cc565912d0eb2120d66c9a8021e243ee41978db644d1ff8f7f6e8a7ae408ecf3","origins/rankn_i64_count_nonzero_command.hepta":"4e7dfbfba6a7aba17cb085b4713832305a43a639f931530bc32f64cbde936a59","origins/rankn_i64_count_nonzero_emit_response.hepta":"9dca52a28175e84c1d36289b0af800c4c46873a48388b13835d7d258b1de7c54","origins/rankn_i64_count_nonzero_output_index.hepta":"4723e2ca7ab7d3f17bf69263e02c4e55ca85c34e0fc6f8accb49e29ef753ba3f","origins/rankn_i64_count_nonzero_tensor.hepta":"b735af9f85f573a96d1b927924022ea495736de1a78e8d9c8c7420583ea6bee5","whole-body-derivations.json":"b920b6f76570b1848f4e97b0a96c6136f1cceb3e1ef6ac357eafe9aa6e5a78ea","PROTOCOL.md":"fdf17a88ac9e3eea3b079d31027d5de06bd989b6730b6fb90c25fa0f3264e673","reference-binding.json":"7fc503b47ab44b7ac3071c401194e7b756faf6723a0e4091c4708ecac83a4f43","origins/inactive-PROTOCOL.md":"be5251c93618d23f9242bade0804ed754ed764a9b74757b28c2d0453f0cf3677","origins/inactive-project.py":"f0bec90e2ede985854c96bbd28830b83defc0cf617448e12a6faed3fc8087123"},"source_sha256":"fdc418d0e7954a421cbc15e4d47623148ad25affcfa93d91ec68bdb2ac962621"}''')
PARENT=Path(CONFIG["parent_path"])
PATTERN=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
def need(value,message):
 if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,pin=None):
 path=Path(path);before=path.lstat()
 need(stat.S_ISREG(before.st_mode)and before.st_nlink==1,"regular single-link source")
 raw=path.read_bytes();after=path.lstat()
 fields=lambda x:(x.st_dev,x.st_ino,x.st_size,x.st_mtime_ns,x.st_ctime_ns,x.st_mode)
 need(fields(before)==fields(after)and len(raw)==before.st_size,"stable complete source")
 need(pin is None or sha(raw)==pin,"full source SHA "+str(path));return raw
def functions(raw):
 matches=list(PATTERN.finditer(raw));result={m[1].decode():m[0]for m in matches}
 need(len(matches)==len(result)==len(re.findall(rb"^fn ",raw,re.M)),"complete unique function census");return result
def one(raw,before,after):
 need(before!=after and raw.count(before)==1,"one exact complete replacement");return raw.replace(before,after,1)
def _module(raw,path):
 name="rankn_count158_fixed1445_parent";module=type(sys)(name);module.__file__=str(path);sys.modules[name]=module
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__);return module
def _inputs(bind=None):
 captured={}
 def capture(path,pin=None):
  path=Path(path);raw=read(path,pin)
  if bind is not None:need(bind(path,pin)==raw,"caller whole source binding")
  need(path not in captured or captured[path]==raw,"one exact stable input")
  captured[path]=raw;return raw
 capture(Path(__file__))
 for name,pin in CONFIG["atoms"].items():capture(HERE/name,pin)
 binding=json.loads(captured[HERE/"reference-binding.json"])
 need(binding["cases"]==82274 and binding["geometries"]==1494 and binding["successes"]==55382 and binding["rejections"]==26892 and binding["native_qualification_transferred"]is False and binding["full_upstream_contract_qualified"]is False,"fixed reference scope")
 for role in("reference_contract","reference_report","reference_authority","census_report","census_authority","census_controller","upstream_source"):
  item=binding[role];need(len(capture(item["path"],item["sha256"]))==item["bytes"],"complete fixed reference evidence "+role)
 census=json.loads(captured[Path(binding["census_report"]["path"])])
 need(census["cases"]==82274 and census["success"]==55382 and census["rejected"]==26892 and census["actual_output_initial_versions"]=={"0":55382}and census["actual_output_mutation_version_deltas"]=={"1":55382}and census["native_executed"]is False and census["HIA_executed"]is False,"actual observation census only")
 need(census["observations"]=={k:binding["observations"][k]for k in("bytes","sha256")}and census["all_case_census"]=={k:binding["all_case_census"][k]for k in("bytes","sha256")},"whole observation and census pins")
 parent=capture(PARENT,CONFIG["parent_sha256"])
 need(len(parent)==CONFIG["parent_bytes"],"complete1445 parent length")
 old=functions(parent);need(len(old)==CONFIG["parent_functions"],"complete1445 parent census")
 parent_code=capture(PARENT_DIRECTORY/"project.py",CONFIG["parent_project_sha256"])
 parent_contract=json.loads(capture(PARENT_DIRECTORY/"source-contract.json",CONFIG["parent_contract_sha256"]))
 need(parent_contract["source_sha256"]==CONFIG["parent_sha256"]and parent_contract["functions"]==1445,"exact1445 source contract")
 parent_module=_module(parent_code,PARENT_DIRECTORY/"project.py")
 parent_proof=parent_module.verify_source(parent,capture)
 need(parent_proof["source_sha256"]==CONFIG["parent_sha256"]and parent_proof["functions"]==1445 and parent_proof["complete_parent_inverse"]and parent_proof["complete_original1433_projection"]and parent_proof["complete_original1411_projection"]and parent_proof["native_qualification_transferred"]is False,"whole actual1445 ancestry without qualification transfer")
 for path,pin in parent_proof["inputs"].items():need(len(capture(path,pin["sha256"]))==pin["bytes"],"complete inherited source inventory")
 before=captured[HERE/"before/command.hepta"];need(old["command"]==before,"whole old dispatcher")
 derivations=json.loads(captured[HERE/"whole-body-derivations.json"])
 need(set(derivations)==set(CONFIG["added"])-{"rankn_i64_count_nonzero_fill"},"five existing-body derivations")
 for name,derivation in derivations.items():
  origin=before if name=="rankn_i64_count_nonzero_previous_command"else captured[HERE/("origins/"+name+".hepta")]
  need(sha(origin)==derivation["original_sha256"],"whole source template SHA")
  if name!="rankn_i64_count_nonzero_previous_command":need(capture(derivation["original_path"],derivation["original_sha256"])==origin,"complete original template file")
  derived=origin
  for edit in derivation["edits"]:
   need(edit["count"]==1,"exact body edit count");derived=one(derived,edit["before"].encode(),edit["after"].encode())
  need(derived==captured[HERE/("added/"+name+".hepta")]and sha(derived)==derivation["derived_sha256"],"whole derived HIA body")
  restored=derived
  for edit in reversed(derivation["edits"]):restored=one(restored,edit["after"].encode(),edit["before"].encode())
  need(restored==origin,"entire function inverse")
 return captured,parent_proof
def verify_inputs(bind=None):return _inputs(bind)[0]
def _construct(parent,inputs):
 need(len(parent)==CONFIG["parent_bytes"]and sha(parent)==CONFIG["parent_sha256"],"fixed entire1445 source")
 old=functions(parent);before=inputs[HERE/"before/command.hepta"];after=inputs[HERE/"after/command.hepta"]
 need(len(old)==1445 and old["command"]==before,"fixed1445 dispatcher")
 need(functions(after)=={"command":after},"complete replacement dispatcher")
 need(not set(CONFIG["added"]).intersection(old),"six fresh function names")
 for name in CONFIG["added"]:
  body=inputs[HERE/("added/"+name+".hepta")]
  need(functions(body)=={name:body},"complete added body")
 suffix=b"".join(inputs[HERE/("added/"+name+".hepta")]for name in CONFIG["added"])
 candidate=one(parent,before,after)+suffix
 new=functions(candidate)
 need(len(candidate)==CONFIG["source_bytes"]and sha(candidate)==CONFIG["source_sha256"]and len(new)==1451 and set(new)==(set(old)|set(CONFIG["added"])),"complete1451 result")
 need(all(new[name]==body for name,body in old.items()if name!="command"),"all1444 other parent bodies unchanged")
 for name in("rankn_i64_dims_fill","rankn_i64_dims_previous_fill","rankn_i64_dims_singleton_copy","rankn_i64_cumsum_command","rankn_i64_cumprod_command","rankn_i64_cumextrema_command","opt_in_count_nonzero"):need(new[name]==old[name],"existing core retained "+name)
 count_kernels=b"".join(inputs[HERE/("added/"+name+".hepta")]for name in CONFIG["added"]if name!="rankn_i64_count_nonzero_previous_command")
 for name in("rankn_i64_dims_fill","rankn_i64_dims_singleton_copy","rankn_i64_dims_previous_fill"):need(('"function":"'+name+'"').encode()not in count_kernels,"direct count cannot enter value-copy path")
 return candidate
def construct(parent):
 inputs,_=_inputs();return _construct(parent,inputs)
def _recover(candidate,inputs):
 need(candidate==_construct(inputs[PARENT],inputs),"entire exact158 candidate")
 suffix=b"".join(inputs[HERE/("added/"+name+".hepta")]for name in CONFIG["added"])
 need(candidate.endswith(suffix),"exact six-function suffix")
 old=one(candidate[:-len(suffix)],inputs[HERE/"after/command.hepta"],inputs[HERE/"before/command.hepta"])
 need(old==inputs[PARENT],"whole1445 parent inverse");return old
def recover_parent(candidate,bind=None):
 inputs,_=_inputs(bind);return _recover(candidate,inputs)
def recover_previous(candidate,bind=None):return recover_parent(candidate,bind)
def _proof(candidate,inputs,parent_proof):
 parent=_recover(candidate,inputs);actual=functions(candidate)
 return dict(schema="heptatorch.rankn-i64-count-nonzero.source-proof.v1",
  status="SOURCE_IDENTITY_AND_COMPLETE1445_INVERSE_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),functions=len(actual),
  parent_source_sha256=sha(parent),parent_functions=1445,changed_parent_functions=CONFIG["changed"],added_functions=CONFIG["added"],
  unchanged_parent_functions=1444,complete_parent_inverse=True,whole_existing_function_inverses=5,
  old138_and_155_156_157_unchanged=True,whole_singleton_copy_component_unchanged=True,
  direct_count_no_singleton_copy_branch=True,original_lookup_dtype_axes_ownership_transaction_helpers_unchanged=True,
  complete1445_parent_proof=parent_proof,fixed_reference_binding_sha256=CONFIG["atoms"]["reference-binding.json"],fixed_reference_cases=82274,reference_observations_reexecuted=False,upstream_physical_source_ancestry_reexecuted=False,
  native_executed=False,compiler_executed=False,Torch_executed=False,native_qualification_transferred=False,full_upstream_contract_qualified=False,
  inputs={str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in inputs.items()})
def verify_source(candidate,bind=None):
 inputs,parent_proof=_inputs(bind);return _proof(candidate,inputs,parent_proof)
def compose():
 inputs,parent_proof=_inputs();candidate=_construct(inputs[PARENT],inputs)
 return candidate,_proof(candidate,inputs,parent_proof)
