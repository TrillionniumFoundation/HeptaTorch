"""Read existing captured Owner buffers matching complete checkpoint metadata.
No missing checkpoint index entry or exact checkpoint-to-raw link is reconstructed.
"""
import ast,base64,hashlib,json,lzma,os,re,resource,signal,stat,struct,sys,time,traceback,types
from pathlib import Path
def need(x,m):
 if not x:raise AssertionError(m)
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,ensure_ascii=True,allow_nan=False)+"\n").encode()
def pin(x):return dict(bytes=len(x),sha256=hashlib.sha256(x).hexdigest())
def read(p,expected=None):
 p=Path(p);need(p.is_absolute(),"absolute fixed input");fd=os.open(p,os.O_RDONLY|os.O_NOFOLLOW)
 try:
  s=os.fstat(fd);need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"single regular input")
  with os.fdopen(fd,"rb",closefd=False)as f:b=f.read()
  z=os.fstat(fd);need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns),"stable complete input")
 finally:os.close(fd)
 if expected is not None:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"complete input identity")
 return b
def put(p,b):
 with open(p,"xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(read(p)==b,"complete output readback");return dict(path=str(p),**pin(b))
q=json.loads(sys.argv[1]);resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(30)
started=time.time_ns();cpu=time.process_time_ns();O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False)
R=dict(schema="r47.query-owner.actual-checkpoint-fixture-read.v1",status="STARTED_READONLY",started_ns=started,limits=dict(cpu_seconds=15,memory_bytes=536870912,alarm_seconds=30),native_executed=False,HIA_executed=False,model_executed=False,SOURCE_executed=False)
error=None;proof=dict(tasks=[])
try:
 put(O/"CONTROLLER.py",q["controller_utf8"].encode());put(O/"REQUEST.raw.json",sys.argv[1].encode())
 source=q["original_observer_utf8"].encode();need(pin(source)==q["original_observer"],"whole original collector source")
 tree=ast.parse(source.decode());names={"require","Memory","indexed_node","live_rows"}
 nodes=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names]
 need({n.name for n in nodes}==names,"exact original decoder definitions")
 C=types.ModuleType("_whole_original_owner_decoder");C.BASE=139264;C.MASK=(1<<64)-1;C.struct=struct
 exec(compile(ast.Module(body=nodes,type_ignores=[]),"owner_observer.original.py","exec"),C.__dict__)
 proof["original_decoder_source"]=dict(whole_utf8=source.decode(),**pin(source));proof["original_decoder_definitions"]={n.name:ast.get_source_segment(source.decode(),n)for n in nodes}
 results=[]
 need([t["task"]for t in q["tasks"]]==[3,4,5],"three exact captured task directories")
 for t in q["tasks"]:
  cr=read(t["census"]["path"],t["census"]);c=json.loads(cr);need(c["label"]==t["label"]and c["frame"]==t["frame"]and c["next_node"]==t["next_node"],"exact last original checkpoint")
  directory=Path(t["census"]["path"]).parent;entries=[]
  for e in os.scandir(directory):
   if not re.fullmatch(r"[0-9a-f]{64}\.owner\.xz",e.name):continue
   s=e.stat(follow_symlinks=False);need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,"original compressed regular Owner")
   entries.append((s.st_mtime_ns,e.name,s.st_size))
  entries.sort(reverse=True);selected=None;attempts=[]
  for mtime,name,size in entries[:8]:
   path=directory/name;packed=read(path);need(len(packed)==size,"fixed candidate extent")
   d=lzma.LZMADecompressor(memlimit=67108864);raw=d.decompress(packed,max_length=33554433)
   need(len(raw)<=33554432 and d.eof and not d.unused_data,"one complete bounded original XZ stream")
   need(pin(raw)["sha256"]==name[:-9],"original filename binds complete raw Owner")
   memory=C.Memory(raw);end=memory.q(8);need(end<=65536,"bounded actual descriptor history")
   tables={str(k):{str(token):list(row)for token,row in C.live_rows(memory,k).items()}for k in range(1,9)}
   live={}
   for node in range(1,end):
    row=C.indexed_node(memory,node);need(row[38]in(0,1),"original full descriptor active domain")
    if row[38]:live[str(node)]=list(row)
   match=end==c["next_node"]and memory.slots==c["slots"]and memory.live_counts()==c["live_counts"]and tables==c["all_eight_live_tables"]and live==c["all_live_descriptors84"]
   ap=dict(path=str(path),compressed=pin(packed),decoded=pin(raw),mtime_ns=mtime,all8_tables_and_all84_live_descriptors_match=match,next_node=end)
   attempts.append(ap)
   if not match:continue
   holders=[dict(node=int(n),public_handle=row[24],parent_node=row[6],active=row[38],kind=row[5])for n,row in live.items()if row[5]==63325]
   transported=put(O/("task-%04d.owner.original.xz"%t["task"]),packed)
   selected=dict(original=ap,transported=transported,full_census=dict(whole_utf8=cr.decode(),**pin(cr)),full_raw_owner_identity=pin(raw),live_holders=holders,all_original_owner_fields_compared=True,unique_original_checkpoint_to_raw_link=None)
   break
  need(selected is not None,"no matching complete Owner in fixed newest eight files")
  proof["tasks"].append(dict(task=t["task"],census=t["census"],candidate_files=len(entries),newest_eight_metadata=[dict(mtime_ns=m,name=n,bytes=s)for m,n,s in entries[:8]],attempts=attempts,selected=selected))
  results.append(dict(task=t["task"],checkpoint=c["label"],frame=c["frame"],next_node=c["next_node"],live_descriptors=len(c["all_live_descriptors84"]),selected=selected["original"],transported=selected["transported"],live_holders=selected["live_holders"]))
  need(read(t["census"]["path"],t["census"])==cr,"original checkpoint unchanged after decode")
 pr=enc(proof);pp=put(O/"COMPLETE_FIXTURE_READ_PROOF.json",pr)
 R.update(status="PASS_READONLY_EXISTING_OWNER_BUFFER_FIELD_MATCH",results=results,proof=pp,original_decoder=pin(source),qualification=None,scope="Existing content-addressed raw Owner bytes with matching full checkpoint metadata. A missing checkpoint index entry is not reconstructed: the exact checkpoint-to-raw link remains unestablished. This does not claim completion of an operation or numerical case.")
except BaseException as e:
 error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc());R.update(status="FAIL_READONLY_ORIGINAL_OWNER_FIXTURE_IDENTITIES",error=error)
R.update(finished_ns=time.time_ns(),cpu_elapsed_ns=time.process_time_ns()-cpu)
rr=put(O/"REPORT.json",enc(R));signal.alarm(0);print(json.dumps(dict(status=R["status"],error=error,report=rr),sort_keys=True),flush=True);raise SystemExit(0 if error is None else 1)
