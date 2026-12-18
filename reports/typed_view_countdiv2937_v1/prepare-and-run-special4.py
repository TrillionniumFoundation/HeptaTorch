import ast,hashlib,importlib.util,json,pathlib,sys
BASE=pathlib.Path("/tmp/heptatorch-view-countdiv2937-cold-c10d-v1")
ROOT=pathlib.Path("/tmp/heptatorch-view-countdiv2937-special4-c10d-v1")
TESTS=BASE/"repository/tests/typed_view_countdiv2937_v1"
BUILD=BASE/"cold-v1"
FIXTURE=pathlib.Path("/tmp/heptatorch-readonly2929-special4-c10d-v1/repository/tests/typed_leaf_general_rank_special4_v1/fixture/special4.py")
REFERENCE=pathlib.Path("/tmp/heptatorch-readonly2929-special4-c10d-v1/actual-reference-v1/actual/report.json")
def pin(p):
    p=pathlib.Path(p)
    with p.open("rb")as f:return {"bytes":p.stat().st_size,"sha256":hashlib.file_digest(f,"sha256").hexdigest()}
def need(v,m):
    if not v:raise AssertionError(m)
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2)+"\n")
def load(p,n,digest):
    need(pin(p)["sha256"]==digest,"exact module "+str(p))
    sp=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(sp);sp.loader.exec_module(m)
    need(pin(p)["sha256"]==digest,"unchanged imported module");return m
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"-I -S -B")
ROOT.mkdir(exist_ok=False);TESTS.mkdir(parents=True,exist_ok=False)
files=json.load(sys.stdin)
need(set(files)=={"binding.py","basis-binding2934.py","binding-source-inverse.json","run-special4.py","basis-run-special4-2934.py","special4-source-inverse.json"},"exact six test sources")
for name,row in files.items():
    raw=row["text"].encode("ascii");need(len(raw)==row["bytes"] and hashlib.sha256(raw).hexdigest()==row["sha256"],"whole source")
    if name.endswith(".py"):ast.parse(raw,filename=name)
    (TESTS/name).write_bytes(raw)
need(pin(FIXTURE)=={"bytes":25949,"sha256":"b4fade1b61e3ac8b90686880fcaf28d05978ee1a4259a1fc3b02e34c9d999562"},"exact original special4 full fixture")
need(pin(REFERENCE)=={"bytes":119419,"sha256":"5f7e07c1bb9aeba9f47f224b43ad94eb7761aa1d5d603a5cb5476afb91489dfa"},"exact already collected fixed Torch reference")
binder=load(TESTS/"binding.py","actual2937_complete_binder","8c738c5e394a7c8c39a58450dd1c73354aa0174a3e1bea2c1c691ed958e852db")
before=binder.bind(BUILD/"build.json",BUILD/"native/heptatorch")
save(ROOT/"initial-complete-binding.json",before)
print(json.dumps({"stage":"initial-full-binding","status":before["status"],"functions":before["functions"],"objects":before["objects"],"source_sha256":before["source_sha256"],"native_sha256":before["native_sha256"]}),flush=True)
builder=load(BASE/"repository/tools/current_runtime/typed_view_countdiv2934_v1/build.py","actual2937_original_capture","691cfe098542cb07866257eef6e8fd8720ac8da2a4047a3b5bac78f06c7364c5")
terminal=builder.run([sys.executable,"-I","-S","-B",str(TESTS/"run-special4.py"),"--build",str(BUILD),"--fixture",str(FIXTURE),"--reference",str(REFERENCE),"--binding",str(TESTS/"binding.py"),"--output",str(ROOT/"actual-native-v1")],ROOT/"special4-supervisor-process",1200)
qualification=json.loads((ROOT/"actual-native-v1/qualification.json").read_bytes())
need(qualification["status"]=="PASS_ACTUAL2937_GENERAL_RANK_SPECIAL4_COMPLETE_NATIVE_PREDICATES" and qualification["cases"]==4 and qualification["complete_build_binding_before_after_identical"],"all four complete actual sessions")
report={"status":"PASS_ACTUAL2937_ORIGINAL_SPECIAL4_COMPLETE_NATIVE_GATE","qualification":qualification,"complete_supervisor_terminal":terminal,"original_fixture":pin(FIXTURE),"original_reference":pin(REFERENCE),"source":before["source_sha256"],"native":before["native_sha256"],"original2929_failure_not_rewritten":True,"old876_qualification_transferred":False}
save(ROOT/"complete-result.json",report)
print(json.dumps({k:qualification[k]for k in ["status","cases","backward_calls","frames","owner_observations","unique_owner_files"]}),flush=True)
