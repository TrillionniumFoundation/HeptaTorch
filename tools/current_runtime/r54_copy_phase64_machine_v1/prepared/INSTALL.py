"""Install12 complete frozen copy/phase64 machine controls; execute no verifier."""
import ast,base64,hashlib,json,os,resource,signal,stat,sys,zlib
from pathlib import Path,PurePosixPath
FIXED=json.loads('{"root":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-machine-readback-controls-v1","bundle":{"bytes":940937,"sha256":"79a8dcb69c54eec409a0d778caf785b9718f4f0ace4ea9c660f1931fa2c3bddc"},"files":{"CURRENT_MACHINE_READBACK.py":{"bytes":44809,"sha256":"d7f224d69e5e96ee40ef5611489bdf4fc6919a2f71b896d0c4b5d28fd3c4390a","git_blob":"6bbe60cc9db5cea37aa8d93297da9a630a55b8fa"},"LAUNCH.ready.json":{"bytes":54215,"sha256":"011d8ab04d5ffe9d3846535b60d8ac99636d880f867d05a32d23e2ef0c12d7db","git_blob":"c3c3b6f43e21dad12f1e6ce73761eb88880cb44e"},"LAUNCH_WHOLE_INVERSE.json":{"bytes":346825,"sha256":"331cdde41b9ba0da3cdff1f540d8ebb9a5944b8fd8a2b0c22f28ccc7e0b32966","git_blob":"c8c23876d7173a9d2f12f405f2fa5afd1f59978d"},"MACHINE_ADAPTATION.json":{"bytes":191074,"sha256":"ca36f0a9cf0522df87cc6762e60c7a737b78bfbd1d864e697cbd805889745382","git_blob":"92f63f50238d103759049746abb14b085b6176e8"},"ORIGINAL_MACHINE_READBACK.py":{"bytes":23945,"sha256":"cf6b0139ea8f580d8bb89c0cc4e7ff05f4c953ee9bd64fa7923ea81ae4dffc06","git_blob":"41b5a94aa2e0a554821cce72c9612ffa2c3011b3"},"PREPARATION.json":{"bytes":5380,"sha256":"ec9f828ef1ece869af9f68a5e3040f678878eae0c7853221fa9ca075380adc39","git_blob":"5c7a5aa7c65f6fbdc763b895a6d4623b31d8a04f"},"REQUEST.ready.json":{"bytes":5982,"sha256":"07b0c81471d09ff4a158b25c3812d26d08387e7b01c7a97e3cbcd1a533914c9e","git_blob":"ef04eb59502d7897b79b6609d1013c6a47f04ab4"},"REQUEST_WHOLE_INVERSE.json":{"bytes":40210,"sha256":"228047b133b4537663eeb862de9023728ad5693722f291207186144ac26e5bfb","git_blob":"692200224a0e6eabc414e954797d1f36ac15d5d1"},"SUPERVISED65_START.raw.json":{"bytes":1219,"sha256":"84bcbbc651c162e38277a7bacef3449db9faed003e3e9b612d33b0c65b5f77bd","git_blob":"00469e1b6efb9af3e2e42960eeebf82018f216d5"},"SUPERVISED65_STATUS.raw.json":{"bytes":730,"sha256":"b8bc7dc13467857c18f3cc368faa81fc2136953bd9021deb466e4a440af5e856","git_blob":"8b7c5b30a7835da1cee2d5d78eb10643093b40d1"},"SUPERVISED65_STREAMS.raw.json":{"bytes":3065,"sha256":"2e94c746be20f1c160d3406014a9b1afbfb4720d1391e4b4b2808a4e09e2d97b","git_blob":"b9149591338f787bd91cc14b434e86076519eec7"},"WHOLE_TARGET_INVERSE.json":{"bytes":118884,"sha256":"f6ebbaca69ac430c7f60606756bbb921ba7924d30aa9fec488405d5daa8f400e","git_blob":"4860c36ffba87292786114576448c71ab14f90ba"}},"native":{"bytes":16773120,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-supervised65-actual-v1/cold/heptatorch","sha256":"a124e74ce721726eecc800a92857529f5876d44f2dccd92e1b7634392947734b"},"source_index":{"bytes":42021,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-copy-phase64-source-v2/SOURCE_INDEX.json","sha256":"7fc1f38b964238bdfdf67ee0037d7f1a57afa6825303fc7050dbbf1259924c9f"},"limits":{"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096},"machine_request":{"bytes":5982,"sha256":"07b0c81471d09ff4a158b25c3812d26d08387e7b01c7a97e3cbcd1a533914c9e"},"machine_launch":{"bytes":54215,"sha256":"011d8ab04d5ffe9d3846535b60d8ac99636d880f867d05a32d23e2ef0c12d7db"},"python_count":2,"transport":{"bytes":257607,"sha256":"082a01ba39020c7021cab355807ddf628e992ab784fd9a2f4fbbef8c4f8a8d93"},"compressed":{"bytes":192946,"sha256":"ba0010b91477479b8903fe89aeaf4723814767e43df574a271f326944675eb81"}}')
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
need(type(t)is dict and set(t)=={"schema","compressed","decoded","base64"}and t["schema"]=="r54.copy-phase64.machine-installation.exact-zlib-transport.v1"and t["compressed"]==FIXED["compressed"]and t["decoded"]==FIXED["bundle"]and type(t["base64"])is str,"exact bounded transport schema and endpoints")
packed=base64.b64decode(t["base64"],validate=True)
need(pin(packed)==FIXED["compressed"],"all compressed input bytes")
decoder=zlib.decompressobj();raw=decoder.decompress(packed,FIXED["bundle"]["bytes"]+1)
need(len(raw)<=FIXED["bundle"]["bytes"]and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,"one bounded complete zlib stream")
raw+=decoder.flush()
need(pin(raw)==FIXED["bundle"],"every exact original bundle byte")
q=parse(raw);need(q["schema"]=="r54.copy-phase64.machine-readback.installation-bundle.v1"and len(q["files"])==q["file_count"]==12 and q["machine_executed"]is False,"all12 exact unexecuted controls")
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
need(adaptation["before"]==pin(original)and adaptation["after"]==pin(candidate)and len(adaptation["replacements"])==61,"entire original61 machine adaptation chain")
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
for inverse_name,after_name,count in(("WHOLE_TARGET_INVERSE.json","CURRENT_MACHINE_READBACK.py",23),("REQUEST_WHOLE_INVERSE.json","REQUEST.ready.json",1),("LAUNCH_WHOLE_INVERSE.json","LAUNCH.ready.json",1)):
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
report=dict(schema="r54.copy-phase64.machine-control-materialization.v1",status="PASS_EXACT12_CONTROLS_AND2_SYNTAX_ONLY",files=written,original_bundle=bundle,original_transport=original_transport,python_AST_and_compile=syntax,machine_resource=dict(cpu_seconds=600,outer_timeout_seconds=600,memory_max_bytes=4294967296,nice=19),materialization_resource=dict(cpu_seconds=15,alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=268435456),compiler_executed=False,linker_executed=False,native_executed=False,source_binding_executed=False,machine_readback_executed=False,readonly_machine_replay_executed=False)
report_raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();rr=put(root,"MATERIALIZATION_REPORT.json",report_raw)
need({x.name for x in root.iterdir()}==set(files)|{"ORIGINAL_BUNDLE.json","ORIGINAL_TRANSPORT.json","MATERIALIZATION_REPORT.json"},"closed12 controls plus exact transport, original bundle and report");fsync_dir(root);fsync_dir(root.parent);signal.alarm(0)
print(json.dumps(dict(status=report["status"],report=rr),sort_keys=True),flush=True)
