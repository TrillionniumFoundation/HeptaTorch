"""Restore one exact historical 3043 reference file from its complete original archive.
This control creates no oracle, starts no child, and transfers no native qualification.
"""
import base64,ctypes,hashlib,json,lzma,os,resource,signal,stat,sys,time
from pathlib import Path,PurePosixPath
FIXED=json.loads("{\"schema\":\"r54.c8fd.original3043.exact-reference-recovery-fixed.v1\",\"host\":\"ai395\",\"target\":{\"path\":\"/home/qq/HeptaTorch-work/r46-rankn-cast-autograd-cast-v1/reference-v1/OBSERVATIONS.json\",\"bytes\":93185648,\"sha256\":\"368c0c101d2cf1b056f5177c553cec87ffcc7a3ff94d0e6313f8768a435bb51f\"},\"decoded_git_sha\":\"e09e29fdf870d85712546f82c3d61b0a09913d8f\",\"compressed\":{\"bytes\":599596,\"sha256\":\"8bf77dad0418e06d4457d4a4bfe92950e366c1c7ed06bce31d152aae6f2adafb\"},\"current_request\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-original3043-preparation-v1/qualified-requests/canonical/REQUEST.json\",\"bytes\":44124,\"sha256\":\"80ddedf100a44945cf03d2a3170c3381dfd16064f7adb567a96991d86d65389f\"},\"current_request_git\":\"412e204f7f49da64a3f76591b03d93263e4cb57b\",\"output\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-original3043-reference-recovery-v1\",\"temporary_basename\":\".OBSERVATIONS.json.r54-c8fd-exact-recovery-v1.pending\",\"original_report\":{\"bytes\":10905,\"path\":\"/home/qq/HeptaTorch-work/r46-rankn-cast-autograd-cast-v1/reference-v1/REPORT.json\",\"sha256\":\"10bf72735330a0df5a92a8545a6962e4f5dd6b10720b8151d9570401a92f2472\"},\"original_job\":\"1a2b4b1d27c-d253-3622a\",\"original_nonce\":\"17e4e684f839a277cbff993219f37bf5\",\"resource\":{\"cpu_seconds\":15,\"wall_alarm_seconds\":30,\"outer_timeout_seconds\":35,\"memory_max_bytes\":268435456,\"nice\":19},\"source_package\":{\"tree\":\"37868d5855e7c01a1035d705ac3adf053782ad2f\",\"index\":{\"sha\":\"ec4f47870c9aca360a9cb4bed5ad8e712144729c\",\"bytes\":16763,\"sha256\":\"7b6d2abe06f451fd8c016337e185fb15f58259fb0b4d13205b27d87116c392b2\"},\"manifest\":{\"sha\":\"a2ebb0c3d63014e385f52569a23c0a1510d695fd\",\"bytes\":21834,\"sha256\":\"5b4a9101599930ee8e43e4a1f699d14b0ff61512c3c21659b48407ef10c10aa0\"},\"member\":\"REFERENCE_OBSERVATIONS.json\",\"parts\":[{\"path\":\"records/parts/368c0c101d2cf1b056f5177c-0000.b64\",\"bytes\":43692,\"sha256\":\"39de5a9300151936feb94e4a293f78e67eecf0e3e5567272b8607ad1b6cf22dc\",\"git_blob_sha1\":\"83e42d7d857902dd70143a9425b6b0d298fc178e\"},{\"path\":\"records/parts/368c0c101d2cf1b056f5177c-0001.b64\",\"bytes\":43692,\"sha256\":\"901a6a1ed70e300209922ce10a53830dd22b2aba99971275205fb472967132b7\",\"git_blob_sha1\":\"1b1f1c9bd91f16449b11cb4c94d24a5e08572d5c\"},{\"path\":\"records/parts/368c0c101d2cf1b056f5177c-0002.b64\",\"bytes\":43692,\"sha256\":\"62f28cba70e27f8890396ebcc6d97a0f5ce62cad455f69d97979bc3f1eb4f7fe\",\"git_blob_sha1\":\"ee10011259568480d6e5968e4890f932b4a96b82\"},{\"path\":\"records/parts/368c0c101d2cf1b056f5177c-0003.b64\",\"bytes\":43692,\"sha256\":\"68186cc68be35a8fc9c8c847a2c8bfe094f96d1dda5088e12b34c2cb74494f1e\",\"git_blob_sha1\":\"0cbdbb3cbeb4aef2650463fb4cdd9729ba781140\"},{\"path\":\"records/parts/368c0c101d2cf1b056f5177c-0004.b64\",\"bytes\":43692,\"sha256\":\"3742d2e6ef683fc0e070b4a9aa4d4c9a175ba592b06e1b2ebc5a7b114867d000\",\"git_blob_sha1\":\"6c143fd69ad1abb23e0839994db8cdcfce74d830\"},{\"path\":\"records/parts/368c0c101d2cf1b056f5177c-0005.b64\",\"bytes\":43692,\"sha256\":\"51d641e58bb805c6ec56e9723d7136df6b476c13147089e9d18dc447b637c505\",\"git_blob_sha1\":\"424cd2ab519115e8fc051c7b0dfa9da64a08f4ce\"},{\"path\":\"records/parts/368c0c101d2cf1b056f5177c-0006.b64\",\"bytes\":43692,\"sha256\":\"d5b5d9785d23e40646519b97fd484cfcfabc78e4dbfa28a0ace6b373d3f16a8b\",\"git_blob_sha1\":\"8d4189ed5d2bd21cd7ce90eb1c2b58acbfa7669a\"},{\"path\":\"records/parts/368c0c101d2cf1b056f5177c-0007.b64\",\"bytes\":43692,\"sha256\":\"dba201f755ce21f74dcbec15a4c31b64eda770e8521e03c261ac39040b188ba8\",\"git_blob_sha1\":\"38ef606cc5c1a21a9e3d6ad1d206e1ad1eacd09e\"},{\"path\":\"records/parts/368c0c101d2cf1b056f5177c-0008.b64\",\"bytes\":43692,\"sha256\":\"f7847e0d276001e5fd8a5eb98125a6218eb24ea955b5d57fcb4e051400d109b4\",\"git_blob_sha1\":\"d26bf4e4e7fcb5b72c05a4f4fb8185d9436eb698\"},{\"path\":\"records/parts/368c0c101d2cf1b056f5177c-0009.b64\",\"bytes\":43692,\"sha256\":\"0df93c47fee47bf788edb574b25da942340866e48eb9855488143cffe3fc972b\",\"git_blob_sha1\":\"3c51998ba8a5b9d1fb4c3d26357faa23c9ab89bf\"},{\"path\":\"records/parts/368c0c101d2cf1b056f5177c-0010.b64\",\"bytes\":43692,\"sha256\":\"4884fe11b8d488f69c209f4c16486933c3087df0910ab27f848bf5302b0ceb38\",\"git_blob_sha1\":\"488d1d5b2719b52c6a7bcc7e373e186248f47071\"},{\"path\":\"records/parts/368c0c101d2cf1b056f5177c-0011.b64\",\"bytes\":43692,\"sha256\":\"6cab454949fd0a8fc0f654a553766ba808d05a5caac9c335906e5834ea4d71bb\",\"git_blob_sha1\":\"a1731005a3bb77f7414f685c77f904d1b8af30e4\"},{\"path\":\"records/parts/368c0c101d2cf1b056f5177c-0012.b64\",\"bytes\":43692,\"sha256\":\"d89be501ce92cc75ed4352600403015c26afdc0d951d8f039128ad40c899f859\",\"git_blob_sha1\":\"db02e74ed5e5869c3a4eccc90816c04239014004\"},{\"path\":\"records/parts/368c0c101d2cf1b056f5177c-0013.b64\",\"bytes\":43692,\"sha256\":\"0152ebaff324d89f6abaa3fa5ae4e295595299de6c7dae64353cf38c9cb571c2\",\"git_blob_sha1\":\"73fa5ca5fd21d02b6ed6fc9f0423a056fc59b66a\"},{\"path\":\"records/parts/368c0c101d2cf1b056f5177c-0014.b64\",\"bytes\":43692,\"sha256\":\"ea4308a18a6f66546062f0917751e03908bc99e8af9a4fb8d27b80e69ba126c7\",\"git_blob_sha1\":\"cd7ccf4c11451ee5ed13c2059fd282ef0a273ca4\"},{\"path\":\"records/parts/368c0c101d2cf1b056f5177c-0015.b64\",\"bytes\":43692,\"sha256\":\"0a53722c63046d754cee79f55665294cbdab8a45aa6d397c11609f2de9c48ff9\",\"git_blob_sha1\":\"de06ef712c700e3f239dfe070ce439d3414f40c2\"},{\"path\":\"records/parts/368c0c101d2cf1b056f5177c-0016.b64\",\"bytes\":43692,\"sha256\":\"8dfc41c97caf4ef5399712db0afcda6ccba12a94d07e16a37e0293b9e89c0a24\",\"git_blob_sha1\":\"3f36298af021d438ddb6b10fa62cca5f9822cf8e\"},{\"path\":\"records/parts/368c0c101d2cf1b056f5177c-0017.b64\",\"bytes\":43692,\"sha256\":\"cbc5724380550fdae375a2d252f396d88ba92c6ecf64a0d68f9e382375017fae\",\"git_blob_sha1\":\"4fb0309ada0e8413c4e266c54917bfabca839623\"},{\"path\":\"records/parts/368c0c101d2cf1b056f5177c-0018.b64\",\"bytes\":13032,\"sha256\":\"ce06b278f404152537fce9f06fa028050fb7b0bd3010ea52246d5ff3c8dbfcf9\",\"git_blob_sha1\":\"b6e4d24015a0a79e0af99bbfb8b4f3433af1fb8a\"}]}}")
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")
OBSERVED={}
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"unique JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique,parse_constant=lambda x:(_ for _ in()).throw(ValueError("nonfinite "+x)))
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def ordinary(path):
 p=Path(path);need(p.is_absolute()and str(PurePosixPath(path))==str(path)and ".."not in p.parts and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary exact absolute path");return p
def stamp(s):return tuple(getattr(s,k)for k in FIELDS)
def read(row):
 need(type(row)is dict and set(row)=={"path","bytes","sha256"}and type(row["bytes"])is int and 0<=row["bytes"]<=1048576,"bounded whole original input")
 p=ordinary(row["path"]);a=p.stat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link original input")
 with p.open("rb")as f:b=f.read(row["bytes"]+1);c=os.fstat(f.fileno())
 d=p.stat();need(stamp(a)==stamp(c)==stamp(d)and pin(b)=={k:row[k]for k in("bytes","sha256")},"whole stable original bytes")
 record=dict(row=dict(row),identity=stamp(a))
 need(str(p)not in OBSERVED or OBSERVED[str(p)]==record,"same complete input on reread")
 OBSERVED[str(p)]=record;return b
def authority(a):
 six={n:read(e)for n,e in a["six"].items()};e=json.loads(six["exit.json"]);w=json.loads(six["exit.witness.json"])
 assert e["job_id"]==a["job_id"]and e["launch_nonce"]==a["nonce"]and e["exit_code"]==0
 assert e["output_complete"]and e["output_durable"]and not e["cancelled"]and not e["timed_out"]and not six["stderr.log"]
 assert w["exit_sha256"]==pin(six["exit.json"])["sha256"]
 assert all(b==a["whole_six_utf8"][n].encode()for n,b in six.items())
 assert json.loads(six["stdout.log"].splitlines()[-1])["report"]==a["report"]
 return json.loads(six["request.json"])
def original_stream(packed,sink=None):
 need(pin(packed)==FIXED["compressed"],"entire original compressed payload")
 dec=lzma.LZMADecompressor(format=lzma.FORMAT_XZ,memlimit=67108864);h=hashlib.sha256()
 gh=hashlib.sha1(b"blob "+str(FIXED["target"]["bytes"]).encode()+b"\0");count=0;incoming=packed
 while True:
  b=dec.decompress(incoming,max_length=1048576);incoming=b"";count+=len(b)
  need(count<=FIXED["target"]["bytes"],"bounded entire decoded stream");h.update(b);gh.update(b)
  if sink is not None:need(sink.write(b)==len(b),"whole streaming write")
  if dec.eof:break
  need(not dec.needs_input,"complete original XZ EOF")
 got=dict(bytes=count,sha256=h.hexdigest())
 need(not dec.unused_data and got=={k:FIXED["target"][k]for k in("bytes","sha256")}and gh.hexdigest()==FIXED["decoded_git_sha"],"entire original decoded bytes and Git identity")
 return dict(**got,git_sha=gh.hexdigest(),compressed=FIXED["compressed"],complete_eof=True)
def digest_file(path):
 p=ordinary(path);a=p.stat();need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular unique complete restored file")
 h=hashlib.sha256();g=hashlib.sha1(b"blob "+str(FIXED["target"]["bytes"]).encode()+b"\0");size=0
 with p.open("rb")as f:
  while True:
   b=f.read(1048576)
   if not b:break
   size+=len(b);need(size<=FIXED["target"]["bytes"],"bounded complete output readback");h.update(b);g.update(b)
  z=os.fstat(f.fileno())
 c=p.stat();need(stamp(a)==stamp(z)==stamp(c),"whole output stable identity")
 need(dict(bytes=size,sha256=h.hexdigest())=={k:FIXED["target"][k]for k in("bytes","sha256")}and g.hexdigest()==FIXED["decoded_git_sha"],"entire restored bytes")
 return dict(path=str(p),bytes=size,sha256=h.hexdigest(),git_sha=g.hexdigest(),identity=stamp(c))
def fsync_dir(path):
 fd=os.open(str(path),os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
 try:os.fsync(fd)
 finally:os.close(fd)
def put(root,name,raw):
 need(PurePosixPath(name).name==name and name not in(".",".."),"single fixed evidence filename")
 p=ordinary(root/name)
 with p.open("xb")as f:need(f.write(raw)==len(raw),"whole evidence write");f.flush();os.fchmod(f.fileno(),0o400);os.fsync(f.fileno())
 need(p.read_bytes()==raw and p.stat().st_nlink==1,"whole new evidence readback")
 return dict(path=str(p),**pin(raw))
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"unoptimized isolated recovery")
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
 started=time.monotonic();cpu=time.process_time()
 raw=REQUEST_BYTES;need(type(raw)is bytes and len(raw)<=1048576,"whole bounded frozen request")
 q=parse(raw);need(set(q)=={"schema","ready","target","compressed","output","resource","original_xz_base64"}and q["schema"]=="r54.c8fd.original3043.exact-reference-recovery-request.v1"and q["ready"]is True,"closed ready restoration request")
 need(q["target"]==FIXED["target"]and q["compressed"]==FIXED["compressed"]and q["output"]==FIXED["output"]and q["resource"]==FIXED["resource"],"all immutable destination and original budget fields")
 need(type(q["original_xz_base64"])is str,"exact base64 transport")
 packed=base64.b64decode(q["original_xz_base64"],validate=True)
 need(base64.b64encode(packed).decode()==q["original_xz_base64"],"canonical complete original XZ transport")
 original=original_stream(packed)
 current=parse(read(FIXED["current_request"]));a=current["reference_authority"]
 need(a["job_id"]==FIXED["original_job"]and a["nonce"]==FIXED["original_nonce"]and a["report"]==current["reference"]==FIXED["original_report"],"same original reference authority")
 actual=authority(a)
 need(actual["timeout_seconds"]==300 and actual["memory_max_bytes"]==4294967296 and actual["args"]==["-I","-S","-B",current["reference_controller"]["path"]],"unchanged actual reference execution")
 report_raw=read(current["reference"]);report=parse(report_raw)
 need(report["status"]=="PASS_FIXED_TORCH_CAST_AUTOGRAD_OBSERVATIONS_ONLY"and len(report["eleven_checks"])==11 and all(report["eleven_checks"].values())and not report["native_executed"],"complete original reference report")
 need(report["observations"]==FIXED["target"]and report["controller"]==current["reference_controller"]and report["common"]==current["common"]and report["plan"]==current["plan"],"original report binds missing complete observations")
 target=ordinary(FIXED["target"]["path"]);parent=ordinary(target.parent);out=ordinary(FIXED["output"]);tmp=ordinary(parent/FIXED["temporary_basename"])
 need(parent.is_dir()and out.parent.is_dir()and not os.path.lexists(target)and not os.path.lexists(tmp)and not os.path.lexists(out),"existing parents and fresh create-only outputs")
 libc=ctypes.CDLL(None,use_errno=True)
 rename=libc.renameat2;rename.argtypes=[ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint];rename.restype=ctypes.c_int
 parent_before=parent.stat();pfd=os.open(str(parent),os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
 try:
  opened=os.fstat(pfd);need((opened.st_dev,opened.st_ino)==(parent_before.st_dev,parent_before.st_ino),"same original directory handle")
  out.mkdir(mode=0o700)
  evidence={}
  evidence["CONTROLLER.py"]=put(out,"CONTROLLER.py",CONTROLLER_BYTES)
  evidence["REQUEST.json"]=put(out,"REQUEST.json",raw)
  evidence["ORIGINAL_SOURCE_CUSTODY.json"]=put(out,"ORIGINAL_SOURCE_CUSTODY.json",enc(FIXED["source_package"]))
  evidence["PREPUBLICATION_CHECK.json"]=put(out,"PREPUBLICATION_CHECK.json",enc(dict(original=original,original_authority=dict(job_id=a["job_id"],nonce=a["nonce"],six=a["six"]),report=current["reference"],complete_inputs=list(OBSERVED.values()),all_original_bytes_validated_before_any_creation=True)))
  fd=os.open(tmp.name,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600,dir_fd=pfd)
  with os.fdopen(fd,"wb")as sink:
   written=original_stream(packed,sink);sink.flush();os.fsync(sink.fileno())
  temporary=digest_file(tmp);need(written==original,"identical full validation and write streams")
  for row in list(OBSERVED.values()):read(row["row"])
  need(not os.path.lexists(target)and stamp(parent.stat())[0:2]==stamp(os.fstat(pfd))[0:2],"no destination and same publish directory")
  result=rename(pfd,tmp.name.encode(),pfd,target.name.encode(),1)
  if result!=0:
   err=ctypes.get_errno();raise OSError(err,os.strerror(err),str(target))
  os.fsync(pfd)
  recovered=digest_file(target)
  for row in list(OBSERVED.values()):read(row["row"])
  report=dict(schema="r54.c8fd.original3043.exact-reference-recovery-result.v1",status="PASS_EXACT_ORIGINAL_REFERENCE_FILE_RESTORED_ONLY",target=recovered,original=original,temporary_before_atomic_publish=temporary,renameat2_flags=1,atomic_no_replace_publication=True,original_authority=dict(job_id=a["job_id"],nonce=a["nonce"],six=a["six"]),original_report=current["reference"],current_request=FIXED["current_request"],every_original_input_reread_before_and_after_publication=True,complete_inputs=list(OBSERVED.values()),artifacts=evidence,resource=FIXED["resource"],elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,max_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,new_Torch_execution=False,new_native_execution=False,original_oracle_recomputed=False,original_prefix_conditions_changed=False,original_native_conditions_changed=False,main_ref_changed=False)
  evidence["REPORT.json"]=put(out,"REPORT.json",enc(report))
  need({p.name for p in out.iterdir()}==set(evidence),"closed restoration evidence")
  fsync_dir(out);fsync_dir(out.parent);signal.alarm(0)
  print(json.dumps(dict(status=report["status"],target=recovered,report=evidence["REPORT.json"],original_job=a["job_id"],original_nonce=a["nonce"]),sort_keys=True),flush=True)
 finally:os.close(pfd)
if __name__=="__main__":main()
