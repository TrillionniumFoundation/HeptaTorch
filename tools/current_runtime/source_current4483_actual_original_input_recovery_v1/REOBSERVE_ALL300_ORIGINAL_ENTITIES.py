#!/usr/bin/env python3
"""Reobserve all300 destinations through the unchanged original entity relation."""
import hashlib,json,os,resource,signal,sys,time,types
from pathlib import Path
ROOT=Path("/tmp/heptatorch-source-original300-entity-recheck-v1")
STAGE=Path("/tmp/heptatorch-source-remote-current4483-v1/original-stage-v14-v3/derived-values/stage")
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(90)
start=time.monotonic();cpu=time.process_time();need(not ROOT.exists(),"new original300 reobservation only");ROOT.mkdir(mode=0o700)
def emit(name,b):
 p=ROOT/name
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"complete new proof");return dict(path=str(p),**pin(b))
program=STAGE/"MODEL_ENTITY_RELOCATION.py";raw=program.read_bytes()
need(pin(raw)==dict(bytes=21986,sha256="d258b92a2c3ef927bf8654b1e9716f16529bf475a66ab65cbf6171215875b987"),"whole unchanged original entity relation")
m=types.ModuleType("_actual_original300_recheck");m.__file__=str(program);sys.modules[m.__name__]=m
exec(compile(raw,str(program),"exec"),m.__dict__)
declaration=dict(path=str(STAGE/"MODEL_ENTITY_BINDING.json"),bytes=1635,sha256="c023a608f01d57b46cab367ccaf454fdef468df35596271f3d4d868c53be9fa6")
r=m.Relocation(declaration);need(len(r.rows)==300 and len(r.original_control_entities)==276,"all original300/276 loaded by original constructor")
observations=[]
for p,row in sorted(r.rows.items()):
 b,entity=m.stable_read(row["actual"]["path"],row["actual"])
 need(entity==row["actual_entity"]and pin(b)==m.ident(row["logical"]),"all actual destination entities and bytes match full original custody")
 current=dict(**pin(b),physical=m.original_entity(entity))
 r.check_entity(p,r.previous["all_inputs"][p],current)
 observations.append(dict(logical=row["logical"],actual=row["actual"],actual_entity=entity,original_expected_entity=row["original_expected_entity"],observed_source_entity=row["observed_source_entity"],whole_bytes_equal=True,complete_EOF=True,original_check_entity_executed=True,original_control=p in r.original_control_entities))
need(len(observations)==300 and sum(x["logical"]["bytes"]for x in observations)==97308752 and sum(x["original_control"]for x in observations)==276,"all original complete populations")
for x in observations:need(m.observed(Path(x["actual"]["path"]).stat())==x["actual_entity"],"all300 actual destination entities unchanged at finish")
for x in r.document_reads:
 b,e=m.stable_read(x["row"]["path"],x["row"]);need(e==x["entity"],"all original documents fully reobserved unchanged")
need(program.read_bytes()==raw,"entire original relation unchanged")
proof=emit("COMPLETE300_AND276_REOBSERVATION.json",enc(dict(schema="heptatorch.source147.same-preserved-original300-actual-reobservation.v1",original_control=dict(path=str(program),**pin(raw)),configuration=declaration,documents=r.document_reads,original_binding=r.binding_read,all300=observations,all276_control_keys=sorted(r.original_control_entities),new_copy_event_claimed=False,source_identity_substitution=False,original_fields_and_predicates_unchanged=True,full_SOURCE_admission=None)))
elapsed=time.monotonic()-start;CPU=time.process_time()-cpu;need(elapsed<=90 and CPU<=30,"actual original entity binding component budget")
report=dict(status="PASS_UNCHANGED_ORIGINAL_RELOCATION_ALL300_ACTUAL_ENTITIES_AND276_PREDICATES",original300_count=300,original276_count=276,complete_bytes=97308752,proof=proof,elapsed_seconds=elapsed,CPU_seconds=CPU,resource=dict(cpu_seconds=30,address_space_bytes=2147483648,alarm_seconds=90),same_original_H_destinations_reobserved=True,new_input_bank_is_separate_recovery_evidence=True,full_original_model_postcheck_executed=False,SOURCE_executed=False,models_executed=False,native_executed=False,full_SOURCE_admission=None)
rp=emit("REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp),sort_keys=True))
