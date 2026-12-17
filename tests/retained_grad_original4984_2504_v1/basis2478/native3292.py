import concurrent.futures,hashlib,importlib.util,json,subprocess,sys,time
from pathlib import Path
B=Path("/data/heptatorch-26f138-recovery/native_gap");C=Path("/data/heptatorch-26f138-recovery/native_gap/retained2478-candidate01")
D=Path("/data/heptatorch-26f138-retained2478-original4984-v1");R=D/"source";T=R/"tests"
O=D/"regressions3292-v1";O.mkdir(exist_ok=False)
L=T/"rankn_strided_chained_layout_legacy_v1";G=T/"rankn_strided_chained_layout_regression_v1"
def identity(p):
 raw=Path(p).read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+"\n")
payload=json.loads(Path("/data/heptatorch-26f138-retained2478-original4984-v1/source/tests/retained_grad_original4984_v1/legacy-payload.json").read_bytes())
for kind,directory in (("legacy",L),("direct",G)):
 for name,text in payload[kind].items():
  if name.endswith(".template"):
   name="native.py";text=text.replace("__ADMISSION_SHA__",identity(G/"admission.py")["sha256"])
  assert (directory/name).read_text()==text,"every prepared legacy source remains exact"
def load(path,name):
 spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);return module
legacy=load(L/"native.py","layout2436_exact_original1032")
direct=load(G/"native.py","layout2436_exact_original2260")
binary=C/"paired-v1/native-first/heptatorch";report=C/"paired-v1/report.json"
source,elf=legacy.SOURCE,legacy.NATIVE
build_legacy=legacy.bind(binary,report);build_direct=direct.bind(binary,report,source,elf)
reference1032=B/"actual-reference-v1/reference"
actual,oracle=legacy.reader.read(reference1032,legacy.cases.cases());assert len(actual)==1032
proof=dict(status="PASS_COMPLETE_ORIGINAL3292_SOURCE_ADMISSION",
 legacy_build=build_legacy,direct_build=build_direct,legacy_derivation=legacy.DERIVATION,
 reference1032=str(reference1032),reference=oracle,original_numerical_and_owner_predicates_unchanged=True)
dump(O/"admission-before.json",proof)
files=[dict(path=p.relative_to(R).as_posix(),**identity(p),content=p.read_text())
 for directory in (L,G) for p in sorted(directory.iterdir()) if p.is_file()]
dump(O/"publication.json",dict(status="SOURCE_ONLY_COMPLETE_ORIGINAL_GATE_DERIVATION",files=files))
sources={str(p.resolve()):identity(p) for p in set(legacy.producer_paths())|set(direct.producer_paths())}
sources[str(Path(__file__).resolve())]=identity(__file__);dump(O/"producers-before.json",sources)
refroot=Path("/data/heptatorch-26f138-build-integration-ci/strided2398-reference-v1/complete-reference/evidence")
plans=[("legacy1032",[sys.executable,"-I","-S","-B",str(L/"native.py"),
 "--runtime",str(binary),"--build-report",str(report),"--reference",str(reference1032),
 "--output",str(O/"legacy1032-native")])]
for label in ("original2088","layout112","version60"):
 argv=[sys.executable,"-I","-S","-B",str(G/("native.py" if label=="original2088" else "targeted.py")),
  "--runtime",str(binary),"--build-report",str(report),"--reference",str(refroot/(label+"-reference")),
  "--source-sha256",source,"--native-sha256",elf,"--output",str(O/(label+"-native"))]
 if label!="original2088":argv+=["--population",label]
 plans.append((label,argv))
dump(O/"plan.json",dict(argv=plans,max_concurrent_children=2,producer=identity(__file__),
 same_image=elf,all_original_populations_and_predicates_unchanged=True))
def run(plan):
 label,argv=plan;start=time.monotonic()
 with (O/(label+".stdout.bin")).open("xb") as out,(O/(label+".stderr.bin")).open("xb") as err:
  p=subprocess.run(argv,stdin=subprocess.DEVNULL,stdout=out,stderr=err,timeout=7200,check=False)
 result=dict(label=label,argv=argv,exit_code=p.returncode,stdout_EOF=True,stderr_EOF=True,
  stdout=identity(O/(label+".stdout.bin")),stderr=identity(O/(label+".stderr.bin")),elapsed_seconds=time.monotonic()-start)
 path=O/(label+"-native/report.json")
 if path.exists():
  saved=json.loads(path.read_bytes());result.update(report=identity(path),status=saved["status"],counts=saved["counts"])
 dump(O/(label+".process.json"),result);return result
results=[]
with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
 for future in concurrent.futures.as_completed([pool.submit(run,p) for p in plans]):
  result=future.result();results.append(result);print(json.dumps(result),flush=True)
after_legacy=legacy.bind(binary,report);after_direct=direct.bind(binary,report,source,elf)
assert after_legacy==build_legacy and after_direct==build_direct
assert all(identity(p)==pin for p,pin in sources.items()),"all complete producers unchanged"
assert legacy.reader.read(reference1032,legacy.cases.cases())[1]==oracle
dump(O/"admission-after.json",dict(legacy_build=after_legacy,direct_build=after_direct))
totals=dict(cases=sum(r.get("counts",{}).get("cases_attempted",r.get("counts",{}).get("cases",0)) for r in results),
 backward_success=sum(r.get("counts",{}).get("backward_success",0) for r in results))
passed=all(r["exit_code"]==0 and r["stderr"]["bytes"]==0 for r in results) and totals==dict(cases=3292,backward_success=13168)
summary=dict(status="PASS_UNCHANGED_ORIGINAL3292_NATIVE_REGRESSIONS" if passed else "FAIL_ORIGINAL3292_NATIVE_REGRESSION",
 results=sorted(results,key=lambda x:x["label"]),totals=totals,
 legacy_build=build_legacy,direct_build=build_direct,source_files=sources,
 original_numerical_and_owner_predicates_changed=False,actual_reference_recomputed=False,
 new1692_qualification_transferred=False)
dump(O/"report.json",summary);print(json.dumps(dict(status=summary["status"],totals=totals)),flush=True)
assert passed,"all original full population reports and process failures preserved"
