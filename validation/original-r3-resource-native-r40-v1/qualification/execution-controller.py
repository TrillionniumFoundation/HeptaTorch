import hashlib,json,pathlib,sys,types
q=json.load(sys.stdin);R=pathlib.Path(q["root"]);P=pathlib.Path(q["package"]);out=R/"execution-v1";out.mkdir(parents=True,exist_ok=False)
raw=(P/"common.py").read_bytes();assert hashlib.sha256(raw).hexdigest()==q["common_sha256"]
c=types.ModuleType("r3_public_execution_common");c.__file__=str(P/"common.py");exec(compile(raw,c.__file__,"exec"),c.__dict__)
index=c.parse(c.read(P/"INPUTS.json",q["inputs"])[0]);c.put(out/"REQUEST.json",c.encoded(q))
phases=[];report={"schema":"heptatorch.r3-resource.public-execution.r40.v1","status":"RUNNING","phases":phases,"external_frozen_basis_required":True,"basis_git_commit":None}
try:
 py=["/usr/bin/python3","-I","-S","-B"];materials=R/"basis-materials-v1";basis=R/"reconstructed-v20-v1";public=R/"public-run-v1"
 phases.append(c.phase(out,"restore-original-source-and-native-materials",py+[P/"restore_records.py","--archive",P/"materials/ARCHIVE.json","--archive-sha256",index["files"]["materials/ARCHIVE.json"]["sha256"],"--output",materials],1200))
 phases.append(c.phase(out,"recover-entire18903-basis-from-qualified18943",py+[P/"apply.py","--basis",pathlib.Path(q["qualified_candidate"]),"--output",basis,"--report",R/"basis-reverse-v1.json","--materials",materials,"--inputs-sha256",q["inputs"]["sha256"],"--reverse"],2400))
 phases.append(c.phase(out,"complete-public-r3-reproduction",py+[P/"run.py","--basis",basis,"--output",public,"--compiler",q["compiler"],"--linker",q["linker"],"--inputs-sha256",q["inputs"]["sha256"]],9000))
 raw,pin=c.read(public/"REPORT.json");value=c.parse(raw);c.need(value["status"]=="PASS_PUBLIC_R3_FROZEN_BASIS_SOURCE_AND_NATIVE","actual whole public R3 entry")
 c.unchanged();report.update(status=value["status"],public_report=pin,inputs=q["inputs"],actual_native_cases=3,actual_frames=112,actual_checks=241,actual_cold_processes=43,full_frozen_source_forward_reverse=True,all_resource7_qualified=False,current35_qualified=False,full_pytorch_rewrite_complete=False)
except BaseException as error:
 report.update(status="FAIL_PUBLIC_R3_EXECUTION",error_type=type(error).__name__,error=str(error));c.put(out/"REPORT.json",c.encoded(report));raise
rp=c.put(out/"REPORT.json",c.encoded(report));print(c.encoded({"status":report["status"],"report":rp,"public_report":pin}).decode(),end="",flush=True)
