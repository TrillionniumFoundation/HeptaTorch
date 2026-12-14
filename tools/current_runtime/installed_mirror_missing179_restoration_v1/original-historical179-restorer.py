from pathlib import Path,PurePosixPath
import base64,ctypes,hashlib,json,os,posixpath,stat,sys,tarfile,traceback,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
R=B/"HeptaTorch"
archive=R/"build/pytorch-reference-installed.tar.zst"
target=R/"build/pytorch-reference-installed"
prior_out=B/"wide-data-alias-installed-archive-readonly-inspection-v1"
out=B/"wide-data-alias-installed-missing179-restoration-v1"
ROOT_NAME="pytorch-reference-installed"
ARCHIVE_BYTES=209368927
ARCHIVE_SHA="306c8745d44eb5f4f84764d3e97440c45fe8b9035b3723dc81248ff14173d4d5"
ARCHIVE_VERSION="66306:87954668:209368927:1797156764720359276:1797156769664052035"
ANCHOR=R/"compatibility/pytorch-official-wheel-members.json"
ANCHOR_BYTES=2227036
ANCHOR_SHA="0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"
CUSTODY=R/"tests/pinned_reference_custody.py"
CUSTODY_SHA="fa91a644b8743493ed6ed8f29da966494983cf5eed7300faa715ee4e08c7212e"
ORIGINAL_FAILURE_JOB="1a27067ff97-10ced-144e2"
FIXED_INPUTS={
 str(ANCHOR):(ANCHOR_BYTES,ANCHOR_SHA),
 str(CUSTODY):(52536,CUSTODY_SHA),
 str(B/"wide-data-alias-three-dtype-fixed-reference-v1/reference-v1/failure.json"):(2162,"bc65d59ce5970a0b151de8b119c5633d08436f68107955c95f0da248f90f255e"),
 str(B/"wide-data-alias-three-dtype-fixed-reference-v1/reference-v1/oracle-provenance.json"):(5847,"e1ad638349ef3fe487fb92ff39fd674104b62dd54bff2314373af3aabd8e205b"),
 str(B/"wide-data-alias-three-dtype-fixed-reference-v1/reference-v1/source-input-manifest.json"):(4845,"997d15bbe9da559536206ba795089b1b4a8e2465c5673250908411e4789392e2"),
 str(R/"tools/current_runtime/wide_data_alias_reference_v1/reference-contract.json"):(1215,"c02665ccd7e55b1122f39fe7f8193e82ae50efed4ea475ecab13f99c5adc5cff")
}
FIXED_INPUTS.update({
 str(prior_out/"inspection.json"):(3199,"f965c7fba32370b9150662f9e78347f141f6ad483d5526b4126b7004d6b5722d"),
 str(prior_out/"input-inventory.json"):(2414,"a7fca12d917342f05ab5895eaa752b60d3b6a52233780779f00bf9b191239363"),
 str(prior_out/"inspection-controller.py"):(12850,"4f40564b4cdd8a84764b98b12a1f13a44eb150309106396046caef0e0a79d5f5"),
 str(prior_out/"member-index.json"):(6729253,"e23af590544528fa91eac690f089a9018e725315d3f81e960f3a741b64d6401c")
})
census_out=B/"wide-data-alias-installed-current-census-transport-v1"
BASE_INPUT_PATHS=set(FIXED_INPUTS)
CENSUS_INPUTS={
 str(census_out/"report.json"):(3289,"f6d2411b44312cb0102094b4fc379f4a99f941c1ae2dc89edfcf99a0f8134e0f"),
 str(census_out/"current-target-census.json"):(11283731,"18ef2168fc24b57ef926b17c1fc08c387fc1edd9344467f636f033306ee6e1bb"),
 str(census_out/"input-inventory.json"):(4042,"80652e3b65fb957e92e0b7b0d7adc7fff3d1cb48e518aa649599df16999629d5"),
 str(census_out/"transport-index.json"):(17091,"1142788a35d0362e2806bcf44d34613c21b7200205d9c7c6aa6905a094fa9a93"),
 str(census_out/"census-controller.py"):(20572,"a82e17b1aef468ae554cf8d6cca377789ad3b8ee3b52a3a43a5b249bc95e0c86")
}
FIXED_INPUTS.update(CENSUS_INPUTS)
PUBLISHED_NAMES=[]
PENDING_PUBLICATION=None
READS={}
OUTPUT_CREATED=False
def need(x,m):
 if not x:raise ValueError(m)
def signature(s):return(s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def absent(p):
 try:p.lstat()
 except FileNotFoundError:return True
 return False
def encoded(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,raw):
 fd=os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'wb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==raw and stat.S_IMODE(p.stat().st_mode)==0o600,'exact new inspection file')
 return dict(path=str(p),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),mode=0o600)
def read_pinned(path,pin):
 p=Path(path);before=p.lstat()
 need(stat.S_ISREG(before.st_mode)and before.st_nlink==1 and p.resolve()==p,"regular fixed original input "+str(p))
 raw=p.read_bytes();after=p.lstat()
 need(signature(before)==signature(after)and len(raw)==pin[0]and hashlib.sha256(raw).hexdigest()==pin[1],"complete unchanged original input "+str(p))
 row=dict(bytes=len(raw),sha256=pin[1],mode=stat.S_IMODE(before.st_mode),signature=[str(x)for x in signature(before)])
 need(str(p)not in READS or READS[str(p)]==row,"unchanged fixed source identity")
 READS[str(p)]=row;return raw
def target_fact():
 try:s=target.lstat()
 except FileNotFoundError:return dict(path=str(target),state="absent")
 return dict(path=str(target),state="present",kind="directory"if stat.S_ISDIR(s.st_mode)else"symlink"if stat.S_ISLNK(s.st_mode)else"other",signature=[str(x)for x in signature(s)])
def current_facts(s):
 kind="directory"if stat.S_ISDIR(s.st_mode)else"regular"if stat.S_ISREG(s.st_mode)else"symlink"if stat.S_ISLNK(s.st_mode)else"other"
 return dict(kind=kind,mode=stat.S_IMODE(s.st_mode),uid=s.st_uid,gid=s.st_gid,links=s.st_nlink,bytes=s.st_size,signature=[str(x)for x in signature(s)])
def current_census(expected,dirs):
 directories={};files={};extra_entries=[]
 base=target.parent;bs=base.lstat()
 need(stat.S_ISDIR(bs.st_mode)and base.resolve()==base,"fixed target parent is a real directory")
 def parent_problem(name):
  for parent in PurePosixPath(name).parents:
   key=str(parent)
   if key==".":continue
   row=directories[key]
   if row["status"]=="missing":return("missing_parent",key)
   if row["status"]=="blocked"or row["actual"]["kind"]!="directory":return("unsafe_parent",key)
  return None
 def open_parent(name):
  parts=PurePosixPath(name).parts
  fd=os.open(base,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
  try:
   need(signature(os.fstat(fd))==signature(bs),"stable fixed parent descriptor")
   for i,part in enumerate(parts[:-1]):
    rel="/".join(parts[:i+1]);row=directories[rel]
    need(row["actual"]is not None and row["actual"]["kind"]=="directory","open only current expected parent directories")
    nxt=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
    os.close(fd);fd=nxt
    need([str(x)for x in signature(os.fstat(fd))]==row["actual"]["signature"],"complete parent descriptor remains identical")
   return fd
  except BaseException:
   os.close(fd);raise
 for name in sorted(dirs,key=lambda x:(len(PurePosixPath(x).parts),x)):
  wanted={k:dirs[name][k]for k in("mode","uid","gid")}
  problem=parent_problem(name)
  if problem:
   directories[name]=dict(status="missing"if problem[0]=="missing_parent"else"blocked",reason=problem[0],parent=problem[1],expected=wanted,actual=None);continue
  fd=open_parent(name)
  try:
   try:s=os.stat(PurePosixPath(name).name,dir_fd=fd,follow_symlinks=False)
   except FileNotFoundError:
    directories[name]=dict(status="missing",reason="absent",expected=wanted,actual=None);continue
   actual=current_facts(s)
   equal=actual["kind"]=="directory"and all(actual[k]==wanted[k]for k in wanted)
   directories[name]=dict(status="matching"if equal else"mismatch",reason=None if equal else"type_mode_or_owner",expected=wanted,actual=actual)
  finally:os.close(fd)
 for name,wanted in sorted(expected.items()):
  want=dict(bytes=wanted["bytes"],sha256=wanted["sha256"],mode=wanted["mode"]&~0o022)
  problem=parent_problem(name)
  if problem:
   files[name]=dict(status="missing"if problem[0]=="missing_parent"else"blocked",reason=problem[0],parent=problem[1],expected=want,actual=None,whole_payload_read=False);continue
  fd=open_parent(name)
  try:
   leaf=PurePosixPath(name).name
   try:s=os.stat(leaf,dir_fd=fd,follow_symlinks=False)
   except FileNotFoundError:
    files[name]=dict(status="missing",reason="absent",expected=want,actual=None,whole_payload_read=False);continue
   actual=current_facts(s)
   if actual["kind"]!="regular"or s.st_size!=want["bytes"]:
    files[name]=dict(status="mismatch",reason="type"if actual["kind"]!="regular"else"size",expected=want,actual=actual,whole_payload_read=False);continue
   digest=hashlib.sha256();total=0
   source=os.open(leaf,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=fd)
   with os.fdopen(source,"rb")as stream:
    need(signature(os.fstat(stream.fileno()))==signature(s),"exact current file descriptor")
    while True:
     block=stream.read(1024*1024)
     if not block:break
     total+=len(block);need(total<=want["bytes"],"bounded current immutable file read");digest.update(block)
    need(total==s.st_size and signature(os.fstat(stream.fileno()))==signature(s)and signature(os.stat(leaf,dir_fd=fd,follow_symlinks=False))==signature(s),"whole current file stable")
   actual["sha256"]=digest.hexdigest()
   same=actual["sha256"]==want["sha256"]and actual["mode"]==want["mode"]
   files[name]=dict(status="matching"if same else"mismatch",reason=None if same else"hash_or_mode",expected=want,actual=actual,whole_payload_read=True,archive_owner_matches=(s.st_uid==s.st_gid==1000))
  finally:os.close(fd)
 known=set(expected)|set(dirs)
 for name,row in sorted(directories.items()):
  if row["actual"]is None or row["actual"]["kind"]!="directory":continue
  fd=open_parent(name)
  try:
   leaf=PurePosixPath(name).name
   child=os.open(leaf,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
   try:
    need([str(x)for x in signature(os.fstat(child))]==row["actual"]["signature"],"stable expected directory before full entry census")
    names=[]
    with os.scandir(child)as entries:
     for ent in entries:
      need(len(names)<78873,"bounded complete target directory entry census")
      names.append(ent.name)
    for child_name in sorted(names):
     rel=name+"/"+child_name
     if rel in known:continue
     need(len(extra_entries)<65536,"bounded complete extra-entry census")
     ent=os.stat(child_name,dir_fd=child,follow_symlinks=False)
     extra_entries.append(dict(name=rel,actual=current_facts(ent),excluded_original_RECORD=(rel==ROOT_NAME+"/torch-2.15.0+cpu.dist-info/RECORD"),payload_or_subtree_read=False))
    need([str(x)for x in signature(os.fstat(child))]==row["actual"]["signature"]and [str(x)for x in signature(os.stat(leaf,dir_fd=fd,follow_symlinks=False))]==row["actual"]["signature"],"stable expected directory after full entry census")
   finally:os.close(child)
  finally:os.close(fd)
 need(signature(base.lstat())==signature(bs),"target parent unchanged through current census")
 need(set(files)==set(expected)and set(directories)==set(dirs),"complete exact current 12567/770 path coverage")
 states=("matching","missing","mismatch","blocked")
 counts=dict(files={k:sum(r["status"]==k for r in files.values())for k in states},directories={k:sum(r["status"]==k for r in directories.values())for k in states},extra_entries=len(extra_entries),whole_payload_files=sum(r["whole_payload_read"]for r in files.values()),whole_payload_bytes=sum(r["actual"]["bytes"]for r in files.values()if r["whole_payload_read"]))
 need(sum(counts["files"].values())==12567 and sum(counts["directories"].values())==770,"exact all-path census denominators")
 return dict(files=files,directories=directories,extra_entries=extra_entries,counts=counts,extra_payload_or_subtrees_read=False,parent_signature=[str(x)for x in signature(bs)])
def transport(label,raw,source_path):
 need(label in("original-member-index","current-target-census")and 0<len(raw)<=64*1024*1024,"bounded exact metadata transport domain")
 compressed=zlib.compress(raw,9)
 dec=zlib.decompressobj();restored=dec.decompress(compressed,len(raw)+1)
 need(dec.eof and not dec.unused_data and not dec.unconsumed_tail and restored==raw,"complete bounded lossless metadata roundtrip")
 compressed_pin=put(out/(label+".zlib"),compressed)
 encoded_compressed=base64.b64encode(compressed);parts=[]
 for offset in range(0,len(encoded_compressed),60000):
  block=encoded_compressed[offset:offset+60000]
  pin=put(out/(label+"-part-%04d.b64"%(offset//60000)),block)
  pin.update(offset=offset,ordinal=offset//60000);parts.append(pin)
 whole=b"".join(Path(p["path"]).read_bytes()for p in parts)
 need(whole==encoded_compressed and base64.b64decode(whole,validate=True)==compressed,"all physical encoded metadata parts reconstruct exact compressed bytes")
 return dict(label=label,source_path=str(source_path),raw_bytes=len(raw),raw_sha256=hashlib.sha256(raw).hexdigest(),compression="zlib",compressed=compressed_pin,base64_bytes=len(whole),base64_sha256=hashlib.sha256(whole).hexdigest(),parts=parts,whole_roundtrip=True)
def stage_missing_archive(expected,dirs,byname,missing,stage):
 s=archive.lstat()
 need(stat.S_ISREG(s.st_mode)and s.st_nlink==1 and s.st_size==ARCHIVE_BYTES and stat.S_IMODE(s.st_mode)==0o600 and s.st_uid==s.st_gid==1000 and archive.resolve()==archive,"exact ordinary original archive")
 version=":".join(str(x)for x in(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns))
 need(version==ARCHIVE_VERSION,"original immutable archive version")
 chosen={name:i for i,name in enumerate(sorted(missing))}
 staged={};seen=set();regular=directories=payload_bytes=0
 fd=os.open(archive,os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(fd,"rb")as stream:
  need(signature(os.fstat(stream.fileno()))==signature(s),"exact original archive descriptor")
  need(hashlib.file_digest(stream,"sha256").hexdigest()==ARCHIVE_SHA,"whole original archive before staging")
  stream.seek(0)
  with tarfile.open(fileobj=stream,mode="r|*",ignore_zeros=True)as tar:
   for member in tar:
    original=member.name;name=original[2:]if original.startswith("./")else original;path=PurePosixPath(name)
    need(name and not path.is_absolute()and ".."not in path.parts and str(path)==name.rstrip("/")and "\\"not in name and path.parts[0]==ROOT_NAME,"exact safe original archive name")
    name=str(path);need(name in byname and name not in seen,"complete unique pinned archive name");seen.add(name)
    prior=byname[name]
    need(member.mode&~0o777==0 and member.uid==member.gid==1000 and not member.issparse(),"ordinary original member metadata")
    need(original==prior["original_name"]and member.mode==prior["mode"]and member.size==prior["bytes"]and member.uid==prior["uid"]and member.gid==prior["gid"],"complete original archive row metadata")
    if member.isdir():
     need(name in dirs and prior["kind"]=="directory"and member.size==0,"original required directory only")
     directories+=1;continue
    need(member.isfile()and name in expected and prior["kind"]=="regular","only original ordinary file payloads")
    wanted=expected[name]
    need(member.size==wanted["bytes"]and member.mode==(wanted["mode"]&~0o022),"exact immutable extent and installed mode")
    source=tar.extractfile(member);need(source is not None,"whole original payload stream")
    destination=stage/("%04d.payload"%chosen[name])if name in chosen else None
    writer=None
    if destination is not None:
     descriptor=os.open(destination,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
     writer=os.fdopen(descriptor,"wb")
    digest=hashlib.sha256();actual=0
    try:
     with source:
      while True:
       block=source.read(1024*1024)
       if not block:break
       actual+=len(block);need(actual<=member.size,"bounded complete original payload")
       digest.update(block)
       if writer is not None:need(writer.write(block)==len(block),"complete staged write")
     need(actual==member.size and digest.hexdigest()==wanted["sha256"]==prior["sha256"]==prior["logical_sha256"],"full original payload equals both fixed sources")
     if writer is not None:
      writer.flush();os.fchmod(writer.fileno(),member.mode);os.fsync(writer.fileno())
    finally:
     if writer is not None:writer.close()
    if destination is not None:
     rawstat=destination.lstat()
     need(stat.S_ISREG(rawstat.st_mode)and rawstat.st_nlink==1 and rawstat.st_uid==rawstat.st_gid==1000 and rawstat.st_size==wanted["bytes"]and stat.S_IMODE(rawstat.st_mode)==member.mode,"new stage regular file identity")
     with destination.open("rb")as check:
      need(signature(os.fstat(check.fileno()))==signature(rawstat)and hashlib.file_digest(check,"sha256").hexdigest()==wanted["sha256"]and signature(os.fstat(check.fileno()))==signature(rawstat),"whole staged payload readback")
     need(signature(destination.lstat())==signature(rawstat),"staged path unchanged")
     staged[name]=dict(path=str(destination),actual=current_facts(rawstat),sha256=wanted["sha256"])
    regular+=1;payload_bytes+=actual
  need(signature(os.fstat(stream.fileno()))==signature(s)and signature(archive.lstat())==signature(s),"archive stable through all original payloads")
  stream.seek(0);need(hashlib.file_digest(stream,"sha256").hexdigest()==ARCHIVE_SHA,"whole original archive after staging")
 need(signature(archive.lstat())==signature(s),"original archive remains unchanged")
 need(seen==set(byname)and len(seen)==13337 and regular==12567 and directories==770 and payload_bytes==751277549,"all original archive members and payloads checked")
 need(set(staged)==set(missing)and len(staged)==179 and sum(expected[n]["bytes"]for n in staged)==667696580,"only the exact missing file set staged")
 return staged,dict(members=len(seen),regular_payloads=regular,directories=directories,payload_bytes=payload_bytes,archive_sha256=ARCHIVE_SHA,archive_version=version)

def fixed_directory(actual,prior,entries_may_change):
 got=current_facts(actual)
 if not entries_may_change:
  need(got==prior,"complete untouched directory identity")
 else:
  need(got["kind"]==prior["kind"]=="directory"and all(got[k]==prior[k]for k in("mode","uid","gid","links"))and got["signature"][:4]==prior["signature"][:4],"existing directory inode/type/permissions/owner/link count retained")

def open_target_parent(name,before,changed):
 base=target.parent;parts=PurePosixPath(name).parts
 fd=os.open(base,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
 try:
  need([str(x)for x in signature(os.fstat(fd))]==before["parent_signature"],"unchanged installed parent directory")
  for i,part in enumerate(parts[:-1]):
   rel="/".join(parts[:i+1]);prior=before["directories"][rel]
   need(prior["status"]=="matching","all original parents were already present")
   nxt=os.open(part,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=fd)
   os.close(fd);fd=nxt;fixed_directory(os.fstat(fd),prior["actual"],rel in changed)
  return fd
 except BaseException:
  os.close(fd);raise

def publish_missing(staged,missing,before,stage):
 global PENDING_PUBLICATION
 library=ctypes.CDLL(None,use_errno=True)
 move=library.renameat2
 move.argtypes=(ctypes.c_int,ctypes.c_char_p,ctypes.c_int,ctypes.c_char_p,ctypes.c_uint)
 move.restype=ctypes.c_int
 stage_fd=os.open(stage,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
 changed=set();receipts=[]
 try:
  for ordinal,name in enumerate(sorted(missing)):
   item=staged[name];source_name=Path(item["path"]).name;leaf=PurePosixPath(name).name
   parent_name=str(PurePosixPath(name).parent)
   fd=open_target_parent(name,before,changed)
   source_fd=None
   try:
    source_fd=os.open(source_name,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=stage_fd)
    source_stat=os.fstat(source_fd)
    need(current_facts(source_stat)==item["actual"],"complete unchanged staged file before publication")
    try:os.stat(leaf,dir_fd=fd,follow_symlinks=False)
    except FileNotFoundError:pass
    else:raise ValueError("original missing destination now exists: "+name)
    PENDING_PUBLICATION=dict(ordinal=ordinal,name=name,destination=str(target.parent/name),stage=item,expected=missing[name]["expected"],before_status="missing",operation="renameat2_RENAME_NOREPLACE")
    intent=put(out/("publication-intent-%04d.json"%ordinal),encoded(PENDING_PUBLICATION))
    ctypes.set_errno(0)
    answer=move(stage_fd,os.fsencode(source_name),fd,os.fsencode(leaf),1)
    if answer!=0:
     error=ctypes.get_errno();raise OSError(error,os.strerror(error),str(target.parent/name))
    PUBLISHED_NAMES.append(name);changed.add(parent_name)
    after=os.stat(leaf,dir_fd=fd,follow_symlinks=False)
    a=signature(source_stat);b=signature(after)
    need(a[:6]==b[:6]and signature(os.fstat(source_fd))==b,"same complete staged inode/mode/extent/mtime published")
    need(stat.S_ISREG(after.st_mode)and after.st_nlink==1 and after.st_uid==after.st_gid==1000,"new ordinary single-link installed file")
    try:os.stat(source_name,dir_fd=stage_fd,follow_symlinks=False)
    except FileNotFoundError:pass
    else:raise ValueError("stage path remains after atomic move")
    os.fsync(fd);os.fsync(stage_fd)
    check_fd=open_target_parent(name,before,changed)
    try:need(signature(os.fstat(check_fd))==signature(os.fstat(fd)),"published parent still at exact original path")
    finally:os.close(check_fd)
    record=dict(ordinal=ordinal,name=name,destination=str(target.parent/name),expected=missing[name]["expected"],stage_before=item["actual"],published_actual=current_facts(after),atomic_no_replace=True,intent=intent)
    receipt=put(out/("publication-receipt-%04d.json"%ordinal),encoded(record))
    receipts.append(dict(record=record,receipt=receipt));PENDING_PUBLICATION=None
   finally:
    if source_fd is not None:os.close(source_fd)
    os.close(fd)
 finally:os.close(stage_fd)
 need(PUBLISHED_NAMES==sorted(missing)and len(receipts)==179,"every and only original missing file published once")
 return receipts,changed

def verify_restored(before,after,missing,receipts,changed):
 need(set(after["files"])==set(before["files"])and set(after["directories"])==set(before["directories"]),"complete original paths retained")
 need(after["extra_entries"]==before["extra_entries"]==[]and not after["extra_payload_or_subtrees_read"],"no new undeclared target entries")
 need(after["parent_signature"]==before["parent_signature"],"original installed parent unchanged")
 need(after["counts"]==dict(files=dict(matching=12567,missing=0,mismatch=0,blocked=0),directories=dict(matching=770,missing=0,mismatch=0,blocked=0),extra_entries=0,whole_payload_files=12567,whole_payload_bytes=751277549),"complete installed payload/mode restoration")
 published={x["record"]["name"]:x["record"]for x in receipts}
 need(set(published)==set(missing)and changed=={str(PurePosixPath(n).parent)for n in missing},"only declared publication and directory-entry changes")
 for name,old in before["files"].items():
  now=after["files"][name]
  need(now["status"]=="matching"and now["reason"]is None and now["whole_payload_read"]and now["expected"]==old["expected"],"all original immutable files fully read and matched")
  if name not in missing:
   need(now==old,"every original matching file retains complete physical identity and bytes")
  else:
   receipt=published[name];actual=dict(now["actual"]);actual.pop("sha256")
   need(old["status"]=="missing"and actual==receipt["published_actual"]and now["actual"]["sha256"]==receipt["expected"]["sha256"]and now["archive_owner_matches"],"each new file exactly matches its actual publication and original payload")
 for name,old in before["directories"].items():
  now=after["directories"][name]
  need(now["status"]==old["status"]=="matching"and now["expected"]==old["expected"]and now["reason"]is None,"all original directory modes/ownership retained")
  if name not in changed:need(now==old,"complete unchanged non-publication directory")
  else:
   a=now["actual"];b=old["actual"]
   need(a["kind"]==b["kind"]=="directory"and all(a[k]==b[k]for k in("mode","uid","gid","links"))and a["signature"][:4]==b["signature"][:4],"only directory entry size/timestamps may change")

def admit_actual_missing(originals,expected,dirs,initial_target):
 report=json.loads(originals[str(census_out/"report.json")])
 recorded=json.loads(originals[str(census_out/"current-target-census.json")])
 inventory=json.loads(originals[str(census_out/"input-inventory.json")])
 need(report["schema"]=="heptatorch.wide-data-alias.installed-current-census-transport.v1"and report["status"]=="PASS_READONLY_CURRENT_CENSUS_COMPLETE","fixed successful actual census report")
 need(report["expected_files"]==12567 and report["expected_directories"]==770 and report["expected_immutable_bytes"]==751277549 and report["fixed_original_inputs"]==10,"unchanged complete actual denominator")
 need(report["two_complete_current_censuses_identical"]and report["all_original_metadata_inputs_unchanged"]and report["original_member_index_fully_read"]and report["same_target_root_as_original_inspection"],"complete actual original custody census")
 for field in("target_modified","target_restored","historical_snapshots_or_RECORD_modified","reference_observations_executed","source_gate_reexecuted","Torch_executed","native_executed","original_HIA_SOURCE_or_cold_reexecuted"):
  need(report[field]is False,"preserve original read-only actual scope "+field)
 need(report["original_failed_reference_job"]==ORIGINAL_FAILURE_JOB and report["original_archive_inspection_job"]=="1a2707fe7be-10ced-14608","original failed reference and complete archive provenance")
 for role,name in(("controller","census-controller.py"),("current_census","current-target-census.json"),("input_inventory","input-inventory.json"),("transport_index","transport-index.json")):
  path=str(census_out/name);pin=CENSUS_INPUTS[path]
  need(report["outputs"][role]==dict(path=path,bytes=pin[0],sha256=pin[1],mode=0o600),"exact actual original census output "+role)
 need(set(inventory)==BASE_INPUT_PATHS and len(inventory)==10,"all ten original census input paths")
 for path,row in inventory.items():
  need(all(row[k]==READS[path][k]for k in("bytes","sha256","mode")),"whole original census source identity; no historical inode substitution")
 need(recorded["schema"]=="heptatorch.wide-data-alias.installed-current-census.v1"and recorded["official_member_anchor_sha256"]==ANCHOR_SHA and recorded["original_archive_index_sha256"]==FIXED_INPUTS[str(prior_out/"member-index.json")][1]and recorded["original_archive_inspection_job"]=="1a2707fe7be-10ced-14608","whole actual census bound to independent original inputs")
 need(recorded["two_complete_censuses_identical"]and recorded["no_target_mutation"]and recorded["historical_snapshots_or_RECORD_modified"]is False,"original census read-only scope")
 need(initial_target==recorded["target_before"]==recorded["target_after"]==report["target_before"]==report["target_after"]and initial_target["state"]=="present"and initial_target["kind"]=="directory","retain exact already-present installed root")
 before=recorded["current"]
 need(set(before["files"])==set(expected)and set(before["directories"])==set(dirs)and before["extra_entries"]==[]and before["extra_payload_or_subtrees_read"]is False,"complete exact file/directory path sets and no extra paths")
 states=("matching","missing","mismatch","blocked")
 counts=dict(files={state:sum(row["status"]==state for row in before["files"].values())for state in states},directories={state:sum(row["status"]==state for row in before["directories"].values())for state in states},extra_entries=0,whole_payload_files=sum(row["whole_payload_read"]for row in before["files"].values()),whole_payload_bytes=sum(row["actual"]["bytes"]for row in before["files"].values()if row["whole_payload_read"]))
 exact=dict(files=dict(matching=12388,missing=179,mismatch=0,blocked=0),directories=dict(matching=770,missing=0,mismatch=0,blocked=0),extra_entries=0,whole_payload_files=12388,whole_payload_bytes=83580969)
 need(counts==before["counts"]==report["counts"]==exact,"original exact actual matching/missing/mismatch/blocked census")
 missing={}
 for name,row in before["files"].items():
  wanted=expected[name];want=dict(bytes=wanted["bytes"],sha256=wanted["sha256"],mode=wanted["mode"]&~0o022)
  need(row["expected"]==want,"independent original bytes/hash/mode for every current path")
  if row["status"]=="missing":
   need(set(row)=={"status","reason","expected","actual","whole_payload_read"}and row["reason"]=="absent"and row["actual"]is None and row["whole_payload_read"]is False,"only directly absent ordinary file destinations")
   missing[name]=row
  else:
   need(row["status"]=="matching"and row["reason"]is None and row["whole_payload_read"]is True and row["actual"]["kind"]=="regular"and all(row["actual"][k]==want[k]for k in want),"all existing ordinary payloads fully matched")
 for name,row in before["directories"].items():
  need(row["status"]=="matching"and row["reason"]is None and row["expected"]=={key:dirs[name][key]for key in("mode","uid","gid")}and row["actual"]["kind"]=="directory","all original parents exist and are retained")
 need(len(missing)==179 and sum(expected[name]["bytes"]for name in missing)==667696580,"exact missing file-only repair extent")
 return before,missing

def main():
 global OUTPUT_CREATED
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize and sys.version_info[:2]==(3,14),"original isolated system Python3.14 for metadata-only tar decoding")
 need(absent(out),"fresh independent inspection output")
 initial_target=target_fact()
 originals={p:read_pinned(p,pin)for p,pin in FIXED_INPUTS.items()}
 anchor=json.loads(originals[str(ANCHOR)])
 need(anchor["schema"]=="heptatorch.pinned-pytorch-wheel-members.v1"and anchor["wheel"]["sha256"]=="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"and anchor["wheel"]["bytes"]==209530490,"original independent wheel anchor")
 need(anchor["member_count"]==len(anchor["members"])==13337 and anchor["file_count"]==12568 and anchor["directory_count"]==769 and len(anchor["shared_libraries"])==12,"unchanged complete official wheel census")
 original_record=anchor["captured_core_members"]["original-wheel-RECORD"]
 need(original_record=="torch-2.15.0+cpu.dist-info/RECORD","exclude only original pip-rewritten RECORD")
 expected={ROOT_NAME+"/"+n:r for n,r in anchor["members"].items()if r["kind"]=="file"and n!=original_record}
 need(len(expected)==12567 and sum(r["bytes"]for r in expected.values())==751277549,"all original immutable file bytes")
 expected_dirs={ROOT_NAME}
 for name in expected:
  for p in PurePosixPath(name).parents:
   if str(p)!=".":expected_dirs.add(str(p))
 need(len(expected_dirs)==770 and not(set(expected)&expected_dirs),"complete original required directory set")
 for n,r in expected.items():
  pp=PurePosixPath(n);need(str(pp)==n and not pp.is_absolute()and ".."not in pp.parts and "\\"not in n and pp.parts[0]==ROOT_NAME,"safe independent member name")
  need(type(r["bytes"])is int and r["bytes"]>=0 and len(r["sha256"])==64 and 0<=r["mode"]<=0o777,"whole independent member identity")
 failure_path=str(B/"wide-data-alias-three-dtype-fixed-reference-v1/reference-v1/failure.json")
 failure=json.loads(originals[failure_path])
 need(failure["status"]=="FAIL_FIXED_REFERENCE"and failure["custody"]is None and "pytorch-reference-installed/torch/_C/_VariableFunctions.pyi"in failure["traceback"],"preserve exact known before-observation failure")
 contract=json.loads(originals[str(R/"tools/current_runtime/wide_data_alias_reference_v1/reference-contract.json")])
 need(contract["cases"]==3,"unchanged pending three-case reference")
 old_report=json.loads(originals[str(prior_out/"inspection.json")])
 old_index=json.loads(originals[str(prior_out/"member-index.json")])
 old_inputs=json.loads(originals[str(prior_out/"input-inventory.json")])
 need(all(r["mode"]==0o600 for r in READS.values()),"all fifteen original metadata/source modes")
 index_signature=READS[str(prior_out/"member-index.json")]["signature"]
 need(":".join(index_signature[i]for i in(0,1,4,5,6))=="66306:95607485:6729253:1797183762857590384:1797183762857590384","exact original member-index immutable version")
 need(old_report["status"]=="PASS_READONLY_ARCHIVE_INSPECTION"and old_report["members"]==13337 and old_report["regular_payloads"]==12567 and old_report["hardlinks"]==0 and old_report["directories"]==770 and old_report["logical_immutable_files"]==12567 and old_report["logical_immutable_bytes"]==old_report["archived_regular_payload_bytes"]==751277549,"actual complete original archive report")
 need(old_report["all_member_payloads_and_installed_modes_verified"]and old_report["all_original_inputs_unchanged"]and not old_report["target_restored"]and not old_report["reference_observations_executed"]and not old_report["Torch_executed"]and not old_report["native_executed"],"preserve original archive-only actual scope")
 need(old_index["schema"]=="heptatorch.wide-data-alias.installed-archive-member-index.v1"and old_index["official_member_anchor_sha256"]==ANCHOR_SHA and old_index["excluded_original_record"]==original_record and old_index["archive"]==old_report["archive"],"whole original member index identity")
 for role,name in(("member_index","member-index.json"),("input_inventory","input-inventory.json"),("controller","inspection-controller.py")):
  pin=old_report["outputs"][role];p=str(prior_out/name)
  need(pin==dict(path=p,bytes=FIXED_INPUTS[p][0],sha256=FIXED_INPUTS[p][1],mode=0o600)and READS[p]["mode"]==0o600,"exact original actual output "+role)
 need(len(old_inputs)==6 and set(old_inputs)==BASE_INPUT_PATHS-{str(prior_out/n)for n in("inspection.json","input-inventory.json","inspection-controller.py","member-index.json")},"all six original archive input paths")
 for p,pin in old_inputs.items():
  need(pin["bytes"]==READS[p]["bytes"]and pin["sha256"]==READS[p]["sha256"]and pin["mode"]==READS[p]["mode"],"whole original source bytes/mode; historical inode not forged")
 rows=old_index["records"];byname={r["name"]:r for r in rows}
 need(len(rows)==len(byname)==13337 and set(byname)==set(expected)|expected_dirs,"independent exact archive name set")
 dirs={}
 for name,row in byname.items():
  need(row["uid"]==row["gid"]==1000 and type(row["mode"])is int and 0<=row["mode"]<=0o777,"actual ordinary original archive metadata")
  if name in expected_dirs:
   need(row["kind"]=="directory"and row["bytes"]==0,"all 770 original directories")
   dirs[name]=row
  else:
   wanted=expected[name]
   need(row["kind"]=="regular"and row["bytes"]==row["logical_bytes"]==wanted["bytes"]and row["sha256"]==row["logical_sha256"]==wanted["sha256"]and row["mode"]==(wanted["mode"]&~0o022),"every original logical file independently equals official anchor")
 need(len(dirs)==770 and len(expected)==12567,"complete current census domain")
 before,missing=admit_actual_missing(originals,expected,dirs,initial_target)
 need(os.geteuid()==os.getegid()==1000,"ordinary original file owner for new payloads")
 need(hasattr(ctypes.CDLL(None),"renameat2"),"atomic no-replace publication is available")
 need(out.parent.resolve()==out.parent and stat.S_ISDIR(out.parent.lstat().st_mode)and out.parent.stat().st_dev==target.parent.stat().st_dev,"fresh evidence/staging output on the original filesystem")
 info=os.statvfs(out.parent);free=info.f_bavail*info.f_frsize
 need(free>=667696580+128*1024*1024,"complete missing payload staging and bounded metadata capacity")
 need(current_census(expected,dirs)==before and target_fact()==initial_target,"all current paths and old payloads exactly equal the fixed actual census before any staging")
 for path,pin in FIXED_INPUTS.items():need(read_pinned(path,pin)==originals[path],"all fifteen fixed inputs unchanged before staging")
 need(absent(out),"one fresh file-only restoration output")
 out.mkdir(mode=0o700);OUTPUT_CREATED=True
 stage=out/"missing-stage";stage.mkdir(mode=0o700)
 plan_rows=[dict(name=name,destination=str(target.parent/name),bytes=row["expected"]["bytes"],sha256=row["expected"]["sha256"],mode=row["expected"]["mode"],uid=1000,gid=1000,before_status="missing")for name,row in sorted(missing.items())]
 plan=put(out/"missing-only-plan.json",encoded(dict(schema="heptatorch.wide-data-alias.existing-root-missing-only-plan.v1",census_job="1a270a5ef12-10ced-14826",census_sha256=CENSUS_INPUTS[str(census_out/"current-target-census.json")][1],target_before=initial_target,matching_files_preserved=12388,existing_directories_preserved=770,new_directories=0,missing_files=179,missing_bytes=667696580,files=plan_rows,minimum_free_bytes=667696580+128*1024*1024,observed_free_bytes=free,no_overwrite=True,no_target_directory_replacement=True)))
 staged,archive_validation=stage_missing_archive(expected,dirs,byname,missing,stage)
 stage_index=put(out/"staged-missing-files.json",encoded(staged))
 archive_receipt=put(out/"archive-validation.json",encoded(archive_validation))
 need(current_census(expected,dirs)==before and target_fact()==initial_target,"all target files and directories still exactly match before atomic publication")
 for path,pin in FIXED_INPUTS.items():need(read_pinned(path,pin)==originals[path],"all fixed inputs unchanged before target publication")
 receipts,changed=publish_missing(staged,missing,before,stage)
 first=current_census(expected,dirs);second=current_census(expected,dirs)
 need(first==second,"two full post-restoration path/payload censuses identical")
 verify_restored(before,second,missing,receipts,changed)
 need(set(os.listdir(stage))==set(),"all staged files moved once with no remaining payload")
 for path,pin in FIXED_INPUTS.items():need(read_pinned(path,pin)==originals[path],"all fifteen original inputs remain complete and unchanged")
 need(len(READS)==15,"complete original and actual-census input union")
 original_archive=archive.lstat()
 need(":".join(str(x)for x in(original_archive.st_dev,original_archive.st_ino,original_archive.st_size,original_archive.st_mtime_ns,original_archive.st_ctime_ns))==ARCHIVE_VERSION and stat.S_ISREG(original_archive.st_mode)and original_archive.st_nlink==1,"original archive still has exact immutable identity")
 archive_fd=os.open(archive,os.O_RDONLY|os.O_NOFOLLOW)
 with os.fdopen(archive_fd,"rb")as check:
  need(signature(os.fstat(check.fileno()))==signature(original_archive)and hashlib.file_digest(check,"sha256").hexdigest()==ARCHIVE_SHA and signature(os.fstat(check.fileno()))==signature(original_archive)and signature(archive.lstat())==signature(original_archive),"whole original archive unchanged after restoration")
 after_raw=encoded(dict(schema="heptatorch.wide-data-alias.restored-current-census.v1",original_census_sha256=CENSUS_INPUTS[str(census_out/"current-target-census.json")][1],target_before=initial_target,target_after=target_fact(),two_complete_censuses_identical=True,current=second,previous_matching_files=12388,restored_missing_files=179,changed_directory_entries=sorted(changed),all_previous_file_identities_retained=True,no_directory_inode_or_mode_replaced=True,historical_snapshots_maps_or_RECORD_modified=False))
 after_pin=put(out/"restored-target-census.json",after_raw)
 publication_pin=put(out/"publication-receipts.json",encoded(receipts))
 transported=transport("current-target-census",after_raw,out/"restored-target-census.json")
 transport_index=put(out/"transport-index.json",encoded(dict(schema="heptatorch.readonly-exact-metadata-transport.v1",files=[transported],raw_total_bytes=transported["raw_bytes"],compressed_total_bytes=transported["compressed"]["bytes"],all_roundtrips=True)))
 input_inventory=put(out/"input-inventory.json",encoded(READS))
 source=sys.orig_argv[sys.orig_argv.index("-c")+1].encode()
 controller=put(out/"restoration-controller.py",source)
 result=dict(schema="heptatorch.wide-data-alias.existing-root-missing-only-restoration.v1",status="PASS_EXACT_MISSING_FILES_RESTORED",original_census_job="1a270a5ef12-10ced-14826",original_failed_reference_job=ORIGINAL_FAILURE_JOB,original_archive_inspection_job="1a2707fe7be-10ced-14608",fixed_inputs=15,expected_files=12567,expected_directories=770,expected_immutable_bytes=751277549,previous_matching_files=12388,restored_missing_files=179,restored_missing_bytes=667696580,created_target_directories=0,target_root_replaced=False,existing_files_overwritten=False,complete_previous_file_identities_retained=True,complete_directory_inode_mode_owner_link_identities_retained=True,directory_entry_changes=sorted(changed),counts=second["counts"],two_complete_post_restoration_censuses_identical=True,complete_original_archive_verified=True,all_fixed_original_inputs_unchanged=True,historical_snapshots_maps_or_RECORD_modified=False,target_modified=True,target_restored=True,target_before=initial_target,target_after=target_fact(),reference_observations_executed=False,source_gate_reexecuted=False,Torch_executed=False,native_executed=False,original_HIA_SOURCE_or_cold_reexecuted=False,transport_parts=len(transported["parts"]),outputs=dict(plan=plan,stage_index=stage_index,archive_validation=archive_receipt,publication_receipts=publication_pin,current_census=after_pin,transport_index=transport_index,input_inventory=input_inventory,controller=controller))
 receipt=put(out/"report.json",encoded(result))
 print(json.dumps(dict(result=result,receipt=receipt),sort_keys=True),flush=True)
try:main()
except BaseException:
 if OUTPUT_CREATED and not(out/"failure.json").exists():
  put(out/"failure.json",encoded(dict(status="FAIL_EXACT_MISSING_FILES_RESTORATION",traceback=traceback.format_exc(),completed_publication_names=PUBLISHED_NAMES,pending_publication=PENDING_PUBLICATION,partial_target_effects_possible=bool(PUBLISHED_NAMES)or PENDING_PUBLICATION is not None,target_root_replaced=False,automatic_rollback=False,original_failed_reference_job=ORIGINAL_FAILURE_JOB,reference_observations_executed=False,source_gate_reexecuted=False,Torch_executed=False,native_executed=False)))
 raise
