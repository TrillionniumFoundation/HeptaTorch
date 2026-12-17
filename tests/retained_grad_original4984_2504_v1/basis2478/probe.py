import ast,gzip,hashlib,importlib.util,json,shutil,sys,time,traceback
from pathlib import Path
B=Path("/data/heptatorch-26f138-recovery/native_gap")
C=Path("/data/heptatorch-26f138-recovery/native_gap/retained2478-candidate01");D=Path("/data/heptatorch-26f138-retained2478-original4984-v1");assert D.is_dir()
R=D/"source";assert R.is_dir()
G=R/"tests/rankn_strided_chained_layout_v1"
def identity(p):
 raw=Path(p).read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+"\n")
payload=json.loads(Path("/data/heptatorch-26f138-retained2478-original4984-v1/source/tests/retained_grad_original4984_v1/native-payload.json").read_bytes())
for name,text in payload.items():
 p=G/name
 assert p.read_text()==text,"every prepared complete probe producer"
 if p.suffix==".py":ast.parse(text)
spec=importlib.util.spec_from_file_location("layout2436_full_actual_gate",G/"native.py")
native=importlib.util.module_from_spec(spec);spec.loader.exec_module(native)
native.need(native.derive()[1]==native.DERIVATION,"whole derivation remains callable after complete imports")
binary=C/"paired-v1/native-first/heptatorch";build=C/"paired-v1/report.json"
proof=native.bind(binary,build)
recipes=native.cases.cases()
reference=B/"chain-layout1692-referencefix-v2/actual-reference-v2/reference"
actual,reference_proof=native.reader.read(reference,recipes)
sources={str(p):identity(p) for p in native.producer_paths()}
dump(D/"preflight.json",dict(status="PASS2436_GATE_FULL_BASELINE_INVERSE_AND_ACTUAL_REFERENCE",
 native_source=identity(G/"native.py"),specification=identity(G/"native-edits.json"),
 derivation=native.DERIVATION,build=proof,reference=reference_proof,population_sha256=native.POPULATION,
 full_cases=len(recipes),producers=sources,core_candidate_unchanged=True))
P=D/"probe48-v1";P.mkdir(exist_ok=False)
selected=list(range(24))+list(range(len(recipes)-24,len(recipes)))
dump(P/"selection.json",dict(indices=selected,ids=[recipes[i]["id"] for i in selected],
 full_population_sha256=native.POPULATION,full_population_not_claimed=True))
results=[]
for index in selected:
 row,observed=recipes[index],actual[index];O=P/("case-%04d"%index);O.mkdir()
 run=native.Runner(binary,O,owner_cas=True)
 try:
  result=native.execute(run,row,observed)
 except BaseException as error:
  capture_error=None
  try:run.owner("unexpected-probe-full-owner")
  except BaseException as capture:capture_error=repr(capture)
  result=dict(id=row["id"],status="FAIL2436_PROBE_CAPTURE",error=repr(error),traceback=traceback.format_exc(),
   owner_capture_error=capture_error)
 finally:
  run.finish()
 result["session"]=dict(frames=run.calls,owner_observations=run.owners,rollback_frames=run.rollbacks,
  exit_code=run.session.exit_code,stdout_EOF=True,stderr_EOF=True,owner_storage=run.cas.report())
 dump(O/"result.json",result);results.append(result)
 print(json.dumps(dict(index=index,id=row["id"],status=result["status"],
  differences=len(result.get("actual_differences",[])),refusal=result.get("construction_refusal"),
  error=result.get("error"))),flush=True)
native.need(native.bind(binary,build)==proof and native.reader.read(reference,recipes)[1]==reference_proof,
 "entire native image and actual reference remain unchanged")
native.need(all(identity(p)==pin for p,pin in sources.items()),"every probe producer unchanged")
passed=all(r["status"]=="PASS_NATIVE2436_ACTUAL_CHAIN_LAYOUT_CASE" for r in results)
dump(P/"report.json",dict(status="PASS2436_FIRST_AND_DEEPEST48_ACTUAL_PROBE" if passed else "FAIL2436_ACTUAL_PROBE",
 selected=selected,results=results,build=proof,reference=reference_proof,full1692_qualified=False))
print(json.dumps(dict(status="PASS2436_FIRST_AND_DEEPEST48_ACTUAL_PROBE" if passed else "FAIL2436_ACTUAL_PROBE",
 cases=len(results),failed=sum(r["status"]!="PASS_NATIVE2436_ACTUAL_CHAIN_LAYOUT_CASE" for r in results))),flush=True)
