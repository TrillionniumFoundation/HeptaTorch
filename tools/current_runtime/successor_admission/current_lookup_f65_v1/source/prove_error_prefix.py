"""Explicit clean-prefix implication; complements the frozen main proof."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import types

def sha(raw):
    return hashlib.sha256(raw).hexdigest()
def need(value, message):
    if not value:
        raise ValueError("lookup error-prefix supplement: " + message)
def main():
    p=argparse.ArgumentParser(allow_abbrev=False)
    p.add_argument("--inputs",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    args=p.parse_args()
    out=args.output.absolute()
    out.mkdir(parents=True,exist_ok=False)
    inputs=args.inputs.resolve()
    originals={}
    records={}
    def physical(path):
        s=path.lstat()
        need(stat.S_ISREG(s.st_mode) and s.st_nlink==1,"complete regular input")
        return [s.st_dev,s.st_ino,s.st_mode,s.st_nlink,s.st_size,s.st_mtime_ns,s.st_ctime_ns]
    def bind(path,pin=None):
        path=Path(path).absolute()
        identity=physical(path)
        raw=path.read_bytes()
        need(identity==physical(path),"stable full read")
        need(pin is None or sha(raw)==pin,"exact input pin")
        key=str(path)
        if key in originals:
            need(originals[key]==raw and records[key]["physical"]==identity,"unchanged full input")
        else:
            originals[key]=raw
            records[key]=dict(bytes=len(raw),sha256=sha(raw),physical=identity)
        return raw
    def save(name,value):
        with (out/name).open("x") as f:
            json.dump(value,f,indent=2,sort_keys=True);f.write("\n");f.flush();os.fsync(f.fileno())
    bind(Path(__file__).resolve())
    for path in sorted(inputs.rglob("*")):
        if path.is_file():bind(path)
    api=types.ModuleType("frozen_lookup_prefix_api")
    api.__file__=str(inputs/"basis/api.py")
    exec(compile(bind(Path(api.__file__)),api.__file__,"exec",dont_inherit=True,optimize=0),api.__dict__)
    M,C,G,contents=api.load(bind)
    raw=bind(inputs/"source-current.hepta",
        "f65b71ebf815c7597bf733483febae06db71526a4d674e25ecbf478ce2e20903")
    bodies=C.functions(raw)
    need(len(bodies)==3752,"complete current function denominator")
    name="rankn_previous_public_node"
    def witness(subject):
        state=G.Symbol("same-state")
        handle=G.Symbol("arbitrary-handle")
        existing=G.Symbol("existing-error",minimum=1,maximum=G.U64_MAX)
        reads=[]
        def getw(values):
            need(values==(state,0),"only the initial error word read")
            reads.append(values)
            return existing
        vm=G.GuardVM(subject,inline={name},readers={"getw":getw})
        need(vm.run(name,(state,handle))==0,"all nonzero error states return zero")
        need(reads==[(state,0)] and [r["function"] for r in vm.calls]==["getw"],
             "no resolver/owner access or write in the whole nonzero-error path")
        return vm.evidence()
    actual=witness(bodies)
    before=b"compare.ne(v3,v2)"
    after=b"compare.eq(v3,v2)"
    need(bodies[name].count(before)==1,"one exact prefix-control anchor")
    mutated=dict(bodies)
    mutated[name]=bodies[name].replace(before,after,1)
    try:
        witness(mutated)
    except ValueError as error:
        negative=dict(outcome="REJECTED",exception=type(error).__name__,message=str(error),
            complete_mutated_body=mutated[name].decode(),sha256=sha(mutated[name]),
            before=before.decode(),after=after.decode())
    else:
        raise ValueError("reversed clean-error prefix was accepted")
    proof=dict(status="PASS_NONZERO_ALIAS_RETURN_REQUIRES_CLEAN_ERROR_PREFIX",
        source_sha256=sha(raw),source_functions=3752,alias_sha256=sha(bodies[name]),
        full_nonzero_error_interval=[1,G.U64_MAX],whole_actual_path=actual,
        contrapositive="For a normal nonzero alias return, the initial error word was zero.",
        primitive_read_frame_is_main_proof_dependency=True,
        no_interleaved_memory_mutation_required=True,
        control=negative,native_executed=False,Torch_executed=False,
        source33_qualified=False,owner_geometry_complete=False,
        population_provenance_complete=False,default_promoted=False)
    save("proof.json",proof)
    for name in list(originals):bind(Path(name))
    save("complete-input-identities.json",dict(files=records,input_count=len(records),
        full_bytes_and_physical_identities_unchanged=True))
    result=dict(status=proof["status"],proof=dict(bytes=(out/"proof.json").stat().st_size,
        sha256=sha((out/"proof.json").read_bytes())),input_count=len(records),
        negative_controls=1,source33_qualified=False)
    save("report.json",result)
    print(json.dumps(result,sort_keys=True),flush=True)
if __name__=="__main__":main()
