"""Reproduce the frozen AI110 archive from complete baseline bytes and three exact changed members; custody only."""
import ast,hashlib,json,os,resource,signal,stat,sys,time,traceback,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(30)
def audit(e,a):
 if e in("subprocess.Popen","os.system","os.fork","os.forkpty")or e.startswith(("socket.connect","os.exec","os.spawn")):raise AssertionError("pure complete-byte reconstruction only")
sys.addaudithook(audit)
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(r):return {k:r[k]for k in("bytes","sha256")}
def stable(p,e):
 p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary input")
 fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  a=os.fstat(fd);need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);c=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 finally:os.close(fd)
 need(pin(b)==ident(e),"complete input pin");return b
request=json.loads(sys.stdin.buffer.read());qb=stable(request["inputs"]["path"],request["inputs"]);Q=json.loads(qb)
sb=stable(Q["original_source"]["path"],Q["original_source"]);S=types.ModuleType("_original_source_io");S.__file__=Q["original_source"]["path"];exec(compile(sb,S.__file__,"exec"),S.__dict__)
cb=S.read(request["controller"]["path"],request["controller"]);need(cb==S.read(__file__),"frozen executing controller");ast.parse(cb)
need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"strict Python")
need(Q["resource"]==dict(cpu_seconds=15,alarm_seconds=30,memory_max_bytes=536870912),"unchanged transport resource")
out=Path(Q["output"]);need(not out.exists(),"create-only reconstruction result");out.mkdir(parents=True)
start=time.monotonic_ns();cpu=time.process_time_ns()
R=dict(schema="r47.page-cursor.exact-transport-reconstruction-report.v1",status="STARTING",SOURCE_executed=False,model_executed=False,compiler_executed=False,native_executed=False,full_SOURCE_admission=None)
try:
 oldz=S.read(Q["baseline_archive"]["path"],Q["baseline_archive"]);zd=zlib.decompressobj();oldraw=zd.decompress(oldz,Q["baseline_archive"]["decoded"]["bytes"]+1)
 need(zd.eof and not zd.unused_data and not zd.unconsumed_tail and pin(oldraw)==Q["baseline_archive"]["decoded"],"entire bounded original archive")
 old=S.parse(oldraw);old_index_raw=old["index_utf8"].encode();old_index=S.parse(old_index_raw)
 need(old_index==old["index"]and pin(old_index_raw)==ident(old["source_index"]),"entire baseline index bytes")
 iraw=Q["canonical_index_utf8"].encode();oraw=Q["origin_index_utf8"].encode();I=S.parse(iraw);O=S.parse(oraw)
 report_raw=Q["ai395_report"]["whole_utf8"].encode();need(pin(report_raw)==ident(Q["ai395_report"]),"whole original AI report")
 report=S.parse(report_raw);need(report["status"]=="PASS_COMPLETE110_TRANSFER_CUSTODY_ONLY","actual AI custody report")
 need(pin(iraw)==ident(report["source_index"])and pin(oraw)==ident(report["original_source_index"]),"two distinct exact index byte identities")
 need(old["source_index"]==report["baseline_source_index"]and I["original_index"]==report["original_source_index"]and O["parent_index"]==old["source_index"],"complete original index ancestry rows")
 need(I["unit_count"]==O["unit_count"]==old_index["unit_count"]==64 and I["functions"]==O["functions"]==old_index["functions"]==4461,"whole target source population")
 need(I["limits"]==O["limits"]==old_index["limits"]and len(I["limits"])==14 and I["limits"]["image_bytes"]==16777216,"all original fourteen limits")
 pre=Q["query_before"]["whole_utf8"];post=Q["query_after"]["whole_utf8"]
 need(pin(pre.encode())==ident(Q["query_before"])and pin(post.encode())==ident(Q["query_after"]),"both entire exact query functions")
 manifest=Q["manifest_utf8"].encode()
 pack_source=Q["ai395_pack_controller"]["whole_utf8"].encode();need(pin(pack_source)==ident(Q["ai395_pack_controller"]),"entire original producer controller")
 GROUPS=(("source82",82),("client14",14),("canonical_client14",14))
 need(set(old["groups"])=={g for g,n in GROUPS},"all original group keys")
 groups={};changed=[];unchanged=[];inverse_rows=[];members=0;member_bytes=0
 replacements={"tools/current_runtime/source/runtime.hepta","tools/current_runtime/source/units/scan3920v1_27.hepta"}
 for g,count in GROUPS:
  need(I[g]==O[g]and set(I[g])==set(old_index[g])==set(old["groups"][g])and len(I[g])==count,"all original, origin and diagnostic member rows")
  groups[g]={}
  for name,row in I[g].items():
   rel=Path(name);need(not rel.is_absolute()and rel.as_posix()==name and ".."not in rel.parts,"safe original member name")
   previous=old["groups"][g][name];b=previous["utf8"].encode()
   need(previous["pin"]==old_index[g][name]and pin(b)==ident(previous["pin"]),"entire original member byte identity")
   if g=="source82"and name in replacements:
    need(previous["utf8"].count(pre)==1,"one complete original query function")
    newtext=previous["utf8"].replace(pre,post,1);need(newtext.count(post)==1 and newtext.replace(post,pre,1)==previous["utf8"],"complete forward and inverse file equality")
    v=newtext.encode();inverse_rows.append(dict(group=g,name=name,before=pin(b),after=pin(v),complete_function_before=ident(Q["query_before"]),complete_function_after=ident(Q["query_after"]),whole_forward_inverse_equal=True))
   elif g=="source82"and name=="tools/current_runtime/source/manifest.json":v=manifest
   else:v=b
   need(pin(v)==ident(row),"each complete target member pin")
   groups[g][name]=dict(pin=row,utf8=v.decode())
   entry=dict(group=g,name=name,before=old_index[g][name],after=row)
   (unchanged if pin(v)==pin(b)else changed).append(entry)
   members+=1;member_bytes+=len(v)
 need(members==110 and len(inverse_rows)==2 and len(changed)==3 and len(unchanged)==107,"exact three changed and 107 byte-identical members")
 need(changed==report["baseline_changed_members"]and unchanged==report["baseline_unchanged_members"],"entire original producer changed/unchanged ordered arrays")
 data=dict(schema="r47.combined47.page-cursor-dual-index-target110-transport.v1",source_index=report["source_index"],index_utf8=iraw.decode(),index=I,original_source_index=report["original_source_index"],original_index_utf8=oraw.decode(),original_index=O,baseline_source_index=report["baseline_source_index"],changed_members=changed,unchanged_members=unchanged,groups=groups)
 raw=(json.dumps(data,sort_keys=True,indent=2,ensure_ascii=False,allow_nan=False)+"\n").encode()
 need(pin(raw)==report["decoded"]==dict(bytes=34592727,sha256="5ae00759d663cd9aee3f51328997f27afc518bf9474a899568e01749d2aefbc3"),"whole original AI payload byte identity")
 packed=zlib.compress(raw,6);need(pin(packed)==ident(report["compressed"])==dict(bytes=5767888,sha256="4e1424511368cc26157a5e913e1c05644f022c58dd229f939778c1cda7035628"),"whole original AI compressed byte identity")
 zd=zlib.decompressobj();back=zd.decompress(packed,len(raw)+1);need(zd.eof and not zd.unused_data and not zd.unconsumed_tail and back==raw,"complete bounded compression inverse")
 restored=S.parse(back);need(restored==data,"complete decoded object equality")
 for g,count in GROUPS:
  for name,row in I[g].items():
   need(restored["groups"][g][name]["pin"]==row and pin(restored["groups"][g][name]["utf8"].encode())==ident(row),"all110 complete decompressed members")
 need(S.read(Q["baseline_archive"]["path"],Q["baseline_archive"])==oldz and S.read(request["inputs"]["path"],request["inputs"])==qb and S.read(Q["original_source"]["path"],Q["original_source"])==sb and S.read(request["controller"]["path"],request["controller"])==cb,"all physical inputs complete final stable reread")
 prefix=Q["destination_prefix"];archive=S.put(prefix+".COMPLETE110.json.zlib",packed);rp=S.put(prefix+".AI395_TRANSPORT_REPORT.json",report_raw)
 need(S.read(archive["path"],archive)==packed and S.read(rp["path"],rp)==report_raw,"complete durable target readback")
 R.update(status="PASS_EXACT_ORIGINAL_AI395_ARCHIVE_BYTES_RECONSTRUCTED",archive=archive,decoded=pin(raw),original_ai395_archive=report["compressed"],original_ai395_report=rp,source_index=report["source_index"],original_source_index=report["original_source_index"],baseline_archive=Q["baseline_archive"],inputs=request["inputs"],controller=request["controller"],member_count=members,member_bytes=member_bytes,changed_members=changed,unchanged_members=unchanged,whole_runtime_unit_inverses=inverse_rows,all110_decompressed_members_checked=True,both_complete_index_bytes_identical_to_original=True,producer_whole_utf8=Q["ai395_pack_controller"])
except BaseException as e:R.update(status="FAIL_EXACT_ARCHIVE_RECONSTRUCTION",error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc()))
R.update(elapsed_ns=time.monotonic_ns()-start,cpu_ns=time.process_time_ns()-cpu,maxrss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,resource=Q["resource"])
rp=S.put(out/"REPORT.json",R);S.put(out/"REQUEST.json",request);S.put(out/"CONTROLLER.py",cb)
print(json.dumps(dict(status=R["status"],report=rp,archive=R.get("archive"),member_bytes=R.get("member_bytes")),sort_keys=True),flush=True)
raise SystemExit(0 if R["status"].startswith("PASS_")else 1)
