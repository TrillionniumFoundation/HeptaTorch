"""Install12 complete frozen page-stack machine controls; execute no verifier."""
import ast,base64,hashlib,json,os,resource,signal,stat,sys,zlib
from pathlib import Path,PurePosixPath
FIXED=json.loads('{"root":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-machine-readback-controls-v1","bundle":{"bytes":1023055,"sha256":"534750e7974c673fadcffb9281f704262f0966c8eba0a269a433303846a90543"},"files":{"CURRENT_MACHINE_READBACK.py":{"bytes":52010,"sha256":"82c85a25bb71f0a82764521dc1e710e521ddfc4a062dc09a7ea7722bc3b726bb","git_blob":"b7a64ecf673668a2be53d01af91b440e5d20af6b"},"LAUNCH.ready.json":{"bytes":61676,"sha256":"107eea8401b46434023eeffdf347e42a9a00d254a4e4a32cbc62606a8004dc19","git_blob":"72764d825cbedc7b67ae4a783719e2ad2ce21ba1"},"LAUNCH_WHOLE_INVERSE.json":{"bytes":371269,"sha256":"db37abafafb6e4aa2d93d7719d52755efb47e4dee75f2b315a1b2b8129452745","git_blob":"c0aebe919f79668cb86d5ba1448f282e2921b07f"},"MACHINE_ADAPTATION.json":{"bytes":212665,"sha256":"dcb93beeb3bca08b9c0a05611d13dd1765f4b96b89a77ebc0533ef41915a60b4","git_blob":"fcdee7738adb10d852b3d8d34bd9dc4fb26ff8ab"},"ORIGINAL_MACHINE_READBACK.py":{"bytes":23945,"sha256":"cf6b0139ea8f580d8bb89c0cc4e7ff05f4c953ee9bd64fa7923ea81ae4dffc06","git_blob":"41b5a94aa2e0a554821cce72c9612ffa2c3011b3"},"PREPARATION.json":{"bytes":9375,"sha256":"eff09ae2c8e736c23d051e2dc3a51c6362ee0dc1c13acb9f676fc92e2124435d","git_blob":"f53c627e02f578c2aa3de4b55409c7e2e710a773"},"REQUEST.ready.json":{"bytes":5878,"sha256":"8c0583c010a61ac06b5bfab7770dcb5d6df6f12490764c896b0af955666e9d3e","git_blob":"eac738c560c8ecd78bdf033824d73725c38751a1"},"REQUEST_WHOLE_INVERSE.json":{"bytes":38502,"sha256":"b49af531036191e421e8415a09501581d109c6b5177e10af5d1ceab7a69caac9","git_blob":"d6a5765f78f5b09ebb2456a2c6236937b26922bf"},"SUPERVISED65_START.raw.json":{"bytes":1198,"sha256":"89f747efec8b6f80c343c0a9a81b64120e63387521abe2a67c0f528b1edf109f","git_blob":"4fffdcb6579c64150a5dac7795730dba302096a0"},"SUPERVISED65_STATUS.raw.json":{"bytes":730,"sha256":"9b84a82e0183896847fbe6780008a41e95baa7a09b07e9442f2c26707fbf4015","git_blob":"94bc931a254ba21d73700f7d5f2b9c46e79664f3"},"SUPERVISED65_STREAMS.raw.json":{"bytes":2999,"sha256":"f00bdf199bf2f4e390fa2b44dbdd53dd0bdfa49c97fc206d29d769184a1c3986","git_blob":"3d86bc719011e27e268d3f10bf7aa4d07d072bef"},"WHOLE_TARGET_INVERSE.json":{"bytes":130634,"sha256":"79de1ff75bc0c6912df8ffe7145da404f8527aa692d8eeff7e82c55710fe3242","git_blob":"efe6496883c5fb7d622fd8ee0d3b899b591cb0a9"}},"native":{"bytes":16773120,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-page-stack-supervised65-actual-v1/cold/heptatorch","sha256":"da4398c12638f56a623281585abf013936be246b71ede9f756c9043ccace264d"},"source_index":{"bytes":42021,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-source-v2/SOURCE_INDEX.json","sha256":"7fc1f38b964238bdfdf67ee0037d7f1a57afa6825303fc7050dbbf1259924c9f"},"limits":{"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096},"machine_request":{"bytes":5878,"sha256":"8c0583c010a61ac06b5bfab7770dcb5d6df6f12490764c896b0af955666e9d3e"},"machine_launch":{"bytes":61676,"sha256":"107eea8401b46434023eeffdf347e42a9a00d254a4e4a32cbc62606a8004dc19"},"python_count":2,"transport":{"bytes":277166,"sha256":"311891a74498d89bfe3c6b4a5bb1b3bd3910d5f2c840aa1931e182f72c7e4205"},"compressed":{"bytes":207616,"sha256":"a14a2a8e2dc6b7d3761b9ad97b8422e97bb6e63ab0bfb46c862df342be96d9da"}}')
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
need(type(t)is dict and set(t)=={"schema","compressed","decoded","base64"}and t["schema"]=="r54.page-stack.machine-installation.exact-zlib-transport.v1"and t["compressed"]==FIXED["compressed"]and t["decoded"]==FIXED["bundle"]and type(t["base64"])is str,"exact bounded transport schema and endpoints")
packed=base64.b64decode(t["base64"],validate=True)
need(pin(packed)==FIXED["compressed"],"all compressed input bytes")
decoder=zlib.decompressobj();raw=decoder.decompress(packed,FIXED["bundle"]["bytes"]+1)
need(len(raw)<=FIXED["bundle"]["bytes"]and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,"one bounded complete zlib stream")
raw+=decoder.flush()
need(pin(raw)==FIXED["bundle"],"every exact original bundle byte")
q=parse(raw);need(q["schema"]=="r54.page-stack.machine-readback.installation-bundle.v1"and len(q["files"])==q["file_count"]==12 and q["machine_executed"]is False,"all12 exact unexecuted controls")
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
need(adaptation["before"]==pin(original)and adaptation["after"]==pin(candidate)and len(adaptation["replacements"])==78,"entire original78 machine adaptation chain")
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
for inverse_name,after_name,count in(("WHOLE_TARGET_INVERSE.json","CURRENT_MACHINE_READBACK.py",17),("REQUEST_WHOLE_INVERSE.json","REQUEST.ready.json",1),("LAUNCH_WHOLE_INVERSE.json","LAUNCH.ready.json",1)):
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
report=dict(schema="r54.page-stack.machine-control-materialization.v1",status="PASS_EXACT12_CONTROLS_AND2_SYNTAX_ONLY",files=written,original_bundle=bundle,original_transport=original_transport,python_AST_and_compile=syntax,machine_resource=dict(cpu_seconds=600,outer_timeout_seconds=600,memory_max_bytes=4294967296,nice=19),materialization_resource=dict(cpu_seconds=15,alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=268435456),compiler_executed=False,linker_executed=False,native_executed=False,source_binding_executed=False,machine_readback_executed=False,readonly_machine_replay_executed=False)
report_raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();rr=put(root,"MATERIALIZATION_REPORT.json",report_raw)
need({x.name for x in root.iterdir()}==set(files)|{"ORIGINAL_BUNDLE.json","ORIGINAL_TRANSPORT.json","MATERIALIZATION_REPORT.json"},"closed12 controls plus exact transport, original bundle and report");fsync_dir(root);fsync_dir(root.parent);signal.alarm(0)
print(json.dumps(dict(status=report["status"],report=rr),sort_keys=True),flush=True)
