#!/usr/bin/env python3
"""Read fixed original35 source and record exact current3368 entry mismatches only."""
import argparse,ast,hashlib,json,re
from pathlib import Path
def sha(raw): return hashlib.sha256(raw).hexdigest()
def need(x,message):
    if not x: raise ValueError(message)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--sources",type=Path,required=True)
    p.add_argument("--command",type=Path,required=True)
    p.add_argument("--cold-contract",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args()
    sources=json.loads(a.sources.read_bytes())
    pins={
      "successor/profile.py":(13603,"6f29b2e1b1764748808d56d115bdda10782aff5040343f006468ae23f8d1cc55"),
      "successor/prepare_execution.py":(29220,"6fcb3108c6176d491d6461e403ca7e23b65091de8be921fd725ac05a51159dd1"),
      "successor/run_original35_python312.py":(14146,"f72814fa7887521bcf0567d14cd2c0a862a6f38e11bc63766206720088956bb1"),
      "successor/run_original35_scoped.py":(13974,"8abe2f2e7bc1fc03dee634128d2a8a3bad754758ce9270521f1ddb7303a398d1"),
      "successor/frozen-inputs.json":(3038,"352ed86b0ce08eb9c7cd3cd433d8222ac382c292397c59a72c35e89e892c15bd"),
      "canonical3335/prepare_inputs.py":(19840,"2f280e811c178dbab65097bf5f00539e146255e145d2731eb51cce058b020a67"),
      "canonical3335/README.md":(1957,"daec004365f42f7bd3d1f683c62dede62c1fdb2ca566b52b309000459c6cb4fa")}
    need(set(sources)==set(pins),"every complete declared source")
    for name,(size,digest) in pins.items():
        raw=sources[name].encode()
        need((len(raw),sha(raw))==(size,digest),"whole source "+name)
    full=sources["successor/run_original35_python312.py"]
    tree=ast.parse(full)
    groups=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(x,ast.Name) and x.id=="GROUPS" for x in n.targets))
    need(len(groups)==35 and sum(n for _,n in groups)==16365,"original35 complete population")
    guard='    need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12),\n         "CPython 3.12 is required for the frozen AST identities and Half input corpus")\n'
    need(full.count(guard)==1 and full.replace(guard,"",1)==sources["successor/run_original35_scoped.py"],"whole CPython runner inverse to scoped runner")
    command=a.command.read_bytes()
    need((len(command),sha(command))==(909,"cf9a9d7fa7a19c030b958a5a0790c58be61efb1f958101153a927504d2af2ce9"),"entire actual high command")
    hooks=re.findall(rb'v494:u64 = call\(v467,v469,v470,v474,v475\) \{"function":"([A-Za-z_][A-Za-z_0-9]*)"\}',command)
    need(not hooks,"old public unary hook does not match the complete ScalarType wrapper")
    prepare=sources["successor/prepare_execution.py"]
    need("hooks = re.findall" in prepare and 'current_bodies["command"]' in prepare and "len(hooks) == 1" in prepare,"old preparation still has its exact public-command hook")
    cold_raw=a.cold_contract.read_bytes()
    need(sha(cold_raw)=="6df3a9c07e25d1c2a09bed84b3ed744c67f9a56dbcdc6a872f681e9f63a5eb6f","complete fixed actual3368 cold contract")
    cold=json.loads(cold_raw);old=json.loads(sources["successor/frozen-inputs.json"])
    current=cold["builder_contract"]["builder_pins"]
    owner=current["tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta"]
    partition=current["tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py"]
    need(owner["sha256"]!=old["tools/current_runtime/source/units/owners.hepta"],"distinct complete Owner identities")
    need(partition["sha256"]!=old["tools/current_runtime/partition.py"],"distinct complete partition implementations")
    result=dict(schema="heptatorch.original35-3368.entry-static-check.v2",status="PASS_STATIC_MAPPING_ONLY",
      inputs={str(path):dict(bytes=path.stat().st_size,sha256=sha(path.read_bytes())) for path in (a.sources,a.command,a.cold_contract)},
      complete_source_pins={name:dict(bytes=size,sha256=digest) for name,(size,digest) in pins.items()},
      groups=groups,groups_count=35,cases=16365,mandatory_F64_cases=1124,mandatory_F64_sessions=1175,
      python312_runner_whole_inverse_to_scoped=True,public_command_legacy_hook_matches=len(hooks),
      old_required_hook_matches=1,current_command=dict(bytes=len(command),sha256=sha(command)),
      original800_owner_sha256=old["tools/current_runtime/source/units/owners.hepta"],current_owner=owner,
      original_partition_sha256=old["tools/current_runtime/partition.py"],current_partition=partition,
      original33_source_gate_executed=False,whole_build_or_source_admission_executed=False,
      native_executed=False,Torch_executed=False,numerical_qualification_transferred=False)
    need(not a.output.exists(),"fresh static audit output")
    a.output.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
    print(json.dumps(dict(status=result["status"],groups=35,cases=16365,legacy_hook_matches=len(hooks),cold_mismatches=2),sort_keys=True))
if __name__=="__main__":main()

