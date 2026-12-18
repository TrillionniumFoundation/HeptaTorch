"""Build explicit dense loader sources and whole inverses; never run a complete reader."""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import sys
import types

FIELDS=("st_dev","st_ino","st_mode","st_size","st_nlink","st_mtime_ns","st_ctime_ns")
SCHEMA="heptatorch.noalias3485.dense-loader-inputs.v1"

def need(ok,message):
    if not ok:raise AssertionError("dense loader source-only: "+message)
def pin(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def git(raw):
    return hashlib.sha1(("blob %d\0"%len(raw)).encode()+raw).hexdigest()
def canonical(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def parse(raw):
    def pairs(items):
        result={}
        for key,value in items:
            need(key not in result,"unique JSON key");result[key]=value
        return result
    def constant(value):raise AssertionError("nonfinite JSON")
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=constant)
def read(path,expected=None):
    path=Path(path)
    need(path.is_absolute() and path.resolve(strict=True)==path,"canonical complete input")
    before=path.lstat();identity={k:getattr(before,k) for k in FIELDS}
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1
         and stat.S_IMODE(before.st_mode)==0o644,"ordinary independent mode0644 file")
    with path.open("rb") as stream:
        need({k:getattr(os.fstat(stream.fileno()),k) for k in FIELDS}==identity,"opened input identity")
        raw=stream.read()
        need({k:getattr(os.fstat(stream.fileno()),k) for k in FIELDS}==identity,"open input stable")
    need({k:getattr(path.lstat(),k) for k in FIELDS}==identity and len(raw)==before.st_size,
         "entire stable input")
    if expected is not None:
        need(pin(raw)=={k:expected[k] for k in ("bytes","sha256")},"whole input pin")
        if "git_blob_sha1" in expected:need(git(raw)==expected["git_blob_sha1"],"complete Git source object")
    return raw,dict(path=str(path),**pin(raw),git_blob_sha1=git(raw),mode=0o644,physical_identity=identity)
def load(raw,path,name):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec)
    sys.modules[name]=module
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module
def census(root,files):
    expected_dirs={str(p) for name in files for p in Path(name).parents if str(p)!="."}
    observed_files=set();observed_dirs=set()
    for path in root.rglob("*"):
        mode=path.lstat().st_mode
        need(not path.is_symlink() and (stat.S_ISREG(mode) or stat.S_ISDIR(mode)),
             "no link or special filesystem entry")
        relative=path.relative_to(root).as_posix()
        (observed_dirs if stat.S_ISDIR(mode) else observed_files).add(relative)
    need(observed_files==set(files) and observed_dirs==expected_dirs,"entire exact file and directory population")
def bootstrap(expected_sha256):
    need(sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12)
         and sys.flags.optimize==0 and sys.dont_write_bytecode and sys.flags.isolated==1
         and sys.flags.no_site==1,"CPython3.12 -I -S -B source-only process")
    root=Path(__file__).resolve().parent;raw,row=read(root/"inputs.json")
    need(type(expected_sha256) is str and pin(raw)["sha256"]==expected_sha256,"explicit caller-pinned package")
    lock=parse(raw)
    need(lock["schema"]==SCHEMA and lock["scope"]=="SOURCE_ONLY_FINITE_CONTROLS_NO_FULL_READER",
         "separate declared source-only package")
    need("inputs.json" not in lock["files"],"nonrecursive lock")
    census(root,set(lock["files"])|{"inputs.json"})
    sources={};records={"inputs.json":row}
    for name,want in lock["files"].items():
        relative=Path(name)
        need(not relative.is_absolute() and str(relative)==name and ".." not in relative.parts,
             "ordinary relative declared file")
        sources[name],records[name]=read(root/relative,want)
    return root,lock,sources,records
def recheck(root,records):
    census(root,records)
    after={name:read(root/name,row)[1] for name,row in records.items()}
    need(after==records,"every complete package byte, mode and physical identity unchanged")
    return after
def save(path,raw):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    need(not path.exists() and not path.is_symlink(),"fresh explicit output")
    with path.open("xb") as stream:stream.write(raw)
    path.chmod(0o644)
    restored,row=read(path,pin(raw));need(restored==raw,"complete output bytes")
    return row
def fresh(path,root):
    path=Path(path)
    need(path.is_absolute() and path.parent.resolve(strict=True)==path.parent
         and path!=root and root not in path.parents and not path.exists() and not path.is_symlink(),
         "fresh independent source-only output")
    path.mkdir(mode=0o755)
    return path

def modules(root,sources):
    selected={"D":"derive.py","P":"dense-cache/derive.py","M":"dense-cache/cache.py",
              "C":"capability.py","F":"dense-cache/fixtures.py"}
    return {key:load(sources[name],root/name,"dense_loader_source_only_"+key)
            for key,name in selected.items()}

def verify_bases(root,sources):
    baseline=sources["basis/support-original.py"]
    K=types.SimpleNamespace(need=need,pin=pin,same=lambda a,b:canonical(a)==canonical(b))
    result={}
    for role in ("e891","factory","noalias"):
        name="provenance/support-"+role+"-producer.py"
        producer=load(sources[name],root/name,"fixed_support_literal_producer_"+role)
        generated,proof=producer.derive(K,baseline)
        need(generated==sources["basis/support-"+role+".py"],"actual complete support literal producer "+role)
        result["support-"+role]=dict(producer=pin(sources[name]),actual_proof=proof,
                                    whole_actual_result_equals_fixed_basis=True)
    for role in ("parent","cold"):
        name="prior/"+role+"-pin.py"
        producer=load(sources[name],root/name,"fixed_retained_pin_producer_"+role)
        original=sources["basis/"+role+"-custody.py"]
        generated,proof=producer.derive(original)
        restored,_=producer.inverse(generated,original)
        need(restored==original and generated==sources["prior/"+role+"-custody-read-once.py"],
             "whole retained custody intermediate and original inverse")
        result[role+"-custody"]=dict(producer=pin(sources[name]),actual_proof=proof,
                                    whole_actual_result_equals_fixed_prior=True)
    proof=parse(sources["provenance/partition-inverse.json"])
    original=sources["provenance/original-partition.py"];actual=sources["basis/dense-partition.py"]
    need(pin(original)==proof["original"] and pin(actual)==proof["generated"],"full original partition inverse inputs")
    restored=actual
    for row in reversed(proof["edits"]):
        at=row["offset"];before=row["before"].encode();after=row["after"].encode()
        need(type(at) is int and at>=0 and restored[at:at+len(after)]==after,"complete original partition inverse span")
        restored=restored[:at]+before+restored[at+len(after):]
    need(restored==original and proof["whole_original_inverse"] is True,"complete admitted b828 partition provenance")
    result["dense-partition"]=dict(original=pin(original),admitted=pin(actual),
                                  full_inverse=proof,whole_original_recovered=True)
    old_parser=sources["provenance/original-dense-parser.py"];new_parser=sources["basis/dense-parser.py"]
    previous=b"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"
    current=b"7270186475f7cabcf7ebd35d70b7a17f47e1d7335cc50fb9e5d72da04ece3806"
    need(old_parser.count(previous)==new_parser.count(current)==1
         and old_parser.replace(previous,current,1)==new_parser,"whole Owner-only dense parser inverse")
    def bodies(raw):
        lines=raw.splitlines(keepends=True)
        return {n.name:b"".join(lines[n.lineno-1:n.end_lineno]) for n in ast.parse(raw).body
                if isinstance(n,ast.FunctionDef)}
    need(bodies(old_parser)==bodies(new_parser) and len(bodies(new_parser))==11,
         "all eleven complete original parser functions identical across Owner pin propagation")
    manifest=parse(sources["provenance/capsule-manifest.json"])
    matched={}
    prefix="tools/current_runtime/integrated_is_set_to1317_v1/"
    for name,raw in (("repository/"+prefix+"build_portable.py",old_parser),
                     ("dense-support/"+prefix+"build_portable.py",new_parser),
                     ("repository/"+prefix+"partition_portable.py",original),
                     ("dense-support/"+prefix+"partition_portable.py",actual)):
        row=manifest["files"][name]
        need(pin(raw)=={k:row[k] for k in ("bytes","sha256")} and git(raw)==row["git_blob"]
             and row["mode"]==0o644,"complete original capsule role "+name)
        matched[name]=dict(**pin(raw),git_blob_sha1=git(raw),mode=0o644)
    result["dense-parser"]=dict(whole_Owner_pin_inverse=True,all_eleven_functions_equal=True,
        original=pin(old_parser),admitted=pin(new_parser),four_complete_capsule_roles=matched,
        historical_physical_identity_transferred=False)
    return result

def derive_all(root,sources):
    mods=modules(root,sources);D,P=mods["D"],mods["P"]
    need(parse(sources["loader-rules.json"])==D.RULES,"complete frozen rule document equals executable rules")
    bases={role:sources["basis/"+role+".py"] for role in (*D.RULES,"dense-parser")}
    candidates={};proofs={}
    for role,raw in bases.items():
        if role=="dense-parser":
            candidate,proof=P.derive(raw);original,_=P.inverse(candidate,raw)
        else:
            candidate,proof=D.derive(raw,role);original,_=D.inverse(candidate,raw,role)
        need(original==raw,"whole exact original source restored for "+role)
        candidates[role]=candidate;proofs[role]=proof
    return mods,bases,candidates,proofs

def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--expected-inputs-sha256",required=True)
    parser.add_argument("--output",required=True,type=Path)
    args=parser.parse_args()
    root,lock,sources,before=bootstrap(args.expected_inputs_sha256)
    out=fresh(args.output,root)
    basis_proofs=verify_bases(root,sources)
    _,bases,candidates,proofs=derive_all(root,sources)
    outputs={role:save(out/"derived"/(role+".py"),raw) for role,raw in candidates.items()}
    after=recheck(root,before)
    report=dict(schema="heptatorch.noalias3485.dense-loader-source-only.v1",
        status="PASS_DENSE_LOADER_FULL_SOURCE_INVERSES_ONLY",inputs_before=before,inputs_after=after,
        lock_sha256=args.expected_inputs_sha256,basis_reconstruction=basis_proofs,
        complete_source_inverses=proofs,outputs=outputs,derived_loader_roles=8,derived_parser_roles=1,
        retained_existing_custody_intermediates=2,support_reader_whole_sources=4,
        original_files_modified=False,full_reader_executed=False,compiler_executed=False,
        native_executed=False,Torch_executed=False,performance_qualified=False,runtime_qualified=False,
        scope="Source construction only. No complete source gate, reader, bind, pair or candidate execution.")
    save(out/"report.json",canonical(report))
    print(report["status"],flush=True)
    return 0

if __name__=="__main__":
    raise SystemExit(main())
