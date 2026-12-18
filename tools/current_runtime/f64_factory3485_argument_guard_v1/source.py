"""Add an original-rank guard after successful public parameter lookup."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import stat
import sys
import types

HERE=Path(__file__).resolve().parent
PARENT="d21a92777d4be709d05872a6d7d838bc8c2016c4106ab634923ce6bcb4b15787"
SOURCE="8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f"
INPUTS="cee4a9695d48af1b7efbb2fc3ea053cc2a4ff8a34d1b52e5cafb28dfda07a3a4"
def need(value,message):
    if not value:raise ValueError("original-rank argument source: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def pin(raw):return dict(bytes=len(raw),sha256=sha(raw))
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2)+"\n").encode()
def configuration():
    raw=(HERE/"inputs.json").read_bytes()
    need(sha(raw)==INPUTS,"whole fixed ten-input manifest")
    config=json.loads(raw)
    need(config["schema"]=="heptatorch.f64-factory3485.argument-guard-inputs.v1" and len(config["files"])==10,
        "complete ten-input population")
    for name,identity in config["files"].items():
        need(Path(name).name==name and pin((HERE/name).read_bytes())==identity,"whole fixed input: "+name)
    return config
def source_paths():
    config=configuration()
    return [Path(__file__).resolve(),HERE/"inputs.json",*[HERE/n for n in config["files"]]]
def module(name,config):
    path=HERE/name;raw=path.read_bytes()
    need(pin(raw)==config["files"][name],"entire helper before import")
    name_id="_argument_guard_"+name.replace(".","_").replace("-","_")
    loaded=types.ModuleType(name_id);loaded.__file__=str(path)
    sys.modules[name_id]=loaded
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),loaded.__dict__)
    need(path.read_bytes()==raw,"helper unchanged during import")
    return loaded
def functions(raw):
    rows=list(re.finditer(rb'^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n',raw,re.M|re.S))
    bodies={m[1].decode():m[0] for m in rows}
    need(len(rows)==len(bodies)==3485,"complete 3485 function population")
    prefix=raw[:rows[0].start()]
    need(prefix+b"".join(bodies.values())==raw,"no unparsed source regions")
    return prefix,bodies
def transform(parent):
    config=configuration()
    need(len(parent)==11581825 and sha(parent)==PARENT,"entire fixed FE source parent")
    old_header,old=functions(parent)
    before=(HERE/"basis-command_argument.hepta").read_bytes()
    after=(HERE/"command_argument.hepta").read_bytes()
    need(old["command_argument"]==before and parent.count(before)==1,"one full original command_argument")
    current=parent.replace(before,after,1)
    need(len(current)==11582508 and sha(current)==SOURCE,"whole derived argument source")
    new_header,new=functions(current)
    need(new_header==old_header and list(new)==list(old),"unchanged whole header and function order")
    need([n for n in old if old[n]!=new[n]]==["command_argument"],"only the declared complete function changes")
    need(current.replace(after,before,1)==parent,"entire source inverse")
    unchanged=[dict(name=n,**pin(b)) for n,b in old.items() if n!="command_argument"]
    need(len(unchanged)==3484 and all(new[row["name"]]==old[row["name"]] for row in unchanged),
        "all other complete functions unchanged")
    return current,dict(parent=pin(parent),source=pin(current),functions=3485,
        changed_functions=["command_argument"],unchanged_complete_functions=unchanged,
        old_function=pin(before),new_function=pin(after),
        whole_header_and_function_order_equal=True,whole_source_inverse=True)

def snapshot(path):
    first=path.lstat()
    need(stat.S_ISREG(first.st_mode) and first.st_nlink==1,"single regular input file")
    raw=path.read_bytes();last=path.lstat()
    fields=("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")
    need(all(getattr(first,n)==getattr(last,n) for n in fields),"stable whole input read")
    return dict(path=str(path),**pin(raw),physical={n:getattr(last,n) for n in fields})
def write(path,raw):
    with path.open("xb") as stream:stream.write(raw)
    path.chmod(0o644)
    need(path.read_bytes()==raw,"complete written output readback")
def prove(parent,candidate):
    config=configuration()
    original=module("basis-factory-source.py",config)
    relations=module("guard_relations.py",config)
    basis=module("command_routes_basis.py",config)
    guard=module("bounded_guard.py",config)
    return dict(original_static_gates=original.original_static_gates(parent,candidate),
        original_rank_relations=relations.prove(parent,candidate,basis,guard))
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--parent",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
        and sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12),
        "asserted isolated CPython3.12")
    need(not args.output.exists(),"new independent candidate output directory")
    paths=[args.parent,*source_paths()]
    before={str(path):snapshot(path) for path in paths}
    parent=args.parent.read_bytes()
    candidate,derivation=transform(parent)
    gates=prove(parent,candidate)
    after={str(path):snapshot(path) for path in paths}
    need(before==after,"all complete source and producer inputs unchanged")
    args.output.mkdir(parents=True,exist_ok=False)
    write(args.output/"aggregate.hepta",candidate)
    report=dict(schema="heptatorch.f64-factory3485.argument-guard-source.v1",
        status="PASS_ORIGINAL_RANK_SOURCE_SSA_RELATIONS_ONLY",
        derivation=derivation,gates=gates,whole_inputs_before=before,whole_inputs_after=after,
        all_inputs_unchanged=True,source=snapshot(args.output/"aggregate.hepta"),
        interpreter=dict(path=sys.executable,version=sys.version),
        native_executed=False,Torch_executed=False,full_original35_qualified=False,
        original_parameter_domain_and_same_image_numeric_gates_still_required=True)
    write(args.output/"report.json",encoded(report))
    print(json.dumps(dict(status=report["status"],functions=3485,source=report["source"],
        graph_return_cells=gates["original_rank_relations"]["original_graph_rank_requirement"]["complete_cases"],
        actual_rank_cells=gates["original_rank_relations"]["actual_rank_prefix"]["complete_cases"],
        report=snapshot(args.output/"report.json")),sort_keys=True))

if __name__=="__main__":main()

