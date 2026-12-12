"""Create-only complete selected continuation; no native or Torch execution."""
import ast,hashlib,importlib.util,json,stat,sys,types
from pathlib import Path
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
C=B/"continuation-inputs";N=B/"original35-exact1247-three-source-domain-repair-v1"
P=N/"prepared-v1/candidate";L=N/"post-failure-legacy-source-v1";R=N/"post-failure-resource-source-recovery-v1"
S=N/"selected-continuation-source-v1";O=N/"selected-continuation-installation-v1"
OLD=N/"execution-v1/original35-complete/original35/native"
BUILD=B/"softmax-exact1247-recovery-unique-cold-v2/two-cold/native-1"
PAYLOAD=C/"prepare-original35-selected-three-v1-payload.json"
PAYLOAD_SHA="159af2cbf149a5959017bd70321673b6d8462e216bf0c1608ce5090ec1ac7ef3"
def sha(b):return hashlib.sha256(b).hexdigest()
def need(v,s):
 if not v:raise AssertionError(s)
external={}
def read(p,digest=None,size=None):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode),"regular source")
 b=p.read_bytes();z=p.stat()
 need((a.st_dev,a.st_ino,a.st_size,a.st_mode,a.st_mtime_ns,a.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mode,z.st_mtime_ns,z.st_ctime_ns),"stable complete source")
 need(digest is None or sha(b)==digest,"SHA "+str(p));need(size is None or len(b)==size,"size "+str(p))
 row=dict(bytes=len(b),sha256=sha(b),mode=stat.S_IMODE(z.st_mode))
 need(str(p)not in external or external[str(p)]==row,"same file all reads")
 external[str(p)]=row;return b
def put(relative,b,mode=0o644):
 p=S/relative;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b)
 p.chmod(mode);need(p.read_bytes()==b and stat.S_IMODE(p.stat().st_mode)==mode,"complete write readback")
 return dict(bytes=len(b),sha256=sha(b),mode=mode)
def js(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def edit(raw,edits):
 a=raw
 for e in edits:
  x=e["before"].encode();y=e["after"].encode()
  need(a.count(x)==e["count"],"unique literal edit "+x[:70].decode());a=a.replace(x,y,e["count"])
 back=a
 for e in reversed(edits):
  x=e["before"].encode();y=e["after"].encode()
  need(back.count(y)==e["count"],"unique full inverse");back=back.replace(y,x,e["count"])
 need(back==raw,"whole byte inverse");return a
need(not sys.flags.optimize and not S.exists()and not O.exists(),"fresh exact isolated source/output")
payload=json.loads(read(PAYLOAD,PAYLOAD_SHA))
need(payload["schema"]=="heptatorch.original35.selected-continuation-preparer-payload.v1","payload")
for section in("programs","evidence"):
 for item in payload[section].values():
  need(sha(item["text"].encode())==item["sha256"]and len(item["text"].encode())==item["bytes"],"entire inline bytes")
S.mkdir();O.mkdir()
local={}
for name,item in payload["programs"].items():
 need(Path(name).name==name and name.endswith(".py"),"program name")
 compile(item["text"],name,"exec",dont_inherit=True,optimize=0)
 local[name]=put(name,item["text"].encode())
for name,item in payload["evidence"].items():
 need(Path(name).name==name,"evidence name")
 local["evidence/"+name]=put("evidence/"+name,item["text"].encode())
coordinator=read(P/"tests/qualify_current_runtime.py","1b46e10d1780586872677ca588becdc77af1eee7e93246090894598cebc23aae",125504)
node=[x for x in ast.parse(coordinator).body if isinstance(x,ast.FunctionDef)and x.name=="main"]
need(len(node)==1,"one original main")
old_main=ast.get_source_segment(coordinator.decode(),node[0])
new_main='''def main(argv=None):
    support_path=Path(__file__).resolve().with_name("selected_support.py")
    support_raw=support_path.read_bytes()
    require(sha(support_raw)=="681a73160c1ef8a7082ce63398e11dd9ca115dad9f13b0ec5895762cad7cde71","whole selected continuation support")
    support_spec=importlib.util.spec_from_file_location("original35_selected_continuation_support",support_path)
    support=importlib.util.module_from_spec(support_spec)
    exec(compile(support_raw,str(support_path),"exec",dont_inherit=True,optimize=0),support.__dict__)
    return support.run(globals(),Path(__file__).resolve(),argv)'''
coordinator_edits=[
 dict(before='_successor_path = Path(__file__).resolve().parents[1] / "tools/current_runtime/successor_admission/runtime.py"',
      after='_successor_path = Path('+repr(str(P))+') / "tools/current_runtime/successor_admission/runtime.py"',count=1),
 dict(before="ROOT = Path(__file__).resolve().parents[1]\n",after="ROOT = Path("+repr(str(P))+")\n",count=1),
 dict(before=old_main,after=new_main,count=1)]
after=edit(coordinator,coordinator_edits);compile(after,"run.py","exec",dont_inherit=True,optimize=0)
local["origin/qualify_current_runtime.py"]=put("origin/qualify_current_runtime.py",coordinator)
local["run.py"]=put("run.py",after)
before_defs={x.name:ast.get_source_segment(coordinator.decode(),x)for x in ast.parse(coordinator).body if isinstance(x,(ast.FunctionDef,ast.ClassDef))}
after_defs={x.name:ast.get_source_segment(after.decode(),x)for x in ast.parse(after).body if isinstance(x,(ast.FunctionDef,ast.ClassDef))}
need(before_defs.keys()==after_defs.keys()and [k for k in before_defs if before_defs[k]!=after_defs[k]]==["main"],"all old functions retained apart from controller main")
for name in("qualify_legacy","qualify_sum32","qualify_resource7","Inputs"):
 local["original-functions/"+name+".py"]=put("original-functions/"+name+".py",(before_defs[name]+"\n").encode())
legacy_contract=json.loads(read(L/"source-contract.json","ced48bf6c375d8dbaca4c7fbc0202cc51af6cf3b0edb8a197dcb8960a6fe1d85",1200))
for name,row in legacy_contract["local_inputs"].items():
 b=read(L/name,row["sha256"],row["bytes"])
 local["legacy/"+name]=put("legacy/"+name,b,stat.S_IMODE((L/name).stat().st_mode))
resource_contract=json.loads(read(R/"source-contract.json","ac7f1bdb8d162a50ac55644f82f9f012ec79e25ccfb7459317e19efcd8d6d1df",1344))
for name,row in resource_contract["local_inputs"].items():
 b=read(R/name,row["sha256"],row["bytes"])
 local["resources/"+name]=put("resources/"+name,b,stat.S_IMODE((R/name).stat().st_mode))
raw=read(P/"tests/current_runtime_resources/sources.json","863e4cc4a101d6280c8cfc69090e1097bcd6e0df7f9c8508a3c74a39d2e0b96a",42049)
local["resources/sources.json"]=put("resources/sources.json",raw,stat.S_IMODE((P/"tests/current_runtime_resources/sources.json").stat().st_mode))
old_resource=read(P/"tests/current_runtime_resources/qualify.py","7b635148466f83a5d2a215c5a9f5a3b34b303e5706c35c6536f9b3460657274c",19597)
resource_edits=[
 dict(before='_successor_path = Path(__file__).resolve().parents[2] / "tools/current_runtime/successor_admission/runtime.py"',
      after='_successor_path = Path('+repr(str(P))+') / "tools/current_runtime/successor_admission/runtime.py"',count=1),
 dict(before="choices=('all',*CASES)",after="choices=('all','failed-r4-backward',*CASES)",count=1),
 dict(before="selected = list(CASES) if args.suite == 'all' else [args.suite]",
      after="selected = list(CASES) if args.suite == 'all' else (['r4','backward'] if args.suite == 'failed-r4-backward' else [args.suite])",count=1)]
new_resource=edit(old_resource,resource_edits);compile(new_resource,"resources/qualify.py","exec",dont_inherit=True,optimize=0)
local["origin/resource-qualify.py"]=put("origin/resource-qualify.py",old_resource)
local["resources/qualify.py"]=put("resources/qualify.py",new_resource)
framework=dict(schema="heptatorch.original35.complete-selected-continuation-inverse.v1",
 old_original32_reexecuted=False,old_original206_reexecuted=False,F64_reexecuted=False,
 original_resource_Case_and_thresholds_unchanged=True,
 files=[
  dict(before="origin/qualify_current_runtime.py",after="run.py",original_sha256=sha(coordinator),derived_sha256=sha(after),edits=coordinator_edits),
  dict(before="origin/resource-qualify.py",after="resources/qualify.py",original_sha256=sha(old_resource),derived_sha256=sha(new_resource),edits=resource_edits)],
 unchanged_coordinator_definitions={k:sha(v.encode())for k,v in before_defs.items()if k!="main"},
 source_prerequisite_complete_inverses={
  "legacy":dict(path=str(L/"derivation.json"),sha256="90686bdd19572a38c6d1c53c78dad78984db76d1d52249b7903f6f017715b68b"),
  "resource":dict(path=str(R/"derivation.json"),sha256="da7f7f0f86158ff9a7a1957fd00d59465a7dce0d27e41c11118e7b51071e6783")},
 reference76="Original run.py reference_inputs restores same eight fixed reference/probe files from original SHA-bound archive because previous failed source admission preceded restoration.",
 resource7="Only r4+backward executed. Whole original outer validator reads those actual files and prior r3 actual files by explicit group-to-directory mapping; no old report is overwritten.")
local["framework-derivation.json"]=put("framework-derivation.json",js(framework))
extra={
 str(L/"report.json"):("73563c80715d59be0504665d80216f67efd0d3c1368dcd1730559d31d6fba43b",5175),
 str(L/"actual-authority-raw-v1.json"):("60308953ea703b57e62e45441e22559f278322ee6880571be5515d9fed345f56",4876),
 str(L/"derivation.json"):("90686bdd19572a38c6d1c53c78dad78984db76d1d52249b7903f6f017715b68b",None),
 str(R/"report.json"):("65804160b1629ba2adbb57b390bd75a81c3e575c711fdfeeaf626236f6d3eb90",18445),
 str(R/"actual-authority-raw-v1.json"):("ef78a5c5b4d1cc3a83ef607fa039908991abfc671f86675ef68974d71fcbb1c0",4740),
 str(R/"derivation.json"):("da7f7f0f86158ff9a7a1957fd00d59465a7dce0d27e41c11118e7b51071e6783",None),
 str(R/"complete-source-domain-proof.json"):("111c9e4abe0182dfaabc564a0cfa189af97acb5db3020db2d26ad182b5b72e2d",9318),
 str(N/"selected-continuation-input-inspection-v2/report.json"):("5fa457296474a15fed4c93b356b959ca0893d96fe0876e9cf207c46b6dad7d4c",107359),
 str(N/"selected-continuation-input-inspection-v2/actual-authority-raw-v1.json"):("280d0dbfb2b2c42565fa6a13cd831d717aed2297f07e19117bdad7c65595b057",121439),
 str(OLD/"qualification.json"):("1c735702e203304266a02a339ebc8dc351119e6fd95c70e81a1ff1a485025103",104263588),
 str(OLD/"resource7/report.json"):("1845cfd5e54709baebb388ee8024a394c63d2f08f4e966d5ba94d2ad8bc18e57",618033),
 str(N/"continuation-v2/run.py"):("7929ca01878395f7e4fe309bf040863590ce55af2363acf5400a159bd98ae171",34138),
 str(P/"tests/current_runtime_process.py"):("36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523",9586),
 str(P/"tools/current_runtime/qualification.py"):("8e0bc3999889b52ae07362401a8acd7a323db987a741ce5bf11fada48578bd06",10143),
 str(P/"validation/current-runtime76-reference/complete.tar.xz"):("ce4aff6daaf5bb727fa6a520cbecf98dd8e09e67ffffa6cb60171a210b82e490",None),
 str(P/"validation/current-runtime-references/complete.tar.xz"):("3a29420768a1bf7808976f04cb3ce3e6091db55ff6ae7858879f1b7ff70b69ea",536900),
 str(P/"validation/current-runtime-references/manifest.json"):("666fa775586679cfd42606c95656ad261c8856332431931ed4b0fcfd8865057e",None)}
for path,(digest,size)in extra.items():read(path,digest,size)
read(Path(__file__))
report0=dict(source_prerequisites={
 "legacy":dict(job_id="1a268be6e8a-10ced-c891",report=str(L/"report.json"),report_sha256=extra[str(L/"report.json")][0],
  authority=str(L/"actual-authority-raw-v1.json"),authority_sha256=extra[str(L/"actual-authority-raw-v1.json")][0],
  contract=str(L/"source-contract.json"),contract_sha256=sha((L/"source-contract.json").read_bytes()),
  status="PASS_COMPLETE_LEGACY_IDENTITY_REPAIR_SOURCE_ONLY"),
 "resource":dict(job_id="1a269125307-10ced-cfaf",report=str(R/"report.json"),report_sha256=extra[str(R/"report.json")][0],
  authority=str(R/"actual-authority-raw-v1.json"),authority_sha256=extra[str(R/"actual-authority-raw-v1.json")][0],
  contract=str(R/"source-contract.json"),contract_sha256=sha((R/"source-contract.json").read_bytes()),
  status="PASS_COMPLETE_CONDITIONAL_SOURCE_INVERSES_AND_DOMAIN_CONTROLS_ONLY")})
contract=dict(schema="heptatorch.original35.three-selected-continuation-source.v1",
 selected=["original76","sum32","resource7"],new_resource_suites=["r4","backward"],
 stage_budgets={"original76":900,"sum32":3600,"resource7":1200},
 source_sha256="241f48b003ea97309cb8e7747b834c42099999ad2f6fd95500868a9b13e036e6",
 native_sha256="f5a14acf6c0176af2a61c0bfa818e9d9664994180095facf8edb85c77eb8714b",
 build_directory=str(BUILD),build_sha256="0cfd9bee45835ec96390cc7e2ecfa1d1ab4e2a3f60cf48afbab672459f3ab92c",
 prepared_root=str(P),old_native=str(OLD),old_qualification=str(OLD/"qualification.json"),
 old_qualification_sha256=extra[str(OLD/"qualification.json")][0],
 old_resource_report=str(OLD/"resource7/report.json"),old_resource_report_sha256=extra[str(OLD/"resource7/report.json")][0],
 original_coordinator=str(P/"tests/qualify_current_runtime.py"),original_coordinator_sha256=sha(coordinator),
 reference_inspection=str(N/"selected-continuation-input-inspection-v2/report.json"),
 reference_inspection_sha256=extra[str(N/"selected-continuation-input-inspection-v2/report.json")][0],
 resource_source_root=str(R),oracle_lock="/home/qq/heptatorch-work/20261209-4aeb/isolated-original35-1009-v1/strict-oracle.lock",
 local_inputs=local,external_inputs=external,**report0)
local_contract=put("source-contract.json",js(contract))
m=types.ModuleType("selected_support_source_controls");m.__file__=str(S/"selected_support.py")
exec(compile((S/"selected_support.py").read_bytes(),m.__file__,"exec"),m.__dict__)
controls=[]
for row in framework["files"]:
 before=(S/row["before"]).read_bytes();after0=(S/row["after"]).read_bytes()
 m.inverse(before,after0,row["edits"])
 for label,b,a,e in(("changed-whole-original",before+b" ",after0,row["edits"]),
                   ("changed-whole-result",before,after0+b" ",row["edits"]),
                   ("missing-edit",before,after0,row["edits"][:-1])):
  try:m.inverse(b,a,e)
  except AssertionError:controls.append(dict(file=row["after"],label=label,rejected=True))
  else:raise AssertionError("admitted inverse control "+label)
need(len(controls)==6,"six complete-module inverse refusals")
for p in S.rglob("*.py"):compile(p.read_bytes(),str(p),"exec",dont_inherit=True,optimize=0)
for p,row in list(external.items()):read(p,row["sha256"],row["bytes"])
summary=dict(schema="heptatorch.original35.selected-continuation-installation.v1",status="PASS_COMPLETE_SOURCE_INSTALL_AND_INVERSES_ONLY",
 source=str(S),source_contract_sha256=local_contract["sha256"],local_inputs=len(local),
 source_inputs=len(external),old_coordinator_definitions=len(before_defs),unchanged_definitions=len(before_defs)-1,
 complete_coordinator_inverse=True,complete_resource_selector_inverse=True,
 unchanged_legacy_inputs=4,unchanged_resource_source_inputs=4,
 negative_controls=controls,native_executed=False,Torch_executed=False,
 original_32_206_F64_or_resource_r3_reexecuted=False,local_files={**local,"source-contract.json":local_contract})
(O/"report.json").write_bytes(js(summary))
print(json.dumps(dict(status=summary["status"],source_contract_sha256=local_contract["sha256"],
 report_path=str(O/"report.json"),report_bytes=len((O/"report.json").read_bytes()),report_sha256=sha((O/"report.json").read_bytes()))),flush=True)
