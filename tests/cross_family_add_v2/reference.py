#!/usr/bin/env python3
"""Actual fixed private Torch92; no HIA or host numerical model is imported."""
import argparse,gc,hashlib,json,os,sys,traceback,weakref
from pathlib import Path
INITIAL_SYS_PATH=sys.path.copy()
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import cases,snapshot
def need(ok,message):
    if not ok:raise AssertionError(message)
def identity(path):
    raw=Path(path).read_bytes();return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def graph(value,refs,leaves):
    initial=value.grad_fn
    if initial is None:return dict(root=None,nodes=[])
    nodes=[];objects=[initial];seen={id(initial):0};cursor=0
    while cursor<len(objects):
        fn=objects[cursor];edges=[]
        for parent,output in fn.next_functions:
            if parent is None:edges.append(dict(node=None,output=output));continue
            key=id(parent)
            if key not in seen:seen[key]=len(objects);objects.append(parent)
            edges.append(dict(node=seen[key],output=output))
        leaf=None
        if type(fn).__name__=="AccumulateGrad":
            matches=[name for name in leaves if refs[name]()is fn.variable]
            need(len(matches)==1,"actual AccumulateGrad resolves to exactly one real input leaf");leaf=matches[0]
        nodes.append(dict(index=cursor,name=type(fn).__name__,edges=edges,leaf=leaf));cursor+=1
        need(cursor<=24,"complete bounded native-scope graph")
    need(type(initial).__name__ in("AddBackward0","AsStridedBackward0"),"actual expected operation identity")
    return dict(root=0,nodes=nodes)
def observe(torch,spec):
    values={};refs={};active={};round_number=0
    row=dict(spec=spec,events=[],status=None)
    leaves=cases.leaf_roles(spec)
    def publish():
        for name in leaves:
            base=refs[name]()
            if base is not None and base.grad is not None:
                if active.get(name)is None:
                    role=cases.gradient_role(round_number,name)
                    need(role not in values,"fresh public gradient role")
                    values[role]=base.grad;refs[role]=weakref.ref(values[role]);active[name]=role
                else:need(base.grad is values[active[name]],"real repeated leaf gradient identity")
            del base
    def record(event,**extra):
        bindings={}
        for name in leaves:
            base=refs[name]()
            if base is not None and base.grad is not None:
                matching=[role for role,value in values.items()if value is base.grad]
                need(len(matching)==1,"one actual public identity per bound leaf gradient");bindings[name]=matching[0]
            else:bindings[name]=None
            del base
        row["events"].append(dict(**event,**extra,images=snapshot.images(values),relations=snapshot.relations(values),
            leaf_grad_roles=bindings,weak_liveness={name:r()is not None for name,r in refs.items()},
            graphs={name:graph(value,refs,leaves)for name,value in values.items()if name=="sum"or name.startswith("v")}))
    try:
        for name,g in zip(leaves,spec["leaves"]):
            values[name]=snapshot.make(torch,g);values[name].requires_grad_(True)
        for g in spec["views"]:
            values[g["role"]]=torch.as_strided(values[g["parent"]],g["shape"],g["strides"],g["storage_offset_elements"])
        values["sum"]=values[spec["left"]]+values[spec["right"]]
        values["seed"]=snapshot.make(torch,spec["seed"])
        refs.update({name:weakref.ref(value)for name,value in values.items()})
        if spec["refusal"]=="stale_left":
            with torch.no_grad():values["leaf0"].fill_(1.0)
        for event in cases.plan(spec):
            action,label=event["action"],event["label"];extra={}
            if action in("backward","refused-backward"):
                try:values[event["root"]].backward(values["seed"],retain_graph=event["retain_graph"])
                except Exception as error:
                    need(action=="refused-backward"and spec["refusal"]=="wrong_shape","all declared actual successful Torch backward calls")
                    row["status"]="torch_error_for_declared_native_refusal"
                    extra["torch_error"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
                else:
                    publish()
                    if action=="refused-backward":row["status"]="torch_success_for_declared_native_refusal"
            elif action=="refused-create":
                row["status"]="torch_success_for_declared_native_refusal"
                extra["actual_forward_already_executed"]=True
            elif action=="clear":
                for name in leaves:values[name].grad=None;active[name]=None
                round_number+=1
            elif action in("release","release-if-present"):
                if label not in values:
                    need(action=="release-if-present","real currently public object")
                    extra["skipped_absent"]=True
                else:del values[label];gc.collect()
            record(event,**extra)
        need(not values,"all actual public tensors released")
        gc.collect();row["final_weak_liveness"]={name:r()is not None for name,r in refs.items()}
        need(not any(row["final_weak_liveness"].values()),"all actual wrappers and private leaves released")
        if spec["implementation_domain"]=="supported":row["status"]="ok"
        return row
    except BaseException:values.clear();gc.collect();raise
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.no_site and sys.version_info[:2]==(3,12),"private Python -I -B")
    prefix=Path(sys.executable).parent.parent
    need(Path(sys.prefix)==prefix and Path(sys.base_prefix)==prefix,"complete independent Python")
    need(all(Path(x).is_relative_to(prefix)for x in INITIAL_SYS_PATH),"all initial interpreter paths remain private")
    os.environ.update(ATEN_CPU_CAPABILITY="avx2",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
    import torch
    need(torch.__version__=="2.15.0+cpu"and torch.version.cuda is None and Path(torch.__file__).is_relative_to(prefix),"actual fixed CPU Torch")
    torch.set_num_threads(1);torch.set_num_interop_threads(1)
    need(torch.backends.cpu.get_cpu_capability()=="AVX2","explicit actual AVX2")
    recipes,specs=cases.load(HERE/"recipes.jsonl");out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    report=dict(schema="heptatorch.cross-family-terminal-add.reference92.v1",status="RUNNING",rows=[],
        recipes=identity(HERE/"recipes.jsonl"),producer_files={p.name:identity(p)for p in HERE.iterdir()if p.is_file()},
        torch_version=torch.__version__,torch_git=torch.version.git_version,python=str(Path(sys.executable)),
        initial_sys_path=INITIAL_SYS_PATH,sys_prefix=sys.prefix,sys_base_prefix=sys.base_prefix,
        cpu_capability=torch.backends.cpu.get_cpu_capability(),thread_count=torch.get_num_threads(),
        native_executed=False,full_pytorch_rewrite_complete=False)
    try:
        snapshots=backwards=attempts=0;first_versions={}
        with(out/"observations.jsonl").open("xb")as stream:
            for spec in specs:
                row=observe(torch,spec);raw=cases.canonical(row)+b"\n";stream.write(raw);stream.flush()
                report["rows"].append(dict(index=spec["index"],status=row["status"],bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
                snapshots+=sum(len(x["images"])for x in row["events"])
                backwards+=sum(x["action"]=="backward"for x in row["events"])
                attempts+=sum(x["action"]in("backward","refused-backward")for x in row["events"])
                if spec["implementation_domain"]=="supported":
                    first=next(x for x in row["events"]if x["label"]=="Add-first")
                    first_versions[str(spec["index"])]={name:first["images"][role]["version"]for name,role in first["leaf_grad_roles"].items()}
        need(len(report["rows"])==92 and sum(x["status"]=="ok"for x in report["rows"])==64,"complete64 supported and28 declared native boundaries")
        need(sum(x["status"]=="torch_error_for_declared_native_refusal"for x in report["rows"])==4,"actual four wrong-shape exceptions")
        need(backwards==452 and attempts==476,"complete predetermined actual backward population")
        report.update(status="PASS_ACTUAL_PRIVATE_TORCH92_CAPTURE",cases=92,supported=64,native_domain_refusals=28,
            observations=identity(out/"observations.jsonl"),backwards=backwards,backward_attempts=attempts,actual_add_forwards=92,
            full17_snapshots=snapshots,fields=17*snapshots,first_grad_versions=first_versions,
            actual_tensor_backward=True,actual_two_distinct_leaf_accumulation=True,actual_shared_tail_accumulation=True,
            actual_private_intermediate_and_leaf_lifetimes=True,reference_provenance_is_input_label_only=True)
    except BaseException as error:
        report.update(status="FAIL",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc());raise
    finally:(out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:report[k]for k in("status","cases","backwards","backward_attempts","full17_snapshots","fields")}),flush=True)
if __name__=="__main__":main()
