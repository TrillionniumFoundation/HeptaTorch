"""Read the fixed Owner196 text and population; never import or execute the model."""
import argparse,ast,copy,hashlib,itertools,json,math,os,resource,signal,stat,time
from pathlib import Path
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(e):
 p=Path(e["path"]);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"ordinary absolute input")
 with p.open("rb")as f:
  a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode)and a.st_nlink==1,"single-link regular input");b=f.read();z=os.fstat(f.fileno())
 c=p.stat();need(all(getattr(a,k)==getattr(z,k)==getattr(c,k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")),"stable input")
 need(pin(b)=={k:e[k]for k in("bytes","sha256")},"whole input identity");return b
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(1073741824,1073741824));signal.alarm(30)
 ap=argparse.ArgumentParser();ap.add_argument("--request",required=True,type=Path);ap.add_argument("--request-sha256",required=True);a=ap.parse_args()
 qr=a.request.read_bytes();need(pin(qr)["sha256"]==a.request_sha256,"request pin");q=json.loads(qr);start=time.monotonic();cpu=time.process_time()
 out=Path(q["output"]);need(not out.exists()and not any(x.is_symlink()for x in(out,*out.parents)),"fresh audit output");out.mkdir()
 data={k:read(e)for k,e in q["inputs"].items()};source=data["model"].decode();lines=source.splitlines(keepends=True);tree=ast.parse(source)
 fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="_verify_with_lexical_cache")
 records=json.loads(data["original_records"]);cases=[json.loads(r["plan"]["whole_utf8"])for r in records["rows"]]
 need(len(cases)==196 and len({c["id"]for c in cases})==196,"all unique original196")
 need({c["source"]for c in cases}=={"complex64","complex128"}and{len(c["base_shape"])for c in cases}=={5,6},"original high-complex domain")
 expected=[(357,"lifecycle",12),(430,"structure",4),(522,"gradient",12),(569,"scatter",6),(591,"fill",8)]
 loops={n.lineno:n for n in fn.body if isinstance(n,ast.For)};phases=[];jobs=[]
 for line,name,count in expected:
  n=loops[line];need(isinstance(n.iter,ast.Call)and isinstance(n.iter.func,ast.Attribute)and n.iter.func.attr=="product","exact literal product")
  domains=[ast.literal_eval(x)for x in n.iter.args];items=list(itertools.product(*domains));need(len(items)==count,"full phase count")
  targets=[x.id for x in n.target.elts];text="".join(lines[n.lineno-1:n.end_lineno]);body="".join(lines[n.body[0].lineno-1:n.end_lineno])
  phases.append(dict(name=name,ordinal=len(phases),start_line=n.lineno,end_line=n.end_lineno,whole_utf8=text,**pin(text.encode()),body=pin(body.encode()),body_ast=pin(ast.dump(ast.Module(body=n.body,type_ignores=[]),include_attributes=False).encode()),targets=targets,domains=domains,count=count,
   loaded_names=sorted({x.id for x in ast.walk(n)if isinstance(x,ast.Name)and isinstance(x.ctx,ast.Load)}),stored_names=sorted({x.id for x in ast.walk(n)if isinstance(x,ast.Name)and isinstance(x.ctx,ast.Store)}),
   all_original_predicate_sites=[dict(line=x.lineno,expression=ast.get_source_segment(source,x))for x in ast.walk(n)if isinstance(x,ast.Call)and isinstance(x.func,ast.Name)and x.func.id in("check","need")]))
  for local,item in enumerate(items):
   args=dict(zip(targets,item));src=args["source"];rank=args["rank"];base_rank=rank if name in("lifecycle","structure")else 5
   base=next(c for c in cases if c["source"]==src and len(c["base_shape"])==base_rank and math.prod(c["base_shape"])==6);c=copy.deepcopy(base)
   if name not in("lifecycle","structure"):
    empty=args.get("empty",False);c["id"]="modeled-"+src+"-"+str(rank)+("-empty"if empty else"-dense");c["base_shape"]=[1]*(rank-2)+([0,3]if empty else[2,3])
    if empty:c["raw_hex"]=""
   jobs.append(dict(ordinal=len(jobs),phase=name,phase_ordinal=local,arguments=list(item),bindings=args,source_case_id=base["id"],construct_case_id=c["id"],shape=c["base_shape"],element_count=math.prod(c["base_shape"]),view_kind=args.get("view_kind",2 if name in("structure","scatter")else 0),complete_construct_case=c,initial_owner="fresh VM over the same original raw bytes"))
 need(len(jobs)==42 and[sum(x["phase"]==p["name"]for x in jobs)for p in phases]==[12,4,12,6,8],"all42 constructs")
 R=dict(schema="r47.highcomplex196.readonly-phase-dependency-audit.v1",status="PASS_READ_ONLY_PHASE_DEPENDENCY_AUDIT",request=pin(qr),inputs=q["inputs"],model_imported_or_executed=False,HIA_executed=False,native_executed=False,source_gate_executed=False,original196_case_ids=[c["id"]for c in cases],whole_construct_jobs=jobs,phases=phases,
  fresh_VM_site=dict(line=225,whole_line=lines[224]),peak_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu)
 for e in q["inputs"].values():read(e)
 def put(name,obj):
  b=enc(obj);p=out/name
  with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
  need(p.read_bytes()==b,"whole output");return dict(path=str(p),**pin(b))
 rp=put("REPORT.json",R);hp=put("HANDOFF.json",dict(status=R["status"],report=rp,phase_count=5,constructs=42,original196=196,model_executed=False))
 print(json.dumps(dict(status=R["status"],handoff=hp,report=rp,elapsed_seconds=R["elapsed_seconds"],cpu_seconds=R["cpu_seconds"],peak_rss_kib=R["peak_rss_kib"]),sort_keys=True),flush=True)
if __name__=="__main__":main()
