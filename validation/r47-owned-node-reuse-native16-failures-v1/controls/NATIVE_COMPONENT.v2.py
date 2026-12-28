"""Real c310 native differential component for cached owned-Node synchronization.
Sixteen captures and sixteen exact wire/complete-Owner replays. No original
population is replaced and no full SOURCE, original344, or original3043 pass
is inferred from this component.
"""
import ast,base64,contextlib,gc,hashlib,importlib,json,os,stat,struct,sys,time,traceback,types,weakref,zlib
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(o):return(json.dumps(o,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(rows):
 d={}
 for k,v in rows:need(k not in d,"duplicate JSON key");d[k]=v
 return d
def parse(b):return json.loads(b,object_pairs_hook=unique)
watched={}
def read(e):
 p=Path(e["path"]);need(p.is_absolute()and not any(v.is_symlink()for v in(p,*p.parents)),"ordinary absolute input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"regular single-link input");b=f.read();z=os.fstat(f.fileno())
 c=p.lstat();need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_size","st_mtime_ns","st_ctime_ns")),"stable complete input")
 need(pin(b)=={k:e[k]for k in("bytes","sha256")},"whole input "+str(p));watched[str(p)]=e;return b
def put(p,o):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);b=o if isinstance(o,bytes)else enc(o)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole create-only output");return dict(path=str(p),**pin(b))
def terminal(p):
 t=parse(p.read_bytes())
 need(t["exit_code"]==0 and t["clean_eof"]and t["process_stopped"]and t["error"]is None and t["cleanup_errors"]==[],"complete clean native termination")
 need(t["stderr"]["bytes"]==t["stdout_after_responses"]["bytes"]==0,"empty residual native streams")
 return t
def frames(raw,magic):
 at=0;out=[]
 while at<len(raw):
  need(at+16<=len(raw),"complete envelope header")
  tag,size=struct.unpack_from("<8sQ",raw,at);need(tag==magic and 32<=size<=67108864 and at+16+size<=len(raw),"complete frame extent")
  out.append(raw[at:at+16+size]);at+=16+size
 need(at==len(raw),"no frame tail");return out
def compare_wire(before,after,N):
 def separate(root):
  qs=frames((root/"requests.frames.bin").read_bytes(),b"HTOWNR01");rs=frames((root/"responses.frames.bin").read_bytes(),b"HTOWNS01")
  need(len(qs)==len(rs),"every request has complete response")
  public=[];probes=[]
  for q,r in zip(qs,rs):
   body=q[16:];probe=False
   if len(body)==96 and struct.unpack_from("<8s3Q",body)==(b"HTINSP01",1,96,1):
    words=struct.unpack_from("<8Q",body,32)
    probe=words[0]==96 and words[1]>0 and words[2:]==(7,2,0,0,0,0)
   if probe:
    rows=N._parse_response(r[16:])
    need(len(rows)==1 and rows[0].opcode==96 and rows[0].value in(0,1)and not rows[0].payload,"exact private read-only graph-probe reply")
    probes.append((q,r))
   else:public.append((q,r))
  return public,probes,len(qs)
 a,ap,ac=separate(before);b,bp,bc=separate(after)
 need(a==b,"all other complete request and response bytes and order identical")
 need(len(ap)>len(bp),"actual cached-Node probes strictly reduced")
 return dict(before_frames=ac,after_frames=bc,public_frames=len(a),before_private_probes=len(ap),after_private_probes=len(bp),removed_private_probes=len(ap)-len(bp),
  all_other_complete_wire_bytes_and_order_equal=True,only_excluded_command=[96,"actual-live-lease",7,2],
  public_requests=pin(b"".join(q for q,r in a)),public_responses=pin(b"".join(r for q,r in a)))
def main():
 need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"Python -I -S -B")
 need(len(sys.argv)==2,"fixed request path")
 qr=Path(sys.argv[1]).read_bytes();q=parse(qr);O=Path(q["output"]);O.mkdir(parents=True,exist_ok=False);put(O/"REQUEST.raw.json",qr)
 started=time.monotonic();R=dict(schema="r47.owned-node-reuse-sync.native-component.v1",status="RUNNING",new_component=True,full_SOURCE_admission=False,original344_qualification=False,original3043_qualification=False,
  full_PyTorch_qualification=False,Torch_executed=False,Python_numerical_fallback=False,captures=[],comparisons=[],native=q["native"],budget=dict(seconds=180,memory_max_bytes=2147483648),complete_original_source_limits_changed=False)
 children=[]
 try:
  need(q["schema"]==R["schema"]and q["expected_captures"]==16 and q["expected_native_children"]==32,"frozen new component population")
  need(read(q["worker"])==Path(__file__).read_bytes(),"whole fixed component worker")
  spec=parse(read(q["spec"]));arc64=read(q["clients_archive"]);need(pin(arc64)==spec["source_archive"]["file"],"original complete28 archive transport")
  packed=base64.b64decode(arc64.strip(),validate=True);need(pin(packed)==spec["source_archive"]["packed"],"whole client archive")
  d=zlib.decompressobj();raw=d.decompress(packed)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(raw)==spec["source_archive"]["decoded"],"complete28 decompression")
  archive=parse(raw);need(set(archive["groups"])==set(q["modules"]["before"])==set(q["modules"]["after"])=={"client14","canonical_client14"},"both original roles")
  for version in("before","after"):
   for role,files in q["modules"][version].items():
    need(set(files)==set(archive["groups"][role])and len(files)==14,"complete14 original module names")
    for rel,e in files.items():
     actual=read(e);expected=archive["groups"][role][rel]["whole_utf8"].encode()
     if version=="after"and rel=="heptatorch/_tensor.py":expected=spec["clients"][role]["whole_after_utf8"].encode()
     need(actual==expected,"exact complete module "+version+"/"+role+"/"+rel);ast.parse(actual);compile(actual,str(e["path"]),"exec")
  for role,v in spec["clients"].items():
   before=v["whole_before_utf8"].encode();after=v["whole_after_utf8"].encode()
   need(pin(before)==v["before"]and pin(after)==v["after"],"complete two-client change identity")
   old=b"        session._sync_native_graph_owners()\n        return result\n";new=b"        if retained:\n            session._sync_native_graph_owners()\n        return result\n"
   need(before.count(old)==1 and after.count(new)==1 and before.replace(old,new,1)==after and after.replace(new,old,1)==before,"sole cached-owned-Node conditional complete inverse")
  read(q["native"]);read(q["python"])
  for e in q["owner_dependencies"].values():read(e)
  op=q["owner_dependencies"]["observer"];OWNER=types.ModuleType("_root_nodesync_original_owner");OWNER.__file__=op["path"];exec(compile(read(op),op["path"],"exec"),OWNER.__dict__)
  def audit(event,args):
   if event=="import"and(args[0]in("torch","numpy")or str(args[0]).startswith(("torch.","numpy."))):raise RuntimeError("no numerical fallback")
   if event=="subprocess.Popen":
    need(len(children)<32 and args[0]==q["native"]["path"]and list(args[1])==[q["native"]["path"]]and args[2]is None and args[3]=={"PATH":""},"only exact native children")
    children.append(dict(executable=args[0],argv=list(args[1]),cwd=args[2],env=args[3]))
   if event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):raise RuntimeError("no extra process or network")
  sys.addaudithook(audit)
  complete={}
  for role in("canonical_client14","client14"):
   for version in("before","after"):
    gc.collect()
    for name in list(sys.modules):
     if name=="heptatorch"or name.startswith("heptatorch."):del sys.modules[name]
    rootdir=str(Path(q["modules"][version][role]["heptatorch/__init__.py"]["path"]).parent.parent);sys.path.insert(0,rootdir)
    L=importlib.import_module("heptatorch");N=importlib.import_module("heptatorch._native")
    for dtype_name in("float32","float64"):
     for graph in("clone_sum","view_sum"):
      label=role+"-"+version+"-"+dtype_name+"-"+graph;D=O/"cases"/label;D.mkdir(parents=True)
      observations=[];owner_rows=[]
      def state(s,phase,refs):
       row=dict(phase=phase,nodes=sorted((list(n._identity),n.name(),list(n._description),n._lease,n._arity)for n in s._grad_nodes.values()),
        tensor_handles=sorted(s._tensors),native_preserved=sorted([list(k)for k in s._native_graph_owners]),weak_alive=[r()is not None for r in refs])
       observations.append(row);owner_rows.append(collector.capture(phase)["record"])
      dtype=getattr(L,dtype_name);fmt="f"if dtype_name=="float32"else"d"
      with L.TensorSession(q["native"]["path"],expected_sha256=q["native"]["sha256"],trace_directory=D/"native",timeout=30)as s:
       root=s.from_bytes(struct.pack("<4"+fmt,1,2,3,4),(2,2),dtype=dtype,requires_grad=True)
       collector=OWNER.Collector(s.native,D/"native"/"owners");owner_rows.append(collector.bind_root(root._handle))
       x=root.clone()if graph=="clone_sum"else root.view(4);y=x.sum()
       need(root.grad_fn is None,"actual native leaf classification")
       yn=y.grad_fn;xn=x.grad_fn;need(yn is not None and xn is not None,"actual owned nonleaf Nodes")
       edges=yn.next_functions;need(len(edges)==1 and edges[0][0]is xn and edges[0][1]==0,"actual native output edge")
       edges=xn.next_functions;need(len(edges)==1 and edges[0][1]==0,"actual native view/clone parent")
       leaf=edges[0][0];need(leaf.name()=="torch::autograd::AccumulateGrad"and leaf.variable is root and leaf.next_functions==(),"actual native accumulator variable")
       refs=[weakref.ref(n)for n in(yn,xn,leaf)];edges=None;state(s,"new-nodes",refs)
       for enabled in(True,False):
        with contextlib.nullcontext()if enabled else L.no_grad():
         for iteration in range(3):
          need(y.grad_fn is yn and x.grad_fn is xn,"actual repeated Node object identity")
          need(yn.next_functions==((xn,0),)and xn.next_functions==((leaf,0),)and leaf.variable is root,"actual repeated parent identity and leaf")
        state(s,"reused-enabled-"+str(enabled),refs)
       oldref=weakref.ref(yn);yn=None;gc.collect();was_alive=oldref()is not None
       yn=y.grad_fn;need(yn is not None and(not was_alive or oldref()is yn),"native preservation or fresh collection semantics")
       observations.append(dict(phase="weak-reacquisition",preserved=was_alive,name=yn.name()))
       refs=[weakref.ref(n)for n in(yn,xn,leaf)];state(s,"reacquired",refs)
       before_error=collector.capture("before-invalid-release");owner_rows.append(before_error["record"])
       try:s.native.command(41,0)
       except L.NativeError as e:observations.append(dict(phase="native-error",type=type(e).__name__,status=e.status,text=str(e)))
       else:raise ValueError("invalid handle unexpectedly accepted")
       after_error=collector.capture("after-invalid-release");owner_rows.append(after_error["record"])
       need(before_error["raw"]==after_error["raw"],"whole Owner bytes unchanged after rejected handle")
       y.backward();g=root.grad;need(g is not None and g.to_bytes()==struct.pack("<4"+fmt,1,1,1,1),"actual native backward gradient")
       observations.append(dict(phase="gradient",dtype=dtype_name,raw_hex=g.to_bytes().hex()))
       root.grad=None;g.release();g=None;state(s,"after-backward",refs)
       for tensor in(y,x,root):tensor.release()
       tensor=y=x=root=yn=xn=leaf=edges=None;gc.collect()
       need(all(r()is None for r in refs)and not s._grad_nodes and not s._native_graph_owners,"all held Python Nodes and native-preserved Nodes released")
       state(s,"nodes-released",refs);final=collector.finish_after_release()
       owner_rows=list(collector.records);need(final["only_descriptor_pages_remain"]and final["all_eight_tables_checked"],"complete terminal Owner contract")
      capture_terminal=terminal(D/"native"/"transport.json");wire=(D/"native"/"requests.frames.bin").read_bytes();request_frames=frames(wire,b"HTOWNR01")
      with OWNER.replay_type(L.NativeSession)(q["native"]["path"],expected_sha256=q["native"]["sha256"],trace_directory=D/"replay",timeout=10)as replay:
       for record in request_frames:
        try:replay.exchange(record[16:])
        except L.NativeError:pass
      for name in("requests.frames.bin","responses.frames.bin"):need((D/"native"/name).read_bytes()==(D/"replay"/name).read_bytes(),"every complete capture/replay wire byte")
      replay_terminal=terminal(D/"replay"/"transport.json");rr=parse((D/"replay"/"full-owner-replay.json").read_bytes())
      need(rr["status"]=="PASS"and rr["reads"]==rr["expected_reads"]==len(owner_rows),"every captured complete Owner replayed")
      record=dict(label=label,role=role,version=version,dtype=dtype_name,graph=graph,status="PASS",observations=observations,owner_records=owner_rows,
       owner_summary=final,capture_terminal=capture_terminal,replay_terminal=replay_terminal,replay=rr,all_wire_bytes_equal=True)
      put(D/"RESULT.json",record);R["captures"].append(record);complete[(role,version,dtype_name,graph)]=(D,record)
      print(json.dumps(dict(case=label,status="PASS",frames=len(request_frames),owner_reads=len(owner_rows)),sort_keys=True),flush=True)
    sys.path.remove(rootdir);gc.collect()
   for dtype_name in("float32","float64"):
    for graph in("clone_sum","view_sum"):
     a,ar=complete[(role,"before",dtype_name,graph)];b,br=complete[(role,"after",dtype_name,graph)]
     need(ar["observations"]==br["observations"],"all actual client values, errors, graph identities and lifecycle states equal")
     ao=[{k:r[k]for k in("label","length","live","sha256")}for r in ar["owner_records"]];bo=[{k:r[k]for k in("label","length","live","sha256")}for r in br["owner_records"]]
     need(ao==bo,"every full Owner checkpoint byte identity across before/after")
     row=dict(role=role,dtype=dtype_name,graph=graph,wire=compare_wire(a/"native",b/"native",N),all_client_observations_equal=True,all_complete_owner_checkpoints_equal=True,owner_checkpoints=len(ao))
     R["comparisons"].append(row)
  need(len(R["captures"])==16 and len(R["comparisons"])==8 and len(children)==32,"entire frozen component population")
  for e in list(watched.values()):read(e)
  R.update(status="PASS_ALL16_REAL_NATIVE_CAPTURES_16_COMPLETE_REPLAYS_AND8_CLIENT_PAIRS",all_inputs_unchanged=True,native_child_count=len(children),children=children,
   native_frame_reduction=sum(x["wire"]["removed_private_probes"]for x in R["comparisons"]),actual_native_executed=True)
 except BaseException as e:
  R.update(status="FAIL_REAL_NATIVE_NODE_SYNC_COMPONENT",error=dict(type=type(e).__name__,text=str(e),traceback=traceback.format_exc()),native_child_count=len(children),children=children)
 finally:
  R["elapsed_seconds"]=time.monotonic()-started;R["cpu_seconds"]=time.process_time();rp=put(O/"REPORT.json",R)
  evidence={}
  for path in sorted(O.rglob("*")):
   if path.is_file():
    raw=path.read_bytes();evidence[path.relative_to(O).as_posix()]={**pin(raw),"base64":base64.b64encode(raw).decode()}
  proof=enc(dict(schema="r47.owned-node-reuse-sync.native-component.complete-artifacts.v1",report=rp,files=evidence,file_count=len(evidence)))
  compressed=zlib.compress(proof,1);need(zlib.decompress(compressed)==proof,"complete artifact archive inverse")
  cp=put(O/"COMPLETE_PROOF.json.zlib.b64",base64.b64encode(compressed)+b"\n")
  hp=put(O/"HANDOFF.json",dict(status=R["status"],report=rp,proof=dict(transport=cp,packed=pin(compressed),decoded=pin(proof)),native_child_count=len(children),
   full_SOURCE_admission=False,original344_qualification=False,original3043_qualification=False,full_PyTorch_qualification=False))
  print(json.dumps(dict(status=R["status"],handoff=hp),sort_keys=True),flush=True)
 return 0 if R["status"].startswith("PASS_")else 1
if __name__=="__main__":raise SystemExit(main())
