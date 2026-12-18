"""Compose all twelve original dispatcher source domains on one final image."""
import argparse
import hashlib
import json
from pathlib import Path
import stat
import sys
import types

HERE=Path(__file__).resolve().parent
SOURCE="8c029f6c60b42868399a68e35f25742d3d593ad6635427e83d4c4cb6b65bb84f"
CANONICAL="aab2e736ff0ef4a282ff73fb1a69a95d2ceeea5260bbdada0af5b30cc16dcd3c"
INPUTS="2d9f54ee9150b2a3614c9a3a1d4df6dacd416bc9f47394ad0d8cb0efce8c7d64"
def need(ok,message):
    if not ok:raise ValueError("final3485 command domains: "+message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def identity(raw):return dict(bytes=len(raw),sha256=sha(raw))
def encoded(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def configuration():
    raw=(HERE/"inputs.json").read_bytes()
    need(sha(raw)==INPUTS,"whole fixed dependency manifest")
    data=json.loads(raw)
    need(data["schema"]=="heptatorch.final3485.command-domain-inputs.v1" and len(data["files"])==20,
        "entire twenty-dependency population")
    for name,expected in data["files"].items():
        path=Path(name)
        need(not path.is_absolute() and ".." not in path.parts,"declared local dependency")
        need(identity((HERE/path).read_bytes())==expected,"whole frozen dependency: "+name)
    return data
def source_paths():
    config=configuration()
    return [Path(__file__).resolve(),HERE/"inputs.json",*[HERE/n for n in config["files"]]]
def load(relative,config):
    path=HERE/relative;raw=path.read_bytes()
    need(identity(raw)==config["files"][relative],"exact frozen producer before load")
    name="_final3485_"+relative.replace("/","_").replace("-","_").replace(".","_")
    module=types.ModuleType(name);module.__file__=str(path);sys.modules[name]=module
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    need(path.read_bytes()==raw,"whole producer unchanged through load")
    return module
def readers():
    config=configuration()
    return dict(original=load("deps/original/basis-command_dispatch.py",config),
        basis=load("deps/original/command_routes_basis.py",config),
        guard=load("deps/original/bounded_guard.py",config),
        binary=load("deps/binary/binary_domain.py",config),
        publication=load("deps/publication/publication_domain.py",config),
        argument=load("deps/argument/argument_domain.py",config))
def prove(source,canonical):
    need(identity(source)==dict(bytes=11582508,sha256=SOURCE)
         and identity(canonical)==dict(bytes=2664217,sha256=CANONICAL),"both entire fixed source images")
    r=readers();original,basis,guard=r["original"],r["basis"],r["guard"]
    actual,old=original.functions(source),original.functions(canonical)
    need(len(actual)==3485 and len(old)==800,"complete actual and original function populations")
    for name in ("getr","getw","object_address","dptr","so_uget","tensor_dtype","frame_valid"):
        need(actual[name]==old[name],"entire unchanged original primitive: "+name)
    domains={
        "retained_whole_body_inverses":r["publication"].retained_bodies(actual,old,basis),
        "actual_outer_command_prefixes":original.command_prefixes(actual,guard),
        "actual_family_tail":original.command_family_suffix(actual,guard,basis),
        "actual_frame_family_induction":original.frame_family_induction(actual,old,guard,basis),
        "actual_entry":original.entry_protocol(actual,old,basis),
        "actual_lookup_original_domain":original.lookup_domains(actual,old,guard),
        "actual_command_argument":r["argument"].command_argument_domain(actual,old,basis),
        "original_actual_predicate_delegations":basis.predicate_routes(actual),
        "original_actual_to_command_delegations":basis.to_command_routes(actual["to_command"],old["to_command"]),
        "original_actual_logical_dispatch":basis.logical_previous_route(actual,old),
        "original_actual_owner_offset":basis.original_owner_offset_path(actual,old),
        "original_actual_resource_binary":r["binary"].prove_bodies(actual,old,basis,guard),
    }
    need(len(domains)==12,"all twelve original domain entries")
    return dict(schema="heptatorch.final3485.complete-original-command-domain.v1",
        status="PASS_TWELVE_CONDITIONAL_ORIGINAL_COMMAND_SOURCE_DOMAINS",
        actual_source=identity(source),canonical_source=identity(canonical),
        actual_functions=3485,canonical_functions=800,complete_domains=len(domains),domains=domains,
        whole_original_33843_byte_dispatcher_and_basis_unchanged=True,
        nine_unchanged_original_predicates_reexecuted=True,
        publication_argument_and_binary_actual_root_proofs_composed=True,
        original_opcode_interval=[0,119],original_dtypes=[0,1,2,3],original_rank_interval=[0,4],
        original_public_counts=[0,1],original_frame_families=[0,217,220],
        original_live_Owner_memory_and_request_domain_conditions_remain_required=True,
        native_executed=False,Torch_executed=False,compiler_executed=False,
        original33_source_gates_passed=False,full_original35_qualified=False,
        numerical_qualification_transferred=False,whole_pytorch_rewrite_complete=False)
def snapshot(path):
    path=Path(path);before=path.lstat()
    need(path.is_absolute() and path.resolve(strict=True)==path,"canonical physical input path")
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"one regular input file")
    raw=path.read_bytes();after=path.lstat()
    fields=("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")
    need(all(getattr(before,k)==getattr(after,k) for k in fields),"stable entire input read")
    return dict(path=str(path),**identity(raw),physical={k:getattr(after,k) for k in fields})
def main():
    p=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    p.add_argument("--source",type=Path,required=True)
    p.add_argument("--canonical",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
        and sys.implementation.name=="cpython" and sys.version_info[:2]==(3,12),"isolated asserted CPython3.12")
    need(not args.output.exists(),"new complete result directory")
    paths=[args.source,args.canonical,*source_paths()]
    before={str(q):snapshot(q) for q in paths}
    need(len(before)==24 and len({(r["physical"]["st_dev"],r["physical"]["st_ino"])
         for r in before.values()})==24,"all twenty-four distinct physical input files")
    report=prove(args.source.read_bytes(),args.canonical.read_bytes())
    after={str(q):snapshot(q) for q in paths}
    need(before==after,"all entire source and reader inputs unchanged")
    report.update(whole_inputs_before=before,whole_inputs_after=after,all_inputs_unchanged=True,
        interpreter=dict(path=sys.executable,version=sys.version))
    args.output.mkdir(parents=True,exist_ok=False)
    target=args.output/"report.json"
    with target.open("xb") as stream:stream.write(encoded(report))
    readback=target.read_bytes()
    need(readback==encoded(report),"complete written report bytes")
    need(isinstance(json.loads(readback),dict),"complete report JSON parses")
    print(json.dumps(dict(status=report["status"],complete_domains=12,
        report=snapshot(target)),sort_keys=True))
if __name__=="__main__":main()
