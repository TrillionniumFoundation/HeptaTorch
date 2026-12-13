#!/usr/bin/env python3
"""Whole nonzero159 source and whole1445 inverse. No compiler, reference, or native execution."""
from pathlib import Path
import hashlib,json,re,stat,types
HERE=Path(__file__).resolve().parent
CONFIG=json.loads(r'''{"parent_source_path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn152-singleton-copy1445-draft-v1/source-v1/aggregate.hepta","parent_directory":"/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/rankn_i64_dims_singleton_copy1445_v1","parent_source_sha256":"a888d4c66207dda86a25d742fce803eff28ac0c2c89932825113d881b76fab08","parent_source_bytes":4707552,"parent_functions":1445,"parent_project_sha256":"558291721faf16e7a3624dd7f79f44bd96c4aa53406cd263cf456fde1d6d4707","parent_contract_sha256":"94a714904b340c4013b9b1e7246b6d30fe50632a9eb665db07f3de8b5afe8853","source_sha256":"8043877cc15a6e3e9dfe47b2205370722f87e928f206fa658b3631120d2db04d","source_bytes":4723265,"functions":1451,"changed":["command"],"added":["rankn_i64_nonzero_previous_command","rankn_i64_nonzero_emit_response","rankn_i64_nonzero_count","rankn_i64_nonzero_fill","rankn_i64_nonzero_tensor","rankn_i64_nonzero_command"],"atoms":{"before/command.hepta":"edf6a2c77217382e41437ec7e6eac06ee9837d1f3a4dd7af4ad3e74cb0f2eba5","after/command.hepta":"ea2aae218b60fc3e87d893b4b5c192324197fc344b6c5a5f5bc13d0450260629","added/rankn_i64_nonzero_previous_command.hepta":"1b7887783dcf9e03e85b284548cc0d9c108928264437a19ef109294d03e19742","added/rankn_i64_nonzero_emit_response.hepta":"f5a8891231e52e1e1fd18467fcfeb74455f5a7a79d4cb17c2a94691fc53a9202","added/rankn_i64_nonzero_count.hepta":"7aaf1b5d62edd931f8163a992e1b56e35e1c3ddf9199e252b6c473d4989cc41a","added/rankn_i64_nonzero_fill.hepta":"d352394b0526f0e86abf9c8aee98cc2e8f0b96456929bd3f4742fecff8b63f0a","added/rankn_i64_nonzero_tensor.hepta":"4323d3bdae02dd20adde88d5ee5244c58ea9d64667394d943495d290c3f267db","added/rankn_i64_nonzero_command.hepta":"9a67ddf4edaf27e596355806cc75efa50177a01ee8a4f932c5337199bf5e4d98"},"seed_literal159_function":"exha_amd_seed_group_2","seed_literal159_sha256":"ecf07d856f0b84d4f0c5f006fbd1e723fd5f049631e7211e0954595b4d1634b6","parallel158_source_path":"/home/qq/heptatorch-work/20261210-96be4b2d/rankn-i64-count-nonzero-draft-v1/source-v2/aggregate.hepta","parallel158_source_sha256":"fdc418d0e7954a421cbc15e4d47623148ad25affcfa93d91ec68bdb2ac962621","parallel158_source_bytes":4735518,"parallel158_command_sha256":"86799170adf05d1b4ca8249aaec2d3cd90afd7c4b9311922216bcf879965cf8a"}''')
PARENT=Path(CONFIG["parent_source_path"]);PARENT_DIRECTORY=Path(CONFIG["parent_directory"])
PATTERN=re.compile(rb"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",re.M)
def need(value,message):
 if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,pin=None):
 path=Path(path)
 for item in(path,*path.parents):need(not item.is_symlink(),"no source symlink")
 a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular complete source")
 raw=path.read_bytes();b=path.lstat()
 fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 need(fields(a)==fields(b)and len(raw)==a.st_size,"stable complete source")
 need(pin is None or sha(raw)==pin,"whole source SHA "+str(path));return raw
def functions(raw):
 need(type(raw)is bytes,"whole source is bytes")
 rows=list(PATTERN.finditer(raw));result={m[1].decode():m[0]for m in rows}
 need(len(result)==len(rows)==len(re.findall(rb"^fn ",raw,re.M)),"complete unique whole functions");return result
def literal159(raw):
 return[name for name,body in functions(raw).items()if re.search(rb"(?<![A-Za-z0-9_])(?:159|0[xX]0*9[fF])(?![A-Za-z0-9_])",body)]
def module(raw,path,name):
 result=types.ModuleType(name);result.__file__=str(path)
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),result.__dict__);return result
def _collect(bind=None):
 captured={}
 def capture(path,pin=None):
  path=Path(path);raw=read(path,pin)
  if bind is not None:need(bind(path,pin)==raw,"explicit whole caller binding")
  need(path not in captured or captured[path]==raw,"one stable complete input");captured[path]=raw;return raw
 contract_raw=capture(HERE/"source-contract.json");contract=json.loads(contract_raw)
 need(contract["schema"]=="heptatorch.rankn-i64-nonzero159.source-contract.v1","exact source contract schema")
 need(contract["source_sha256"]==CONFIG["source_sha256"]and contract["source_bytes"]==CONFIG["source_bytes"]and contract["functions"]==CONFIG["functions"],"complete candidate contract")
 need(contract["changed_parent_functions"]==CONFIG["changed"]and contract["added_functions"]==CONFIG["added"],"complete claimed changed and added functions")
 need(contract["parent_source_sha256"]==CONFIG["parent_source_sha256"]and contract["parent_project_sha256"]==CONFIG["parent_project_sha256"]and contract["parent_contract_sha256"]==CONFIG["parent_contract_sha256"],"fixed whole parent bindings")
 need(contract["native_qualification_transferred"]is False and contract["native_executed"]is False and contract["compiler_executed"]is False,"source-only contract")
 for name,pin in contract["local_inputs"].items():
  path=Path(name);need(not path.is_absolute()and ".."not in path.parts and path.as_posix()==name,"bounded exact local source")
  capture(HERE/name,pin)
 need(captured[Path(__file__)]==read(Path(__file__),contract["local_inputs"]["project.py"]),"entire current project")
 need({p.relative_to(HERE).as_posix()for p in HERE.rglob("*")if p.is_file()}==set(contract["local_inputs"])|{"source-contract.json"},"all new local source files")
 for name,pin in CONFIG["atoms"].items():need(sha(captured[HERE/name])==pin,"entire fixed HIA atom")
 parent_contract=json.loads(capture(PARENT_DIRECTORY/"source-contract.json",CONFIG["parent_contract_sha256"]))
 need(parent_contract["source_sha256"]==CONFIG["parent_source_sha256"]and parent_contract["functions"]==CONFIG["parent_functions"],"entire original1445 contract")
 for name,pin in parent_contract["local_inputs"].items():capture(PARENT_DIRECTORY/name,pin)
 parent_source=capture(PARENT,CONFIG["parent_source_sha256"]);need(len(parent_source)==CONFIG["parent_source_bytes"],"whole parent byte extent")
 parent_project=capture(PARENT_DIRECTORY/"project.py",CONFIG["parent_project_sha256"])
 previous=module(parent_project,PARENT_DIRECTORY/"project.py","nonzero159_actual_previous1445_project")
 inherited=previous.verify_inputs(capture)
 for path,raw in inherited.items():need(capture(path,sha(raw))==raw,"all actual inherited source bytes")
 parallel=capture(Path(CONFIG["parallel158_source_path"]),CONFIG["parallel158_source_sha256"])
 need(len(parallel)==CONFIG["parallel158_source_bytes"],"whole separately frozen158 source")
 parent_bodies=functions(parent_source);parallel_bodies=functions(parallel)
 need(len(parent_bodies)==1445 and len(parallel_bodies)==1451 and set(parent_bodies)<=set(parallel_bodies),"whole independent dispatcher census")
 need([n for n in parent_bodies if parent_bodies[n]!=parallel_bodies[n]]==["command"],"parallel158 only changes its outer dispatcher")
 need(sha(parallel_bodies["command"])==CONFIG["parallel158_command_sha256"],"entire reviewed158 command")
 need(literal159(parent_source)==literal159(parallel)==[CONFIG["seed_literal159_function"]],"no159 protocol reservation in complete1445 or separate158 source")
 need(sha(parent_bodies[CONFIG["seed_literal159_function"]])==CONFIG["seed_literal159_sha256"]and parent_bodies[CONFIG["seed_literal159_function"]]==parallel_bodies[CONFIG["seed_literal159_function"]],"only159 literal is the complete reviewed numerical table body")
 for path,raw in tuple(captured.items()):need(read(path,sha(raw))==raw,"all complete source inputs still unchanged")
 return captured,previous,capture
def verify_inputs(bind=None):return _collect(bind)[0]
def _construct(inputs):
 parent=inputs[PARENT];before=inputs[HERE/"before/command.hepta"];after=inputs[HERE/"after/command.hepta"]
 need(parent.count(before)==1 and functions(parent)["command"]==before,"whole original dispatcher")
 tail=b"".join(inputs[HERE/("added/"+name+".hepta")]for name in CONFIG["added"])
 candidate=parent.replace(before,after,1)+tail
 need(len(candidate)==CONFIG["source_bytes"]and sha(candidate)==CONFIG["source_sha256"],"entire fixed nonzero candidate")
 return candidate
def _recover(candidate,inputs):
 need(type(candidate)is bytes and candidate==_construct(inputs),"exact whole supplied candidate")
 tail=b"".join(inputs[HERE/("added/"+name+".hepta")]for name in CONFIG["added"])
 before=inputs[HERE/"before/command.hepta"];after=inputs[HERE/"after/command.hepta"]
 need(tail and candidate.endswith(tail),"complete added function suffix")
 prefix=candidate[:-len(tail)];need(prefix.count(after)==1,"one complete changed dispatcher")
 parent=prefix.replace(after,before,1);need(parent==inputs[PARENT],"whole1445 byte inverse")
 old=functions(parent);new=functions(candidate)
 need(len(old)==1445 and len(new)==1451 and set(new)-set(old)==set(CONFIG["added"]),"all parent and exactly six new functions")
 need([name for name in old if old[name]!=new[name]]==CONFIG["changed"],"all1444 parent non-dispatch functions byte-identical")
 need(new["rankn_i64_nonzero_previous_command"]==before.replace(b"fn command(",b"fn rankn_i64_nonzero_previous_command(",1),"complete former command retained as exact alias")
 derivation=json.loads(inputs[HERE/"whole-source-derivation.json"])
 need(derivation["parent_source_sha256"]==sha(parent)and derivation["candidate_source_sha256"]==sha(candidate),"whole derivation endpoints")
 need(derivation["before_command"].encode()==before and derivation["after_command"].encode()==after,"complete old and new dispatcher records")
 need(derivation["added_order"]==CONFIG["added"]and all(derivation["added_bodies"][name].encode()==new[name]for name in CONFIG["added"]),"all six complete added body records")
 command_derivation=json.loads(inputs[HERE/"command-template-derivation.json"]);command=new["rankn_i64_nonzero_command"]
 need(sha(command)==command_derivation["after_sha256"]and sha(old["rankn_i64_cumprod_command"])==command_derivation["before_sha256"],"complete command template endpoints")
 restored=command.decode()
 for edit in reversed(command_derivation["edits"]):
  need(edit["count"]==1 and restored.count(edit["after"])==1,"unique complete command template inverse")
  restored=restored.replace(edit["after"],edit["before"],1)
 need(restored.encode()==old["rankn_i64_cumprod_command"],"entire published156 command template recovered")
 emitter=old["rankn_i64_cumprod_emit_response"].replace(b"fn rankn_i64_cumprod_emit_response(",b"fn rankn_i64_nonzero_emit_response(",1)
 need(emitter.count(b'{"value":156}')==1,"unique original emitter opcode")
 need(emitter.replace(b'{"value":156}',b'{"value":159}',1)==new["rankn_i64_nonzero_emit_response"],"entire original emitter with exact name and opcode edits")
 return parent
def recover_parent(candidate,bind=None):
 inputs,previous,capture=_collect(bind);return _recover(candidate,inputs)
def recover_previous(candidate,bind=None):return recover_parent(candidate,bind)
def verify_source(candidate,bind=None):
 inputs,previous,capture=_collect(bind);parent=_recover(candidate,inputs)
 inherited=previous.verify_source(parent,bind=capture)
 need(inherited["source_sha256"]==CONFIG["parent_source_sha256"]and inherited["source_bytes"]==CONFIG["parent_source_bytes"]and inherited["functions"]==1445,"actual original1445 verifier executed on complete recovered bytes")
 need(inherited["complete_parent_inverse"]is True and inherited["complete_original1433_projection"]is True and inherited["native_qualification_transferred"]is False,"all original1445 whole-source predicates retained")
 for path,raw in tuple(inputs.items()):need(read(path,sha(raw))==raw,"all whole captured inputs unchanged")
 return dict(schema="heptatorch.nonzero159.whole-source-proof.v1",status="SOURCE_IDENTITY_AND_WHOLE1445_INVERSE_ONLY",source_sha256=sha(candidate),source_bytes=len(candidate),functions=len(functions(candidate)),parent_source_sha256=sha(parent),parent_functions=1445,unchanged_parent_functions=1444,changed_parent_functions=CONFIG["changed"],added_functions=CONFIG["added"],complete_parent_inverse=True,complete_previous_command_alias=True,independent158_dispatch_census_verified=True,parent_proof=inherited,native_qualification_transferred=False,native_executed=False,compiler_executed=False,reference_executed=False,HIA_interpreted=False,output_layout_version_native_qualification_claimed=False,inputs={str(path):dict(bytes=len(raw),sha256=sha(raw))for path,raw in inputs.items()})
def compose():
 inputs,previous,capture=_collect();candidate=_construct(inputs);return candidate,verify_source(candidate)
