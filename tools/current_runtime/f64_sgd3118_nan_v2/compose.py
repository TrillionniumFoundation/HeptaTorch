#!/usr/bin/env python3
"""Emit the exact separate SGD and clone-source successor for original paired build."""
import argparse,hashlib,importlib.util,json,re,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def pin(b):
    if isinstance(b,str):b=b.encode()
    return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def need(c,m):
    if not c:raise ValueError(m)
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"actual source interpreter")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--parent",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    s=importlib.util.spec_from_file_location("fixed_sgd3118_graft",HERE/"source/graft.py");G=importlib.util.module_from_spec(s);s.loader.exec_module(G)
    idx=G.source_index();parent=a.parent.read_bytes();s1,s2,r,bodies=G.compose(parent)
    previous_s2=s2
    ns=importlib.util.spec_from_file_location("fixed_sgd_nan_continuation",HERE/"apply-nan-continuation.py");N=importlib.util.module_from_spec(ns);ns.loader.exec_module(N)
    s2,nan_proof=N.apply(s2)
    bodies["sgd_nan_continuation"]=dict(proof=nan_proof,patch=json.loads((HERE/"sgd-nan-continuation.json").read_bytes()))
    checker=G.helper();before=checker.functions(parent);after=checker.functions(s2)
    nan_graph=checker.graph(checker.functions(previous_s2),after);nan_proof["complete_graph"]=nan_graph
    contract_raw=(HERE/"readonly17.json").read_bytes();contract=json.loads(contract_raw)
    need(contract["schema"]=="heptatorch.f64-sgd3118.original17-readonly-roots.v1" and len(contract["roots"])==17,"complete original readonly roots")
    forbidden=('"function":"putw"','"function":"terror"','"function":"typed_store"','"function":"so_put"',"buffer.store(","buffer.store_bytes(","buffer.try_new(","owner.drop(")
    def closure(fs,root):
        seen=set();pending=[root]
        while pending:
            n=pending.pop()
            if n in seen:continue
            need(n in fs,("read-only external call",n));seen.add(n)
            need(not any(t in fs[n] for t in forbidden),("read-only mutation",root,n))
            pending.extend(re.findall(r'\bcall\([^\n)]*\) \{"function":"(\w+)"\}',fs[n]))
        return sorted(seen)
    readonly={}
    for name in contract["roots"]:
        old=closure(before,name);new=closure(after,name)
        need(old==new and all(after[n]==before[n] for n in old),("complete original readonly closure preserved",name))
        readonly[name]=new
    inputs={str(p):pin(p.read_bytes()) for p in sorted(HERE.rglob("*")) if p.is_file()}
    need(G.source_index()==idx and a.parent.read_bytes()==parent,"all source after")
    out=a.output;out.mkdir(parents=True,exist_ok=False)
    report=dict(schema="heptatorch.f64-sgd3118.source-admission.v1",status="PASS_COMPLETE_SOURCE_INVERSE",
      parent=pin(parent),source=pin(s2),functions=3118,complete_parent_inverse=True,
      complete_stage3117_inverse=True,graft=r,sgd_nan_continuation=nan_proof,readonly_admission_closures=readonly,inputs=inputs,
      all_complete_inputs_unchanged=True,native_executed=False,Torch_executed=False,runtime_qualified=False,
      previous_numerical_qualification_transferred=False,full_pytorch_rewrite_complete=False)
    for n,text in (("aggregate.hepta",s2),("stage3117.hepta",s1),("previous-sgd3118.hepta",previous_s2)):
        with (out/n).open("x") as f:f.write(text)
    for n,obj in (("source-admission.json",report),("complete-function-inverse.json",bodies)):
        with (out/n).open("x") as f:json.dump(obj,f,sort_keys=True,indent=2);f.write("\n")
    print(json.dumps({k:report[k] for k in ("status","parent","source","functions","complete_parent_inverse")}),flush=True)
if __name__=="__main__":main()
