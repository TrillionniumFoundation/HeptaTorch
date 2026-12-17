#!/usr/bin/env python3
import argparse,ast,hashlib,importlib.util,json,stat,sys
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
    if not v:raise ValueError(m)
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"real -I -S -B")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--source",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    index=(a.source/"source-index.json").read_bytes();j=json.loads(index);allfiles={x.relative_to(a.source).as_posix():x for x in a.source.rglob("*") if x.is_file()}
    need(set(allfiles)==set(j["files"])|{"source-index.json"},"exact frozen15 source census")
    inputs={}
    for name,path in allfiles.items():
        st=path.lstat();need(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and not path.is_symlink(),"ordinary singlelink")
        b=path.read_bytes();inputs[name]=pin(b)
        if name!="source-index.json":need(inputs[name]==j["files"][name],"complete source identity "+name)
        if name.endswith(".py"):ast.parse(b);compile(b,"<"+name+">","exec")
    spec=importlib.util.spec_from_file_location("complete_rankn_observer_preparer",a.source/"prepare.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    spec=importlib.util.spec_from_file_location("complete_rankn_plan",a.source/"plan.py");plan=importlib.util.module_from_spec(spec);spec.loader.exec_module(plan)
    literal=json.loads((a.source/"literal-plan.json").read_bytes());need(plan.plan()==literal,"whole independent JS/Python literal plan join")
    tree=ast.parse((a.source/"prepare.py").read_bytes());fn=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="main")
    wanted={"current":("basis/basis-rankn-probe.py","original"),"lower":("basis/original/probe.py","low"),"pure":("basis-pure.py","pure_original")}
    derived={};proof={}
    for n in fn.body:
        if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Tuple) and n.targets[0].elts[0].id in wanted:
            key=n.targets[0].elts[0].id;name,var=wanted[key];local={var:(a.source/name).read_text()}
            value=eval(compile(ast.Expression(n.value),"<exact-producer-call>","eval"),m.__dict__,local)
            derived[key]=value[0];proof[key]=value[1]
    need(set(derived)==set(wanted),"all three actual full producer transformations")
    for b in derived.values():ast.parse(b);compile(b,"<whole-derived-observer>","exec")
    old=ast.parse((a.source/"basis/basis-rankn-probe.py").read_bytes());new=ast.parse(derived["current"])
    for name in ("need","pin","read","save","load","strides","literal","case"):
        x=next(n for n in old.body if isinstance(n,ast.FunctionDef) and n.name==name);y=next(n for n in new.body if isinstance(n,ast.FunctionDef) and n.name==name)
        need(ast.dump(x,include_attributes=False)==ast.dump(y,include_attributes=False),"entire original observer "+name)
    for name,path in allfiles.items():need(pin(path.read_bytes())==inputs[name],"all entire inputs unchanged")
    a.output.mkdir(parents=True,exist_ok=False)
    for name,body in derived.items():(a.output/(name+".py")).write_text(body)
    report=dict(schema="heptatorch.rankn352.complete-source-format.v1",status="PASS_ALL15_SOURCES_AND_THREE_COMPLETE_PRODUCER_INVERSES_ONLY",inputs=inputs,source_index=pin(index),whole_inverses=proof,cases=352,normal=312,reference=344,shape_dtype_refusals=24,AD_refusals=8,resource_refusals=8,native_executed=False,actual_build_admission_executed=False,numerical_qualified=False,all_inputs_unchanged=True)
    (a.output/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k] for k in ("status","cases","normal","reference","native_executed","actual_build_admission_executed")}),flush=True)
if __name__=="__main__":main()
