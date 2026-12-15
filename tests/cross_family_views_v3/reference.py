#!/usr/bin/env python3
"""Actual fixed private Torch88, including mixed-parent and shared-leaf topology."""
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
def graph(x):
    result=[];fn=x.grad_fn
    while fn is not None:
        name=type(fn).__name__;result.append(name)
        if name=="AccumulateGrad":break
        edges=fn.next_functions;need(len(edges)==1 and edges[0][1]==0,"actual single immediate view parent")
        fn=edges[0][0];need(len(result)<=9,"actual bounded complete graph path")
    return result
def observe(torch,spec):
    values={};refs={};row=dict(spec=spec,events=[],status=None)
    def leaf():
        if "base"in values:return values["base"]
        for name in spec["roots"]:
            if name in values:return values[name]._base
        return None
    def record(event):
        base=leaf();binding=None
        if base is not None and base.grad is not None:
            same=[name for name,value in values.items()if value is base.grad]
            need(len(same)==1,"actual bound gradient has one public identity");binding=same[0]
        row["events"].append(dict(**event,images=snapshot.images(values),relations=snapshot.relations(values),
            leaf_grad_role=binding,weak_liveness={name:r()is not None for name,r in refs.items()},
            graph_chains={name:graph(value)for name,value in values.items()if name.startswith("v")}))
    try:
        values["base"]=snapshot.make(torch,spec["base"]);values["base"].requires_grad_(True)
        for i,g in enumerate(spec["views"]):
            parent="base"if g["parent"]<0 else"v"+str(g["parent"])
            values["v"+str(i)]=torch.as_strided(values[parent],g["shape"],g["strides"],g["storage_offset_elements"])
        values["seed"]=snapshot.make(torch,spec["seed"])
        refs.update({name:weakref.ref(value)for name,value in values.items()})
        if spec["refusal"]=="stale_view_version":
            with torch.no_grad():values["base"].fill_(1.0)
        active=None
        for event in cases.plan(spec):
            action,label=event["action"],event["label"]
            if action in("backward","refused-backward"):
                try:values[event["root"]].backward(values["seed"],retain_graph=True)
                except Exception as error:
                    need(action=="refused-backward","every supported actual backward")
                    row["status"]="torch_error_for_declared_native_refusal"
                    row["torch_error"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
                else:
                    base=leaf();need(base is not None and base.grad is not None,"actual leaf.grad bound")
                    if active is None:
                        active="grad0"if"grad0"not in values else"grad1"
                        values[active]=base.grad;refs[active]=weakref.ref(values[active])
                    else:need(base.grad is values[active],"real same gradient across mixed roots")
                    del base
                    if action=="refused-backward":row["status"]="torch_success_for_declared_native_refusal"
            elif action=="clear":
                values["base"].grad=None;active=None
            elif action in("release","release-if-present"):
                if label not in values:
                    need(action=="release-if-present","existing actual public wrapper");continue
                del values[label];gc.collect()
            record(event)
        need(not values,"all actual public tensors released")
        gc.collect();row["final_weak_liveness"]={name:r()is not None for name,r in refs.items()}
        need(not any(row["final_weak_liveness"].values()),"all Python wrapper and private leaf lifetimes end")
        if spec["implementation_domain"]=="supported":row["status"]="ok"
        return row
    except BaseException:values.clear();gc.collect();raise
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.no_site and sys.version_info[:2]==(3,12),"private Python -I -B")
    prefix=Path(sys.executable).parent.parent
    need(Path(sys.prefix)==prefix and Path(sys.base_prefix)==prefix,"complete independent Python prefix and base prefix")
    need(all(Path(x).is_relative_to(prefix)for x in INITIAL_SYS_PATH),"all initial interpreter paths inside private prefix")
    os.environ.update(ATEN_CPU_CAPABILITY="avx2",OMP_NUM_THREADS="1",MKL_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1")
    import torch
    need(torch.__version__=="2.15.0+cpu"and torch.version.cuda is None and Path(torch.__file__).is_relative_to(prefix),"actual fixed private CPU Torch")
    torch.set_num_threads(1);torch.set_num_interop_threads(1)
    need(torch.backends.cpu.get_cpu_capability()=="AVX2","explicit actual AVX2 policy")
    recipes,specs=cases.load(HERE/"recipes.jsonl");out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    report=dict(schema="heptatorch.cross-family-views.reference88.v1",status="RUNNING",rows=[],
        recipes=identity(HERE/"recipes.jsonl"),producer_files={p.name:identity(p)for p in HERE.iterdir()if p.is_file()},
        torch_version=torch.__version__,torch_git=torch.version.git_version,python=str(Path(sys.executable)),
        initial_sys_path=INITIAL_SYS_PATH,sys_prefix=sys.prefix,sys_base_prefix=sys.base_prefix,
        cpu_capability=torch.backends.cpu.get_cpu_capability(),thread_count=torch.get_num_threads(),
        native_executed=False,full_pytorch_rewrite_complete=False)
    try:
        snapshots=backwards=0
        with(out/"observations.jsonl").open("xb")as stream:
            for spec in specs:
                row=observe(torch,spec);raw=cases.canonical(row)+b"\n";stream.write(raw);stream.flush()
                report["rows"].append(dict(index=spec["index"],status=row["status"],bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest()))
                snapshots+=sum(len(x["images"])for x in row["events"])
                backwards+=sum(x["action"]=="backward"for x in row["events"])
        need(len(report["rows"])==88 and sum(x["status"]=="ok"for x in report["rows"])==80,"all80 positive and8 declared native scope boundaries")
        report.update(status="PASS_ACTUAL_PRIVATE_TORCH88_CAPTURE",cases=88,supported=80,native_domain_refusals=8,
            observations=identity(out/"observations.jsonl"),backwards=backwards,full17_snapshots=snapshots,fields=17*snapshots,
            actual_tensor_backward=True,actual_shared_leaf_accumulation=True,actual_private_intermediate_and_leaf_lifetimes=True,
            reference_provenance_is_input_label_only=True)
    except BaseException as error:
        report.update(status="FAIL",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc());raise
    finally:(out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps({k:report[k]for k in("status","cases","backwards","full17_snapshots","fields")}),flush=True)
if __name__=="__main__":main()
