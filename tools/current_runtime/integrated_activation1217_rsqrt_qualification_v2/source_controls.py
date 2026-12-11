#!/usr/bin/env python3
"""Exercise exact source, raw-word comparison and pure-reader refusal controls only."""
import argparse,ast,hashlib,importlib.util,json,shutil,struct,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def sha(b):return hashlib.sha256(b).hexdigest()
def load(path,name):
 s=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(s);sys.modules[name]=m
 exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
 a=argparse.ArgumentParser();a.add_argument("--output",type=Path,required=True);args=a.parse_args()
 assert sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
 args.output.mkdir(parents=True,exist_ok=False)
 c=json.loads((HERE/"source-contract.json").read_bytes())
 watched={p:p.read_bytes() for p in sorted(HERE.rglob("*")) if p.is_file()}
 for name,pin in c["local_inputs"].items():assert sha((HERE/name).read_bytes())==pin
 project=load(HERE/"project.py","rsqrt_source_controls_project");project.verify_framework()
 common=load(HERE/"common.py","rsqrt_source_controls_common");inputs=common.input_contract()
 cases=load(HERE/"cases.py","rsqrt_source_controls_cases");rows=cases.cases()
 assert len(rows)==13276 and sum(x["requires_grad"] for x in rows)==13203
 assert cases.summary(rows)==inputs["matrix"] and cases.digest(rows)==inputs["cases_sha256"]
 assert len(cases.lifecycle_cases())==42 and cases.digest(cases.lifecycle_cases())==inputs["lifecycle_sha256"]
 gate=load(HERE/"gate.py","rsqrt_source_controls_gate")
 assert gate.command(19)==(3,65562,19) and gate.GRAPH==83
 original=(HERE/"derivation-originals/expm1-gate.py").read_text()
 start=original.index("def counter():");end=original.index("def command(handle):")
 original_numeric=original[start:end];assert (HERE/"gate.py").read_text().count(original_numeric)==1
 controls=[];positive_words=[0,0x80000000,0x3f800000,0xbf800000,1,0x80000001,0x7f7fffff,0xff7fffff,0x7f800000,0xff800000,0x7fc00001,0xffc00001,0x7fa12345,0xffa12345]
 for i,w in enumerate(positive_words):
  raw=struct.pack("<I",w);counter=gate.counter();gate.compare(raw,raw,"positive exact bits",counter);assert counter["words"]==1
  for bit in (0,22,31):
   wrong=struct.pack("<I",w^(1<<bit))
   try:gate.compare(wrong,raw,"actual changed bit",gate.counter())
   except AssertionError:controls.append(dict(kind="raw-word-bit-refusal",index=i,bit=bit))
   else:raise AssertionError("nonidentical word admitted")
 for left,right in ((b"",b"\0"*4),(b"\0"*4,b""),(b"\0",b"\0"),(b"\0"*3,b"\0"*3),(b"\0"*5,b"\0"*5),(b"\0"*8,b"\0"*4)):
  try:gate.compare(left,right,"whole word and byte length",gate.counter())
  except AssertionError:controls.append(dict(kind="whole-word-length-refusal",actual_bytes=len(left),expected_bytes=len(right)))
  else:raise AssertionError("invalid word extent admitted")
 reader=load(HERE/"read_record.py","rsqrt_source_controls_pure")
 events=[("subprocess.Popen",()),("os.system",()),("os.posix_spawn",()),("os.posix_spawnp",()),("os.fork",()),("os.forkpty",()),("resource.prlimit",()),("resource.setrlimit",()),("import",("torch",)),("import",("torch.nn",)),("open",("/proc",)),("open",("/proc/1/status",))]
 for event,arguments in events:
  try:reader.pure_audit(event,arguments)
  except RuntimeError:controls.append(dict(kind="pure-live-execution-refusal",event=event,arguments=list(arguments)))
  else:raise AssertionError("pure reader admitted live effect")
 reader.pure_audit("open",("/a/frozen/regular/file",))
 mutations=[
 ("wrong-selector","gate.py",'SELECTOR=65562','SELECTOR=65563'),
 ("wrong-graph","gate.py",'GRAPH=83','GRAPH=84'),
 ("relaxed-numeric-comparator","gate.py",'if actual != wanted:','if False:'),
 ("omit-full-owner-rollback","gate.py",'need(native.owner()==before,','need(True,'),
 ("omit-gradient-alias","gate.py",'and second==gradient','and True'),
 ("short-main-denominator","qualify.py",'completed==list(range(13276))','completed==list(range(13275))'),
 ("omit-full-source","qualify.py",'for path,raw in project.verify_inputs().items():','for path,raw in {}.items():'),
 ("omit-original-reference-custody","qualify.py",'receipt=strict.finish_oracle(state,args.output)','receipt={}'),
 ("pure-skip-counter-equality","read_record.py",'need(counters==report["numerical_checks"],','need(True,'),
 ("pure-skip-owner-census","read_record.py",'owners.observed==set(owners.rows)','True'),
 ("pure-skip-native-image-equality","read_record.py",'and report["native_sha256"]==profile["native_sha256"]','and True'),
 ("pure-skip-complete-frame-consumption","read_record.py",'need(replay.frames==process["frames"],','need(True,'),
 ("omit-fixed-reference-census","frozen_reference.py",'assert actual==catalog["paths"]','assert True'),
 ("omit-installed-custody","frozen_reference.py",'==12567','==12566')]
 with tempfile.TemporaryDirectory(prefix="mutations-",dir=args.output) as td:
  root=Path(td)
  for i,(label,name,before,after) in enumerate(mutations):
   target=root/str(i);shutil.copytree(HERE,target)
   p=target/name;raw=p.read_text();assert before in raw,(label,before);bad=raw.replace(before,after,1);assert bad!=raw;p.write_text(bad)
   altered=load(target/"project.py","rsqrt_source_controls_mutant_"+str(i))
   try:altered.verify_framework()
   except (AssertionError,KeyError):controls.append(dict(kind="actual-framework-source-refusal",name=label,path=name,sha256=sha(p.read_bytes())))
   else:raise AssertionError("altered framework admitted: "+label)
 for key,value in (("cases_sha256","0"*64),("lifecycle_sha256","0"*64),("lifecycle_cases",41)):
  with tempfile.TemporaryDirectory(prefix="input-",dir=args.output) as td:
   target=Path(td)/"source";shutil.copytree(HERE,target);path=target/"input-contract.json";obj=json.loads(path.read_bytes());obj[key]=value
   path.write_text(json.dumps(obj,sort_keys=True,indent=2)+"\n")
   altered=load(target/"project.py","rsqrt_source_controls_input_"+key)
   try:altered.verify_framework()
   except (AssertionError,KeyError):controls.append(dict(kind="complete-input-declaration-refusal",field=key))
   else:raise AssertionError("changed input declaration admitted")
 assert len(controls)==77
 assert {p:p.read_bytes() for p in sorted(HERE.rglob("*")) if p.is_file()}==watched
 report=dict(status="PASS_RSQRT_NATIVE_QUALIFIER_SOURCE_CONTROLS_ONLY",cases=13276,gradient_cases=13203,lifecycle_cases=42,positive_raw_words=len(positive_words),
  source_and_numeric_refusals=len(controls),controls=controls,complete_framework_inverses=len(json.loads((HERE/"framework-derivation.json").read_bytes())["complete_text_derivations"]),
  all_expected_words_and_inputs_unchanged=True,original_numeric_helper_sha256=sha(original_numeric.encode()),native_executed=False,Torch_executed=False,compiler_executed=False)
 (args.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
 print(json.dumps({k:report[k] for k in ("status","cases","gradient_cases","lifecycle_cases","source_and_numeric_refusals")},sort_keys=True),flush=True)
if __name__=="__main__":main()
