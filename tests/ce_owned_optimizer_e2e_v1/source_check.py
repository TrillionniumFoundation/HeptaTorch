#!/usr/bin/env python3
"""Verify every frozen source byte and whole original inverses without Torch/native execution."""
import argparse,ast,hashlib,importlib.util,json,math,stat,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
FIELDS=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset","version","requires_grad","is_leaf","is_view","retains_grad","logical_hex","storage_hex")
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p):
    s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and not p.is_symlink() and stat.S_IMODE(s.st_mode)==0o644,"ordinary complete mode0644 source")
    b=p.read_bytes();z=p.lstat();need(all(getattr(s,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable source bytes");return b
def verify():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and "torch" not in sys.modules,"isolated source-only verifier")
    index_raw=read(HERE/"source-index.json");index=json.loads(index_raw)
    actual={str(p.relative_to(HERE)) for p in HERE.rglob("*") if p.is_file()}
    need(actual==set(index["files"])|{"source-index.json"},"all and only frozen source files")
    inputs={}
    for name,want in index["files"].items():
        data=read(HERE/name);need(pin(data)==want,"complete source pin "+name);inputs[name]=want
        if name.endswith(".py"):ast.parse(data,filename=name)
    bases=json.loads(read(HERE/"basis-pins.json"))
    for name,want in bases["files"].items():need(pin(read(HERE/name))==want,"unchanged entire original observer/Owner source "+name)
    inverses=[]
    for name in ("collect","run"):
        root=HERE/"reference";proof=json.loads(read(root/(name+"-inverse.json")));derived=read(root/(name+".py"));original=read(root/("basis-"+name+".py"))
        need(pin(derived)==proof["derived"] and pin(original)==proof["basis"],"whole original and derived reference modules")
        restored=derived.decode()
        for e in reversed(proof["edits"]):
            at=e["offset"];need(restored[at:at+len(e["after"])]==e["after"],"complete declared inverse segment")
            restored=restored[:at]+e["before"]+restored[at+len(e["after"]):]
        need(restored.encode()==original and proof["whole_inverse"],"entire reference coordinator/collector restored")
        inverses.append(name)
    for name in ("reference","native"):
        d=HERE/name;ix=json.loads(read(d/"source-index.json"));need({p.name for p in d.iterdir()}==set(ix["files"])|{"source-index.json"},"exact complete subpackage")
        for p,want in ix["files"].items():need(pin(read(d/p))==want,"complete subpackage source")
    case_raw=read(HERE/"cases.json");need(case_raw==read(HERE/"reference/cases.json")==read(HERE/"native/cases.json"),"all literal cases byte-identical")
    sp=importlib.util.spec_from_file_location("e2e_literal_freeze",HERE/"make_cases.py");G=importlib.util.module_from_spec(sp);sp.loader.exec_module(G)
    plan=json.loads(case_raw);need(plan==G.generate(),"complete literal source reproducibility")
    need(plan["original_tensor_fields"]==list(FIELDS) and len(plan["cases"])==12,"all original fields and complete Cartesian matrix")
    triples=set();counts=dict(cycles=0,backward=0,none=0,zero_grad=0,updates=0,snapshots=0)
    for row in plan["cases"]:
        triples.add((row["algorithm"],row["options"]["amsgrad"],row["reduction"]))
        need([c["action"]for c in row["cycles"]]==["none","ce","zero_grad","none","ce","zero_grad","none","ce"],"declared lazy/None/defined-zero/fresh-backward order")
        k=4 if row["options"]["amsgrad"] else 3
        expected=2+2+(6+k)+(4+2*k)+(2+2*k)+(6+2*k)+(4+2*k)+(2+2*k)+(6+2*k)+1+3+k
        need(expected==row["expected_snapshot_count"] and row["expected_updates"]==5,"independent complete snapshot/update census")
        counts["snapshots"]+=expected
        need(row["parameter"]["shape"]==[2,3] and row["target"]["shape"]==[2] and row["target"]["dtype"]==2,"literal supported class-index domain")
        need(struct.unpack("<2q",bytes.fromhex(row["target"]["raw_hex"]))==(2,0),"complete signed64 target words")
        for c in row["cycles"]:
            counts["cycles"]+=1;action=c["action"]
            if action=="ce":
                counts["backward"]+=1;counts["updates"]+=1;need(c["backward_opcode"]==(58 if c["index"]==4 else 57),"ordinary and partial backward ABI retained")
                need(c["seed"]["shape"]==([2] if row["reduction"]==0 else []),"complete explicit unreduced seed geometry")
            elif action=="none":counts["none"]+=1
            else:counts["zero_grad"]+=1;counts["updates"]+=1
        for source in [row["parameter"]]+[c["seed"]for c in row["cycles"]if c["action"]=="ce"]:
            raw=bytes.fromhex(source["raw_hex"]);need(len(raw)==4*math.prod(source["shape"]),"all literal finite F32 bytes")
            need(all(math.isfinite(x[0])for x in struct.iter_unpack("<f",raw)),"new matrix has only preregistered finite values")
    need(len(triples)==12 and counts==dict(cycles=96,backward=36,none=36,zero_grad=24,updates=60,snapshots=1044),"complete independent 12-case scope")
    for name in ("native/driver.py","reference/driver.py","native/compare.py"):
        tree=ast.parse(read(HERE/name));fields=next(n for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="FIELDS" for t in n.targets))
        need(tuple(ast.literal_eval(fields.value))==FIELDS,"no missing or renamed original tensor field")
    need(b"(93," not in read(HERE/"native/driver.py"),"no incorrect retain_grad reserved-slot call")
    binding_spec=importlib.util.spec_from_file_location("frozen_e2e_CE_binding_controls",HERE/"binding_controls.py")
    binding_module=importlib.util.module_from_spec(binding_spec);binding_spec.loader.exec_module(binding_module)
    binding_proof=binding_module.verify(HERE)
    for path,want in inputs.items():need(pin(read(HERE/path))==want,"all complete inputs reread")
    return dict(schema="heptatorch.ce-optimizer-e2e.source-only-proof.v1",status="PASS_SOURCE_ONLY_FROZEN_E2E12",source_manifest=pin(index_raw),files=len(inputs)+1,unchanged_basis_files=len(bases["files"]),whole_reference_inverses=inverses,exact_CE_prerequisite_source_controls=binding_proof,counts=counts,full14_fields_preserved=True,native_executed=False,Torch_executed=False,numerically_qualified=False,inputs=inputs)
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args();report=verify()
    with a.output.open("x")as f:f.write(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps({k:report[k]for k in ("status","files","counts","native_executed","Torch_executed")}),flush=True)
if __name__=="__main__":raise SystemExit(main())
