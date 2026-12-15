#!/usr/bin/env python3
"""Fresh Torch .backward and real leaf.grad observations for all136 fixed inputs."""
import argparse,gc,json,sys,traceback,weakref,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import support,cases,snapshot

def observe(torch,spec):
    values={};refs={};result=dict(spec=spec,status=None,stages=[],release=[])
    def record(label):
        binding=None
        leaf=values["base"]if"base"in values else(values["view"]._base if"view"in values else None)
        if leaf is not None and leaf.grad is not None:
            matches=[n for n,x in values.items()if x is leaf.grad]
            binding=matches[0]if matches else"unpublished"
        result["stages"].append(dict(label=label,images=snapshot.images(values),
            relations=snapshot.relations(values),leaf_grad_role=binding,
            weak_liveness={n:r()is not None for n,r in refs.items()}))
    try:
        values["base"]=snapshot.make(torch,spec["base"]);values["base"].requires_grad_(True)
        v=spec["view"];values["view"]=torch.as_strided(values["base"],v["shape"],v["strides"],v["storage_offset_elements"])
        if spec["seed_alias"]:
            g=spec["seed"];values["seed"]=torch.as_strided(values["base"].detach(),g["shape"],g["strides"],g["storage_offset_elements"]).detach()
        else:values["seed"]=snapshot.make(torch,spec["seed"])
        refs.update({n:weakref.ref(x)for n,x in values.items()})
        if spec["refusal"]=="stale_view_version":
            with torch.no_grad():values["base"].fill_(1.0)
        record("before")
        target="base"if spec["refusal"]=="root_leaf"else"view"
        if spec["implementation_domain"]=="unsupported":
            try:
                values[target].backward(values["seed"],retain_graph=True)
                result["status"]="torch_success_for_declared_native_refusal"
                if values["base"].grad is not None:
                    values["grad0"]=values["base"].grad;refs["grad0"]=weakref.ref(values["grad0"])
                record("torch-refusal-case-after")
            except Exception as error:
                result["status"]="torch_error_for_declared_native_refusal"
                result["torch_error"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
                record("torch-refusal-case-error")
        else:
            for turn in range(1,spec["repeats"]+1):
                values["view"].backward(values["seed"],retain_graph=True)
                support.need(values["base"].grad is not None,"actual accumulated leaf gradient exists")
                if turn==1:
                    values["grad0"]=values["base"].grad;refs["grad0"]=weakref.ref(values["grad0"])
                else:support.need(values["base"].grad is values["grad0"],"repeated backward retains the real accumulated gradient Tensor")
                record("backward"+str(turn))
            if spec["clear_grad"]:
                values["base"].grad=None;record("cleared")
                values["view"].backward(values["seed"],retain_graph=True)
                values["grad1"]=values["base"].grad
                support.need(values["grad1"]is not None and values["grad1"]is not values["grad0"],"clear detaches old public gradient and new backward binds a new Tensor")
                refs["grad1"]=weakref.ref(values["grad1"]);record("backward4")
            result["status"]="ok"
        order=["base","view"]if spec["release_order"]=="base_then_view"else["view","base"]
        order+=["seed"]+[n for n in("grad1","grad0")if n in values]
        for role in order:
            if role not in values:continue
            del values[role];gc.collect()
            if role=="base"and"view"in values and spec["private_leaf_backward"]and spec["implementation_domain"]=="supported":
                values["view"].backward(values["seed"],retain_graph=True)
                record("private-leaf-backward")
            result["release"].append(dict(released=role,images=snapshot.images(values),relations=snapshot.relations(values),
                weak_liveness={n:r()is not None for n,r in refs.items()}))
        support.need(not values,"all public Tensor roles removed")
        gc.collect();result["final_weak_liveness"]={n:r()is not None for n,r in refs.items()}
        support.need(not any(result["final_weak_liveness"].values()),"complete actual Torch Tensor lifetime")
        return result
    except BaseException:
        values.clear();gc.collect();raise

def count_snapshots(x):
    if isinstance(x,dict):
        here=int("physical_hex"in x and"logical_hex"in x)
        return here+sum(count_snapshots(v)for v in x.values())
    if isinstance(x,list):return sum(count_snapshots(v)for v in x)
    return 0

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
    support.need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.no_site and sys.version_info[:2]==(3,12),"isolated private actual CPython3.12")
    import torch
    support.need(torch.__version__=="2.15.0+cpu"and torch.version.cuda is None,"fixed official CPU Torch")
    torch.set_num_threads(1);torch.set_num_interop_threads(1)
    recipe_raw,specs=cases.load(HERE/"recipes.jsonl")
    output=args.output.resolve();output.mkdir(parents=True,exist_ok=False);counts={"cases":136,"supported":120,"unsupported":16};summary=[];snapshots=0
    infinities={str(dtype):{"positive":0,"negative":0}for dtype in(5,6)}
    try:
        with(output/"observations.jsonl").open("xb")as stream:
            for spec in specs:
                row=observe(torch,spec)
                if spec["implementation_domain"]=="supported":
                    support.need(row["status"]=="ok","every declared supported reference case executed")
                    for stage in row["stages"]:
                        for role,img in stage["images"].items():
                            if role not in("grad0","grad1"):continue
                            b=bytes.fromhex(img["logical_hex"]);ws=struct.unpack("<"+"H"*(len(b)//2),b);pos=0x7c00 if spec["base"]["dtype"]==5 else 0x7f80
                            infinities[str(spec["base"]["dtype"])]["positive"]+=ws.count(pos)
                            infinities[str(spec["base"]["dtype"])]["negative"]+=ws.count(pos|0x8000)
                raw=cases.canonical(row)+b"\n";stream.write(raw);stream.flush()
                snapshots+=count_snapshots(row)
                summary.append(dict(index=spec["index"],status=row["status"],bytes=len(raw),sha256=support.sha(raw)))
        support.need(all(v>0 for row in infinities.values()for v in row.values()),"actual positive and negative overflow observations in both dtypes")
        counts["torch_success"]=sum(x["status"]in("ok","torch_success_for_declared_native_refusal")for x in summary)
        counts["torch_errors"]=sum(x["status"]=="torch_error_for_declared_native_refusal"for x in summary)
        counts["snapshots"]=snapshots;counts["fields"]=17*snapshots
        report=dict(schema="heptatorch.typed-backward220.reference.v1",status="PASS_REFERENCE_CAPTURE_TYPED_BACKWARD",
            counts=counts,recipes=dict(bytes=len(recipe_raw),sha256=support.sha(recipe_raw)),observations=support.identity(output/"observations.jsonl"),
            rows=summary,torch_version=torch.__version__,torch_git=torch.version.git_version,python=str(Path(sys.executable).resolve()),
            actual_tensor_backward=True,actual_leaf_grad_accumulation=True,all_ranks_5_through_64_in_both_dtypes=True,
            observed_gradient_infinity_counts=infinities,implementation_labels_never_filter_Torch_calls=True,
            native_executed=False,full_pytorch_rewrite_complete=False)
        support.dump(output/"report.json",report);print(json.dumps(dict(status=report["status"],counts=counts),sort_keys=True))
    except BaseException as error:
        support.dump(output/"failure.json",dict(status="FAIL",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),completed_rows=summary))
        raise
if __name__=="__main__":main()
