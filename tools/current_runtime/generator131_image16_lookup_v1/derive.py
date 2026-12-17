#!/usr/bin/env python3
"""Make explicit, reversible driver adaptations for the new actual HIA linker.

All original entry59/dispatcher37 programs remain under the existing source
preparation's complete inverses. This changes the linker content pin and the
fresh production tree selected by the driver; no case or deadline is changed.
"""
import argparse
import hashlib
import json
from pathlib import Path

PINS={
 "prepare_entry96.py":(9915,"592cf07bb95bfd6118b73ab2770df44c8be59e1221115fd847bf8c7615961586"),
 "run_entry96.py":(15368,"a1ef3ec5a47de267cff397c048579b24bc70c396a1fb6a66af334e52b0910615"),
}
OLD_LINKER="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"
NEW_LINKER="02efd32107e97dd327af1e46a16f672adbe717ea81406cbfe6574adca62eae33"


def need(ok,why):
    if not ok:raise ValueError(why)
def identity(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def replacements(name):
    if name=="run_entry96.py":
        return [("select separately linked production tree",
          "actual_args=types.SimpleNamespace(build_directory=cold/'native',stack_build=prepared/'stack-build')",
          "actual_args=types.SimpleNamespace(build_directory=Path(prep['production_cold'])/'native',stack_build=prepared/'stack-build')")]
    block="""    bind(args.cold/'native/toolchain/stack-linker-session','"""+OLD_LINKER+"""')
    production=abi.audit(args.production_cold)
    need(production['native']==base['native'] and production['source']==base['source']
         and production['objects_count']==54 and production['relocations_recomputed']==25737,
         'entire new production image and unchanged complete source/object/relocation binding')
    save(output/'production-entry-abi.json',production)
    for path,row in production['inputs_before'].items():bind(path,row['sha256'])
    new_build=json.loads(bind(args.production_cold/'native/build.json'))
    new_link=json.loads(bind(args.production_cold/'production-link.json'))
    need(new_build['schema']=='heptatorch.generator131-image16.new-link-record.v1'
         and new_build['status']=='PASS_NEW_54_OBJECT_LINK_ONLY'
         and new_build['linker_sha256']==LINKER and new_build['native_sha256']==IMAGE
         and new_build['actual_compile_processes']==0 and new_build['reused_original_objects']==54
         and new_build['actual_native_link_processes']==1
         and new_build['complete_cold_build_qualified'] is False,
         'explicit one new link of the original objects, no cold-build qualification transfer')
    need(new_link['status']=='PASS_NEW_FIXED2831_LINK_AND_COMPLETE_ENTRY_ABI'
         and new_link['all_original_inputs_unchanged']
         and new_link['actual_native_link_processes']==1
         and len(new_link['processes'])==1,'complete real new production link record')
    process=new_link['processes'][0]
    need(process['started'] and process['actual_executable_observed']
         and process['tool']['sha256']==LINKER and process['exit_code']==0
         and not process['timed_out'] and process['stdout_EOF'] and process['stderr_EOF']
         and process['stdout']['sha256']==IMAGE and process['stderr']['bytes']==0
         and process['deadline_seconds']==30 and process['elapsed_seconds']<=30,
         'real exact production output under the original deadline')
    bind(args.production_cold/'native/toolchain/stack-linker-session',LINKER)"""
    return [
      ("new independently built HIA tool identity","LINKER='"+OLD_LINKER+"'","LINKER='"+NEW_LINKER+"'"),
      ("explicit new production tree argument",
       "['original-source','cold','stack-build','runtime-linker','legacy-linker','abi-reader','profiles','output']",
       "['original-source','cold','production-cold','stack-build','runtime-linker','legacy-linker','abi-reader','profiles','output']"),
      ("join original cold and whole separately linked image",
       "    bind(args.cold/'native/toolchain/stack-linker-session',LINKER)",block),
      ("record separately linked tree without replacing the original cold",
       "cold=str(args.cold.resolve()),abi_reader=str(args.abi_reader.resolve()),profiles=str(args.profiles.resolve()),",
       "cold=str(args.cold.resolve()),production_cold=str(args.production_cold.resolve()),\n        abi_reader=str(args.abi_reader.resolve()),profiles=str(args.profiles.resolve()),"),
    ]


def transform(name,parent):
    pin=PINS[name];need((len(parent),identity(parent)["sha256"])==pin,"complete original driver")
    source=parent;rows=[]
    for label,before,after in replacements(name):
        a,b=before.encode(),after.encode()
        need(source.count(a)==1 and b not in source,"one exact driver adaptation: "+label)
        source=source.replace(a,b,1)
        rows.append(dict(purpose=label,before=before,after=after))
    inverse=source
    for row in reversed(rows):
        a,b=row["before"].encode(),row["after"].encode()
        need(inverse.count(b)==1,"one exact inverse adaptation")
        inverse=inverse.replace(b,a,1)
    need(inverse==parent,"entire driver byte inverse")
    compile(source,name,"exec",dont_inherit=True,optimize=0)
    proof=dict(parent=identity(parent),source=identity(source),changes=rows,complete_byte_inverse=True,
        original_case_population=dict(entry59=59,dispatcher37=37,original_native_processes=110),
        original_native_deadline_seconds=30,original_supervisor_deadline_seconds=900,
        all_original_case_programs_kept=True,whole_original_owner_predicates_kept=True,
        historical_cold_qualification_transferred=False,native_executed=False)
    return source,proof


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--parents",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    a=p.parse_args();a.output.mkdir(parents=True,exist_ok=False)
    result=dict(schema="heptatorch.generator131-image16.lookup-driver-derivation.v1",drivers={})
    for name in PINS:
        parent=(a.parents/name).read_bytes();source,proof=transform(name,parent)
        (a.output/name).write_bytes(source)
        need((a.parents/name).read_bytes()==parent and (a.output/name).read_bytes()==source,
             "complete original and new driver readback")
        result["drivers"][name]=proof
    raw=(json.dumps(result,indent=2,sort_keys=True)+"\n").encode()
    (a.output/"driver-derivation.json").write_bytes(raw)
    print(json.dumps({k:v["source"] for k,v in result["drivers"].items()},sort_keys=True))


if __name__=="__main__":main()
