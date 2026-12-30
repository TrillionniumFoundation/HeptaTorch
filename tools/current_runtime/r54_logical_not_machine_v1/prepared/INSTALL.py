"""Install12 complete frozen logical-not machine controls; execute no verifier."""
import ast,base64,hashlib,json,os,resource,signal,stat,sys,zlib
from pathlib import Path,PurePosixPath
FIXED=json.loads('{"root":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-machine-readback-controls-v1","bundle":{"bytes":1235342,"sha256":"19e1fd085a0f97620666ecdfdfc81deb407ef0b80233daa447854fe67d81efba"},"files":{"CURRENT_MACHINE_READBACK.py":{"bytes":58905,"sha256":"c492224e86d41342c711ee177499784301db408593d81310c470d6751a44bb07","git_blob":"a7048453062e0218dedc06ad9229facc91d4dccc"},"LAUNCH.ready.json":{"bytes":68899,"sha256":"5d376ef12a88ab1789c84c51dbb70b370e3a19f48f670d6fc26e9b9adff924d3","git_blob":"a841807581484c3efc1a5f460686be9872881533"},"LAUNCH_WHOLE_INVERSE.json":{"bytes":437017,"sha256":"3504c0024b6a42681c52bf2a56f0075336d17fe67a1f65ee6cc9c09cfa802ac9","git_blob":"fc33f85d31b931868a31a5950500e7115454573c"},"MACHINE_ADAPTATION.json":{"bytes":281328,"sha256":"d762b98b7101849d3ffcb12179907f86a699f085a03825e124a4b59f1626934e","git_blob":"a8d32f79a8ee9133e2722106b86790919cec71db"},"ORIGINAL_MACHINE_READBACK.py":{"bytes":23945,"sha256":"cf6b0139ea8f580d8bb89c0cc4e7ff05f4c953ee9bd64fa7923ea81ae4dffc06","git_blob":"41b5a94aa2e0a554821cce72c9612ffa2c3011b3"},"PREPARATION.json":{"bytes":8228,"sha256":"2826be1de203ff485dbcc393911c2741232c52c99acf57aaff57d5c6420410b4","git_blob":"34c99972e590e63e27e82fe02e2a01d0a7f55430"},"REQUEST.ready.json":{"bytes":5880,"sha256":"91fb7374f0ab68fa53ddd03dd7ee5dadf0df475355a348b699065af977a12a42","git_blob":"cda7018eda587c007f450fc24169319f77f5d472"},"REQUEST_WHOLE_INVERSE.json":{"bytes":40163,"sha256":"198e72437bfc227e4248a99d7a3fb301dce31b61d86a7bf3f44aee79a2fbe2c2","git_blob":"4ca2a830775c820214d3b9c139aeadcbb7545bb7"},"SUPERVISED65_START.raw.json":{"bytes":1200,"sha256":"371a7142aac1c94f12a0944b233b36f8ebd68e6b90a99289464083eed69d6c56","git_blob":"e30bac18ed18ddb5371b73e9fe0ebe3b9250a32f"},"SUPERVISED65_STATUS.raw.json":{"bytes":730,"sha256":"463030710bcb20f690740ce77ac25fdd6b880dae7dd90031f91108371d53e960","git_blob":"11c147f89be815612534fc81ce984c72c501c4af"},"SUPERVISED65_STREAMS.raw.json":{"bytes":3008,"sha256":"3618a83017493b72d5217de90bccbc50e5b7b107c59c954236befb4f24eac37e","git_blob":"34848c447cd17f2c182e9a0bedbdbf01d56330f7"},"WHOLE_TARGET_INVERSE.json":{"bytes":174397,"sha256":"d26dddc73138a6990c3434d05b78e0490c20146320e9219de7546b8bfdaad69c","git_blob":"f39b40a3db246674bfc4a072150ad72bb53d00fe"}},"native":{"bytes":16773120,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-supervised65-actual-v1/cold/heptatorch","sha256":"58adc45296b425a4895d26431acb0c192ba417ab30a70fa1cbb25a7ee3a1d9d4"},"source_index":{"bytes":41254,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-logical-not-source110-v1/SOURCE_INDEX.json","sha256":"f7ecf1f932293354c7e696b9d2376f19e3755b8dac9ef84bd9dd467f8c79540e"},"limits":{"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096},"machine_request":{"bytes":5880,"sha256":"91fb7374f0ab68fa53ddd03dd7ee5dadf0df475355a348b699065af977a12a42"},"machine_launch":{"bytes":68899,"sha256":"5d376ef12a88ab1789c84c51dbb70b370e3a19f48f670d6fc26e9b9adff924d3"},"python_count":2,"transport":{"bytes":322915,"sha256":"81245f6bf531dae9a94a7ce024675d7c7a12fa3ace859cd46c25bcd551ad46ad"},"compressed":{"bytes":241928,"sha256":"278b98e9333dd632babb4ef4ae6efb0f091da863bb3b1660bc10bcc568438ec0"}}')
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
transport_raw=sys.stdin.buffer.read(FIXED["transport"]["bytes"]+1)
need(pin(transport_raw)==FIXED["transport"]and len(transport_raw)<=1048576,"entire fixed H stdin transport")
t=parse(transport_raw)
need(type(t)is dict and set(t)=={"schema","compressed","decoded","base64"}and t["schema"]=="r54.logical-not.machine-installation.exact-zlib-transport.v1"and t["compressed"]==FIXED["compressed"]and t["decoded"]==FIXED["bundle"]and type(t["base64"])is str,"exact bounded transport schema and endpoints")
packed=base64.b64decode(t["base64"],validate=True)
need(pin(packed)==FIXED["compressed"],"all compressed input bytes")
decoder=zlib.decompressobj();raw=decoder.decompress(packed,FIXED["bundle"]["bytes"]+1)
need(len(raw)<=FIXED["bundle"]["bytes"]and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,"one bounded complete zlib stream")
raw+=decoder.flush()
need(pin(raw)==FIXED["bundle"],"every exact original bundle byte")
q=parse(raw);need(q["schema"]=="r54.logical-not.machine-readback.installation-bundle.v1"and len(q["files"])==q["file_count"]==12 and q["machine_executed"]is False,"all12 exact unexecuted controls")
files={};syntax=[]
for row in q["files"]:
 name=row["name"];need(name in FIXED["files"]and name not in files,"exact unique file")
 b=row["whole_utf8"].encode("utf-8");f=FIXED["files"][name]
 need(pin(b)=={k:f[k]for k in("bytes","sha256")}=={k:row[k]for k in("bytes","sha256")},"whole file pin")
 need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==f["git_blob"]==row["git_blob"],"exact Git blob identity")
 need(row["path"]==FIXED["root"]+"/"+name,"fixed complete path");files[name]=b
 if name.endswith(".py"):ast.parse(b,filename=name);compile(b,name,"exec");syntax.append(name)
 else:parse(b)
need(set(files)==set(FIXED["files"])and sum(map(len,files.values()))==q["total_bytes"]and len(syntax)==FIXED["python_count"]==2,"closed12 complete controls and2 syntax checks")
req=parse(files["REQUEST.ready.json"]);launch=parse(files["LAUNCH.ready.json"])
need(pin(files["REQUEST.ready.json"])==FIXED["machine_request"]and pin(files["LAUNCH.ready.json"])==FIXED["machine_launch"],"whole current machine request and launch")
need(launch["stdin"].encode()==files["REQUEST.ready.json"]and launch["args"]==["-I","-S","-B","-c",files["CURRENT_MACHINE_READBACK.py"].decode()],"exact whole-source machine launch")
need(req["ready"]is True and req["native"]==FIXED["native"]and req["source_index"]==FIXED["source_index"]and req["limits"]==FIXED["limits"]and len(req["limits"])==14,"all14 original bounds and genuine source/native endpoint")
need(req["native"]["bytes"]==FIXED["native"]["bytes"]<=req["limits"]["image_bytes"]==16777216 and req["execution"]==dict(cwd=str(Path(FIXED["root"]).parent),environment=dict(LC_ALL="C",PATH=""),wall_limit_seconds=600),"exact16MiB image and original reader execution profile")
need(launch["timeout_seconds"]==600 and launch["memory_max_bytes"]==4294967296 and launch["nice"]==19 and launch["env"]=={}and launch["cwd"]==str(Path(FIXED["root"]).parent)and "cpu_quota_percent"not in launch,"unchanged600s4GiB machine launch")
need(req["full_SOURCE_admission"]is None and req["numerical_qualification"]is None,"machine-only scope")
for key,name in(("readback_controller","CURRENT_MACHINE_READBACK.py"),("controller_adaptation","MACHINE_ADAPTATION.json"),("original_readback_controller","ORIGINAL_MACHINE_READBACK.py")):
 need(req[key]==dict(path=FIXED["root"]+"/"+name,**pin(files[name])),"complete installed machine dependency")
for key in("start","status","streams"):
 name="SUPERVISED65_"+key.upper()+".raw.json";need(req["cold_execution"][key]==dict(path=FIXED["root"]+"/"+name,**pin(files[name])),"complete original actual65 receipt")
adaptation=parse(files["MACHINE_ADAPTATION.json"]);original=files["ORIGINAL_MACHINE_READBACK.py"];candidate=files["CURRENT_MACHINE_READBACK.py"]
need(adaptation["before"]==pin(original)and adaptation["after"]==pin(candidate)and len(adaptation["replacements"])==129,"entire original129 machine adaptation chain")
value=original
for e in adaptation["replacements"]:
 a,b=e["before_utf8"].encode(),e["after_utf8"].encode();need(a and b and a!=b and value.count(a)==1,"unique whole forward machine edit");value=value.replace(a,b,1)
need(value==candidate,"all candidate machine bytes reconstructed")
for e in reversed(adaptation["replacements"]):
 a,b=e["before_utf8"].encode(),e["after_utf8"].encode();need(value.count(b)==1,"unique complete reverse machine edit");value=value.replace(b,a,1)
need(value==original,"all original23945 machine bytes restored")
for item in adaptation["preserved_blocks"]:
 a,b=item["start_utf8"].encode(),item["end_utf8"].encode();need(original.count(a)==original.count(b)==candidate.count(a)==candidate.count(b)==1,"unique complete computational boundaries")
 x=original[original.index(a):original.index(b)];y=candidate[candidate.index(a):candidate.index(b)];need(x==y and pin(x)==item["identity"],"complete original computational block retained")
need(len(adaptation["preserved_blocks"])==4,"all four original machine algorithms")
for inverse_name,after_name,count in(("WHOLE_TARGET_INVERSE.json","CURRENT_MACHINE_READBACK.py",27),("REQUEST_WHOLE_INVERSE.json","REQUEST.ready.json",1),("LAUNCH_WHOLE_INVERSE.json","LAUNCH.ready.json",1)):
 v=parse(files[inverse_name]);old=v["before"]["whole_utf8"].encode();new=v["after"]["whole_utf8"].encode();need(new==files[after_name]and pin(old)=={k:v["before"][k]for k in("bytes","sha256")}and pin(new)=={k:v["after"][k]for k in("bytes","sha256")}and len(v["edits"])==count,"whole exact inverse endpoints and population")
 value=old
 for e in v["edits"]:
  a,b=e["before_utf8"].encode(),e["after_utf8"].encode();at=e["offset"];need(pin(value)==e["input"]and value[at:at+len(a)]==a,"complete inverse forward input");value=value[:at]+b+value[at+len(a):];need(pin(value)==e["output"],"complete inverse forward output")
 need(value==new,"entire forward result")
 for e in reversed(v["edits"]):
  a,b=e["before_utf8"].encode(),e["after_utf8"].encode();at=e["offset"];need(pin(value)==e["output"]and value[at:at+len(b)]==b,"complete inverse reverse input");value=value[:at]+a+value[at+len(b):];need(pin(value)==e["input"],"complete inverse reverse output")
 need(value==old,"entire original endpoint recovered")
prepared=parse(files["PREPARATION.json"])
need(prepared["status"]=="PREPARED_GENUINE_COLD_BOUND_MACHINE_NOT_EXECUTED"and prepared["native"]==req["native"]and prepared["source_index"]==req["source_index"]and prepared["machine_execution"]is None and prepared["native_execution"]is None and prepared["full_SOURCE"]is None,"unexecuted machine and numerical qualifications remain null")
root=ordinary(FIXED["root"]);need(not os.path.lexists(root),"fresh create-only root");root.mkdir(mode=0o700)
written={n:put(root,n,files[n])for n in sorted(files)};bundle=put(root,"ORIGINAL_BUNDLE.json",raw);original_transport=put(root,"ORIGINAL_TRANSPORT.json",transport_raw)
report=dict(schema="r54.logical-not.machine-control-materialization.v1",status="PASS_EXACT12_CONTROLS_AND2_SYNTAX_ONLY",files=written,original_bundle=bundle,original_transport=original_transport,python_AST_and_compile=syntax,machine_resource=dict(cpu_seconds=600,outer_timeout_seconds=600,memory_max_bytes=4294967296,nice=19),materialization_resource=dict(cpu_seconds=15,alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=268435456),compiler_executed=False,linker_executed=False,native_executed=False,source_binding_executed=False,machine_readback_executed=False,readonly_machine_replay_executed=False)
report_raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();rr=put(root,"MATERIALIZATION_REPORT.json",report_raw)
need({x.name for x in root.iterdir()}==set(files)|{"ORIGINAL_BUNDLE.json","ORIGINAL_TRANSPORT.json","MATERIALIZATION_REPORT.json"},"closed12 controls plus exact transport, original bundle and report");fsync_dir(root);fsync_dir(root.parent);signal.alarm(0)
print(json.dumps(dict(status=report["status"],report=rr),sort_keys=True),flush=True)
