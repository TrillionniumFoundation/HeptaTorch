#!/usr/bin/env python3
"""Actual Torch multilevel .backward, graph edges, public images and weak lifetimes."""
import argparse,gc,json,sys,traceback,weakref,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE))
import support,cases,snapshot
def graph(x):
    seen=[];f=x.grad_fn
    while f is not None:
        name=type(f).__name__;seen.append(name)
        if name=="AccumulateGrad":break
        edges=f.next_functions
        support.need(len(edges)==1 and edges[0][1]==0,"actual single op44 parent edge")
        f=edges[0][0]
        support.need(len(seen)<=65,"bounded real graph chain")
    return seen
def observe(torch,spec):
    values={};refs={};root=cases.root_role(spec);result=dict(spec=spec,status=None,events=[])
    def record(action,label):
        leaf=values.get("base")
        if leaf is None and root in values:leaf=values[root]._base
        binding=None
        if leaf is not None and leaf.grad is not None:
            matches=[n for n,x in values.items()if x is leaf.grad];binding=matches[0]if matches else"unpublished"
        result["events"].append(dict(action=action,label=label,images=snapshot.images(values),relations=snapshot.relations(values),
            leaf_grad_role=binding,weak_liveness={n:r()is not None for n,r in refs.items()},
            graph_chains={n:graph(x)for n,x in values.items()if n.startswith("v")}))
    try:
        values["base"]=snapshot.make(torch,spec["base"]);values["base"].requires_grad_(True)
        for i,g in enumerate(spec["views"]):
            parent="base"if i==0 else"v"+str(i-1)
            values["v"+str(i)]=torch.as_strided(values[parent],g["shape"],g["strides"],g["storage_offset_elements"])
        if spec["seed_alias"]:
            g=spec["seed"];values["seed"]=torch.as_strided(values["base"].detach(),g["shape"],g["strides"],g["storage_offset_elements"]).detach()
        else:values["seed"]=snapshot.make(torch,spec["seed"])
        refs.update({n:weakref.ref(x)for n,x in values.items()})
        if spec["refusal"]=="stale_view_version":
            with torch.no_grad():values["base"].fill_(1.0)
        active=None
        for action,label in cases.plan(spec):
            if action=="backward":
                values[root].backward(values["seed"],retain_graph=True)
                leaf=values.get("base",values[root]._base)
                if active is None:
                    active="grad0"if"grad0"not in values else"grad1"
                    values[active]=leaf.grad;refs[active]=weakref.ref(values[active])
                    support.need(values[active]is not None,"actual newly bound leaf gradient")
                else:support.need(leaf.grad is values[active],"same real gradient on repeated backward")
                del leaf
            elif action=="clear":values["base"].grad=None;active=None
            elif action=="refused-backward":
                target="base"if spec["refusal"]=="root_leaf"else root
                try:
                    values[target].backward(values["seed"],retain_graph=spec["refusal"]!="retain_graph_false")
                    result["status"]="torch_success_for_declared_native_refusal"
                    if values["base"].grad is not None:
                        values["grad0"]=values["base"].grad;refs["grad0"]=weakref.ref(values["grad0"])
                except Exception as error:
                    result["status"]="torch_error_for_declared_native_refusal"
                    result["torch_error"]=dict(type=type(error).__name__,message=str(error),traceback=traceback.format_exc())
            elif action in("release","release-if-present"):
                if label not in values:
                    support.need(action=="release-if-present","declared existing public release")
                    continue
                del values[label];gc.collect()
            record(action,label)
        support.need(not values,"all public tensor roles released");gc.collect()
        result["final_weak_liveness"]={n:r()is not None for n,r in refs.items()}
        support.need(not any(result["final_weak_liveness"].values()),"every actual Python Tensor lifetime ends")
        if spec["implementation_domain"]=="supported":result["status"]="ok"
        return result
    except BaseException:values.clear();gc.collect();raise
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    support.need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode and not sys.flags.no_site and sys.version_info[:2]==(3,12),"isolated actual private CPython3.12")
    import torch
    support.need(torch.__version__=="2.15.0+cpu"and torch.version.cuda is None,"fixed official CPU Torch")
    torch.set_num_threads(1);torch.set_num_interop_threads(1)
    recipe_raw,specs=cases.load(HERE/"recipes.jsonl");out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    summary=[];snapshots=0;infinities={str(dtype):{"positive":0,"negative":0}for dtype in(5,6)}
    try:
        with(out/"observations.jsonl").open("xb")as stream:
            for spec in specs:
                row=observe(torch,spec)
                if spec["implementation_domain"]=="supported":
                    support.need(row["status"]=="ok","every supported real chain executes")
                    for event in row["events"]:
                        for role,img in event["images"].items():
                            if not role.startswith("grad"):continue
                            raw=bytes.fromhex(img["logical_hex"]);words=struct.unpack("<"+"H"*(len(raw)//2),raw);pos=0x7c00 if spec["base"]["dtype"]==5 else 0x7f80
                            infinities[str(spec["base"]["dtype"])]["positive"]+=words.count(pos)
                            infinities[str(spec["base"]["dtype"])]["negative"]+=words.count(pos|0x8000)
                raw=cases.canonical(row)+b"\n";stream.write(raw);stream.flush()
                snapshots+=sum(len(x["images"])for x in row["events"])
                summary.append(dict(index=spec["index"],status=row["status"],bytes=len(raw),sha256=support.sha(raw)))
        support.need(all(v>0 for x in infinities.values()for v in x.values()),"positive and negative actual accumulation overflow in both dtypes")
        counts=dict(cases=cases.TOTAL,supported=cases.SUPPORTED,unsupported=cases.REFUSED,
            torch_success=sum(x["status"]!="torch_error_for_declared_native_refusal"for x in summary),
            torch_errors=sum(x["status"]=="torch_error_for_declared_native_refusal"for x in summary),snapshots=snapshots,fields=17*snapshots)
        report=dict(schema="heptatorch.typed-backward221.reference.v1",status="PASS_REFERENCE_CAPTURE_TYPED_CHAIN",
            counts=counts,recipes=dict(bytes=len(recipe_raw),sha256=support.sha(recipe_raw)),observations=support.identity(out/"observations.jsonl"),rows=summary,
            torch_version=torch.__version__,torch_git=torch.version.git_version,python=str(Path(sys.executable).resolve()),
            actual_tensor_backward=True,actual_leaf_grad_accumulation=True,actual_multilevel_graph_edges=True,
            all_ranks_5_through_64_in_both_dtypes=True,observed_gradient_infinity_counts=infinities,
            implementation_labels_never_filter_Torch_calls=True,native_executed=False,full_pytorch_rewrite_complete=False)
        support.dump(out/"report.json",report);print(json.dumps(dict(status=report["status"],counts=counts),sort_keys=True))
    except BaseException as error:
        support.dump(out/"failure.json",dict(status="FAIL",error_type=type(error).__name__,error=str(error),traceback=traceback.format_exc(),completed_rows=summary));raise
if __name__=="__main__":main()
