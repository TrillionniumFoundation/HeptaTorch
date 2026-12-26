import ast,difflib,hashlib,json,pathlib,sys,types
q=json.load(sys.stdin);P=pathlib.Path(q["output"]);P.mkdir(parents=True,exist_ok=False)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(x):return (json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def read(e):
    p=pathlib.Path(e["path"]);s=p.lstat()
    assert p.is_file() and not p.is_symlink() and s.st_nlink==1
    b=p.read_bytes();assert pin(b)=={k:e[k] for k in ("bytes","sha256")};return b
def put(n,b):
    if not isinstance(b,bytes):b=enc(b)
    p=P/n;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(b)
    assert p.read_bytes()==b
    return dict(path=str(p),**pin(b))
def audit(event,args):
    if event in ("subprocess.Popen","os.system","os.fork","os.forkpty") or event.startswith(("socket.connect","os.exec","os.spawn")):
        raise RuntimeError("execution preparation cannot start children/network")
    if event=="import" and (args[0]=="torch" or str(args[0]).startswith("torch.")):
        raise RuntimeError("execution preparation cannot run Torch")
sys.addaudithook(audit)
C=put("PREPARATION_CONTROLLER.py",q["program"].encode());Q=put("PREPARATION_REQUEST.json",q)
prior=q["prior_attempt"];six={}
for name in ("request.json","stdin.bin","stdout.log","stderr.log","exit.json","exit.witness.json"):
    p=pathlib.Path(prior["job_dir"])/name;b=p.read_bytes()
    six[name]=dict(file=dict(path=str(p),**pin(b)),whole_utf8=b.decode())
exitj=json.loads(six["exit.json"]["whole_utf8"]);w=json.loads(six["exit.witness.json"]["whole_utf8"])
assert exitj["job_id"]==w["job_id"]==prior["job_id"] and exitj["launch_nonce"]==w["launch_nonce"]==prior["nonce"]
assert exitj["exit_code"]==1 and exitj["output_complete"] and exitj["output_durable"] and not exitj["cancelled"] and not exitj["timed_out"]
assert w["exit_sha256"]==six["exit.json"]["file"]["sha256"]
assert json.loads(six["stdin.bin"]["whole_utf8"])==q["prior_request"]
assert "line 47" in six["stderr.log"]["whole_utf8"] and "AssertionError" in six["stderr.log"]["whole_utf8"]
put("ORIGINAL_PREPARATION_V1_FAILURE_AND_WHOLE_REPAIR.json",dict(six=six,old_controller=q["prior_request"]["program"],new_controller=q["program"],old_request=q["prior_request"],new_request=q,
    reason="Preparation-only added regular-single-link assertion did not match the original executable identity predicate. Original reference uses complete executable bytes; all original test/input predicates are unchanged."))
oldq=json.loads(read(q["original_reference_request"]));oldruntime=json.loads(read(q["original_reference_runtime"]))
assert oldq==q["reference_template"] and oldruntime==q["resource"]
assert oldruntime["timeout_seconds"]==300 and oldruntime["memory_max_bytes"]==2147483648
assert oldruntime["args"][:3]==["-I","-S","-B"] and oldruntime["executable"]==oldq["python"]["path"]
assert read(q["parents"]["REFERENCE.py"]["expected"]).decode()==q["parents"]["REFERENCE.py"]["whole"]
for name,row in q["parents"].items():
    b=row["whole"].encode();assert len(b)==row["expected"]["bytes"]
    if "sha256" in row["expected"]:assert pin(b)["sha256"]==row["expected"]["sha256"]
    if "git_blob" in row["expected"]:assert hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==row["expected"]["git_blob"]
    put("original-controls/"+name,b)
files={}
for name,whole in q["files"].items():
    raw=whole.encode();ast.parse(raw,filename=str(P/name));files[name]=put(name,raw)
assert q["files"]["ITEM_COMMON.py"]==q["parents"]["ITEM_COMMON.py"]["whole"]
for role in ("owner_client","owner_observer"):
    assert read(oldq["inputs"][role]).decode()==q["files"]["owner/"+role+".py"]
assert q["cases"]["cases"][:70]==json.loads(read(q["original_case_pin"]))["cases"]
cases=put("ACTUAL_CONTRACT_CASES.json",q["cases"])
sys.path.insert(0,str(P))
import INDEX_COMMON as IC
common_q=dict(source=q["source"],source_completion=q["source_completion"],cold_handoff=q["cold_handoff"],
              client_manifest=q["client_manifest"],native=oldq["native"])
S,E,cold,manifest=IC.check_bound_context(common_q)
obj,population=IC.cases_from(cases);assert len(population)==101
for value in oldq["inputs"].values():read(value)
executable_identity={}
for role in ("python","platform_probe"):
    p=pathlib.Path(oldq[role]["path"]);b=p.read_bytes()
    assert pin(b)=={k:oldq[role][k] for k in ("bytes","sha256")}
    st=p.lstat();executable_identity[role]=dict(bound=oldq[role],resolved=str(p.resolve()),nlink=st.st_nlink,symlink=p.is_symlink())
put("ORIGINAL_EXECUTABLE_IDENTITY_PREDICATES.json",executable_identity)
up={}
for name in ("python_variable_methods.cpp","test_nb_index.py","torch_tensor.py"):
    p=pathlib.Path(q["upstream_root"])/name
    up[name]=dict(path=str(p),**pin(p.read_bytes()))
assert b"only integer tensors of a single element can be converted to an index" in read(up["python_variable_methods.cpp"])
ref=oldq.copy();ref.update(common_q);ref.update(cases=cases,phase="capture",output=str(P.parent/"reference-v1"))
ref["inputs"]=dict(oldq["inputs"],cpp_contract=up["python_variable_methods.cpp"],original_dynamo=up["test_nb_index.py"])
rq=put("REFERENCE_REQUEST.json",ref)
base=dict(common_q,cases=cases,capture_report=None,python=oldq["python"],
          inputs={n:oldq["inputs"][n] for n in ("owner_client","owner_observer")},
          client_version="baseline",client_root=str(pathlib.Path(manifest["before"]["heptatorch/_tensor.py"]["path"]).parents[1]),
          output=str(P.parent/"native-baseline-v1"))
candidate=dict(base,client_version="candidate",client_root=manifest["client_root"],output=str(P.parent/"native-candidate-v1"))
bq=put("NATIVE_BASELINE_REQUEST_UNBOUND.json",base);nq=put("NATIVE_CANDIDATE_REQUEST_UNBOUND.json",candidate)
compare=dict(ref,phase="compare",capture_report=None,native_reports={"baseline":None,"candidate":None},
             output=str(P.parent/"comparison-v1"))
cq=put("COMPARE_REQUEST_UNBOUND.json",compare)
resource={k:oldruntime[k] for k in ("executable","cwd","env","timeout_seconds","memory_max_bytes","nice")}
resource["env"]=dict(resource["env"],TORCHINDUCTOR_CACHE_DIR=str(P.parent/"reference-cache"))
launch=dict(host="h0027",**resource,args=["-I","-S","-B",str(P/"REFERENCE.py")],
            stdin=read(rq).decode(),idempotency_key="r46-scalar-index-reference-v1-"+rq["sha256"][:20])
lp=put("REFERENCE_LAUNCH.json",launch)
controls={}
for name in ("REFERENCE.py","NATIVE.py"):
    before=q["parents"][name]["whole"];after=q["files"][name]
    controls[name]=dict(before=pin(before.encode()),after=pin(after.encode()),
        whole_before_utf8=before,whole_after_utf8=after,
        unified_diff="".join(difflib.unified_diff(before.splitlines(True),after.splitlines(True),fromfile=name+".before",tofile=name+".after")))
inv=put("WHOLE_EXECUTION_CONTROLLER_ADAPTATION.json",dict(controls=controls,
    item_common_before=pin(q["files"]["ITEM_COMMON.py"].encode()),item_common_after=files["ITEM_COMMON.py"],
    new_index_observations=files["INDEX_COMMON.py"],original_reference_request=q["original_reference_request"],
    old_request_whole=oldq,new_reference_request_whole=ref,actual_original_runtime=q["original_reference_runtime"],
    old_resource=oldruntime,new_reference_launch=launch))
report=dict(status="PASS_INDEX_ACTUAL_ENTRY_PREPARATION",source=q["source"],completion=q["source_completion"],
    cold=q["cold_handoff"],canonical_parent=q["parent_commit"],static_report=q["static_report"],
    client_manifest=q["client_manifest"],cases=cases,count=101,first70_preserved=True,
    controls=files,whole_controller_adaptation=inv,original_custody_inputs_unchanged=True,
    original_Owner_helpers_unchanged=True,reference_timeout=300,reference_memory_max=2147483648,
    native_per_request_timeout=10,native_processes_per_phase=2,actual_Torch_native_source_cold_executed=False,
    original_Dynamo_methods_not_run=True)
rp=put("REPORT.json",report)
hp=put("HANDOFF.json",dict(status=report["status"],report=rp,controller=C,request=Q,files=files,cases=cases,
   reference_request=rq,reference_launch=lp,baseline_request=bq,candidate_request=nq,compare_request=cq,
   inverse=inv,upstream=up))
print(json.dumps(dict(status=report["status"],handoff=hp,report=rp),sort_keys=True),flush=True)
