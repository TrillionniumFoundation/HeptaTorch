"""Prepare complete original reference populations with explicit H path-only inverses."""
import ast,hashlib,importlib.util,json,os,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
DEST=Path("/tmp/HeptaTorch-common2778-desktop-discovery-source-v1")
ROOT=DEST/"HeptaTorch"
def need(x,m):
    if not x:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def write(p,raw):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb") as f:f.write(raw)
    os.chmod(p,0o644)
def bodies(raw):
    s=raw.decode();tree=ast.parse(s)
    return {f"{type(n).__name__}:{n.name}:{n.lineno}":ast.get_source_segment(s,n)
      for n in ast.walk(tree) if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef))}
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode,"actual complete source preflight")
    need(not DEST.exists(),"fresh independent H derivation")
    lock=json.loads((HERE/"input-lock.json").read_bytes())
    original={}
    for p,value in lock["inputs"].items():
        raw=(HERE/"originals"/p).read_bytes();need(pin(raw)==value,"complete fixed original "+p);original[p]=raw
    effective=dict(original);changes={}
    def edit(p,pairs):
        before=original[p].decode();after=before
        for a,b in pairs:
            need(after.count(a)==1,"exact forward replacement "+p);after=after.replace(a,b)
        inverse=after
        for a,b in reversed(pairs):
            need(inverse.count(b)==1,"exact reverse replacement "+p);inverse=inverse.replace(b,a)
        need(inverse==before and bodies(after.encode())==bodies(original[p]),"entire original functions/classes and full inverse "+p)
        effective[p]=after.encode();changes[p]=dict(edits=pairs,original=pin(original[p]),effective=pin(effective[p]),whole_file_inverse=True,all_function_class_bodies_unchanged=True)
    scalar_old="/workspace/scratch/d5c0a953b5f8/inplace-not-reference-discovery-v2/producer.py"
    scalar_new=str(ROOT/"tests/rankn_inplace_not_v1/discover_reference.py")
    floating="tests/rankn_inplace_logical_float_discovery_v1/producer.py"
    ad="tests/rankn_inplace_logical_ad_discovery_v2"
    for p in (floating,ad+"/floating_producer.py"):edit(p,[(scalar_old,scalar_new)])
    for p in ("tests/rankn_inplace_logical_float_discovery_v1/resource.py",ad+"/resource.py"):
        edit(p,[('ROOT = Path("/workspace/scratch/d5c0a953b5f8/HeptaTorch")','ROOT = Path('+json.dumps(str(ROOT))+')')])
    edit(ad+"/producer.py",[('BASE_SHA = "7f09d0630b586e907c10254ea265cdf75d2e305cdaf64a6265c58741449eda8d"','BASE_SHA = "'+pin(effective[ad+"/floating_producer.py"])["sha256"]+'"')])
    old_lock=json.loads(original[ad+"/source-lock.json"]);mapping={}
    for p,value in old_lock["complete_inputs"].items():
        if p.startswith("/tmp/HeptaTorch-inplace-logical-ad-discovery-source-v2/"):q=ad+"/"+p.rsplit("/",1)[1]
        elif p==scalar_old:q="tests/rankn_inplace_not_v1/discover_reference.py"
        elif p.startswith("/workspace/scratch/d5c0a953b5f8/HeptaTorch/"):q=p[len("/workspace/scratch/d5c0a953b5f8/HeptaTorch/"):]
        else:raise ValueError("unmapped complete original source")
        need(pin(original[q])==value,"every complete old input fixed")
        mapping[p]=dict(actual=str(ROOT/q),original=value,effective=pin(effective[q]))
    proof=dict(schema="heptatorch.common2778.desktop-discovery.path-inverse.v1",
      original_git_commit=lock["git_commit"],actual_root=str(ROOT),changes=changes,
      all_nine_original_captured_inputs_preserved=mapping,all_original_numeric_function_bodies_unchanged=True,
      all_original_resource_predicates_unchanged=True,no_existing_Primary_or_H_source_modified=True,
      original_source_preflight_preserved_as_input_not_executed=True,qualification_transferred=False)
    proof_raw=(json.dumps(proof,sort_keys=True,indent=2)+"\n").encode()
    effective["derivation.json"]=proof_raw
    new_lock=dict(old_lock);new_lock["complete_inputs"]={x["actual"]:x["effective"] for x in mapping.values()}
    for p,raw in original.items():new_lock["complete_inputs"][str(DEST/"originals"/p)]=pin(raw)
    new_lock["complete_inputs"][str(ROOT/"derivation.json")]=pin(proof_raw)
    for name in ("prepare.py","run.py","input-lock.json"):
        new_lock["complete_inputs"][str(HERE/name)]=pin((HERE/name).read_bytes())
    effective[ad+"/source-lock.json"]=(json.dumps(new_lock,sort_keys=True,indent=2)+"\n").encode()
    for p,raw in original.items():write(DEST/"originals"/p,raw)
    for p,raw in effective.items():write(ROOT/p,raw)
    def load(p,name):
        raw=p.read_bytes();m=types.ModuleType(name);m.__file__=str(p);exec(compile(raw,str(p),"exec",dont_inherit=True),m.__dict__);return m
    base=load(ROOT/"tests/rankn_inplace_not_v1/discover_reference.py","complete_original_base289")
    flo=load(ROOT/floating,"complete_path_only_float226")
    graph=load(ROOT/ad/"producer.py","complete_path_only_original_AD48")
    need(len(base.cases())==289 and len(flo.cases())==226 and len(graph.cases())==48,"all complete original populations")
    need(len({r["id"] for r in base.cases()})==289 and len({r["id"] for r in flo.cases()})==226
      and len({r["id"] for r in graph.cases()})==48,"no missing/duplicated fixed case")
    source_paths=graph.source_paths()
    need(len(source_paths)==len(set(source_paths)) and all(p.is_file() for p in source_paths),"complete actual physical AD source census")
    resource=load(ROOT/"tools/ci/common2699_original_groups_v1/resource.py","whole_original_resource")
    resource.derived_process()
    for p in ("tests/rankn_inplace_not_v1/discovery_resource.py","tests/rankn_inplace_logical_float_discovery_v1/resource.py",ad+"/resource.py"):
        load(ROOT/p,"actual_complete_resource_"+str(len(p)))
    need("torch" not in sys.modules and "numpy" not in sys.modules,"no Oracle/native execution in source preflight")
    all_inputs={str(p):pin(p.read_bytes()) for p in sorted(DEST.rglob("*")) if p.is_file()}
    for p in sorted(HERE.rglob("*")):
        if p.is_file():all_inputs[str(p)]=pin(p.read_bytes())
    need(all(pin(Path(p).read_bytes())==v for p,v in all_inputs.items()),"every original and derived source unchanged")
    result=dict(schema="heptatorch.common2778.desktop-discovery.source-preflight.v1",status="PASS_FULL_ORIGINAL_SOURCE_INVERSES_AND_ALL_POPULATIONS_SOURCE_ONLY",
      changes=proof,source_inputs=all_inputs,base_cases=289,floating_recipes=226,floating_rows=238,AD_cases=48,
      complete_AD_source_paths=[str(p) for p in source_paths],original_supervisor_complete_inverse=True,
      original_guard=dict(startup_disk_bytes=640<<20,startup_memory_bytes=1<<30,disk_reserve_bytes=512<<20,memory_reserve_bytes=512<<20,cap=64<<20,early=56<<20,seconds=300),
      Torch_imports=0,native_executed=False,new_numeric_qualification=False)
    write(DEST/"source-preflight.json",(json.dumps(result,sort_keys=True,indent=2)+"\n").encode())
    print(json.dumps({k:result[k] for k in ("status","base_cases","floating_recipes","floating_rows","AD_cases")}),flush=True)
if __name__=="__main__":main()
