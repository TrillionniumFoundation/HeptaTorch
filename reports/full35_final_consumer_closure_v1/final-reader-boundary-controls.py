#!/usr/bin/env python3
"""Explicit synthetic final-join boundary controls; no original35/native/Torch."""
import argparse,ast,copy,gzip,hashlib,json,stat,sys,types
from pathlib import Path
def sha(raw):return hashlib.sha256(raw).hexdigest()
def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def module(path):
 raw=path.read_bytes();m=types.ModuleType(path.stem);m.__file__=str(path);sys.modules[path.stem]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--sources",required=True,type=Path);ap.add_argument("--output",required=True,type=Path);a=ap.parse_args()
 assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 a.output.mkdir()
 sources={p.name:dict(bytes=len(p.read_bytes()),sha256=sha(p.read_bytes()),mode=p.stat().st_mode&511)
          for p in a.sources.iterdir()if p.is_file()}
 subject=module(a.sources/"full35_process_family_binding.py")
 utility=module(a.sources/"f64_process_family_binding.py")
 custody=module(a.sources/"full35_execution_custody.py")
 for name,pin in subject.FIXED.items():
  if (a.sources/name).exists():assert sources[name]["sha256"]==pin,(name,sources[name],pin)
 for p in a.sources.glob("*.py"):ast.parse(p.read_bytes(),filename=str(p))
 inv=custody.original_inventories((a.sources/"original-qualifier.py").read_bytes())
 assert sources["original-scoped35.py"]["sha256"]==custody.SCOPED_SHA
 scoped=module(a.sources/"original-scoped35.py")
 assert len(inv["GROUPS"])==35 and tuple(name for name,count in scoped.GROUPS)==inv["GROUPS"]
 assert sum(count for name,count in scoped.GROUPS)==16365
 assert len(set(inv["GROUPS"])-set(custody.SEPARATE_GROUPS))==21
 assert set(subject.ARCHIVED_GROUPS)<=set(custody.SEPARATE_GROUPS)
 positive=[dict(name="full-actual-source-syntax-and-original35-inventory",
                 source_rows=sources,groups=inv,execution_predicates_executed=False)]
 layout=subject.legacy_layout(a.output/"native")
 assert layout["current35"]==dict(capture_output=a.output/"native/current35/observer",
  original_report=a.output/"native/current35/original-report.json",population_report=a.output/"native/current35/observer-report.json")
 assert layout["live32"]==dict(capture_output=a.output/"native/live32/original",
  original_report=a.output/"native/live32/original/original-report.json",population_report=a.output/"native/live32/original/report.json")
 positive.append(dict(name="original-live32-nested-output-and-current35-observer-layout",
  layout={k:{key:str(path)for key,path in row.items()}for k,row in layout.items()},
  source_review_correction_not_a_numeric_run=True))
 rejected=[]
 def reject(name,fn):
  try:fn()
  except (AssertionError,ValueError,KeyError,TypeError,FileNotFoundError)as e:
   rejected.append(dict(name=name,error=repr(e)));return
  raise AssertionError("accepted negative: "+name)
 physical=utility.StreamingInputs()
 candidate=a.output/"candidate";candidate.mkdir()
 original=candidate/"original.py";original.write_bytes(b"# complete source\n")
 rel="original.py";pin=sha(original.read_bytes());record=dict(bytes=original.stat().st_size,sha256=pin,mode=original.stat().st_mode&511)
 config={"helper_inputs":{rel:pin}};gate={"inputs":{str(original):record}}
 closure=subject.gate_sources(candidate,gate,config,[original],physical.bind)
 assert closure=={rel:record}
 positive.append(dict(name="complete-source-gate-helper-record",proof=closure))
 bad=copy.deepcopy(gate);bad["inputs"][str(original)]["mode"]^=64
 reject("source-gate-mode",lambda:subject.gate_sources(candidate,bad,config,[original],physical.bind))
 reject("source-gate-missing-input",lambda:subject.gate_sources(candidate,{"inputs":{}},config,[original],physical.bind))
 outside=a.output/"outside.py";outside.write_bytes(b"outside")
 reject("consumer-outside-frozen-candidate",lambda:subject.gate_sources(candidate,gate,config,[outside],physical.bind))
 badconfig={"helper_inputs":{rel:"f"*64}}
 reject("source-config-wrong-whole-sha",lambda:subject.gate_sources(candidate,gate,badconfig,[original],physical.bind))
 capture=a.output/"capture";(capture/"kind"/"expected").mkdir(parents=True)
 subject.exact_capture_roots(capture,{"kind":["expected"]})
 positive.append(dict(name="independently-named-capture-population",synthetic=True))
 reject("capture-extra-required-kind",lambda:subject.exact_capture_roots(capture,{"kind":["expected"],"other":[]}))
 reject("capture-extra-required-child",lambda:subject.exact_capture_roots(capture,{"kind":["expected","absent"]}))
 (capture/"kind"/"extra").mkdir()
 reject("unlisted-actual-capture",lambda:subject.exact_capture_roots(capture,{"kind":["expected"]}))
 (capture/"kind"/"extra").rmdir()
 pairs={"first":[1]};subject.merge_groups(pairs,{"second":[2]});assert pairs=={"first":[1],"second":[2]}
 reject("group-two-population-authorities",lambda:subject.merge_groups(pairs,{"first":[3]}))
 positive.append(dict(name="disjoint-original-population-authorities",synthetic=True))

 witness=a.output/"complete-input.bin";witness.write_bytes(b"explicit synthetic complete bytes")
 wrow=dict(bytes=len(witness.read_bytes()),sha256=sha(witness.read_bytes()),mode=witness.stat().st_mode&511)
 records={str(witness):wrow}
 coord=a.output/"f64-execution.json";coord_raw=enc({"explicit_synthetic_control":True});coord.write_bytes(coord_raw)
 execution=dict(actual_build_sha256="b"*64,source_gate_sha256="c"*64,
   complete_original_arguments={"--f64-execution-report":str(coord),"--expected-f64-execution-sha256":sha(coord_raw)})
 policy={"domains":{"f64":{"capture_root":str(a.output/"f64-capture")}}}
 expected=[dict(pid=1000+i,start_ticks=2000+i,image_sha256=subject.IMAGE,exit_code=0,
               minimum_entry_calls=1,wire_sha256_counts={"d"*64:1})for i in range(1175)]
 population=dict(process_capture_root=policy["domains"]["f64"]["capture_root"],
   complete_original_population=dict(complete_native_processes=1175),expected_native_processes=expected)
 family=dict(status="PASS_COMPLETE_OBSERVED_FAMILY_DOMAIN",
   family_preconditions_observed_for_all_expected_processes=True,complete_native_processes=1175,
   observer_source_sha256=subject.OBSERVER,original_minimum_entry_calls=1175,
   original_required_wire_occurrences=1175,whole_file_reads=records)
 inner=dict(status="PASS_COMPLETE_F64_ORIGINAL_PHYSICAL_AND1175_FAMILY_PROCESS_JOIN",
  source_gate_sha256="c"*64,source_sha256=subject.SOURCE,native_sha256=subject.IMAGE,
  actual_build_sha256="b"*64,cases=1124,native_sessions=1175,original35_qualified=False,
  original_coordinator=json.loads(coord_raw),complete_original_process_population=population,
  complete_family_replay=family,inputs=records)
 prior=dict(status="PASS_JOINT_F64_COMPLETE_ORIGINAL_REPLAY_AND_FROZEN_DOMAINS",
  cases=1124,native_sessions=1175,source_sha256=subject.SOURCE,native_sha256=subject.IMAGE,
  actual_build_sha256="b"*64,source_gate_sha256="c"*64,original35_qualified=False,
  all_inputs_unchanged=True,prior_source_gate_transferred=False,
  complete_original_F64_result=inner,complete_domain_population=dict(policy=policy,role="f64"),
  complete_joint_source_readback=dict(policy=policy),inputs=records)
 def saved(name,value):
  p=a.output/(name+".json.gz");raw=gzip.compress(enc(value),mtime=0);p.write_bytes(raw);return p,sha(raw)
 path,digest=saved("valid-synthetic-F64",prior)
 result=subject.read_f64_family(path,digest,execution,policy,utility,utility.StreamingInputs().bind)
 assert result["complete_result"]==prior and result["full_prior_input_census_independently_reread"]
 positive.append(dict(name="full-prior-report-and-nested-physical-input-recheck",
                      report_wholly_synthetic=True,proof=result))
 reject("wrong-full-F64-gzip-pin",lambda:subject.read_f64_family(path,"0"*64,execution,policy,utility,utility.StreamingInputs().bind))
 mutations=[
 ("outer-status",("status",),"FAIL"),
 ("outer-cases-bool",("cases",),True),
 ("outer-sessions-bool",("native_sessions",),True),
 ("different-source-gate",("source_gate_sha256",),"f"*64),
 ("different-cold-build",("actual_build_sha256",),"f"*64),
 ("different-native-image",("native_sha256",),"f"*64),
 ("prior-qualification-transfer",("prior_source_gate_transferred",),True),
 ("early-original35-qualification",("original35_qualified",),True),
 ("inner-status",("complete_original_F64_result","status"),"FAIL"),
 ("inner-sessions-bool",("complete_original_F64_result","native_sessions"),True),
 ("wrong-whole-original-coordinator",("complete_original_F64_result","original_coordinator"),{}),
 ("wrong-capture-domain",("complete_domain_population","role"),"full35"),
 ("wrong-whole-policy",("complete_joint_source_readback","policy"),{}),
 ("wrong-population",("complete_original_F64_result","complete_original_process_population","complete_original_population","complete_native_processes"),1174),
 ("family-domain-failed",("complete_original_F64_result","complete_family_replay","family_preconditions_observed_for_all_expected_processes"),False),
 ("wrong-family-count",("complete_original_F64_result","complete_family_replay","complete_native_processes"),1174),
 ("wrong-family-producer",("complete_original_F64_result","complete_family_replay","observer_source_sha256"),"e"*64),
 ("lost-required-wire",("complete_original_F64_result","complete_family_replay","original_required_wire_occurrences"),1174),
 ("family-input-mode",("complete_original_F64_result","complete_family_replay","whole_file_reads",str(witness),"mode"),0o777),
 ("outer-input-bytes",("inputs",str(witness),"bytes"),1),
 ("inner-input-sha",("complete_original_F64_result","inputs",str(witness),"sha256"),"e"*64)]
 for name,keys,value in mutations:
  clone=copy.deepcopy(prior);at=clone
  for key in keys[:-1]:at=at[key]
  at[keys[-1]]=value
  changed,pin=saved(name,clone)
  reject(name,lambda changed=changed,pin=pin:subject.read_f64_family(changed,pin,execution,policy,utility,utility.StreamingInputs().bind))
 reject("duplicate-json-key",lambda:subject.strict(b'{"a":1,"a":2}'))
 reject("nonfinite-json",lambda:subject.strict(b'{"a":NaN}'))
 archive_rows={};serial=9000
 for name,count in subject.ARCHIVED_COUNTS.items():
  archive_rows[name]={"expected_native_processes":[]}
  for ignored in range(count):
   serial+=1
   archive_rows[name]["expected_native_processes"].append(dict(pid=serial,start_ticks=serial+10000,
    image_sha256=subject.IMAGE,exit_code=0,minimum_entry_calls=1,wire_sha256_counts={"a"*64:1}))
 archive=dict(status="PASS_COMPLETE_EIGHT_ARCHIVED_PROCESS_POPULATIONS",groups=archive_rows,
  expected_native_processes=[r for group in archive_rows.values()for r in group["expected_native_processes"]],
  all_original_inputs_unchanged=True)
 expectation=module(a.sources/"full35_process_expectations.py")
 def archive_call(value):
  loaded={"full35_archived_process_identity.py":types.SimpleNamespace(readback_population=lambda *args:value),
   "full35_entry_classifier.py":types.SimpleNamespace(classify_session_body=lambda *args:None),
   "full35_process_expectations.py":expectation}
  return subject.archived_populations(candidate,a.output/"native",{"explicit_synthetic":True},loaded,physical.bind)
 archive_groups,whole=archive_call(archive)
 assert whole is archive and sum(map(len,archive_groups.values()))==317
 positive.append(dict(name="all-eight-original-archive-population-counts",explicit_synthetic=True,
  group_counts={k:len(v)for k,v in archive_groups.items()},complete_population=whole))
 bad=copy.deepcopy(archive);bad["status"]="PASS"
 reject("archive-inexact-status",lambda:archive_call(bad))
 bad=copy.deepcopy(archive);bad["all_original_inputs_unchanged"]=1
 reject("archive-bool-source-custody",lambda:archive_call(bad))
 bad=copy.deepcopy(archive);bad["groups"].pop("half47")
 reject("archive-missing-group",lambda:archive_call(bad))
 bad=copy.deepcopy(archive);bad["groups"]["other"]={"expected_native_processes":[]}
 reject("archive-extra-group",lambda:archive_call(bad))
 bad=copy.deepcopy(archive);bad["groups"]["bool27"]["expected_native_processes"].pop()
 reject("archive-case-count-substituted-for-process-count",lambda:archive_call(bad))
 bad=copy.deepcopy(archive);bad["expected_native_processes"].pop()
 reject("archive-incomplete-flat-population",lambda:archive_call(bad))
 bad=copy.deepcopy(archive);bad["groups"]["bool27"]["expected_native_processes"][0]["pid"]=True
 reject("archive-boolean-process-identity",lambda:archive_call(bad))
 bad=copy.deepcopy(archive);bad["expected_native_processes"][0]=dict(bad["expected_native_processes"][0],start_ticks=999999)
 reject("archive-flat-group-population-disagreement",lambda:archive_call(bad))

 needcounts=(len(positive),len(rejected));assert needcounts==(7,40),needcounts
 physical.recheck()
 assert sources=={p.name:dict(bytes=len(p.read_bytes()),sha256=sha(p.read_bytes()),mode=p.stat().st_mode&511)
          for p in a.sources.iterdir()if p.is_file()}
 result=dict(schema="heptatorch.full35.final-reader.source-and-synthetic-boundary-controls.v1",
  status="PASS_SOURCE_AND_EXPLICIT_SYNTHETIC_FINAL_BOUNDARIES_ONLY",
  positive_controls=len(positive),rejected_controls=len(rejected),positive=positive,rejected=rejected,
  complete_source_inputs_before=sources,complete_source_inputs_after=sources,
  actual_native_processes=0,Torch_imports=0,actual_original35_executed=False,
  complete_final_verify_executed=False,synthetic_F64_statuses_do_not_grant_qualification=True,
  all_original_numeric_owner_and_family_gates_still_required=True)
 (a.output/"report.json").write_bytes(enc(result))
 print(json.dumps({k:result[k]for k in ("status","positive_controls","rejected_controls")}))
if __name__=="__main__":main()
