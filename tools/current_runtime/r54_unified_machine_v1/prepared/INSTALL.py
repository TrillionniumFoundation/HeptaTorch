"""Install12 complete frozen unified-page-stack machine controls; execute no verifier."""
import ast,base64,hashlib,json,os,resource,signal,stat,sys,zlib
from pathlib import Path,PurePosixPath
FIXED=json.loads('{"root":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-page-stack-machine-readback-controls-v1","bundle":{"bytes":1139348,"sha256":"447be9e6a4f65b7f35dac57becd298dd8f80a93b670c52ce5f011b301a8fb0b0"},"files":{"CURRENT_MACHINE_READBACK.py":{"bytes":57701,"sha256":"0657420361a5cb3efca52c86d73458dea899f7c10ae191c70070206c4d1d1755","git_blob":"0e952426eabb33a4b3c471f093641dbedcbeb75a"},"LAUNCH.ready.json":{"bytes":67777,"sha256":"b01fbcd7fd1e6d7b2c88d8aa86661cbe9a27efbbf0841de859023e73bd8b4c39","git_blob":"2c8524ac1985d58a51f9e51950f95750b26eea62"},"LAUNCH_WHOLE_INVERSE.json":{"bytes":414237,"sha256":"9d48223c19d68231d429137a7eebbc9aa7a058bede441d169481f4f6b45df678","git_blob":"727ab98cac644fe7e91c36207f53d245224c944a"},"MACHINE_ADAPTATION.json":{"bytes":240590,"sha256":"346dde27998c1a723189cec3d72294a43eceb68b7a90ad45ce768e3de92a71c7","git_blob":"dbdc5467a61672255fe8414442353b51438b821d"},"ORIGINAL_MACHINE_READBACK.py":{"bytes":23945,"sha256":"cf6b0139ea8f580d8bb89c0cc4e7ff05f4c953ee9bd64fa7923ea81ae4dffc06","git_blob":"41b5a94aa2e0a554821cce72c9612ffa2c3011b3"},"PREPARATION.json":{"bytes":8379,"sha256":"0a932171d88a678534111e9e7bedbe0b8917c0ffe648e24da54eb4dfce6e07cf","git_blob":"873a45eebb3edeb62a49cbc69c55264b8a41c01e"},"REQUEST.ready.json":{"bytes":6032,"sha256":"8682f39a46c90714284e1b3a3533b7e0773c0053b30a556df48db1980d307b54","git_blob":"af588f9bced12a4e09a017815a13509b3c3c96c8"},"REQUEST_WHOLE_INVERSE.json":{"bytes":39390,"sha256":"afa5586d8c05959efd23808d79c2c2094835dcc5fd51f03041ef7f397498b6bb","git_blob":"1002b56a430aa7fe485b061d5ce69729a822bd9b"},"SUPERVISED65_START.raw.json":{"bytes":1214,"sha256":"91985cbf48aa56fa0ab0bdc68ba567f71058fbfcd2e0af6b9e56b5e579533e87","git_blob":"655256b253916e58888d48b201cbb39220534b8f"},"SUPERVISED65_STATUS.raw.json":{"bytes":730,"sha256":"893150db218762ce3675e50b7afdf6843b70ee72d8199f84fcea318c4371a5fa","git_blob":"569c0c6b28675ac8e9f8527345d7f0ba67394314"},"SUPERVISED65_STREAMS.raw.json":{"bytes":3047,"sha256":"115ab41c34b60be977d6bae552e24536341312321b95b0ceadef3941edf6ccba","git_blob":"fdba96a7f700412ba91e77e964848a0c6ebc71cc"},"WHOLE_TARGET_INVERSE.json":{"bytes":153223,"sha256":"3a0af972f389d32cc43be28e6a2030344b7598dd77405b64804ca850441005db","git_blob":"7ce0d6f7d80e303e7150f5ddede63fe93e7c3e03"}},"native":{"bytes":16773120,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-page-stack-supervised65-actual-v1/cold/heptatorch","sha256":"da4398c12638f56a623281585abf013936be246b71ede9f756c9043ccace264d"},"source_index":{"bytes":43277,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-unified-matching-copy-phase64-source110-v1/SOURCE_INDEX.prepared.json","sha256":"378a4edbf142be415dad55f242911b434b07e23f1909cffab1797f8a9e910761"},"limits":{"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096},"machine_request":{"bytes":6032,"sha256":"8682f39a46c90714284e1b3a3533b7e0773c0053b30a556df48db1980d307b54"},"machine_launch":{"bytes":67777,"sha256":"b01fbcd7fd1e6d7b2c88d8aa86661cbe9a27efbbf0841de859023e73bd8b4c39"},"python_count":2,"transport":{"bytes":303026,"sha256":"f4e2f3aadfe31bbcc04e21c04aa89a68f7be3c52c2579424dac93eda65df8ab6"},"compressed":{"bytes":227006,"sha256":"396e51e6c771f5e12a3375843a91f61445fb6437bc38e16e88e0fab43493dacc"}}')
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
need(type(t)is dict and set(t)=={"schema","compressed","decoded","base64"}and t["schema"]=="r54.unified-page-stack.machine-installation.exact-zlib-transport.v1"and t["compressed"]==FIXED["compressed"]and t["decoded"]==FIXED["bundle"]and type(t["base64"])is str,"exact bounded transport schema and endpoints")
packed=base64.b64decode(t["base64"],validate=True)
need(pin(packed)==FIXED["compressed"],"all compressed input bytes")
decoder=zlib.decompressobj();raw=decoder.decompress(packed,FIXED["bundle"]["bytes"]+1)
need(len(raw)<=FIXED["bundle"]["bytes"]and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,"one bounded complete zlib stream")
raw+=decoder.flush()
need(pin(raw)==FIXED["bundle"],"every exact original bundle byte")
q=parse(raw);need(q["schema"]=="r54.unified-page-stack.machine-readback.installation-bundle.v1"and len(q["files"])==q["file_count"]==12 and q["machine_executed"]is False,"all12 exact unexecuted controls")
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
need(adaptation["before"]==pin(original)and adaptation["after"]==pin(candidate)and len(adaptation["replacements"])==102,"entire original102 machine adaptation chain")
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
for inverse_name,after_name,count in(("WHOLE_TARGET_INVERSE.json","CURRENT_MACHINE_READBACK.py",24),("REQUEST_WHOLE_INVERSE.json","REQUEST.ready.json",1),("LAUNCH_WHOLE_INVERSE.json","LAUNCH.ready.json",1)):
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
report=dict(schema="r54.unified-page-stack.machine-control-materialization.v1",status="PASS_EXACT12_CONTROLS_AND2_SYNTAX_ONLY",files=written,original_bundle=bundle,original_transport=original_transport,python_AST_and_compile=syntax,machine_resource=dict(cpu_seconds=600,outer_timeout_seconds=600,memory_max_bytes=4294967296,nice=19),materialization_resource=dict(cpu_seconds=15,alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=268435456),compiler_executed=False,linker_executed=False,native_executed=False,source_binding_executed=False,machine_readback_executed=False,readonly_machine_replay_executed=False)
report_raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();rr=put(root,"MATERIALIZATION_REPORT.json",report_raw)
need({x.name for x in root.iterdir()}==set(files)|{"ORIGINAL_BUNDLE.json","ORIGINAL_TRANSPORT.json","MATERIALIZATION_REPORT.json"},"closed12 controls plus exact transport, original bundle and report");fsync_dir(root);fsync_dir(root.parent);signal.alarm(0)
print(json.dumps(dict(status=report["status"],report=rr),sort_keys=True),flush=True)
