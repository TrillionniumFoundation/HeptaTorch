#!/usr/bin/env python3
"""Derive the complete original raw Owner observer and replay for exact3112."""
import argparse,ast,hashlib,importlib.util,json,re,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
SOURCE={"bytes":10173445,"sha256":"2ae27b3b1516be62b0a5383af6e26752917c11755bc51108cbc716b35fc08e17"}
IMAGE={"bytes":11657216,"sha256":"af97fe1122590a6eed6361746e4ee9f55592bfbaca7a8104e3c7c46465721f4a"}
PAIR={"bytes":105794,"sha256":"828bb6962ddc135c38722d5a5610571270e691a63cf1a98e96ff635912e6edc5"}
BUILD={"bytes":92485,"sha256":"0b2e623322a1c4ec5c015553771424acc2ba37cdde8a2048b03bd68c937223de"}
INPUTS={}
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):
    if isinstance(b,str):b=b.encode()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,"ordinary single-link input "+str(p))
    b=p.read_bytes();z=p.lstat()
    need(len(b)==a.st_size and all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable entire input")
    want=pin(b);old=INPUTS.setdefault(str(p),want);need(old==want,"unchanged repeated full input");return b
def save(p,value):
    with Path(p).open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def load(p,name):
    before=read(p);s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);need(read(p)==before,"complete import unchanged");return m
def derive(before,changes,label):
    current=before;proof=[]
    for old,new,count in changes:
        need(old!=new and current.count(old)==count and new not in current,("exact whole source edit",label,old,count,current.count(old)))
        current=current.replace(old,new);proof.append(dict(before=old,after=new,count=count))
    inverse=current
    for item in reversed(proof):
        need(inverse.count(item["after"])==item["count"],"complete inverse occurrence "+label);inverse=inverse.replace(item["after"],item["before"])
    need(inverse==before,"every original source byte recovered "+label)
    ast.parse(current);compile(current,"<"+label+">","exec")
    return current,dict(original=pin(before),derived=pin(current),edits=proof,whole_original_inverse=True)
def source_inputs():
    raw=read(HERE/"source-index.json");index=json.loads(raw)
    names={p.relative_to(HERE).as_posix() for p in HERE.rglob("*") if p.is_file()}
    need(names==set(index["files"])|{"source-index.json"},"complete source census")
    for name,wanted in index["files"].items():
        need(not Path(name).is_absolute() and ".." not in Path(name).parts,"bounded source input")
        b=read(HERE/name);need(pin(b)==wanted,"complete source "+name)
        if name.endswith(".py"):ast.parse(b);compile(b,"<"+name+">","exec")
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"real isolated source producer")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--build",type=Path,required=True);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    source_inputs()
    source=read(a.build/"runtime.hepta");image=read(a.build/"heptatorch")
    buildraw=read(a.build/"build.json");pairraw=read(a.build.parent/"report.json")
    need(pin(source)==SOURCE and pin(image)==IMAGE and pin(buildraw)==BUILD and pin(pairraw)==PAIR,"four entire fixed actual identities")
    build=json.loads(buildraw);pair=json.loads(pairraw)
    need(build["status"]=="PASS_NATIVE_BUILD_ONLY" and build["functions"]==3112 and build["units_planned"]==59 and not build["objects_reused"] and build["all_inputs_unchanged"],"complete actual59-unit cold build")
    need(build["source_sha256"]==SOURCE["sha256"] and build["native_sha256"]==IMAGE["sha256"],"complete actual build identities")
    need(pair["functions"]==3112 and pair["source"]==SOURCE and pair["native_sha256"]==IMAGE["sha256"] and pair["paired_artifacts"]==184 and pair["complete_products_identical"] and pair["complete_parent_inverse"] and pair["all_inputs_unchanged"],"all original paired cold predicates")
    need(all(len(pair["builds"][n]["artifacts"])==184 and pair["builds"][n]["units"]==59 for n in ("native-first","native-second")),"both full paired unit and product counts")
    fns={m[1]:m[0] for m in re.finditer(r"^fn (\w+)\([^\n]*\n[\s\S]*?^end\n",source.decode(),re.M)}
    contracts=json.loads(read(HERE/"basis/original-true-asstrided-contracts.json"))
    need(len(fns)==3112 and len(contracts)==10 and all(fns[n]==body for n,body in contracts.items()),"all ten original entire AsStrided/create/release contracts")
    generated=load(HERE/"plan.py","floating352_plan").plan();literal=json.loads(read(HERE/"literal-plan.json"))
    need(generated==literal and len(literal["cases"])==352,"independently serialized entire literal plan")
    original=read(HERE/"basis/basis-rankn-probe.py").decode()
    need(pin(original)=={"bytes":14590,"sha256":"f93a5051c7187ac8d2a75cdca185e1ceaaa6c0e9881b20ecb65c440e292ed286"},"entire original highrank observer")
    current,inverse=derive(original,[
        ('SOURCE="24b2ecb9a21f7382ad9746a1871fca5f5e76addad85982d8f9620a7eeea762b2"','SOURCE="'+SOURCE["sha256"]+'"',1),
        ('IMAGE="20492b880eeb90e851c468505a79c17997ad1d6fac907ec05894f2b1e9f737fd"','IMAGE="'+IMAGE["sha256"]+'"',1),
        ('Normal rank-N F32/F64 matmul with original true AsStrided inputs on exact2792.','Normal current3112 F32/F64/Half/BFloat16 matmul with all original Owner predicates.',1),
        ('return struct.pack("<"+("d" if spec["dtype"]==4 else "f")*len(spec["values"]),*spec["values"])','return G.module("literal_encoding").encode(spec["dtype"],spec["values"])',1),
        ('width={0:4,4:8}[dtype]','width={0:4,4:8,5:2,6:2}[dtype]',1),
        ('build["functions"]==2792 and build["units_planned"]==54','build["functions"]==3112 and build["units_planned"]==59',1),
        ('len(plan["cases"])==52 and plan["success_cases"]==36 and plan["refusal_cases"]==16','len(plan["cases"])==352 and plan["success_cases"]==312 and plan["refusal_cases"]==40',1),
        ('whole fixed literal52 plan','whole fixed literal352 floating plan',1),
        ('schema="heptatorch.rankn-matmul52.true-asstrided-actual-native-owner.v3"','schema="heptatorch.rankn-floating352.actual-native-owner.v1"',1),
        ('PASS_ALL52_NORMAL_RANKN_CASES_AND_COMPLETE_OWNER','PASS_ALL352_FLOATING_MATMUL_CASES_AND_COMPLETE_OWNER',1),
        ('cases=52,rows=rows','cases=352,rows=rows',1),
        ('expected_supported_forward_cases=36,shape_dtype_refusals=10,unsupported_gradient_refusals=2,native_resource_refusals=4','expected_supported_forward_cases=312,shape_dtype_refusals=24,unsupported_gradient_refusals=8,native_resource_refusals=8',1),
    ],"rankn-floating352-observer")
    current,metadata_inverse=derive(current,[('            need(all(node[x//8]==0 for x in offsets) and not observed["requires_grad"] and observed["is_leaf"] and not observed["is_view"],\n                 "new high-rank result has no AD, view, or input-retention edge")','            legacy_f32 = spec["a"]["dtype"] == spec["b"]["dtype"] == 0 and 1 <= len(spec["a"]["shape"]) <= 4 and 1 <= len(spec["b"]["shape"]) <= 4\n            if legacy_f32:\n                expected_batch_rank = max(0, len(spec["a"]["shape"]) - 2, len(spec["b"]["shape"]) - 2)\n                need(node[176//8] == expected_batch_rank and node[184//8] == spec["a"]["shape"][-1],\n                     "unchanged low-rank F32 matmul whole original batch-rank and contraction-K metadata")\n                need(all(node[x//8] == 0 for x in offsets if x not in (176,184)) and not observed["requires_grad"] and observed["is_leaf"] and not observed["is_view"],\n                     "unchanged low-rank F32 result has every original AD, view, and input-retention edge zero")\n            else:\n                need(all(node[x//8]==0 for x in offsets) and not observed["requires_grad"] and observed["is_leaf"] and not observed["is_view"],\n                     "new high-rank result has no AD, view, or input-retention edge")',1)],"exact-original-lowrank-F32-geometry-metadata")
    legacy_body=read(HERE/"basis-lowrank-F32-matmul.hepta").decode()
    need(fns["trainingf64_previous_matmul"]==legacy_body,"entire original lowrank F32 geometry kernel retained")
    before_tree=ast.parse(original);after_tree=ast.parse(current)
    for name in ("need","pin","read","save","load","strides","literal"):
        x=next(n for n in before_tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
        y=next(n for n in after_tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
        need(ast.dump(x,include_attributes=False)==ast.dump(y,include_attributes=False),"unchanged complete observer function "+name)
    low=read(HERE/"basis/original/probe.py").decode()
    lower,lower_inverse=derive(low,[
        ('dtype=spec["dtype"];raw=struct.pack("<"+("d" if dtype==4 else "f")*len(spec["values"]),*spec["values"])','dtype=spec["dtype"];raw=module("literal_encoding").encode(dtype,spec["values"])',1),
        ('dtype in (0,4) and width=={0:4,4:8}[dtype]','dtype in (0,4,5,6) and width=={0:4,4:8,5:2,6:2}[dtype]',1),
    ],"same-lowrank-full-Owner-four-floating-dtypes")
    pure_original=read(HERE/"basis-pure.py").decode()
    pure,pure_inverse=derive(pure_original,[
        ("heptatorch.int64-matmul94.complete-independent-physical-replay.v1","heptatorch.rankn-floating352.complete-independent-physical-replay.v1",1),
        ("PASS_ALL94_INT64_MATMUL_CASES_AND_COMPLETE_OWNER","PASS_ALL352_FLOATING_MATMUL_CASES_AND_COMPLETE_OWNER",1),
        ("observed['cases']==len(observed['rows'])==94,","observed['cases']==len(observed['rows'])==352,",1),
        ("len(plan['cases'])==94,","len(plan['cases'])==352,",1),
        ("len(sessions)==94 and","len(sessions)==352 and",1),
        ("all original94 native sessions and frames","all original352 native sessions and frames",1),
        ("PASS_ALL94_COMPLETE_RAW_NUMERICAL_METADATA_OWNER_REPLAY","PASS_ALL352_COMPLETE_RAW_NUMERICAL_METADATA_OWNER_REPLAY",2),
        ("cases=94,","cases=352,",1),
    ],"full-zero-process-floating352-replay")
    a.output.mkdir(parents=True,exist_ok=False);observer=a.output/"observer";observer.mkdir()
    for path in sorted((HERE/"basis").rglob("*")):
        if path.is_file():
            target=observer/path.relative_to(HERE/"basis");target.parent.mkdir(parents=True,exist_ok=True)
            with target.open("xb") as f:f.write(read(path))
    (observer/"probe.py").write_text(current);(observer/"original/probe.py").write_text(lower)
    (observer/"original/basis-f32-f64-probe.py").write_text(low)
    save(observer/"original/four-dtype-observer-inverse.json",lower_inverse)
    save(observer/"observer-inverse.json",inverse)
    save(observer/"observer-lowrank-metadata-inverse.json",metadata_inverse)
    (observer/"basis-lowrank-F32-matmul.hepta").write_text(legacy_body)
    (observer/"plan.py").write_bytes(read(HERE/"plan.py"));save(observer/"cases.json",literal)
    entries={p.relative_to(observer).as_posix():pin(read(p)) for p in sorted(observer.rglob("*")) if p.is_file()}
    save(observer/"source-index.json",dict(schema="heptatorch.rankn-floating352.complete-observer-source.v1",files=entries))
    pureout=a.output/"pure";pureout.mkdir();(pureout/"pure.py").write_text(pure)
    (pureout/"basis-int64-pure.py").write_text(pure_original);save(pureout/"pure-inverse.json",pure_inverse)
    for path,wanted in list(INPUTS.items()):need(pin(read(path))==wanted,"all actual source/build inputs unchanged")
    report=dict(schema="heptatorch.rankn-floating352.complete-source-admission.v1",status="PASS_WHOLE_NATIVE_AND_PURE_SOURCE_INVERSES_ONLY",native_executed=False,pure_executed=False,source=SOURCE,image=IMAGE,paired=PAIR,build=BUILD,cases=352,normal=312,reference=344,resources=8,observer_index=pin(read(observer/"source-index.json")),observer=inverse,legacy_F32_metadata=metadata_inverse,lowrank_observer=lower_inverse,pure=pure_inverse,inputs=INPUTS,all_inputs_unchanged=True)
    save(a.output/"source-admission.json",report)
    print(json.dumps({k:report[k] for k in ("status","cases","normal","reference","resources","observer_index","native_executed","pure_executed")}),flush=True)
if __name__=="__main__":main()
