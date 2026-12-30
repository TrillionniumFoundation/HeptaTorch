"""Install exactly nine genuine original32 request records; no model execution."""
import ast,hashlib,json,os,resource,signal,stat,sys
from pathlib import Path,PurePosixPath
FIXED=json.loads("{\"root\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/original32-r54-c8fd-source-v5-ready-v2\",\"bundle\":{\"bytes\":72153,\"sha256\":\"e57e1dafb5e5017405f0a51ec5041d014c57a7e24060f0fc8f8ef99546cbd437\"},\"files\":{\"EXECUTOR_REQUEST.json\":{\"bytes\":1204,\"sha256\":\"7d9600f498dc9ef4579f154ca1b168dc11c0f1c0c86f64fbfcfbf5772b467c43\",\"git_blob\":\"2e77553df6b5242ed37a62b628e102f6480f087c\"},\"EXECUTOR_REQUEST_WHOLE_INVERSE.json\":{\"bytes\":3447,\"sha256\":\"605ff1947ceb78077e7d83ed9e31352238f7d35b9de34a1639428818a352873f\",\"git_blob\":\"69dcaff9bb9e2c592b2f0a16496fe4f83b90d864\"},\"CALLER_REQUEST.json\":{\"bytes\":896,\"sha256\":\"defac546b5f270fa35769776a685aefeb81224bf3b0bb6b58709f43db463a0b2\",\"git_blob\":\"cd873a229582980b7d1cda2ec2a93e75bdfe1466\"},\"CALLER_REQUEST_WHOLE_INVERSE.json\":{\"bytes\":2655,\"sha256\":\"536376aade64018aea72be308dc27251b2b499dfb5bae116d1a3b16c1e4ab54e\",\"git_blob\":\"b290f4c8209a48d4f023685d270a1c4a5b8da39a\"},\"LAUNCH.json\":{\"bytes\":1439,\"sha256\":\"b3c8f4ba986a2449130425c776aa84db08e13035b431f167330758c934264da7\",\"git_blob\":\"9761a4dd687af3cf7cae5a71f5020e6ceab9516e\"},\"LAUNCH_WHOLE_INVERSE.json\":{\"bytes\":5162,\"sha256\":\"e7f68befe07313316dcb011626578a738aadcc208a0bbd471845ff2764c95923\",\"git_blob\":\"53a92c75c35e226507a4cd9a05326f0fb8ec5bc1\"},\"PREPARED_RELATION.json\":{\"bytes\":16764,\"sha256\":\"9f1a08412909eb8e648301c85633d2081318ffd670e9a184fcfee0c0ed52a453\",\"git_blob\":\"0f911cd6499440e63f9d6a1ad7187e3eba843af0\"},\"REVIEW.json\":{\"bytes\":3069,\"sha256\":\"2c40342c377ad9677f4ca99c5664914771d536658eadbe8b36823de621355e76\",\"git_blob\":\"01e53ea62741ac51a3dd6cdbc10e4736e4002bb6\"},\"HISTORICAL_SOURCE_BUNDLE.json\":{\"bytes\":22192,\"sha256\":\"7a5aed4b633fe84bfb019204059b4e361f63e2dd72487cff0ce7d3778c8e9c03\",\"git_blob\":\"53b52a1166aef1b196c9872f482d442da91bb3d6\"}},\"existing\":[{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/original32-r54-c8fd-source-v5-controls-v2/RUN_ORIGINAL32.py\",\"bytes\":9670,\"sha256\":\"a53b88ec3e599f3b4fcb91b63fa6c596c27c534fa1266eacaf157500e1df8549\"},{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/original32-r54-c8fd-source-v5-controls-v2/EXECUTOR.source-v5.py\",\"bytes\":33010,\"sha256\":\"43f7c3b205daf39e786b2b3ba8c879113e3ba218469736d7378a54e123b6229c\"},{\"bytes\":56755,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-binding-controls-v1/SOURCE_COLD_BINDING.py\",\"sha256\":\"b588e2df42dd459f341db1c6f9a1c357967354c76408401011bcede85d8b84c5\"},{\"bytes\":9232,\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/PAGE_CURSOR_SOURCE_COLD_BINDING_NEGATIVE_PLAN.v1.json\",\"sha256\":\"996651898285fd39e67dadff9c217264e8bcc3871ec969c7a5f453b3add9561b\"},{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-binding-actual-v1/BINDING_REQUEST_READY.json\",\"bytes\":369,\"sha256\":\"b62663fc744e1236b62a69f73eb245b7310eea97496de7d77f15d0597f7a09c0\"},{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-source-cold-binding-actual-v1/SOURCE_CONTRACT.json\",\"bytes\":11210,\"sha256\":\"b50555b36c28f9abd458fd32a8f7f1f7bd35998d93acb6481f74f828fcda470a\"}]}")
def need(x,m):
 if not x:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unique(rows):
 d={}
 for k,v in rows:
  need(k not in d,"unique JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
def ordinary(p):
 p=Path(p);need(p.is_absolute() and ".."not in p.parts and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute path");return p
def fsync_dir(p):
 fd=os.open(str(p),os.O_RDONLY|os.O_DIRECTORY)
 try:os.fsync(fd)
 finally:os.close(fd)
def put(root,name,b):
 need(str(PurePosixPath(name))==name and "/"not in name and name not in(".",".."),"fixed filename")
 p=ordinary(root/name)
 with p.open("xb")as f:f.write(b);f.flush();os.fchmod(f.fileno(),0o400);os.fsync(f.fileno())
 need(p.read_bytes()==b and p.lstat().st_nlink==1,"whole new control")
 return dict(path=str(p),**pin(b))
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"unoptimized isolated installer")
raw=sys.stdin.buffer.read(1048577);need(pin(raw)==FIXED["bundle"],"entire frozen bundle")
q=parse(raw);need(q["schema"]=="r54.c8fd.original32.genuine-ready-complete-files.v1" and len(q["files"])==q["file_count"]==9 and q["total_bytes"]==56828 and q["root"]==FIXED["root"] and q["original32_executed"]is False,"all nine actual-ready records")
files={};syntax=[]
for row in q["files"]:
 name=row["name"];need(name in FIXED["files"]and name not in files,"exact unique file")
 b=row["whole_utf8"].encode("utf-8");f=FIXED["files"][name]
 need(pin(b)=={k:f[k]for k in("bytes","sha256")}=={k:row[k]for k in("bytes","sha256")},"whole file pin")
 need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==f["git_blob"]==row["git_blob"],"exact Git blob identity")
 need(row["path"]==FIXED["root"]+"/"+name,"fixed complete path");files[name]=b
 if name.endswith(".py"):ast.parse(b,filename=name);compile(b,name,"exec");syntax.append(name)
 else:parse(b)
need(set(files)==set(FIXED["files"]) and sum(map(len,files.values()))==56828 and syntax==[],"closed nine JSON records")
req=parse(files["CALLER_REQUEST.json"]);launch=parse(files["LAUNCH.json"]);executor=parse(files["EXECUTOR_REQUEST.json"])
need(launch["stdin"].encode()==files["CALLER_REQUEST.json"] and launch["args"]==["-I","-S","-B",req["driver"]["path"]],"exact original32 launch")
need(req["resource"]==dict(cpu_seconds=900,alarm_seconds=1200,timeout_seconds=1210,memory_max_bytes=2147483648) and launch["timeout_seconds"]==1210 and launch["memory_max_bytes"]==2147483648 and launch["nice"]==19 and "cpu_quota_percent"not in launch,"unchanged original32 resources")
need(req["ready"]is True and executor["ready"]is True and req["executor_request"]==dict(path=FIXED["root"]+"/EXECUTOR_REQUEST.json",**pin(files["EXECUTOR_REQUEST.json"])),"complete real ready request linkage")
need(req["driver"]==FIXED["existing"][0] and executor["binding"]==FIXED["existing"][2] and executor["plan"]==FIXED["existing"][3] and executor["actual_request"]==FIXED["existing"][4],"fixed original controls and actual request")
genuine=parse(ordinary(FIXED["existing"][4]["path"]).read_bytes());need(genuine["ready"]is True and genuine["source_contract"]==FIXED["existing"][5],"genuine published source contract reference")
historical=parse(files["HISTORICAL_SOURCE_BUNDLE.json"])
need(executor["historical_source_receipt"]==historical["source_receipt"] and historical["claim_for_current_genuine_positive"]is False,"unchanged negative-only historical receipt")
existing=list(FIXED["existing"])
for item in historical["files"]:
 need(pin(item["whole_utf8"].encode())=={k:item["row"][k]for k in("bytes","sha256")},"whole historical input pin");existing.append(item["row"])
existing_first=[]
for row in existing:
 b=ordinary(row["path"]).read_bytes();need(pin(b)=={k:row[k]for k in("bytes","sha256")},"complete fixed existing reference")
 existing_first.append(dict(path=row["path"],**pin(b)))
root=ordinary(FIXED["root"]);need(not os.path.lexists(root),"fresh create-only root");root.mkdir(mode=0o700)
written={n:put(root,n,files[n])for n in sorted(files)};bundle=put(root,"ORIGINAL_BUNDLE.json",raw)
for name,b in files.items():need(ordinary(root/name).read_bytes()==b,"all nine final complete bytes")
existing_final=[]
for row in existing:
 b=ordinary(row["path"]).read_bytes();need(pin(b)=={k:row[k]for k in("bytes","sha256")},"all existing complete final bytes")
 existing_final.append(dict(path=row["path"],**pin(b)))
need(existing_first==existing_final,"entire fixed input readback unchanged")
report=dict(schema="r54.c8fd.original32-ready.control-materialization.v1",status="PASS_EXACT_NINE_READY_RECORDS_ONLY",files=written,original_bundle=bundle,complete_file_count=9,complete_file_bytes=56828,complete_JSON_documents=9,python_AST_and_compile=syntax,complete_existing_first_read=existing_first,complete_existing_final_read=existing_final,original32_resource=req["resource"],materialization_resource=dict(cpu_seconds=15,alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=268435456),compiler_executed=False,linker_executed=False,native_executed=False,source_binding_executed=False,original32_executed=False)
report_raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();rr=put(root,"MATERIALIZATION_REPORT.json",report_raw)
need({x.name for x in root.iterdir()}==set(files)|{"ORIGINAL_BUNDLE.json","MATERIALIZATION_REPORT.json"},"closed eleven-file ready root")
need(ordinary(bundle["path"]).read_bytes()==raw and ordinary(rr["path"]).read_bytes()==report_raw,"whole bundle and report readback")
fsync_dir(root);fsync_dir(root.parent);signal.alarm(0)
print(json.dumps(dict(status=report["status"],report=rr),sort_keys=True),flush=True)
