"""Install25 complete frozen smallint machine controls; execute no verifier."""
import ast,base64,hashlib,json,os,resource,signal,stat,sys,zlib
from pathlib import Path,PurePosixPath
FIXED=json.loads('{"root":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-machine-readback-controls-v1","bundle":{"bytes":1711159,"sha256":"5c9588771dcda1790d76eb602a18a476c04047806f6c3ac1627b1d6f14329711"},"files":{"CURRENT_MACHINE_READBACK.py":{"bytes":44712,"sha256":"05b86f1d455463c15ad74c47750b2f9eaa9de9b099ed3f62566195bc61be75d7","git_blob":"e92835bcf2ff87261a0e592a6f6af337bae683ef"},"CURRENT_READONLY_MACHINE_BINDING.unbound.py":{"bytes":9067,"sha256":"1666e2a659b091ab3941133d559bc53b61f5b6f548149f151ee8e45a04f947f4","git_blob":"3001469876370072573f8602a76489b70a17a3f2"},"FACTORY_ACTUAL.json":{"bytes":31495,"sha256":"70a866b6e822101299209f909f492973e9a12498f3884707ac437ccdc09c45e8","git_blob":"0e7fae4c53a1f56cfee18f567fdc97cd49e224db"},"FACTORY_REQUEST.ready.json":{"bytes":4963,"sha256":"60970342ec2b16b1ea35a5dbccf0b1c1add4ec6021d07b2d7353a4037c42b6c3","git_blob":"b5d15ab2084126df31ca2afb6891f7b2e2b91546"},"FACTORY_REQUEST.unbound.json":{"bytes":3181,"sha256":"aa234c8a2ad5421cb2e286d36595fb284b6d3a6a6e9811dd9cc4887c51381280","git_blob":"143ed004bee4f2d7348b95de423772e83e55f660"},"LAUNCH.ready.json":{"bytes":53992,"sha256":"6de9e08045d96fd37b2b886e2246f055f3d1fe2fce425eaa50d16c611c8c5e06","git_blob":"518eab51df32282bf10103c938b0353ab51d11af"},"LAUNCH_WHOLE_INVERSE.json":{"bytes":387677,"sha256":"7f925185aadd65c55ffb5a9b0772462a0faa9cc9f4efa14460e9d4b4577559a1","git_blob":"7ad7547f0b10788e66f491805611f20d3e76f00c"},"MACHINE_ADAPTATION.json":{"bytes":175526,"sha256":"0836b2a250a94e5ce169eb2ed97a63f2b4c2d2bd43aaf20c4ab46110667a5925","git_blob":"595ee8357eb1ea77906d530774f2bb66e3555f61"},"MACHINE_ADAPTATION.unbound.json":{"bytes":175178,"sha256":"72d6ca01018776cae13cb67bd73edd160a3d0619ebdb241bd149bad7a9663e87","git_blob":"5ef116edbd3c7169ee8864cb1390f3602449adae"},"MACHINE_BINDING_FACTORY.py":{"bytes":19499,"sha256":"f19588d1384eef9e3cfa4265aa85faacbd428237d05d611ccc8904da2ed3be81","git_blob":"9dab4c42753cd15cf7534dd3f0218d57c6c6f630"},"MACHINE_TEMPLATE.unbound.py":{"bytes":44471,"sha256":"0cc4beedb78eb3ddd6665d33ecc9fa6adc6b0ec100adef1512b46f5ba11d903c","git_blob":"ee18235b963e26976b67ef12726dd859b139bb1b"},"ORIGINAL_MACHINE_READBACK.py":{"bytes":23945,"sha256":"cf6b0139ea8f580d8bb89c0cc4e7ff05f4c953ee9bd64fa7923ea81ae4dffc06","git_blob":"41b5a94aa2e0a554821cce72c9612ffa2c3011b3"},"PREVIOUS_CURRENT_MACHINE_READBACK.py":{"bytes":54055,"sha256":"bfceb4035d81ea981c6e611e22bea8d07fb12fbd9908d7e3dcf7b69ea0bb8cfc","git_blob":"11c714d029e6008f9eab6ed3e37057c2c1318e80"},"PREVIOUS_MACHINE_LAUNCH.json":{"bytes":66905,"sha256":"274588de3ae084b545136485f94ae7cd8986dcf3a82bbed878dd72fae162455a","git_blob":"ee56d4cd391cdbb2099a9fc06a7e4ea4ee2676fe"},"PREVIOUS_MACHINE_REQUEST.json":{"bytes":8628,"sha256":"cae6bc6f8235e0f11c84ce353b54c599c404006330b196fc63daa409e523785a","git_blob":"60ac185e0ed615bca42ff7d710d66deaef1b8fe1"},"PREVIOUS_READONLY_MACHINE_BINDING.py":{"bytes":9719,"sha256":"b769386bbe6dece26760f395e1d606bdc23f4c33dca1816c673d7233e4c0c9f4","git_blob":"a8a8d92f62776f8864f22c61899dd3681bb571d8"},"READONLY_REQUEST.unbound.json":{"bytes":1268,"sha256":"3eb447cb7c2f920a32bf67430c8696abe1eacffb96fc4c3100b858ad1c85810c","git_blob":"619b9d033baa8414c751fde32afcb2371a6dbcb0"},"READONLY_WHOLE_INVERSE.unbound.json":{"bytes":27203,"sha256":"e72ba0e11f3a2d134b7732c73666af86b7faab8e6102fc2a41e77b0f1dd1f626","git_blob":"f108aa0a882b5479715dcd79dd77c142b92d39cc"},"REQUEST.ready.json":{"bytes":5860,"sha256":"cfca801745f13dec83bb0c1e9f8a7f21044ab1a6b9dbcda167744a6c1b4f2afb","git_blob":"b46f37b0e24f31235c761ed87454346e4a9e394f"},"REQUEST_WHOLE_INVERSE.json":{"bytes":49146,"sha256":"8e4b7b948cda5a3454e1284755c3f8f8a9072e3aef77ad1574a515dc61ab1a4f","git_blob":"72911f4704679d39d93e77743e926c1162ece68e"},"SUPERVISED65_START.raw.json":{"bytes":1212,"sha256":"ee9ea9731cf0b68dc56a2e4fdf0a9303b4697553ac3727f9dee6f888cd70186b","git_blob":"852d5966a60620fbb7e6814c046a14f33c7d1b93"},"SUPERVISED65_STATUS.raw.json":{"bytes":730,"sha256":"a4fbf598202ddf1c49fa45e0ffdd6389159fa37e6afe1915b1a297e78039625a","git_blob":"501d7081ef4390a982c46c71ec0096db0666a6be"},"SUPERVISED65_STREAMS.raw.json":{"bytes":3041,"sha256":"1ae7aea7f6047a1fea284601e98d4788d7ccff4a8c3f6486253870772a5cd0dc","git_blob":"27a2e5a306ab31ae5bc61fb6dc3945b8409638ea"},"WHOLE_TARGET_INVERSE.json":{"bytes":167418,"sha256":"702bc2a9c9fcb57009207bf8d5d729043c842d6490ef5b498211963a0cf9a1a4","git_blob":"3e0b4afa2b5188f6beef5709c8e75a6b68e582b7"},"WHOLE_TARGET_INVERSE.unbound.json":{"bytes":166479,"sha256":"0b3e7941f018de45ef99fe65503b268e90256131b33ed907f59852d28a2c4eef","git_blob":"71aa8350da11b2678ec7c541808ed4337a180e7b"}},"native":{"bytes":16777216,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-supervised65-actual-v1/cold/heptatorch","sha256":"91e7b3342cafa19afb03d7305831f6303d4e61dae1503b5ad1b42d7ef067896a"},"source_index":{"bytes":41581,"path":"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-source-v1/SOURCE_INDEX.json","sha256":"31e41f6403b4076b6e5e92e569491c752b775bbc956811169fcd3ccf9cd98313"},"limits":{"blocks":2560,"blocks_per_function":256,"functions":256,"image_bytes":16777216,"instructions":8192,"link_bytes":33554432,"object_bytes":1048576,"objects":64,"parameters":16,"results":3,"source_bytes":1048576,"stack_bytes":8388608,"stack_path_bytes":8384512,"stack_reserve_bytes":4096},"machine_request":{"bytes":5860,"sha256":"cfca801745f13dec83bb0c1e9f8a7f21044ab1a6b9dbcda167744a6c1b4f2afb"},"machine_launch":{"bytes":53992,"sha256":"6de9e08045d96fd37b2b886e2246f055f3d1fe2fce425eaa50d16c611c8c5e06"},"python_count":7,"transport":{"bytes":597093,"sha256":"cf01dd3f17965885e591209f6d6185a25ebdb62a5100e50c7335903ec7fe8a92"},"compressed":{"bytes":447557,"sha256":"817b55a9f190d683f31660680397da178312ab5ddae9bea05e70d110a5ac0f19"}}')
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
need(type(t)is dict and set(t)=={"schema","compressed","decoded","base64"}and t["schema"]=="r54.smallint-classify.machine-installation.exact-zlib-transport.v1"and t["compressed"]==FIXED["compressed"]and t["decoded"]==FIXED["bundle"]and type(t["base64"])is str,"exact bounded transport schema and endpoints")
packed=base64.b64decode(t["base64"],validate=True)
need(pin(packed)==FIXED["compressed"],"all compressed input bytes")
decoder=zlib.decompressobj();raw=decoder.decompress(packed,FIXED["bundle"]["bytes"]+1)
need(len(raw)<=FIXED["bundle"]["bytes"]and decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,"one bounded complete zlib stream")
raw+=decoder.flush()
need(pin(raw)==FIXED["bundle"],"every exact original bundle byte")
q=parse(raw);need(q["schema"]=="r54.smallint-classify.machine-readback.installation-bundle.v1"and len(q["files"])==q["file_count"]==25 and q["machine_executed"]is False,"all25 exact unexecuted controls")
files={};syntax=[]
for row in q["files"]:
 name=row["name"];need(name in FIXED["files"]and name not in files,"exact unique file")
 b=row["whole_utf8"].encode("utf-8");f=FIXED["files"][name]
 need(pin(b)=={k:f[k]for k in("bytes","sha256")}=={k:row[k]for k in("bytes","sha256")},"whole file pin")
 need(hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest()==f["git_blob"]==row["git_blob"],"exact Git blob identity")
 need(row["path"]==FIXED["root"]+"/"+name,"fixed complete path");files[name]=b
 if name.endswith(".py"):ast.parse(b,filename=name);compile(b,name,"exec");syntax.append(name)
 else:parse(b)
need(set(files)==set(FIXED["files"])and sum(map(len,files.values()))==q["total_bytes"]and len(syntax)==FIXED["python_count"]==7,"closed25 complete controls and7 syntax checks")
req=parse(files["REQUEST.ready.json"]);launch=parse(files["LAUNCH.ready.json"])
need(pin(files["REQUEST.ready.json"])==FIXED["machine_request"]and pin(files["LAUNCH.ready.json"])==FIXED["machine_launch"],"whole current machine request and launch")
need(launch["stdin"].encode()==files["REQUEST.ready.json"]and launch["args"]==["-I","-S","-B","-c",files["CURRENT_MACHINE_READBACK.py"].decode()],"exact whole-source machine launch")
need(req["ready"]is True and req["native"]==FIXED["native"]and req["source_index"]==FIXED["source_index"]and req["limits"]==FIXED["limits"]and len(req["limits"])==14,"all14 original bounds and genuine source/native endpoint")
need(req["native"]["bytes"]==req["limits"]["image_bytes"]==16777216 and req["execution"]==dict(cwd=str(Path(FIXED["root"]).parent),environment=dict(LC_ALL="C",PATH=""),wall_limit_seconds=600),"exact16MiB image and original reader execution profile")
need(launch["timeout_seconds"]==600 and launch["memory_max_bytes"]==4294967296 and launch["nice"]==19 and launch["env"]=={}and launch["cwd"]==str(Path(FIXED["root"]).parent)and "cpu_quota_percent"not in launch,"unchanged600s4GiB machine launch")
need(req["full_SOURCE_admission"]is None and req["numerical_qualification"]is None,"machine-only scope")
for key,name in(("readback_controller","CURRENT_MACHINE_READBACK.py"),("controller_adaptation","MACHINE_ADAPTATION.json"),("original_readback_controller","ORIGINAL_MACHINE_READBACK.py")):
 need(req[key]==dict(path=FIXED["root"]+"/"+name,**pin(files[name])),"complete installed machine dependency")
for key in("start","status","streams"):
 name="SUPERVISED65_"+key.upper()+".raw.json";need(req["cold_execution"][key]==dict(path=FIXED["root"]+"/"+name,**pin(files[name])),"complete original actual65 receipt")
factory=parse(files["FACTORY_REQUEST.ready.json"]);fact=parse(files["FACTORY_ACTUAL.json"])
need(factory["ready"]is True and fact["status"]=="PASS_GENUINE_ORIGINAL65_METADATA_BOUND_MACHINE_NOT_EXECUTED"and fact["machine_executed"]is False and fact["actual_cold"]==factory["actual_cold"]and fact["native"]==req["native"],"actual65-only factory fact")
for row in fact["input_rows"]:
 if row["path"].startswith(FIXED["root"]+"/"):
  name=row["path"][len(FIXED["root"])+1:];need(name in files and row==dict(path=FIXED["root"]+"/"+name,**pin(files[name])),"factory installed input closure")
readonly=parse(files["READONLY_REQUEST.unbound.json"])
need(readonly["actual_report"]is None and readonly["actual_proof"]is None and readonly["native"]==req["native"]and readonly["machine_request"]==dict(path=FIXED["root"]+"/REQUEST.ready.json",**pin(files["REQUEST.ready.json"])),"readonly qualification remains unbound")
root=ordinary(FIXED["root"]);need(not os.path.lexists(root),"fresh create-only root");root.mkdir(mode=0o700)
written={n:put(root,n,files[n])for n in sorted(files)};bundle=put(root,"ORIGINAL_BUNDLE.json",raw);original_transport=put(root,"ORIGINAL_TRANSPORT.json",transport_raw)
report=dict(schema="r54.smallint-classify.machine-control-materialization.v1",status="PASS_EXACT25_CONTROLS_AND7_SYNTAX_ONLY",files=written,original_bundle=bundle,original_transport=original_transport,python_AST_and_compile=syntax,machine_resource=dict(cpu_seconds=600,outer_timeout_seconds=600,memory_max_bytes=4294967296,nice=19),materialization_resource=dict(cpu_seconds=15,alarm_seconds=30,outer_timeout_seconds=35,memory_max_bytes=268435456),compiler_executed=False,linker_executed=False,native_executed=False,source_binding_executed=False,machine_readback_executed=False,readonly_machine_replay_executed=False)
report_raw=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode();rr=put(root,"MATERIALIZATION_REPORT.json",report_raw)
need({x.name for x in root.iterdir()}==set(files)|{"ORIGINAL_BUNDLE.json","ORIGINAL_TRANSPORT.json","MATERIALIZATION_REPORT.json"},"closed25 controls plus exact transport, original bundle and report");fsync_dir(root);fsync_dir(root.parent);signal.alarm(0)
print(json.dumps(dict(status=report["status"],report=rr),sort_keys=True),flush=True)
