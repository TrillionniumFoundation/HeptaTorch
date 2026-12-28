"""Apply the exact two-client graph-owner request synchronization correction."""
import argparse,ast,hashlib,json,os,pathlib,sys
P=pathlib.Path
GROUPS=(("client14","client14"),("canonical_client14","canonical-client14"))
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(p,e=None):
 p=P(p);assert p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents))
 with p.open("rb")as f:
  a=os.fstat(f.fileno());b=f.read();z=os.fstat(f.fileno())
 assert all(getattr(a,k)==getattr(z,k)==getattr(p.stat(),k)for k in("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns"))
 if e is not None:assert pin(b)=={k:e[k]for k in("bytes","sha256")},str(p)
 return b
def put(p,b):
 if not isinstance(b,bytes):b=enc(b)
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert read(p)==b;return dict(path=str(p),**pin(b))
def main():
 ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--base-assembly",type=P,required=True);ap.add_argument("--base-index",type=P,required=True);ap.add_argument("--output",type=P,required=True);a=ap.parse_args()
 assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
 here=P(__file__).absolute().parent;cfg=json.loads(read(here/"INPUTS.json"));specraw=read(here/"PATCH_SPEC.json",cfg["patch_spec"]);spec=json.loads(specraw)
 ip=a.base_index.absolute();ib=read(ip);assert pin(ib)in cfg["allowed_parent_indexes"];I=json.loads(ib);base=a.base_assembly.absolute();out=a.output.absolute()
 assert not out.exists()and base!=out and base not in out.parents and out not in base.parents
 old=spec["whole_before_utf8"].encode();new=spec["whole_after_utf8"].encode();assert pin(old)==spec["before"]and pin(new)==spec["after"]
 before={};after={};edits={}
 for group,folder in GROUPS:
  rows=I[group];assert len(rows)==14 and {p.relative_to(base/folder).as_posix()for p in(base/folder).rglob("*")if p.is_file()}==set(rows)
  before[group]={};after[group]={}
  for name,e in rows.items():
   b=read(base/folder/name,e);before[group][name]=b;t=b
   if name=="heptatorch/_tensor.py":
    assert pin(b)==cfg["original_tensor_files"][group]
    classes=[n for n in ast.parse(b).body if isinstance(n,ast.ClassDef)and n.name=="_OwnedGraphNativeSession"];assert len(classes)==1
    defs=[n for n in classes[0].body if isinstance(n,ast.FunctionDef)and n.name=="request"];assert len(defs)==1
    n=defs[0];body=b"".join(b.splitlines(keepends=True)[n.lineno-1:n.end_lineno]);assert body==old and b.count(old)==1
    t=b.replace(old,new,1);assert t.count(new)==1 and t.replace(new,old,1)==b
    edits[group]=dict(member=name,before=pin(b),after=pin(t),whole_before_utf8=b.decode(),whole_after_utf8=t.decode())
   ast.parse(t,name);compile(t,name,"exec");after[group][name]=t
 assert len(edits)==2
 out.mkdir();files={}
 for group,folder in GROUPS:
  files[group]={name:put(out/"candidate"/folder/name,b)for name,b in after[group].items()}
 for group,folder in GROUPS:
  for name,b in before[group].items():assert read(base/folder/name,I[group][name])==b
 inv=put(out/"COMPLETE_TWO_CLIENT_FILE_INVERSE.json",dict(schema="r47.graph-owner-request-sync.two-client-inverse.v1",files=edits,original_other26_files_byte_identical=True))
 rr=dict(schema="r47.graph-owner-request-sync.client-materialization.v1",status="PASS_EXACT_TWO_CLIENT_REQUEST_SYNC_CORRECTION",source_parent_index=dict(path=str(ip),**pin(ib)),changed_members={g:["heptatorch/_tensor.py"]for g,_ in GROUPS},client_files=files,files=28,other26_byte_identical=True,whole_file_inverse=inv,patch_spec=dict(path=str(here/"PATCH_SPEC.json"),**pin(specraw)),original_native_transport_unchanged=True,original_graph_probe_and_sync_unchanged=True,every_actual_frame_retains_original_graph_observation=True,compiler_executed=False,native_executed=False,whole_pytorch_rewrite_complete=False)
 r=put(out/"REPORT.json",rr);h=put(out/"HANDOFF.json",dict(status=rr["status"],report=r,clients=files,whole_file_inverse=inv,actual_native=None))
 print(json.dumps(dict(status=rr["status"],handoff=h),sort_keys=True),flush=True);return 0
if __name__=="__main__":raise SystemExit(main())
