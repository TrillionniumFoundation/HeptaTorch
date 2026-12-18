PACKET_PIN={"bytes":525077,"sha256":"403b82450c712773e4721135c3d37985fa3bfe020929247513778ed6fe4963e5"}
import base64,hashlib,json,os,stat,sys
from pathlib import Path,PurePosixPath

def need(ok,label):
 if not ok:raise ValueError(label)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encoded(value):return (json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+"\n").encode()
def relative(root,name):
 p=PurePosixPath(name)
 need(not p.is_absolute() and p.parts and all(x not in ("",".","..") for x in p.parts),"plain relative source file")
 value=root.joinpath(*p.parts);need(value.absolute()==value.resolve(),"no source path aliases")
 return value
def read(path,expected=None):
 first=path.lstat();need(stat.S_ISREG(first.st_mode) and first.st_nlink==1 and first.st_size<=64*1024*1024,"bounded regular original file")
 fields=lambda s:(s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
 with path.open("rb") as f:raw=f.read(first.st_size+1);need(f.read(1)==b"","whole original EOF")
 need(len(raw)==first.st_size and fields(first)==fields(path.lstat()),"whole original stable read")
 if expected is not None:need(pin(raw)==expected,"whole original expected bytes/SHA")
 return raw,first
def write(root,name,raw,expected):
 need(pin(raw)==expected,"entire restored original file pin "+name)
 path=relative(root,name);path.parent.mkdir(mode=0o700,parents=True,exist_ok=True)
 with path.open("xb") as f:f.write(raw)
 need(read(path,expected)[0]==raw,"whole restored file readback")
 return dict(path=name,**expected)
def audit(event,args):
 if event.startswith(("subprocess.","socket.")) or event in ("os.system","os.fork","os.forkpty","os.posix_spawn","os.exec"):
  raise RuntimeError("data restoration only")
 if event=="import" and args and (args[0]=="torch" or args[0].startswith("torch.")):raise RuntimeError("no Torch")
sys.addaudithook(audit)
packet_raw=sys.stdin.buffer.read()
need(pin(packet_raw)==PACKET_PIN,"whole frozen data restoration packet")
P=json.loads(packet_raw)
root=Path(P["root"]);need(root.is_absolute() and not root.exists(),"one fresh data-only output root")
root.mkdir(mode=0o700)
records=[]
for name,row in P["literal_files"].items():
 records.append(write(root,name,row["text"].encode(),row["pin"]))
blueprint=P["capsule_blueprint"];original_root=Path(blueprint["root"])
capsule=dict(schema=blueprint["schema"],root=blueprint["root"],source_manifest=blueprint["source_manifest"],files={})
original_sources=[]
for name,expected in blueprint["files"].items():
 raw,_=read(relative(original_root,name),expected)
 capsule["files"][name]=dict(text=raw.decode("utf-8"),bytes=expected["bytes"],sha256=expected["sha256"])
 original_sources.append(dict(path=str(relative(original_root,name)),**expected))
records.append(write(root,"inputs/original-native160-capsule.json",encoded(capsule),P["original_native_capsule"]))
source=P["original_gzip"];packed,st=read(Path(source["path"]),{k:source[k] for k in ("bytes","sha256")})
version="%s:%s:%s:%s:%s"%(st.st_dev,st.st_ino,st.st_size,st.st_mtime_ns,st.st_ctime_ns)
need(version==source["version"],"same complete immutable original gzip version")
need(len(P["success_responses"])==26,"complete26 original successful responses")
for row in P["success_responses"]:
 part=row["part"];offset=part*65536;chunk=packed[offset:offset+65536];end=offset+len(chunk)
 need(row["chunk"]==dict(offset=offset,next_offset=end,eof=end==len(packed),bytes=len(chunk),sha256=hashlib.sha256(chunk).hexdigest(),version=version),"same entire original chunk metadata")
 payload=dict(chunk_sha256=hashlib.sha256(chunk).hexdigest(),data_base64=base64.b64encode(chunk).decode("ascii"),eof=end==len(packed),next_offset=end,offset=offset,path=source["path"],size=len(packed),version=version)
 inner=json.dumps(payload,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False)
 wrapper=dict(content=[dict(type="text",text=inner)],structuredContent=None,isError=False)
 records.append(write(root,row["path"],encoded(wrapper),row["pin"]))
C=json.loads((root/"reader-config.json").read_bytes())
need(len(C["inputs"])==58,"all58 whole historical reader inputs")
for name,row in C["inputs"].items():
 read(relative(root,name),{k:row[k] for k in ("bytes","sha256")})
read(root/"readback-v6.py",C["reader"])
report=dict(schema="heptatorch.failed160.historical-reader-input-restoration.r157.v1",status="PASS_ALL58_EXACT_HISTORICAL_INPUT_BYTES_RESTORED",original_capsule=P["original_native_capsule"],original_source_files=original_sources,original_gzip=source,restored_files=records,original_response_files_reconstructed=True,new_filesystem_API_observation_claimed_for_reconstructed_wrappers=False,original_whole_response_pins_all_exact=True,original_runtime_Torch_or_observer_reexecuted=False,reader_not_yet_executed=True)
with (root/"input-restoration-report.json").open("xb") as f:f.write(encoded(report))
sys.argv=[str(root/"readback-v6.py"),"--config",str(root/"reader-config.json"),"--sha256",hashlib.sha256((root/"reader-config.json").read_bytes()).hexdigest(),"--output",C["output_root"]]
exec(compile((root/"readback-v6.py").read_bytes(),str(root/"readback-v6.py"),"exec"),{"__name__":"__main__","__file__":str(root/"readback-v6.py")})
