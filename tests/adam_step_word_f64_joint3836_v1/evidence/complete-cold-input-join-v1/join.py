"""Explicit whole-byte/mode join of actual F64step16 cold inputs to the immutable public Make archive."""
import base64,gzip,hashlib,importlib.util,io,json,os,stat,sys,tarfile,zlib
from pathlib import Path,PurePosixPath
OUT=Path("/tmp/HeptaTorch-F64-step16-joint3836-coldjoin-H-v1")
E=Path("/tmp/HeptaTorch-joint3836-retain800-public-Make-complete-evidence-v1")
R=Path("/tmp/HeptaTorch-F64-step16-joint3836-retain800-H-v1")
RAW=Path("/tmp/HeptaTorch-F64-step16-joint3836-raw-readback-H-v1")
AUDIT={"process_attempts":0,"Torch_import_attempts":0}
RULES=[
("/tmp/HeptaTorch-joint-scalar67-ad3836-source-H-v1/package/","actual/inputs/package/"),
("/tmp/HeptaTorch-joint-scalar67-ad3836-source-H-v1/source/","actual/source/"),
("/tmp/HeptaTorch-joint3836-retain800-native-H-v1/native/","actual/native/"),
("/tmp/HeptaTorch-joint3836-retain800-native-H-v1/package/","actual/native-package/"),
("/tmp/HeptaTorch-joint3836-retain800-native-H-v1/preflight/","actual/preflight/"),
("/tmp/HeptaTorch-original35-projection-retain800-H-v1/source-package/","actual/native-package/projection-package/"),
("/tmp/HeptaTorch-primary-offline-recovery-v1/shared/","actual/inputs/")]
EXACT={"/tmp/HeptaTorch-original35-common3700-full-profile-H-v3/repository/tools/current_runtime/source/runtime.hepta":"actual/canonical800.hepta"}
OWN=str(R/"source-package/admission/basis-lock.json")
def need(v,m):
 if not v:raise ValueError(m)
def hook(event,args):
 if event.startswith("subprocess")or event in("os.system","os.posix_spawn","os.fork","os.forkpty"):AUDIT["process_attempts"]+=1;raise RuntimeError("join cannot execute workloads")
 if event=="import"and args and(str(args[0])=="torch"or str(args[0]).startswith("torch.")):AUDIT["Torch_import_attempts"]+=1;raise RuntimeError("join cannot sample Torch")
sys.addaudithook(hook)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ident(path):
 a=path.lstat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1 and not path.is_symlink(),"ordinary single-link input")
 b=path.read_bytes();z=path.lstat();keys=("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns");physical=[getattr(a,k)for k in keys]
 need(physical==[getattr(z,k)for k in keys]and len(b)==a.st_size,"stable whole input")
 return b,{"physical":physical,"mode":stat.S_IMODE(a.st_mode),**pin(b)}
def write(path,b):
 path.parent.mkdir(parents=True,exist_ok=True)
 with path.open("xb")as f:f.write(b)
 path.chmod(0o644);need(path.read_bytes()==b,"whole publication")
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original isolated interpreter");os.umask(0o022);OUT.mkdir(parents=True,exist_ok=False)
 saved={}
 def fixed(path,size,sha):
  b,m=ident(path);need(pin(b)=={"bytes":size,"sha256":sha},"exact fixed dependency "+str(path));saved[str(path)]=m;return b
 jr=fixed(R/"strict-v1/pure/admission-before.json",586172,"f348d12b33b7893e7964db6023fa628344bb2b62a27d5a837dd60dd200bb4e9c");J=json.loads(jr);need(len(J["inputs"])==654,"whole 654 input set")
 ir=fixed(E/"complete-index.json",1831410,"62236f56327b734bd9ea95453e4c784c1a50698845f1c7f14d32d20f7e5aec4b");index=json.loads(ir);need(index["file_count"]==3387 and index["total_file_bytes"]==934572159,"whole shared population")
 tr=fixed(E/"transport-index.json",43726,"8b2c7209ac9dfb547b20a30bb08d5802a48471c63333dd00c31f0a3beecb7e54");transport=json.loads(tr)
 source=fixed(E/"restore.py",3360,"5b64f7e1f4915dd4b6f4b391b664e6bebd52ae2b0b3b51a0f5c29c15a97194b5")
 rawindex=json.loads(fixed(RAW/"complete/archive-index.json",133036,"f536ad56baa13bf50ebde7dab3da51933ecb17f1152c39ac18c1d5e915418453"))
 invrow=[r for r in rawindex["files"]if r["path"]=="custody/current-cold-physical-inputs.json"];need(len(invrow)==1,"exact current inventory")
 inv=json.loads(fixed(RAW/"current-cold-physical-inputs.json",invrow[0]["bytes"],invrow[0]["sha256"]));need(inv["original_admission_inputs"]==J["inputs"]and inv["complete_current_inputs_rechecked"]and inv["physical_identities_not_inherited"],"whole collector/current admission link")
 spec=importlib.util.spec_from_file_location("frozen_shared_complete_restorer",E/"restore.py");S=importlib.util.module_from_spec(spec);spec.loader.exec_module(S)
 oldargv=sys.argv;sys.argv=[str(E/"restore.py"),"--transport-root",str(E),"--verify-only","--report",str(OUT/"shared-original-restorer-report.json")]
 try:S.main()
 finally:sys.argv=oldargv
 need(AUDIT=={"process_attempts":0,"Torch_import_attempts":0},"original restorer is readonly")
 compressed=bytearray();part_names=set()
 for row in transport["parts"]:
  rel=PurePosixPath(row["path"]);need(not rel.is_absolute()and all(p not in("..",".")for p in rel.parts)and str(rel)==row["path"]and row["path"]not in part_names,"exact shared part");part_names.add(row["path"])
  text=fixed(E/row["path"],row["encoded"]["bytes"],row["encoded"]["sha256"]);need(text.endswith(b"\n")and b"\n"not in text[:-1],"one exact encoded part");b=base64.b64decode(text[:-1],validate=True)
  need(pin(b)==row["decoded"]and row["offset"]==len(compressed),"ordered complete shared transport");compressed.extend(b)
 need(pin(compressed)=={"bytes":63715848,"sha256":"cd987e5fe6054f2fc818d7e604455ee467eba4828c9b740b3e437518f12574a1"}and transport["archive"]==pin(compressed)and transport["index"]==pin(ir),"whole immutable shared archive")
 members={r["path"]:r for r in index["files"]};need(len(members)==3387,"unique shared population")
 rows=[];exceptions=[];exception_blobs={};counts={"shared_bytes_mode_equal":0,"preserved_current_difference":0,"preserved_consumer_original":0}
 with tarfile.open(fileobj=io.BytesIO(compressed),mode="r:xz")as tf:
  lookup={m.name:m for m in tf.getmembers()};need(len(lookup)==3388 and set(lookup)=={"complete-index.json",*("workbench/"+n for n in members)},"complete exact archive closure");need(tf.extractfile(lookup["complete-index.json"]).read()==ir,"whole embedded shared index")
  for name,want in sorted(J["inputs"].items()):
   raw,now=ident(Path(name));need(now==want,"all current physical identities and bytes exactly preserved");saved[name]=now
   candidates=[dst+name[len(src):]for src,dst in RULES if name.startswith(src)]
   if name in EXACT:candidates.append(EXACT[name])
   need(len(candidates)<=1,"unambiguous explicit root map");target=candidates[0]if candidates else None
   shared=None;same=False
   if target is not None:
    need(target in members,"declared logical member exists");shared=members[target];member=lookup["workbench/"+target];need(member.isfile()and member.uid==member.gid==member.mtime==0 and member.mode==shared["mode"]and member.size==shared["bytes"],"actual archive member metadata")
    sb=tf.extractfile(member).read();need(pin(sb)=={k:shared[k]for k in("bytes","sha256")},"whole logical archive member");same=sb==raw and shared["mode"]==want["mode"]
   else:need(name==OWN,"only exact consumer basis lock is external to shared namespace")
   category="shared_bytes_mode_equal"if same else "preserved_current_difference"if target else "preserved_consumer_original";counts[category]+=1
   row={"current_path":name,"current":want,"shared_member":target,"shared_original":shared,"classification":category,"whole_bytes_and_mode_equal":same,"physical_identities_inherited":False}
   if not same:
    alias="current-cold/"+name.lstrip("/");meta={"path":alias,"original_path":name,"bytes":len(raw),"sha256":want["sha256"],"mode":want["mode"],"physical":want["physical"],"dev":want["physical"][0],"ino":want["physical"][1],"nlink":want["physical"][4],"mtime_ns":want["physical"][5],"ctime_ns":want["physical"][6]}
    exceptions.append(meta);exception_blobs[meta["sha256"]]=base64.b64encode(raw).decode();row["preserved_member"]=alias
   rows.append(row)
 need(counts=={"shared_bytes_mode_equal":626,"preserved_current_difference":27,"preserved_consumer_original":1},"exact explicit full population")
 mapping={"schema":"heptatorch.joint3836.complete-explicit-cold-join.v1","shared_ref":"da34c2d5947c7a6f324b4199e180d60d058283ae","shared_prefix":"tools/current_runtime/combined_scalar67_ad3836_v1/evidence/public-make-retain800-complete-v1","shared_index":pin(ir),"shared_transport_index":pin(tr),"shared_archive":pin(compressed),"actual_admission":pin(jr),"rules":[{"current_root":a,"shared_member_root":b}for a,b in RULES],"exact":EXACT,"counts":counts,"rows":rows,"physical_identities_inherited":False,"all_current_bytes_and_modes_verified":True}
 write(OUT/"complete-explicit-map.json",enc(mapping));map_gzip=gzip.compress(enc(mapping),compresslevel=6,mtime=0);need(gzip.decompress(map_gzip)==enc(mapping),"complete map gzip");write(OUT/"complete-explicit-map.json.gz",map_gzip);write(OUT/"basis-restorer.py",source)
 originals={"schema":"heptatorch.complete-original-deduplicated-files.v1","files":exceptions,"blobs":exception_blobs}
 payload=enc(originals);archive=gzip.compress(payload,compresslevel=6,mtime=0);d=zlib.decompressobj(16+zlib.MAX_WBITS);back=d.decompress(archive)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and back==payload,"whole exceptions gzip CRC EOF")
 write(OUT/"current-originals.json.gz",archive);parts=[]
 for no,offset in enumerate(range(0,len(archive),524288)):
  b=archive[offset:offset+524288];t=base64.b64encode(b)+b"\n";name=f"parts/{no:03d}.base64";write(OUT/name,t);parts.append({"path":name,"offset":offset,"raw":pin(b),"encoded":pin(t)})
 exception_index={"schema":"heptatorch.complete-original-archive-index.v1","archive":pin(archive),"uncompressed":pin(payload),"file_count":len(exceptions),"blob_count":len(exception_blobs),"materialized_bytes":sum(r["bytes"]for r in exceptions),"files":exceptions,"parts":parts};write(OUT/"current-originals-index.json",enc(exception_index))
 for name,want in saved.items():
  raw,now=ident(Path(name));need(now==want,"all complete inputs byte/mode/identity unchanged after join")
 need(AUDIT=={"process_attempts":0,"Torch_import_attempts":0},"pure join")
 report={"schema":"heptatorch.joint3836.complete-cold-join-result.v1","status":"PASS_ALL654_WHOLE_BYTES_MODES_AND_ORIGINAL_IDENTITIES","shared_index":pin(ir),"shared_archive":pin(compressed),"complete_shared_original_restorer_executed":True,"shared_files_verified":3387,"shared_bytes_verified":934572159,"all_current_inputs":654,"counts":counts,"explicit_map":pin(enc(mapping)),"explicit_map_gzip":pin(map_gzip),"preserved_current_originals_index":pin(enc(exception_index)),"preserved_current_originals_archive":pin(archive),"all_original_input_identities_unchanged":True,"physical_identities_inherited":False,"native_executed":False,"Torch_executed":False,"audit":AUDIT,"original35_qualified":False,"full_PyTorch_rewrite_complete":False}
 write(OUT/"report.json",enc(report));print(json.dumps(report,sort_keys=True))
if __name__=="__main__":main()
