#!/usr/bin/env python3
"""Explicit synthetic wire/population controls; no HIA or Torch executes."""
import argparse, collections, copy, hashlib, json, os, struct, sys, types
from pathlib import Path
PINS = {
 "full35_process_expectations.py":"9cbf9d51bb6bd285c47cdf46d4ffd2729972ddb301018dadddd56cfbc57604ad",
 "full35_entry_classifier.py":"7fd5bcd4730cc8a920a3e80c906cf211f9592c561ad16ed986229aa0647900e7",
 "full35_entry_classifier_basis.json":"cb1f451e4fbfabb5803abb638420119b4140b5d35d5afb8e0d2e53f1186b4c63",
 "resource_process_identity.py":"e7bcf597971aed6fb788a210c21acbc016ea07815ecd649a9fe0bb39a747a81b"}
def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def load(path):
 raw=path.read_bytes();assert sha(raw)==PINS[path.name]
 m=types.ModuleType(path.stem);m.__file__=str(path);sys.modules[path.stem]=m
 exec(compile(raw,str(path),"exec",dont_inherit=True),m.__dict__)
 return m
def main():
 ap=argparse.ArgumentParser();ap.add_argument("--sources",required=True,type=Path);ap.add_argument("--output",required=True,type=Path);a=ap.parse_args()
 assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
 a.output.mkdir();before={str(p):dict(bytes=len(p.read_bytes()),sha256=sha(p.read_bytes()),mode=p.stat().st_mode&511) for p in [a.sources/n for n in PINS]}
 for p,r in before.items():assert r["sha256"]==PINS[Path(p).name]
 subject=load(a.sources/"full35_process_expectations.py");classifier=load(a.sources/"full35_entry_classifier.py");basis=load(a.sources/"resource_process_identity.py")
 bound={}
 def bind(path,expected=None):
  p=Path(path);before=p.stat();raw=p.read_bytes();after=p.stat()
  assert before==after and before.st_nlink==1 and p.resolve()==p
  assert expected is None or sha(raw)==expected
  row=dict(bytes=len(raw),sha256=sha(raw),mode=before.st_mode&511)
  assert str(p) not in bound or bound[str(p)]==row
  bound[str(p)]=row
  return raw
 magic=3688527548797375560
 valid=struct.pack("<4Q",magic,1,96,0)+bytes(64)
 invalid=b""
 stale=struct.pack("<4Q",magic,1,97,0)+bytes(64)
 def stream(name,bodies):
  p=a.output/name;p.write_bytes(b"".join(struct.pack("<8sQ",b"HTOWNR01",len(b))+b for b in bodies));p.chmod(0o600)
  raw=p.read_bytes();return dict(path=str(p),bytes=len(raw),sha256=sha(raw),mode=0o600)
 def row(bodies,pid=123,start=456):
  return dict(pid=pid,start_ticks=start,image_sha256="a"*64,exit_code=0,minimum_entry_calls=len(bodies),wire_sha256_counts=dict(sorted(collections.Counter(sha(b)for b in bodies).items())))
 rec=stream("repeated-and-invalid.frames.bin",[valid,invalid,valid]);original=row([valid,invalid,valid])
 mixed=subject.session_expectation(original,[rec],basis,classifier,bind)
 assert mixed["expected_native_process"]["minimum_entry_calls"]==2
 assert mixed["expected_native_process"]["wire_sha256_counts"]=={sha(valid):2}
 assert mixed["source_proved_no_entry_occurrences"]==1 and mixed["original_wire_occurrences"]==3
 assert subject.same(mixed["original_expected_native_process"],original)
 assert [x["required_entry_calls"]for x in mixed["complete_original_frames"]]==[1,0,1]
 assert all(x["classification"]["actual_owner_bytes_supplied"]is False for x in mixed["complete_unique_source_classifications"].values())
 badrec=stream("only-invalid.frames.bin",[invalid,stale])
 bad=subject.session_expectation(row([invalid,stale],124),[badrec],basis,classifier,bind)
 assert bad["expected_native_process"]["minimum_entry_calls"]==0 and bad["expected_native_process"]["wire_sha256_counts"]=={}
 rec2=stream("more-valid.frames.bin",[valid])
 multiple=subject.session_expectation(row([valid,invalid,valid,valid],125),[rec,rec2],basis,classifier,bind)
 assert multiple["expected_native_process"]["wire_sha256_counts"]=={sha(valid):3}
 names=["synthetic-group-%02d"%n for n in range(35)]
 groups={name:[dict(mixed["expected_native_process"],pid=1000+n,start_ticks=2000+n)]for n,name in enumerate(names)}
 groups[names[1]].append(dict(bad["expected_native_process"],pid=4000,start_ticks=5000))
 combined=subject.combine(groups,names,{"a"*64})
 assert combined["complete_native_processes"]==36 and combined["complete_required_entry_occurrences"]==70
 positive=[dict(name="all-complete-duplicate-wire-occurrences",proof=mixed),dict(name="all-invalid-zero-obligation",proof=bad),dict(name="ordered-multiple-original-streams",proof=multiple),dict(name="all35-independent-populations-with-zero-entry-process",proof=combined)]
 rejected=[]
 def reject(name,call):
  try:call()
  except (AssertionError,ValueError,KeyError,TypeError,FileNotFoundError) as error:rejected.append(dict(name=name,error=repr(error)));return
  raise AssertionError("accepted negative: "+name)
 def altered_identity(**kw):return dict(original,**kw)
 for name,mut in [
 ("bool-pid",{"pid":True}),("bool-birth",{"start_ticks":True}),("zero-birth",{"start_ticks":0}),
 ("bool-exit",{"exit_code":False}),("failure-exit",{"exit_code":1}),("bool-minimum",{"minimum_entry_calls":True}),
 ("upper-image",{"image_sha256":"A"*64}),("wrong-sum",{"minimum_entry_calls":2}),
 ("zero-wire-count",{"wire_sha256_counts":{sha(valid):0}}),
 ("bool-wire-count",{"minimum_entry_calls":1,"wire_sha256_counts":{sha(valid):True}})]:
  reject(name,lambda mut=mut:subject.identity(altered_identity(**mut)))
 reject("extra-independent-field",lambda:subject.identity(dict(original,from_trace=True)))
 reject("missing-independent-field",lambda:subject.identity({k:v for k,v in original.items()if k!="start_ticks"}))
 reject("duplicate-original-request-path",lambda:subject.request_streams([rec,rec],basis,bind))
 reject("wrong-original-request-sha",lambda:subject.request_streams([dict(rec,sha256="b"*64)],basis,bind))
 reject("wrong-original-request-length",lambda:subject.request_streams([dict(rec,bytes=rec["bytes"]-1)],basis,bind))
 reject("wrong-original-request-mode",lambda:subject.request_streams([dict(rec,mode=0o644)],basis,bind))
 reject("missing-complete-request-population",lambda:subject.request_streams([],basis,bind))
 truncated=a.output/"truncated.frames.bin";truncated.write_bytes(b"HTOWNR01")
 tr=dict(path=str(truncated),bytes=8,sha256=sha(truncated.read_bytes()),mode=truncated.stat().st_mode&511)
 reject("truncated-original-frame",lambda:subject.request_streams([tr],basis,bind))
 link=a.output/"linked.frames.bin";link.symlink_to(Path(rec["path"]))
 reject("indirect-original-request",lambda:subject.request_streams([dict(rec,path=str(link))],basis,bind))
 missing=row([valid,invalid])
 reject("dropped-duplicate-wire",lambda:subject.session_expectation(missing,[rec],basis,classifier,bind))
 fake=dict(original,wire_sha256_counts={sha(valid):1,sha(invalid):2})
 reject("same-count-wrong-multiplicity",lambda:subject.session_expectation(fake,[rec],basis,classifier,bind))
 def bad_classifier(**changes):
  def classify_session_body(body,output_capacity=None):
   p=classifier.classify_session_body(body,output_capacity)
   return dict(p,**changes)
  return types.SimpleNamespace(classify_session_body=classify_session_body)
 for name,changes in [
 ("bool-minimum-classification",dict(minimum_entry_calls=True)),
 ("fabricated-owner",dict(actual_owner_bytes_supplied=True)),
 ("trace-inferred-obligation",dict(actual_entry_inferred_without_hardware=True)),
 ("false-entry-with-required-count",dict(reached_entry=False)),
 ("wrong-valid-obligation",dict(obligation="SOURCE_PROVED_NO_ENTRY"))]:
  reject(name,lambda changes=changes:subject.session_expectation(original,[rec],basis,bad_classifier(**changes),bind))
 reject("invalid-frame-with-unproved-route",lambda:subject.session_expectation(row([invalid,stale]),[badrec],basis,bad_classifier(route="other"),bind))
 reject("missing-original-group",lambda:subject.combine({k:v for k,v in groups.items()if k!=names[0]},names,{"a"*64}))
 reject("extra-original-group",lambda:subject.combine(dict(groups,extra=groups[names[0]]),names,{"a"*64}))
 reject("duplicate-original-name",lambda:subject.combine(groups,names[:-1]+names[:1],{"a"*64}))
 reject("empty-original-process-population",lambda:subject.combine(dict(groups,**{names[0]:[]}),names,{"a"*64}))
 duplicate=copy.deepcopy(groups);duplicate[names[1]][0]=duplicate[names[0]][0]
 reject("same-process-in-two-groups",lambda:subject.combine(duplicate,names,{"a"*64}))
 reject("image-outside-frozen-bundle",lambda:subject.combine(groups,names,{"b"*64}))
 zero={n:[dict(bad["expected_native_process"],pid=6000+i,start_ticks=7000+i)]for i,n in enumerate(names)}
 reject("no-required-entry-across-entire-suite",lambda:subject.combine(zero,names,{"a"*64}))
 assert len(positive)==4 and len(rejected)==34,(len(positive),len(rejected))
 after={str(p):dict(bytes=len(p.read_bytes()),sha256=sha(p.read_bytes()),mode=p.stat().st_mode&511) for p in [a.sources/n for n in PINS]}
 assert before==after
 for p,r in list(bound.items()):assert bind(p,r["sha256"]) is not None
 report=dict(schema="heptatorch.full35.process-expectations.synthetic-controls.v1",status="PASS_SOURCE_AND_EXPLICIT_SYNTHETIC_WIRE_CONTROLS",
  positive_controls=len(positive),rejected_controls=len(rejected),positive=positive,rejected=rejected,
  source_inputs_before=before,source_inputs_after=after,complete_wire_inputs=bound,
  original_case_metadata_is_synthetic=True,actual_native_processes=0,Torch_imports=0,
  actual_original35_executed=False,numerical_or_owner_qualification_transferred=False)
 (a.output/"report.json").write_bytes(encoded(report))
 print(json.dumps(dict(status=report["status"],positive=len(positive),rejected=len(rejected))))
if __name__=="__main__":main()
