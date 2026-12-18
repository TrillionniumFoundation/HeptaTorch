"""Separate the legacy97 F64 refusal from the explicit F64 AD factory.

This producer only constructs and checks source. It does not build or execute
native code, run Torch, transfer qualification, or select a default profile.
"""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import stat

HERE = Path(__file__).resolve().parent
PARENT = {"bytes":11523263,"sha256":"e8910472b0e8d32a9881ddd00184fcbb93196810ffcd6bb592bcb814c4c8a921"}
HEADER = b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
OPCODE = 60029
BASIS = {
    "basis-source-checker.py":{"bytes":9493,"sha256":"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"},
    "basis-dense-parser.py":{"bytes":18770,"sha256":"46cd0f9365409c04cec2d79c4154183febd50e386aa47b72d9db607050d1bb71"},
    "basis-call-checker.py":{"bytes":12760,"sha256":"2467cc360b9178e007b9929939b05657cc16ac5bb6a3c15efa0c56d9c812aa51"},
    "basis-ssa-slot-checker.py":{"bytes":3762,"sha256":"512b3ae595821ba00ad3229407495352390ae18e96e29189baa057a95fdedae7"},
}
PREFIX = "f64factory60029_"
F64_GUARD = (
    b'  f64ad_four:u64 = const() {"value":4}\n'
    b'  f64ad_non_f64:bool = compare.ne(v110,f64ad_four)\n'
    b'  f64ad_non_float:bool = bool.and(v119,f64ad_non_f64)\n'
)
HALF_PARENT = b"  halfad_not_float1:bool = bool.and(f64ad_non_float,halfad_not_half)\n"
HALF_LEGACY = b"  halfad_not_float1:bool = bool.and(v119,halfad_not_half)\n"
STRICT_GUARD = (
    b'  f64factory_dtype:u64 = const() {"value":4}\n'
    b'  f64factory_requires:u64 = const() {"value":1}\n'
    b'  f64factory_bad_dtype:bool = compare.ne(v110,f64factory_dtype)\n'
    b'  f64factory_bad_requires:bool = compare.ne(v115,f64factory_requires)\n'
    b'  f64factory_bad:bool = bool.or(f64factory_bad_dtype,f64factory_bad_requires)\n'
    b'  branch f64factory_bad b13(v108,v109) b14(v108,v109,v110,v111,v112,v113,v114,v115)\n'
)
COMMAND = b"""fn command(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64) -> (u64) effects(read,write,trap) entry(start)
block start(r:readbuf,o:mutbuf,s:mutbuf,rec:u64,at:u64,floor:u64)
  opcode:u64 = call(r,rec) {"function":"getr"}
  factory_opcode:u64 = const() {"value":60029}
  selected:bool = compare.eq(opcode,factory_opcode)
  branch selected factory(r,o,s,rec,at,floor) previous(r,o,s,rec,at,floor)
block factory(fr:readbuf,fo:mutbuf,fs:mutbuf,frec:u64,fat:u64,ffloor:u64)
  factory_result:u64 = call(fr,fo,fs,fs,frec,fat,ffloor) {"function":"f64factory60029_typed_command"}
  ret(factory_result)
block previous(pr:readbuf,po:mutbuf,ps:mutbuf,prec:u64,pat:u64,pfloor:u64)
  previous_result:u64 = call(pr,po,ps,prec,pat,pfloor) {"function":"f64factory60029_previous_command"}
  ret(previous_result)
end
"""

def need(value, message):
    if not value:
        raise ValueError("F64 explicit factory source: " + str(message))

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def encoded(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def read(path):
    path=Path(path)
    a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),"regular complete input: "+str(path))
    raw=path.read_bytes()
    z=path.lstat()
    need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")),"stable input")
    need(len(raw)==a.st_size,"entire input")
    return raw

def functions(raw):
    need(type(raw) is bytes and raw.startswith(HEADER),"complete aggregate header")
    at=len(HEADER);result={}
    for match in re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n.*?^end\n",raw,re.M|re.S):
        name=match[1].decode()
        need(match.start()==at and name not in result,"all top-level bytes and unique names")
        result[name]=match[0];at=match.end()
    need(at==len(raw) and HEADER+b"".join(result.values())==raw,"whole aggregate reconstruction")
    return result

def once(raw, old, new, label):
    need(raw.count(old)==1,"one exact edit: "+label)
    at=raw.index(old)
    result=raw[:at]+new+raw[at+len(old):]
    need(result[:at]+old+result[at+len(new):]==raw,"whole local inverse: "+label)
    return result,dict(label=label,offset=at,old=old.decode(),new=new.decode())

def rename(raw, old, new):
    return once(raw,("fn "+old+"(").encode(),("fn "+new+"(").encode(),"function header "+old+" -> "+new)

def inverse_edits(raw, edits):
    for row in reversed(edits):
        at=row["offset"];old=row["old"].encode();new=row["new"].encode()
        need(raw[at:at+len(new)]==new,"inverse exact replacement extent")
        raw=raw[:at]+old+raw[at+len(new):]
    return raw

def derive_body(raw, original_name, new_name, replacements=()):
    current,rename_row=rename(raw,original_name,new_name)
    edits=[rename_row]
    for label,old,new in replacements:
        current,row=once(current,old,new,label);edits.append(row)
    need(inverse_edits(current,edits)==raw,"complete named body inverse")
    return current,dict(original_name=original_name,derived_name=new_name,original=pin(raw),derived=pin(current),edits=edits,whole_inverse=True)

def transform(parent):
    need(pin(parent)==PARENT,"exact complete independent e891 parent")
    old=functions(parent);need(len(old)==3478,"entire parent population")
    need(not any(n.startswith(PREFIX) for n in old),"new namespace absent")
    literal=re.compile(rb'const\(\) \{"value":60029\}')
    need(not literal.search(parent),"60029 absent from every complete parent function")
    parser=old["scalar_previous_typed_from_wire"]
    legacy,e0=once(parser,F64_GUARD,b"","remove only three F64 exception rows")
    legacy,e1=once(legacy,HALF_PARENT,HALF_LEGACY,"preserve Half/BF16 guard using original non-F32 test")
    need(inverse_edits(legacy,[e0,e1])==parser,"complete parser inverse")
    replaced={"command":COMMAND,"scalar_previous_typed_from_wire":legacy}
    added={};derivations={}
    def add(name,body,proof):
        need(name not in old and name not in added,"new name no collision")
        added[name]=body;derivations[name]=proof
    for old_name,new_name in [
        ("command",PREFIX+"previous_command"),
        ("scalar_previous_typed_from_wire",PREFIX+"previous_scalar_previous_typed_from_wire")]:
        body,proof=derive_body(old[old_name],old_name,new_name);add(new_name,body,proof)
    start=parser.index(b'block b12(');start=parser.index(b"\n",start)+1
    end=parser.index(b"block b13(",start)
    original_guard=parser[start:end]
    strict,proof=derive_body(parser,"scalar_previous_typed_from_wire",PREFIX+"parser",
        [("strict F64 requires1 domain after unchanged complete header bounds",original_guard,STRICT_GUARD)])
    add(PREFIX+"parser",strict,proof)
    typed,proof=derive_body(old["typed_from_wire"],"typed_from_wire",PREFIX+"from_wire",
        [("preserve original dtype gate and delegate explicit parser",
          b'{"function":"scalar_previous_typed_from_wire"}',
          b'{"function":"f64factory60029_parser"}')])
    add(PREFIX+"from_wire",typed,proof)
    original_command=old["view_previous_typed_command"]
    edits=[
        ("explicit route lower bound",b'  v22:u64 = const() {"value":96}\n',b'  v22:u64 = const() {"value":60029}\n'),
        ("explicit route upper bound",b'  v24:u64 = const() {"value":102}\n',b'  v24:u64 = const() {"value":60029}\n'),
        ("same factory reserved-field selector",b'  v311:u64 = const() {"value":97}\n',b'  v311:u64 = const() {"value":60029}\n'),
        ("same factory operation selector",b'  v397:u64 = const() {"value":97}\n',b'  v397:u64 = const() {"value":60029}\n'),
        ("preserve complete factory parsing call",b'{"function":"typed_from_wire"}',b'{"function":"f64factory60029_from_wire"}'),
    ]
    handler,proof=derive_body(original_command,"view_previous_typed_command",PREFIX+"command",edits)
    add(PREFIX+"command",handler,proof)
    for old_name,new_name,target,new_target in [
        ("scalar_previous_typed_command",PREFIX+"scalar_typed_command",
         "view_previous_typed_command",PREFIX+"command"),
        ("typed_command",PREFIX+"typed_command",
         "scalar_previous_typed_command",PREFIX+"scalar_typed_command")]:
        body,proof=derive_body(old[old_name],old_name,new_name,
            [("preserve full intermediate typed-command wrapper",
              ('{"function":"'+target+'"}').encode(),
              ('{"function":"'+new_target+'"}').encode())])
        add(new_name,body,proof)
    candidate=parent
    for name,body in replaced.items():
        need(candidate.count(old[name])==1,"one full changed old body")
        candidate=candidate.replace(old[name],body,1)
    suffix=b"".join(added.values());candidate+=suffix
    recovered=candidate[:-len(suffix)]
    need(candidate.endswith(suffix),"whole new suffix")
    for name,body in reversed(list(replaced.items())):
        need(recovered.count(body)==1,"one entire inverse replacement")
        recovered=recovered.replace(body,old[name],1)
    need(recovered==parent,"whole e891 parent inverse including order and top-level bytes")
    current=functions(candidate)
    need(len(current)==3485 and list(current)[:3478]==list(old),"exact complete population and original ordering")
    need([n for n in old if current[n]!=old[n]]==[n for n in old if n in replaced],"only two declared functions changed")
    need(all(current[n]==old[n] for n in old if n not in replaced),"all3476 other bodies unchanged")
    aliases={PREFIX+"previous_command":"command",PREFIX+"previous_scalar_previous_typed_from_wire":"scalar_previous_typed_from_wire"}
    for new,original in aliases.items():
        need(added[new].replace(("fn "+new+"(").encode(),("fn "+original+"(").encode(),1)==old[original],"full historical alias")
    proof=dict(schema="heptatorch.f64-factory60029.source-inverse.v1",
        status="PREPARED_FULL_SOURCE_INVERSE_NOT_NATIVE_QUALIFICATION",
        parent=PARENT,source=pin(candidate),functions=3485,changed_functions=list(replaced),
        new_functions=list(added),unchanged_parent_functions=3476,
        whole_parent_inverse=True,original_function_order_preserved=True,top_level_bytes_preserved=True,
        complete_historical_aliases=aliases,parser_inverse=[e0,e1],derived_bodies=derivations,
        old_97_dtype4_requires1_status=5,new_60029_dtype=4,new_60029_requires=1,
        old_97_half_bf16_and_float32_grad_policy_unchanged=True,
        typed_descriptor_whole_body_unchanged=True,rankn147_and_enable202_whole_bodies_unchanged=True,
        existing_command_wrapper_chain_preserved=True,
        full_new_factory_path=["command",PREFIX+"typed_command",PREFIX+"scalar_typed_command",PREFIX+"command",PREFIX+"from_wire",PREFIX+"parser"],
        new_aux_argument_alias_scope="The new60029 handler receives state as unused auxiliary buffer. Complete source controls must prove the entire selected factory path never consumes that fourth buffer.",
        original_native_tests_and_reference_still_required=True,native_executed=False,Torch_executed=False,
        native_built=False,default_runtime_changed=False,qualification_transferred=False)
    return candidate,proof

def source_paths():
    return [Path(__file__).resolve(),*[HERE/name for name in BASIS]]

def module(path, expected, name):
    raw=read(path);need(pin(raw)==expected,"whole fixed checker: "+str(path))
    spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec);spec.loader.exec_module(result)
    need(read(path)==raw,"checker unchanged through import")
    return result

def original_static_gates(parent,candidate):
    snapshots={name:read(HERE/name) for name in BASIS}
    need(all(pin(raw)==BASIS[name] for name,raw in snapshots.items()),"all four original checker inputs")
    checker=module(HERE/"basis-source-checker.py",BASIS["basis-source-checker.py"],"f64factory60029_original_ssa")
    parser=module(HERE/"basis-dense-parser.py",BASIS["basis-dense-parser.py"],"f64factory60029_original_parser")
    calls=module(HERE/"basis-call-checker.py",BASIS["basis-call-checker.py"],"f64factory60029_original_calls")
    slots=module(HERE/"basis-ssa-slot-checker.py",BASIS["basis-ssa-slot-checker.py"],"f64factory60029_original_slots")
    old,current=functions(parent),functions(candidate)
    for name,body in current.items():checker.check_function(name,body)
    parsed=parser.parse_source(candidate)
    need(parsed["functions"]==3485 and parsed["definitions"]==current,"original complete dense parser agrees")
    external=calls.check_calls({n:b.decode() for n,b in old.items()},{n:b.decode() for n,b in current.items()})
    rows=slots.inspect_source(candidate,parser)
    need(len(rows)==3485 and all(r["highest_ssa_slot"]<=slots.LIMIT for r in rows),"original compiler SSA limits")
    need(all(read(HERE/n)==raw for n,raw in snapshots.items()),"all original checkers unchanged")
    return dict(status="PASS_ALL3485_ORIGINAL_SOURCE_SSA_ARITY_DAG_GATES",
                original_checkers=BASIS,functions=3485,all_function_SSA_checked=True,
                native_block_parameter_limit=16,original_call_arity_and_DAG=True,
                external=external,maximum_highest_SSA_slot=max(r["highest_ssa_slot"] for r in rows),
                original_highest_SSA_limit=slots.LIMIT,whole_source=pin(candidate),
                native_or_Torch_executed=False)

def write(path,raw):
    with path.open("xb") as f:f.write(raw)
    path.chmod(0o644);need(read(path)==raw,"whole output readback")

def main():
    need(__debug__,"assertions enabled")
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--parent",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args()
    parent=read(args.parent);own={str(p):read(p) for p in source_paths()}
    candidate,proof=transform(parent)
    gates=original_static_gates(parent,candidate)
    proof.update(status="PASS_F64_FACTORY60029_SOURCE_ONLY",static_gates=gates)
    args.output.mkdir(parents=True,exist_ok=False)
    old,current=functions(parent),functions(candidate)
    delta=b"".join(current[n] for n in proof["changed_functions"]+proof["new_functions"])
    write(args.output/"aggregate.hepta",candidate)
    write(args.output/"complete-delta.hepta",delta)
    write(args.output/"source-admission.json",encoded(proof))
    write(args.output/"source-gates.json",encoded(gates))
    provenance={n:dict(pin(b),callees=sorted(set(x.decode() for x in re.findall(rb'\{"function":"([A-Za-z_][A-Za-z0-9_]*)"\}',b))),parent_unchanged=n in old and old[n]==b) for n,b in current.items()}
    write(args.output/"function-provenance.json",encoded(provenance))
    compressed=gzip.compress(candidate,compresslevel=9,mtime=0)
    need(gzip.decompress(compressed)==candidate,"complete gzip inverse")
    write(args.output/"aggregate.hepta.gz",compressed)
    need(read(args.parent)==parent and all(read(p)==raw for p,raw in own.items()),"all whole physical inputs unchanged")
    print(json.dumps({k:proof[k] for k in ("status","parent","source","functions","changed_functions","new_functions","unchanged_parent_functions")},sort_keys=True),flush=True)

if __name__=="__main__":
    main()
