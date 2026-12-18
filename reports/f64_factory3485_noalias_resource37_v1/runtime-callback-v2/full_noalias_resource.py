"""Whole actual bf resource source replay; no cold profile or native process."""
from pathlib import Path
import ast,gzip,hashlib,json,os,stat,sys,traceback,types
ROOT=Path(__file__).resolve().parent
REPOSITORY=ROOT/"repository"
PRODUCER=REPOSITORY/"tools/current_runtime/f64_factory3485_noalias_resource37_v1/resource_noalias.py"
GENERATED=REPOSITORY/"tools/current_runtime/successor_admission/command_routes.py"
ACTUAL=ROOT/"source-inputs/actual-e48.hepta"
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
def noalias_controls(adapter,old,proof,actual,output):
 rows=[]
 def reject(label,fn):
  try:fn()
  except (ValueError,AssertionError,KeyError) as error:
   rows.append(dict(label=label,rejected=True,error=type(error).__name__,message=str(error)))
  else:raise ValueError("noalias control unexpectedly accepted: "+label)
 mutations=[
  ("actual-is-not-BF",["actual_source"],adapter.PARENT),
  ("BF-is-not-actual",["explicit_BF_subject"],adapter.SOURCE),
  ("8c-is-not-BF",["older_8c_subject"],adapter.PARENT),
  ("projection-concealed",["source_projection_explicit"],False),
  ("old164-inputs-omitted",["old_BF_implementation_and_164_inputs_byte_exact"],False),
  ("old149-contents-omitted",["all_original149_input_contents_preserved"],False),
  ("owner-family-premise-removed",["normal_result_owner_family_conditions_preserved"],False),
  ("unchanged3484-not-proved",["source_relation","all_other3484_complete_functions_unchanged"],False),
  ("rejected-parent-called-native-equivalent",["source_relation","historical_rejected_parent_not_declared_native_equivalent"],False),
  ("old-predicates-not-preserved",["source_relation","old149_input_contents_and_all_old_predicates_preserved"],False),
  ("source-static-gates-not-run",["source_relation","actual_noalias_relation_and_static_gates","original_static_gates_executed"],False),
  ("incomplete-source-inverse",["source_relation","actual_noalias_relation_and_static_gates","complete_inverse","whole_byte_inverse_exact"],False),
  ("partial-caller-canonical",["source_relation","caller_actual_canonical_inverse","whole_actual_to_original800_source_chain_verified"],False),
  ("partial-independent-canonical",["source_relation","independent_actual_canonical_inverse","whole_forward_roundtrip_exact"],False),
  ("old-BF-proof-not-run",["BF_subject_calls","actual_source"],0),
  ("old-BF-restore-not-run",["BF_subject_calls","restore_canonical"],0),
  ("postread-removed",["complete_inputs_after"],{}),
  ("cold-promoted",["actual_cold_profile_admitted"],True),
  ("compiler-promoted",["compiler_executed"],True),
  ("native-promoted",["native_executed"],True),
  ("Torch-promoted",["Torch_executed"],True),
  ("numerical-promoted",["numerical_qualification_transferred"],True),
  ("original7-promoted",["original7_qualified"],True),
  ("original33-promoted",["original33_qualified"],True),
  ("original35-promoted",["full_original35_qualified"],True),
  ("runtime-callback-code-replaced",["source_relation","actual_runtime_callback","sha256"],"0"*64),
  ("runtime-callback-ref-replaced",["source_relation","actual_runtime_callback_commit"],"0"*40),
  ("runtime-callback-comparison-omitted",["source_relation","complete_actual_runtime_callback_report_equal"],False),
  ("runtime-callback-input-omitted",["source_relation","all_four_actual_runtime_callback_inputs_bound"],False),
  ("runtime-numerical-bodies-omitted",["source_relation","caller_actual_canonical_inverse","all_68_original_numerical_bodies_byte_identical"],False),
  ("runtime-native-qualification-inferred",["source_relation","caller_actual_canonical_inverse","native_execution_performed"],True)]
 for label,path,value in mutations:
  changed=field_replace(proof,path,value)
  reject(label,lambda changed=changed:adapter.validate_result(changed,old))
 reject("truncated-actual-E48",lambda:adapter.verify(actual[:-1]))
 reject("complete-BF-is-not-E48",lambda:adapter.verify((ROOT/"source-inputs/actual-bf3485.hepta").read_bytes()))
 physical=output/"noalias-physical-controls";physical.mkdir()
 regular=physical/"source.py";write(regular,b"complete_noalias_source=True\n")
 link=physical/"source-link.py";link.symlink_to(regular)
 reject("noalias-symlink",lambda:adapter.read(link))
 hard=physical/"source-hard.py";os.link(regular,hard)
 reject("noalias-shared-inode",lambda:adapter.read(regular));hard.unlink()
 reject("noalias-directory",lambda:adapter.read(physical))
 reject("noalias-whole-SHA",lambda:adapter.read(regular,"0"*64))
 def changing_reader(path,expected=None):
  raw=path.read_bytes();path.write_bytes(raw+b"#changed\n");return raw
 reject("noalias-changing-input",lambda:adapter.read(regular,bind=changing_reader))
 need(len(rows)==38 and all(r["rejected"] for r in rows),"all38 new refusal controls")
 return rows

def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated asserted Python")
 output=Path(sys.argv[1]).absolute();need(not output.exists(),"fresh exclusive source result");output.mkdir(parents=True)
 adapter=load(PRODUCER,PRODUCER.read_bytes(),"_actual_noalias_resource_adapter")
 old=adapter.module(adapter.OLD_BRIDGE,None,"_unchanged_full_BF_adapter")
 bf=ROOT/"source-inputs/actual-bf3485.hepta"
 older=old.OLD_ROOT/"source-inputs/actual3485.hepta";canonical_path=old.OLD_ROOT/"source-inputs/canonical800.hepta"
 prior_paths=[adapter.OLD_REPOSITORY/r["path"] for r in old.configuration()["prior_complete_input_projection"]]
 original170=old.source_paths()+[older,canonical_path,bf,adapter.OLD_GENERATED,adapter.OLD_DRIVER,adapter.OLD_GENERATED_INVERSE]
 need(len(original170)==len(set(original170))==170,"all previous complete170 physical inputs")
 paths=adapter.source_paths()+[older,canonical_path,bf,ACTUAL,GENERATED,Path(__file__).resolve(),ROOT/"generated-source-inverse.json",ROOT/"test-source-inverse.json"]
 need(len(paths)==len(set(paths))==204 and set(original170)<=set(paths),"all204 complete physical source inputs including unchanged170")
 before={str(p):snapshot(p) for p in paths};allowed=set(paths);observed={}
 def bind(path,expected=None):
  p=Path(path).absolute();need(p in allowed,"no undeclared complete input: "+str(p))
  raw=adapter.read(p,expected);now=snapshot(p)
  need(now==before[str(p)] and (p not in observed or observed[p]==now),"whole unchanged declared input")
  observed[p]=now;return raw
 for row in old.configuration()["prior_complete_input_projection"]:
  raw=bind(adapter.OLD_REPOSITORY/row["path"],row["sha256"])
  need(pin(raw)=={k:row[k] for k in ("bytes","sha256")} and adapter.git(raw)==row["git_sha"],"all149 whole original inputs")
 actual=bind(ACTUAL,adapter.SOURCE["sha256"]);parent=bind(bf,adapter.PARENT["sha256"])
 old8c=bind(older,adapter.OLDER_PARENT["sha256"]);canonical=bind(canonical_path,adapter.CANONICAL["sha256"])
 original_runtime_path=old.OLD_ROOT/"source-join-inputs/runtime.py"
 original_runtime=load(original_runtime_path,bind(original_runtime_path),"_original_source_runtime_read")
 calls=dict(runtime=0,actual_source=0,restore_canonical=0)
 class ActualSourceFiles:
  read=staticmethod(original_runtime.read)
  def actual_source(self,reader):
   need(reader is bind,"same actual reader");calls["actual_source"]+=1
   return bind(ACTUAL,adapter.SOURCE["sha256"])
  def restore_canonical(self,current,reader):
   need(reader is bind and current==actual,"whole actual E48 to full inverse");calls["restore_canonical"]+=1
   restored,proof=adapter.runtime_callback(reader).verify(current,reader)
   need(restored==canonical,"every canonical byte restored")
   return restored,proof
 facade=ActualSourceFiles()
 def runtime(reader):
  need(reader is bind,"preserved generated runtime callback");calls["runtime"]+=1;return facade
 generated_raw=bind(GENERATED);generated=load(GENERATED,generated_raw,"_actual_E48_generated_resource")
 source_inverse=json.loads(bind(ROOT/"generated-source-inverse.json"));restored=generated_raw
 for row in reversed(source_inverse["replacements"]):
  need(restored.count(row["after"].encode())==1,"one full generated inverse replacement")
  restored=restored.replace(row["after"].encode(),row["before"].encode(),1)
 previous=bind(adapter.OLD_GENERATED)
 need(restored==previous and pin(previous)==adapter.PREVIOUS_GENERATED and source_inverse["whole_file_inverse_exact"] is True,"entire BF generated reader preserved")
 previous_inverse=json.loads(bind(adapter.OLD_GENERATED_INVERSE));older_generated=previous
 for row in reversed(previous_inverse["replacements"]):
  need(older_generated.count(row["after"].encode())==1,"one complete previous BF generated inverse")
  older_generated=older_generated.replace(row["after"].encode(),row["before"].encode(),1)
 need(older_generated==bind(old.OLD_GENERATED) and pin(older_generated)==old.PREVIOUS_GENERATED and previous_inverse["whole_file_inverse_exact"] is True,"entire old c755 generated inverse also replayed")
 test_inverse=json.loads(bind(ROOT/"test-source-inverse.json"));test=bind(Path(__file__).resolve())
 for row in reversed(test_inverse["replacements"]):
  after=row["after"].encode();before_bytes=row["before"].encode()
  need(test.count(after)==1,"one complete test inverse")
  test=test.replace(after,before_bytes,1)
 need(test==bind(adapter.OLD_DRIVER) and test_inverse["whole_file_inverse_exact"] is True,"complete original13710 test producer inverse")
 entry=adapter.function(generated_raw,"resource_original_domain");audit=adapter.function(generated_raw,"resource_half_audit_path")
 audit_calls=[n for n in ast.walk(ast.parse(audit)) if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute) and isinstance(n.func.value,ast.Name) and n.func.value.id=="implementation" and n.func.attr=="resource_half_audit_path"]
 need(len(audit_calls)==1 and [ast.unparse(v) for v in audit_calls[0].args]==["actual","canonical","rt","bind"] and audit_calls[0].keywords==[],"whole direct-audit call and argument order")
 namespace=dict(generated.__dict__);namespace["runtime"]=runtime
 exec(compile(entry,str(GENERATED)+":whole-resource-source-entry","exec",dont_inherit=True,optimize=0),namespace)
 proof=None
 try:
  proof=namespace["resource_original_domain"](bind)
  need(calls==dict(runtime=1,actual_source=1,restore_canonical=1),"one actual whole source and restore through emitted resource entry")
  adapter.validate_result(proof,old)
  bfproof=proof["complete_unchanged_BF_resource_proof"]
  c755=old.module(old.OLD_BRIDGE,bind,"_unchanged_c755_original_validator")
  headers=old.module(old.HEADERS,bind,"_unchanged_BF_header_controls")
  old.validate_result(bfproof,c755)
  need(bfproof["source_relation"]["original149_aggregate_input_contents"]==dict(parent=pin(old8c),canonical=pin(canonical)),"all old whole aggregate inputs")
  original_controls_path=old.OLD_ROOT/"full_generated_join.py"
  original_controls=load(original_controls_path,bind(original_controls_path),"_complete_original32_controls")
  original_control_output=output/"original32-controls";original_control_output.mkdir()
  original_refusals=original_controls.refusal_controls(c755,bfproof["complete_unchanged_parent_resource_proof"],original_control_output)
  old_refusals=controls(old,c755,headers,bfproof,parent,output)
  new_refusals=noalias_controls(adapter,old,proof,actual,output)
  noalias_control_path=adapter.HERE/"basis/noalias/controls.py"
  original_noalias_controls=load(noalias_control_path,bind(noalias_control_path),"_unchanged_noalias11_controls")
  old_argv=list(sys.argv)
  try:
   sys.argv=[str(noalias_control_path),"--producer",str(adapter.NOALIAS),"--parent",str(bf),"--candidate",str(ACTUAL),"--output",str(output/"original-noalias11-controls")]
   original_noalias_controls.main()
  finally:sys.argv=old_argv
  noalias11=json.loads((output/"original-noalias11-controls/report.json").read_bytes())
  need(noalias11["positive_cases"]==1 and noalias11["required_refusals"]==11,"complete unchanged noalias1positive11negative")
  after={str(p):snapshot(p) for p in paths};need(before==after,"all204 full inputs unchanged")
  need(set(observed)==allowed,"every complete input was consumed")
  report=dict(schema="heptatorch.final3485.actual-noalias-resource37-replay.v1",status=proof["status"],source_only=True,
   complete_actual_resource_source_proof=proof,actual_source=pin(actual),explicit_BF_subject=pin(parent),older_8c_subject=pin(old8c),canonical=pin(canonical),
   complete_generated_inverse=source_inverse,complete_previous_BF_generated_inverse=previous_inverse,complete_test_inverse=test_inverse,complete_generated_file=pin(generated_raw),
   complete_generated_resource_entry=pin(entry.encode()),complete_generated_audit_entry=pin(audit.encode()),
   generated_runtime_calls=calls,source_file_facade_used=True,original_runtime_cold_loader_executed=False,actual_cold_profile_supplied=False,
   all_original149_input_paths=sorted(str(p) for p in prior_paths),original149_before={str(p):before[str(p)] for p in prior_paths},original149_after={str(p):after[str(p)] for p in prior_paths},
   old170_before={str(p):before[str(p)] for p in original170},old170_after={str(p):after[str(p)] for p in original170},
   full_input_count=len(paths),whole_inputs_before=before,whole_inputs_after=after,bound_input_paths=sorted(str(p) for p in observed),
   original32_refusals=original_refusals,original_BF36_refusals=old_refusals,new_noalias38_refusals=new_refusals,original_noalias11_controls=noalias11,
   all_original37_obligations_executed=True,all_original_five_fusion_relations_preserved=True,complete_actual_parent_audit_executed=True,
   all12_parent_command_domains_executed=True,all_original_owner_family_normal_return_conditions_preserved=True,
   compiler_executed=False,native_executed=False,Torch_executed=False,numerical_qualification_transferred=False,original7_qualified=False,original33_qualified=False,original35_qualified=False)
  join=c755.implementation(bind)[0];receipt=join.write_report(output/"report.json.gz",report)
  summary=dict(status=proof["status"],source_only=True,actual_source=pin(actual),explicit_BF_subject=pin(parent),older_8c_subject=pin(old8c),
   all_other3484_functions_unchanged=True,complete_noalias_and_header_inverse_and_original_static_gates_executed=True,
   obligations=37,changed=10,unchanged=27,fusion_relations=5,complete_parent_command_domains=12,complete_parent_audit_executed=True,
   old_complete_inputs=149,old_BF_complete_inputs=170,full_input_count=len(paths),all_inputs_unchanged=True,
   original_refusals=len(original_refusals),original_BF_refusals=len(old_refusals),original_noalias_refusals=11,new_refusals=len(new_refusals),
   actual_cold_profile_supplied=False,compiler_executed=False,native_executed=False,Torch_executed=False,original7_qualified=False,original33_qualified=False,original35_qualified=False,report=receipt)
  write(output/"summary.json",encoded(summary));print(json.dumps(summary,sort_keys=True),flush=True)
 except BaseException:
  write(output/"failure.json",encoded(dict(status="FAIL_ACTUAL_NOALIAS_RESOURCE37_SOURCE_REPLAY",error=traceback.format_exc(),generated_runtime_calls=calls,compiler_executed=False,native_executed=False,Torch_executed=False,source_only=True)))
  if proof is not None:
   c755=old.module(old.OLD_BRIDGE,bind,"_failed_complete_parent_preservation")
   c755.implementation(bind)[0].write_report(output/"failure-complete-proof.json.gz",proof)
  raise
if __name__=="__main__":main()

