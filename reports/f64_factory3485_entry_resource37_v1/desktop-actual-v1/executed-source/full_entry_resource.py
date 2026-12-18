"""Whole actual bf resource source replay; no cold profile or native process."""
from pathlib import Path
import ast,gzip,hashlib,json,os,stat,sys,traceback,types
ROOT=Path(__file__).resolve().parent
REPOSITORY=ROOT/"repository"
PRODUCER=REPOSITORY/"tools/current_runtime/f64_factory3485_entry_resource37_v1/resource_headers.py"
GENERATED=REPOSITORY/"tools/current_runtime/successor_admission/command_routes.py"
ACTUAL=ROOT/"source-inputs/actual-bf3485.hepta"
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
 if not v:raise ValueError("actual entry3485 resource replay: "+m)
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def write(path,raw):
 need(not path.exists() and not path.is_symlink(),"fresh evidence")
 with path.open("xb") as f:f.write(raw)
 need(path.read_bytes()==raw,"whole evidence")
def load(path,raw,name):
 m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
 return m
def snapshot(path):
 s=path.lstat()
 need(path.resolve(strict=True)==path and stat.S_ISREG(s.st_mode) and s.st_nlink==1,"one independent regular source")
 raw=path.read_bytes()
 need(len(raw)==s.st_size and all(getattr(path.lstat(),k)==getattr(s,k) for k in FIELDS),"whole unchanged source")
 return dict(**pin(raw),physical={k:getattr(s,k) for k in FIELDS})
def field_replace(value,path,replacement):
 if not path:return replacement
 result=dict(value);result[path[0]]=field_replace(value[path[0]],path[1:],replacement);return result
def controls(adapter,old,headers,proof,actual,output):
 rows=[]
 def reject(label,fn):
  try:fn()
  except (ValueError,AssertionError,KeyError) as error:
   rows.append(dict(label=label,rejected=True,error=type(error).__name__,message=str(error)))
  else:raise ValueError("control unexpectedly accepted: "+label)
 lock,_=headers.fixed()
 for edit in lock["changed_functions"]:
  before=edit["after_header"].encode();after=edit["before_header"].encode()
  need(actual.count(before)==1,"one whole changed header")
  mutant=actual.replace(before,after,1)
  reject("entry-name-semantic-refusal:"+edit["name"],lambda mutant=mutant:headers.check_entry_parameters(mutant))
 reject("old8c-is-not-new-bf",lambda:headers.inverse((adapter.OLD_ROOT/"source-inputs/actual3485.hepta").read_bytes()))
 reject("changed-complete-block",lambda:headers.inverse(actual.replace(b"end\n",b"end\n\n",1)))
 reject("truncated-actual-source",lambda:headers.inverse(actual[:-1]))
 reject("missing-whole-header-inverse",lambda:adapter.validate_header_relation(field_replace(
  proof["source_relation"]["actual_header_and_static_proof"],["complete_inverse","whole_byte_inverse_exact"],False)))
 mutations=[
  ("source-projection-concealed",["source_projection_explicit"],False),
  ("wrong-actual-identity",["actual_source"],adapter.PARENT),
  ("wrong-parent-identity",["explicit_parent_subject"],adapter.SOURCE),
  ("old-source-lock-changed",["old_c755_body_and_input_lock_unmodified"],False),
  ("original149-omitted",["all_original149_input_contents_preserved"],False),
  ("original-owner-premise-removed",["normal_result_owner_family_conditions_preserved"],False),
  ("changed-blocks-claimed-equal",["source_relation","all_3485_block_bodies_byte_equal"],False),
  ("old-native-equivalence-claimed",["source_relation","old_uncompilable_source_not_declared_native_equivalent"],False),
  ("old-proof-not-executed",["parent_subject_calls","actual_source"],0),
  ("old-restore-not-executed",["parent_subject_calls","restore_canonical"],0),
  ("removed-source-readback",["complete_inputs_after"],{}),
  ("cold-qualification-transferred",["actual_cold_profile_admitted"],True),
  ("native-qualification-transferred",["native_executed"],True),
  ("Torch-qualification-transferred",["Torch_executed"],True),
  ("old-numeric-qualification-transferred",["numerical_qualification_transferred"],True),
  ("original7-promoted",["original7_qualified"],True),
  ("original33-promoted",["original33_qualified"],True),
  ("original35-promoted",["full_original35_qualified"],True)]
 for label,path,value in mutations:
  changed=field_replace(proof,path,value)
  reject(label,lambda changed=changed:adapter.validate_result(changed,old))
 bad_inverse=dict(proof["source_relation"]["independent_actual_source_inverse"])
 bad_inverse["whole_forward_roundtrip_verified"]=False
 reject("partial-actual-canonical-inverse",lambda:adapter.validate_actual_inverse(bad_inverse))
 physical=output/"new-physical-controls";physical.mkdir()
 regular=physical/"source.py";write(regular,b"complete_source=True\n")
 link=physical/"source-link.py";link.symlink_to(regular)
 reject("new-symlink-source",lambda:adapter.read(link))
 hard=physical/"source-hard.py";os.link(regular,hard)
 reject("new-shared-inode-source",lambda:adapter.read(regular));hard.unlink()
 reject("new-directory-source",lambda:adapter.read(physical))
 reject("new-whole-sha-mismatch",lambda:adapter.read(regular,"0"*64))
 def changing_reader(path,expected=None):
  raw=path.read_bytes();path.write_bytes(raw+b"#changed\n");return raw
 reject("new-input-changed-during-read",lambda:adapter.read(regular,bind=changing_reader))
 need(len(rows)==36 and all(r["rejected"] for r in rows),"all36 new source refusals")
 return rows
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated asserted Python")
 output=Path(sys.argv[1]).absolute();need(not output.exists(),"fresh exclusive source result");output.mkdir(parents=True)
 adapter=load(PRODUCER,PRODUCER.read_bytes(),"_entry_resource_replay_adapter")
 prior_paths=[REPOSITORY/r["path"] for r in adapter.configuration()["prior_complete_input_projection"]]
 paths=adapter.source_paths()+[adapter.OLD_ROOT/"source-inputs/actual3485.hepta",
  adapter.OLD_ROOT/"source-inputs/canonical800.hepta",ACTUAL,GENERATED,Path(__file__).resolve(),ROOT/"generated-source-inverse.json"]
 need(len(paths)==len(set(paths))==170,"all170 complete physical source inputs")
 before={str(p):snapshot(p) for p in paths};allowed=set(paths);observed={}
 def bind(path,expected=None):
  p=Path(path).absolute();need(p in allowed,"no undeclared complete input: "+str(p))
  raw=adapter.read(p,expected);now=snapshot(p)
  need(now==before[str(p)],"unchanged complete declared input")
  need(p not in observed or observed[p]==now,"same physical identity across rereads")
  observed[p]=now;return raw
 for row in adapter.configuration()["prior_complete_input_projection"]:
  raw=bind(REPOSITORY/row["path"],row["sha256"])
  need(pin(raw)=={k:row[k] for k in ("bytes","sha256")} and adapter.git(raw)==row["git_sha"],"all149 whole original inputs")
 old149_before={str(p):before[str(p)] for p in prior_paths}
 actual=bind(ACTUAL,adapter.SOURCE["sha256"])
 parent=bind(adapter.OLD_ROOT/"source-inputs/actual3485.hepta",adapter.PARENT["sha256"])
 canonical=bind(adapter.OLD_ROOT/"source-inputs/canonical800.hepta",adapter.CANONICAL["sha256"])
 inverse=load(adapter.CANONICAL_INVERSE,bind(adapter.CANONICAL_INVERSE),"_actual_bf_canonical_callback")
 runtime_path=adapter.OLD_ROOT/"source-join-inputs/runtime.py"
 original_runtime=load(runtime_path,bind(runtime_path),"_unchanged_original_runtime_read")
 calls=dict(runtime=0,actual_source=0,restore_canonical=0)
 class ActualSourceFiles:
  read=staticmethod(original_runtime.read)
  def actual_source(self,reader):
   need(reader is bind,"same actual input callback");calls["actual_source"]+=1
   return bind(ACTUAL,adapter.SOURCE["sha256"])
  def restore_canonical(self,current,reader):
   need(reader is bind and current==actual,"whole actual bf to fixed inverse");calls["restore_canonical"]+=1
   restored,proof=inverse.verify(current,reader)
   need(restored==canonical,"whole independently restored canonical source")
   return restored,proof
 facade=ActualSourceFiles()
 def runtime(reader):
  need(reader is bind,"original generated runtime callback");calls["runtime"]+=1;return facade
 generated_raw=bind(GENERATED);generated=load(GENERATED,generated_raw,"_actual_bf_generated_command_resource")
 source_inverse=json.loads(bind(ROOT/"generated-source-inverse.json"))
 previous=bind(adapter.OLD_GENERATED);restored=generated_raw
 for row in reversed(source_inverse["replacements"]):
  need(restored.count(row["after"].encode())==1,"unique complete generated inverse")
  restored=restored.replace(row["after"].encode(),row["before"].encode(),1)
 need(restored==previous and pin(previous)==adapter.PREVIOUS_GENERATED and source_inverse["whole_file_inverse_exact"] is True,
      "the complete c755 generated file is recoverable")
 entry=adapter.function(generated_raw,"resource_original_domain")
 audit=adapter.function(generated_raw,"resource_half_audit_path");tree=ast.parse(audit)
 audit_calls=[n for n in ast.walk(tree) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)
  and isinstance(n.func.value,ast.Name) and n.func.value.id=="implementation" and n.func.attr=="resource_half_audit_path"]
 need(len(audit_calls)==1 and [ast.unparse(v) for v in audit_calls[0].args]==["actual","canonical","rt","bind"]
  and audit_calls[0].keywords==[],"whole emitted direct-audit argument order")
 namespace=dict(generated.__dict__);namespace["runtime"]=runtime
 exec(compile(entry,str(GENERATED)+":whole-resource-source-entry","exec",dont_inherit=True,optimize=0),namespace)
 proof=None
 try:
  proof=namespace["resource_original_domain"](bind)
  need(calls==dict(runtime=1,actual_source=1,restore_canonical=1),"one whole actual source and canonical restore through emitted entry")
  old=adapter.module(adapter.OLD_BRIDGE,bind,"_unchanged_c755_validator");adapter.validate_result(proof,old)
  headers=adapter.module(adapter.HEADERS,bind,"_fixed_header_control_reader")
  restored_parent,reverse=headers.inverse(actual,bind)
  need(restored_parent==parent and headers.transform(parent,bind)[0]==actual,"whole actual inverse and forward equal old physical source")
  need(proof["source_relation"]["original149_aggregate_input_contents"]==dict(parent=pin(parent),canonical=pin(canonical)),
       "both original aggregate inputs equal reconstructed bytes")
  original_controls_path=adapter.OLD_ROOT/"full_generated_join.py"
  original_controls=load(original_controls_path,bind(original_controls_path),"_unchanged_c755_full_replay_controls")
  original_control_output=output/"original32-controls";original_control_output.mkdir()
  original_refusals=original_controls.refusal_controls(old,proof["complete_unchanged_parent_resource_proof"],original_control_output)
  new_refusals=controls(adapter,old,headers,proof,actual,output)
  after={str(p):snapshot(p) for p in paths};need(before==after,"all170 complete physical inputs unchanged")
  need({str(p):after[str(p)] for p in prior_paths}==old149_before,"all original149 physical inputs unchanged")
  report=dict(schema="heptatorch.final3485.actual-entry-resource37-replay.v1",status=proof["status"],source_only=True,
   complete_actual_resource_source_proof=proof,actual_source=pin(actual),parent_subject=pin(parent),canonical=pin(canonical),
   complete_generated_inverse=source_inverse,complete_generated_file=pin(generated_raw),
   complete_generated_resource_entry=pin(entry.encode()),complete_generated_audit_entry=pin(audit.encode()),
   generated_runtime_calls=calls,source_file_facade_used=True,original_runtime_cold_loader_executed=False,
   actual_cold_profile_supplied=False,all_original149_input_paths=sorted(str(p) for p in prior_paths),
   original149_before=old149_before,original149_after={str(p):after[str(p)] for p in prior_paths},
   full_input_count=len(paths),whole_inputs_before=before,whole_inputs_after=after,
   bound_input_paths=sorted(str(p) for p in observed),original32_refusals=original_refusals,new36_refusals=new_refusals,
   all_original37_obligations_executed=True,all_original_five_fusion_relations_preserved=True,
   complete_actual_parent_audit_executed=True,all12_parent_command_domains_executed=True,
   all_original_owner_family_normal_return_conditions_preserved=True,native_executed=False,Torch_executed=False,
   numerical_qualification_transferred=False,original7_qualified=False,original33_qualified=False,original35_qualified=False)
  join=old.implementation(bind)[0];receipt=join.write_report(output/"report.json.gz",report)
  summary=dict(status=proof["status"],source_only=True,actual_source=pin(actual),parent_subject=pin(parent),
   all3485_block_bodies_unchanged=True,complete_eight_header_inverse_and_original_static_gates_executed=True,
   obligations=37,changed=10,unchanged=27,complete_parent_command_domains=12,complete_parent_audit_executed=True,
   old_complete_inputs=149,full_input_count=len(paths),all_inputs_unchanged=True,original_refusals=len(original_refusals),
   new_refusals=len(new_refusals),actual_cold_profile_supplied=False,native_executed=False,Torch_executed=False,
   original7_qualified=False,original33_qualified=False,original35_qualified=False,report=receipt)
  write(output/"summary.json",encoded(summary));print(json.dumps(summary,sort_keys=True),flush=True)
 except BaseException:
  write(output/"failure.json",encoded(dict(status="FAIL_ACTUAL_ENTRY_RESOURCE37_SOURCE_REPLAY",
   error=traceback.format_exc(),generated_runtime_calls=calls,native_executed=False,Torch_executed=False,source_only=True)))
  if proof is not None:
   old=adapter.module(adapter.OLD_BRIDGE,bind,"_failed_complete_parent_preservation")
   old.implementation(bind)[0].write_report(output/"failure-complete-proof.json.gz",proof)
  raise
if __name__=="__main__":main()

