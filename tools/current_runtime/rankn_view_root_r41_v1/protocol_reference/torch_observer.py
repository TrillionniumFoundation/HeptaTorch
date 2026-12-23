#!/usr/bin/env python3
"""Actual Torch reference for the two unchanged Half/BF16 packet literals."""
import argparse,fcntl,hashlib,importlib,json,os,stat,sys,time,types,weakref
from pathlib import Path
FIELDS=("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def enc(v):return(json.dumps(v,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
def save(p,v):
    p.parent.mkdir(parents=True,exist_ok=True);b=enc(v)
    with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,"complete output readback")
    return pin(b)
def main():
    a=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    a.add_argument("--request",type=Path,required=True);a.add_argument("--output",type=Path,required=True)
    args=a.parse_args()
    need(sys.flags.isolated and sys.dont_write_bytecode and not sys.flags.no_site and not sys.flags.optimize,"actual Torch -I -B")
    watched={}
    def read(p,expected=None):
        p=Path(p);need(p.is_absolute()and not any(x.is_symlink()for x in(p,*p.parents)),"direct input")
        first=p.lstat()
        with p.open("rb")as f:opened=os.fstat(f.fileno());b=f.read();last=os.fstat(f.fileno())
        physical={k:str(getattr(last,k))for k in FIELDS}
        need(stat.S_ISREG(first.st_mode)and first.st_nlink==1 and all({k:str(getattr(s,k))for k in FIELDS}==physical for s in(first,opened,p.lstat())),"stable physical input")
        row={**pin(b),"physical":physical}
        if expected is not None:need(pin(b)=={k:expected[k]for k in("bytes","sha256")},"fixed bytes")
        need(str(p)not in watched or watched[str(p)]==row,"unchanged input");watched[str(p)]=row
        return b
    q=json.loads(read(args.request));here=Path(__file__).resolve().parent
    for n,e in q["sources"].items():read(here/n,e)
    for e in q["original_execution_sources"].values():read(e["path"],e)
    for e in q["modules"].values():read(e["path"],e)
    plan=json.loads(read(here/"plan.json"))
    need(len(plan)==2 and {(c["native_dtype"],c["torch_dtype"])for c in plan}=={(5,"float16"),(6,"bfloat16")},"exact two original dtypes")
    old_raw=read(here/"original_layout_torch_observer.py")
    need(pin(old_raw)=={"bytes":9434,"sha256":"cbfc66a217bbcdc9376d52239511a6f89b1e216f9a7ea3e8a6e8bccd8b563e26"},"fixed physical Storage backend")
    old=types.ModuleType("original_layout_torch_backend");old.__file__=str(here/"original_layout_torch_observer.py")
    exec(compile(old_raw,old.__file__,"exec"),old.__dict__)
    obs=types.ModuleType("original_half_bf16_packet_observer");obs.__file__=str(here/"observe.py")
    exec(compile(read(here/"observe.py"),obs.__file__,"exec"),obs.__dict__)
    lp=Path(q["oracle_lock"]);read(lp);lock=lp.open("rb");started=time.monotonic()
    fcntl.flock(lock.fileno(),fcntl.LOCK_EX);lock_wait=time.monotonic()-started
    torch=importlib.import_module("torch")
    need(str(Path(torch.__file__).resolve())==q["modules"]["torch"]["path"]and str(Path(torch._C.__file__).resolve())==q["modules"]["torch_C"]["path"],"pinned actual imports")
    need(torch.__version__==q["torch_version"]and torch.version.git_version==q["torch_git_version"],"fixed actual Torch build")
    class Backend(old.TorchBackend):
        def __init__(self):super().__init__(torch);self.parents=[]
        def literal(self,hex_bytes,dtype_name,shape):
            tensor=torch.frombuffer(bytearray.fromhex(hex_bytes),dtype=getattr(torch,dtype_name)).clone()
            need(list(tensor.shape)==shape,"original rank-one literal shape")
            return tensor
        def describe(self,tensor):
            if tensor is None:return None
            return {**super().describe(tensor),"dtype":str(tensor.dtype),"numel":int(tensor.numel()),"element_size":int(tensor.element_size()),"storage_offset":int(tensor.storage_offset()),"is_view":bool(tensor._is_view()),"history_present":tensor.grad_fn is not None,"retains_grad":bool(tensor.retains_grad)}
        def release_parent(self,tensor):
            self.parents.append(weakref.ref(tensor))
            return {"operation":"drop caller Python parent reference","native_public_handle_release_is_not_a_Torch_API":True}
        def parent_release_observation(self):
            return {"parent_wrapper_still_alive":[r()is not None for r in self.parents],"recorded_while_view_is_still_live":True}
    out=args.output
    need(out.is_absolute()and not out.exists()and out.parent.is_dir(),"fresh output")
    out.mkdir(mode=0o700);save(out/"request.json",q);save(out/"plan.json",plan);save(out/"inputs-before.json",watched)
    rows=[]
    for case in plan:
        row={"id":case["id"],"case":case,"status":"FAIL"}
        try:
            observation,details=obs.observe_case(Backend(),case)
            row.update(observation=observation,details=details)
            need(observation["shares_parent_storage"]and observation["view_values_and_metadata_unchanged_after_parent_reference_drop"]and observation["view_storage_identity_unchanged_after_parent_reference_drop"],"actual view remains an unchanged usable alias")
            row["status"]="PASS"
        except BaseException as error:row["error"]=obs.full_error(error)
        save(out/"cases"/(case["id"]+".json"),row);rows.append(row)
        print(json.dumps({"id":case["id"],"status":row["status"],"observation":row.get("observation")},sort_keys=True),flush=True)
    fcntl.flock(lock.fileno(),fcntl.LOCK_UN);lock.close()
    for p,e in list(watched.items()):read(p,e)
    inputs=save(out/"inputs-after.json",watched);reference=save(out/"case-results.json",rows)
    passed=sum(r["status"]=="PASS"for r in rows)
    report={"schema":"heptatorch.original-half-bf16-packet.actual-torch2.r41.v1","status":"PASS_ACTUAL_TORCH2_PROTOCOL_OBSERVATIONS"if passed==2 else"FAILURES_PRESERVED","cases":2,"passed":passed,"failed":2-passed,"original_negative_expected_status":7,"original_negative_observer_modified":False,"reference":reference,"inputs":inputs,"torch_version":torch.__version__,"torch_git_version":torch.version.git_version,"python":sys.executable,"all_input_bytes_and_nine_fields_unchanged":True,"complete_installation_revalidated_this_run":False,"native_was_not_executed":True,"oracle_lock":{"path":str(lp),"wait_seconds":lock_wait,"exclusive_held_during_sampling":True,"released":lock.closed},"semantic_scope":q["semantic_scope"],"full_pytorch_rewrite_complete":False}
    rp=save(out/"report.json",report)
    print(json.dumps({"status":report["status"],"reference":reference,"report":rp},sort_keys=True),flush=True)
    raise SystemExit(0 if passed==2 else 2)
if __name__=="__main__":main()
