from pathlib import Path,PurePosixPath
import base64,hashlib,json,os,posixpath,stat,sys,tarfile,traceback,zlib
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
R=B/"HeptaTorch"
archive=R/"build/pytorch-reference-installed.tar.zst"
target=R/"build/pytorch-reference-installed"
prior_out=B/"wide-data-alias-installed-archive-readonly-inspection-v1"
out=B/"wide-data-alias-installed-current-census-transport-v1"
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
 need(all(r["mode"]==0o600 for r in READS.values()),"all ten original metadata/source modes")
 index_signature=READS[str(prior_out/"member-index.json")]["signature"]
 need(":".join(index_signature[i]for i in(0,1,4,5,6))=="66306:95607485:6729253:1797183762857590384:1797183762857590384","exact original member-index immutable version")
 need(old_report["status"]=="PASS_READONLY_ARCHIVE_INSPECTION"and old_report["members"]==13337 and old_report["regular_payloads"]==12567 and old_report["hardlinks"]==0 and old_report["directories"]==770 and old_report["logical_immutable_files"]==12567 and old_report["logical_immutable_bytes"]==old_report["archived_regular_payload_bytes"]==751277549,"actual complete original archive report")
 need(old_report["all_member_payloads_and_installed_modes_verified"]and old_report["all_original_inputs_unchanged"]and not old_report["target_restored"]and not old_report["reference_observations_executed"]and not old_report["Torch_executed"]and not old_report["native_executed"],"preserve original archive-only actual scope")
 need(old_index["schema"]=="heptatorch.wide-data-alias.installed-archive-member-index.v1"and old_index["official_member_anchor_sha256"]==ANCHOR_SHA and old_index["excluded_original_record"]==original_record and old_index["archive"]==old_report["archive"],"whole original member index identity")
 for role,name in(("member_index","member-index.json"),("input_inventory","input-inventory.json"),("controller","inspection-controller.py")):
  pin=old_report["outputs"][role];p=str(prior_out/name)
  need(pin==dict(path=p,bytes=FIXED_INPUTS[p][0],sha256=FIXED_INPUTS[p][1],mode=0o600)and READS[p]["mode"]==0o600,"exact original actual output "+role)
 need(len(old_inputs)==6 and set(old_inputs)==set(FIXED_INPUTS)-{str(prior_out/n)for n in("inspection.json","input-inventory.json","inspection-controller.py","member-index.json")},"all six original archive input paths")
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
 first=current_census(expected,dirs);second=current_census(expected,dirs)
 need(first==second,"two complete current path/payload censuses identical")
 need(target_fact()==initial_target and absent(out),"read-only target root identity unchanged")
 out.mkdir(mode=0o700);OUTPUT_CREATED=True
 census_raw=encoded(dict(schema="heptatorch.wide-data-alias.installed-current-census.v1",official_member_anchor_sha256=ANCHOR_SHA,original_archive_index_sha256=FIXED_INPUTS[str(prior_out/"member-index.json")][1],original_archive_inspection_job="1a2707fe7be-10ced-14608",target_before=initial_target,target_after=target_fact(),two_complete_censuses_identical=True,current=second,no_target_mutation=True,historical_snapshots_or_RECORD_modified=False))
 census=put(out/"current-target-census.json",census_raw)
 transports=[transport("original-member-index",originals[str(prior_out/"member-index.json")],prior_out/"member-index.json"),transport("current-target-census",census_raw,out/"current-target-census.json")]
 transport_index=put(out/"transport-index.json",encoded(dict(schema="heptatorch.readonly-exact-metadata-transport.v1",files=transports,raw_total_bytes=sum(x["raw_bytes"]for x in transports),compressed_total_bytes=sum(x["compressed"]["bytes"]for x in transports),all_roundtrips=True)))
 for p,pin in FIXED_INPUTS.items():need(read_pinned(p,pin)==originals[p],"all ten original metadata/source inputs unchanged")
 need(len(READS)==10,"complete original input census")
 input_inventory=put(out/"input-inventory.json",encoded(READS))
 source=sys.orig_argv[sys.orig_argv.index("-c")+1].encode()
 controller=put(out/"census-controller.py",source)
 final_target=target_fact();need(final_target==initial_target,"target root identity unchanged through new evidence writes")
 result=dict(schema="heptatorch.wide-data-alias.installed-current-census-transport.v1",status="PASS_READONLY_CURRENT_CENSUS_COMPLETE",expected_files=12567,expected_directories=770,expected_immutable_bytes=751277549,counts=second["counts"],all_original_custody_files_match=(second["counts"]["files"]["matching"]==12567),two_complete_current_censuses_identical=True,target_before=initial_target,target_after=final_target,same_target_root_as_original_inspection=(initial_target==old_report["target_after"]),fixed_original_inputs=len(READS),all_original_metadata_inputs_unchanged=True,target_restored=False,target_modified=False,historical_snapshots_or_RECORD_modified=False,original_archive_payload_reread=False,original_member_index_fully_read=True,original_failed_reference_job=ORIGINAL_FAILURE_JOB,original_archive_inspection_job="1a2707fe7be-10ced-14608",reference_observations_executed=False,source_gate_reexecuted=False,Torch_executed=False,native_executed=False,original_HIA_SOURCE_or_cold_reexecuted=False,physical_source_payloads_retained=False,transport_files=2,transport_parts=sum(len(x["parts"])for x in transports),transport_raw_total_bytes=sum(x["raw_bytes"]for x in transports),outputs=dict(current_census=census,transport_index=transport_index,input_inventory=input_inventory,controller=controller))
 receipt=put(out/"report.json",encoded(result))
 print(json.dumps(dict(result=result,receipt=receipt),sort_keys=True),flush=True)
try:main()
except BaseException:
 if OUTPUT_CREATED and not(out/"failure.json").exists():
  put(out/"failure.json",encoded(dict(status="FAIL_READONLY_CURRENT_CENSUS",traceback=traceback.format_exc(),target_restored=False,target_modified=False,reference_observations_executed=False,original_failed_reference_job=ORIGINAL_FAILURE_JOB)))
 raise
