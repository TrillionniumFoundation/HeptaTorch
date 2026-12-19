#!/usr/bin/env python3
"""Check the complete focused F64-parameter patch without claiming whole-runtime admission."""
import argparse,base64,hashlib,importlib.util,json,re,stat,sys,zlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT={"bytes":11900931,"sha256":"3148c7516dbb3e3253f522e232b117a132fd3f8d9c1b61f073eca9b421897fdc"}
SNAPSHOT={"bytes":1136564,"sha256":"fb9e4c337532f265e98c40a27bf81713edebcc5b49d96f45d2256f32573cf79f"}
IDENTITY=("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns")
def need(value,message):
    if not value:raise ValueError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def encode(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def read(path):
    path=Path(path);before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1 and not path.is_symlink(),"ordinary complete input")
    raw=path.read_bytes();after=path.lstat()
    need(len(raw)==before.st_size and all(getattr(before,k)==getattr(after,k) for k in IDENTITY),"stable complete input")
    return raw
def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def decode_snapshot(raw,wanted):
    need(raw.endswith(b"\n") and raw.count(b"\n")==1,"one canonical complete base64 record")
    compressed=base64.b64decode(raw[:-1],validate=True)
    need(pin(compressed)==wanted,"whole original snapshot gzip")
    decoder=zlib.decompressobj(31);body=decoder.decompress(compressed)+decoder.flush()
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and pin(body)==SNAPSHOT,"complete original snapshot gzip CRC/EOF and raw identity")
    snapshot=json.loads(body)
    need(snapshot["source"]==PARENT and snapshot["function_count"]==3700 and len(snapshot["whole_function_index"])==3700,"complete exact parent function census")
    need(len(snapshot["selected_functions"])==76,"all original selected current functions retained")
    for name,text in snapshot["selected_functions"].items():
        need(pin(text.encode())==snapshot["whole_function_index"][name],"entire original selected function "+name)
    return body,snapshot
def signature(body):
    m=re.match(r"^fn (\w+)\(([^)]*)\) -> \(([^)]*)\) effects\(([^)]*)\) entry\((\w+)\)\n",body)
    need(m is not None,"complete current defined function signature")
    return dict(name=m[1],parameters=tuple(x.split(":")[1] for x in m[2].split(",") if x),
                results=tuple(x for x in m[3].split(",") if x),effects=set(x for x in m[4].split(",") if x))
def direct_abi(current,dependencies):
    bodies={**dependencies,**current};signatures={n:signature(b) for n,b in bodies.items()};count=0;targets=set()
    for name,body in current.items():
        caller=signatures[name]
        declarations=re.findall(r"\b([A-Za-z_]\w*):(u8|u16|u32|u64|i8|i16|i32|i64|bool|readbuf|mutbuf|buffer|chain|unit)\b",body)
        kinds={}
        for variable,kind in declarations:
            need(variable not in kinds or kinds[variable]==kind,"consistent complete SSA type")
            kinds[variable]=kind
        calls=list(re.finditer(r'^  ([A-Za-z_]\w*):(\w+) = call\(([^)]*)\) \{"function":"(\w+)"\}$',body,re.M))
        need(len(calls)==body.count(" = call("),"every direct call has the admitted single-result spelling")
        for m in calls:
            args=tuple(x for x in m[3].split(",") if x);callee=m[4]
            need(callee in signatures,"complete actual callee body required: "+callee)
            target=signatures[callee]
            need(tuple(kinds.get(x) for x in args)==target["parameters"],"complete direct call parameter types: "+name+" -> "+callee)
            need((m[2],)==target["results"] and target["effects"]<=caller["effects"],"complete result and effects: "+name+" -> "+callee)
            count+=1;targets.add(callee)
    return dict(complete_direct_call_sites=count,complete_current_callee_bodies=len(targets),actual_targets=sorted(targets))
def verify(root=HERE):
    root=Path(root).resolve(strict=True);lock_raw=read(root/"source-lock.json");lock=json.loads(lock_raw)
    captured={"source-lock.json":lock_raw}
    for name,want in lock["files"].items():
        p=Path(name);need(not p.is_absolute() and ".." not in p.parts and p.as_posix()==name,"canonical complete package member")
        raw=read(root/name);need(pin(raw)==want,"whole locked source "+name);captured[name]=raw
    population=list(root.rglob("*"))
    need(not any(p.is_symlink() for p in population) and {p.relative_to(root).as_posix() for p in population if p.is_file()}==set(captured),"complete focused source population")
    need(all(stat.S_IMODE((root/name).stat().st_mode)==0o644 for name in captured),"all source modes0644")
    components=json.loads(captured["component-lock.json"])
    raw,snapshot=decode_snapshot(captured["parent-snapshot.json.gz.b64"],components["parent_snapshot_gzip"])
    need(components["parent"]==PARENT and components["parent_snapshot"]==SNAPSHOT,"complete current parent provenance")
    index=snapshot["whole_function_index"]
    D=module(root/"derive.py","adam_f64_focused_deriver")
    expected,report=D.produce(root/"original",raw)
    need(set(expected)==set(components["generated_files"]),"all focused output files reproduced")
    for name,text in expected.items():need(captured["generated/"+name]==text.encode(),"entire focused output reproduced "+name)
    helpers,changes,derivations,originals=D.generate(root/"original",index)
    need(set(originals)==set(p.stem for p in (root/"original").iterdir()),"exact twelve whole original functions")
    dependencies={}
    for p in (root/"dependencies").iterdir():
        need(p.suffix==".hepta","declared complete dependency function")
        text=captured["dependencies/"+p.name].decode()
        need(pin(text.encode())==index[p.stem],"whole current actual dependency "+p.stem);dependencies[p.stem]=text
    current={**changes,**helpers}
    S=module(root/"checkers/basis-source-checker.py","adam_f64_original_block_checker")
    A=module(root/"checkers/basis-ssa-slot-checker.py","adam_f64_original_SSA_checker")
    B=module(root/"checkers/basis-dense-builder.py","adam_f64_original_dense_parser")
    slots={}
    for name,body in current.items():
        S.check_function(name,body.encode());slots[name]=A.highest_slot(body.encode());need(slots[name]<=2047,"unchanged original highest SSA slot bound")
    calls=direct_abi(current,dependencies)
    exports="exports("+",".join(current)+")\n"
    imports=[]
    for name in sorted(set(calls["actual_targets"])-set(current)):
        body=dependencies[name];header=body.split("\n",1)[0]
        imports.append(re.sub(r"entry\(\w+\)$","external()",header)+"\n")
    unit=("hia-asm.v1 hepta.hia.program.v8 adam_parameter_f64_focused_unit\n"+exports+"".join(imports)+"".join(current.values())).encode()
    parsed=B.parse_source(unit,unit=True)
    need(captured["focused-unit.hepta"]==unit and parsed["functions"]==16,"entire focused module and original per-unit envelope")
    need(set(changes)==set(components["changed_functions"]) and set(helpers)==set(components["new_functions"]),"exact additive scope")
    need(changes["owned_adam_fill_group"].replace('"function":"owned_rmsprop_real_rankn_public"','"function":"owned_rankn_adam_public"')==originals["owned_adam_fill_group"],"the sole group change is the approved admission callee")
    need(not {"owned_adam_config","owned_adam_word","owned_adam_create","owned_adam_group_payload","owned_adam_element","owned_amsgrad_element4"}&set(changes),"complete original wire/config and F32 arithmetic remain outside patch")
    controls=[]
    def refuse(name,callback):
        try:callback()
        except (ValueError,AssertionError,KeyError) as error:controls.append(dict(name=name,status="REJECTED",error=str(error)))
        else:raise ValueError("corrupted focused source accepted: "+name)
    def exact(name,text):
        need(text==current[name],"entire intended candidate body")
    refuse("restored_F32_only_group_admission",lambda:exact("owned_adam_fill_group",originals["owned_adam_fill_group"]))
    refuse("missing_F64_option_widening",lambda:exact("adam_f64_element",helpers["adam_f64_element"].replace('  v28:u64 = call(v28_carrier32) {"function":"widen32"}\n',"",1)))
    bad=helpers["adam_f64_lerp_layout"].replace("call(start_value,end_value,weight,lane)","call(start_value,end_value,weight)",1)
    refuse("wrong_actual_direct_callee_arity",lambda:direct_abi({**current,"adam_f64_lerp_layout":bad},dependencies))
    duplicate=helpers["adam_f64_less"].replace("  aa:u64 = bit.and(a,mask)","  zero:u64 = const() {\"value\":0}\n  aa:u64 = bit.and(a,mask)",1)
    refuse("duplicate_native_SSA_definition",lambda:S.check_function("adam_f64_less",duplicate.encode()))
    refuse("duplicate_complete_unit_body",lambda:B.parse_source(unit+helpers["adam_f64_less"].encode(),unit=True))
    for name,want in captured.items():
        need(read(root/name)==want and stat.S_IMODE((root/name).stat().st_mode)==0o644,"all focused input bytes and modes unchanged")
    return dict(schema="heptatorch.adam-true-f64-parameter.focused-source.v1",status="PASS_FOCUSED_SOURCE_ONLY",
        parent=PARENT,parent_snapshot=SNAPSHOT,parent_whole_function_index_count=3700,parent_selected_functions_retained=76,
        changed_functions=sorted(changes),added_functions=sorted(helpers),whole_original_function_inverses=len(derivations),
        every_focused_output_reproduced_byte_for_byte=True,source_derivation=report,
        current_dependency_functions={n:pin(b.encode()) for n,b in sorted(dependencies.items())},
        direct_call_ABI=calls,focused_unit=pin(unit),original_unit_limits_preserved=True,
        focused_unit_counts={k:parsed[k] for k in ("functions","blocks","instructions")},
        highest_SSA_slot=max(slots.values()),highest_SSA_slot_by_function=slots,original_SSA_ceiling=2047,
        negative_controls=controls,inputs={n:pin(b) for n,b in sorted(captured.items())},
        all_inputs_unchanged=True,all_source_modes_0644=True,whole_aggregate_reconstructed=False,
        inherited_seventeen_whole_source_gates_reexecuted=False,native_compilation_executed=False,
        numerical_qualification_transferred=False,true_F64_parameter_native_qualified=False,
        full_precision_hyperparameter_qualified=False,whole_PyTorch_rewrite_complete=False)
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"use Python -I -S -B")
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument("--output",type=Path,required=True);a=p.parse_args()
    report=verify()
    with a.output.open("xb") as f:f.write(encode(report))
    a.output.chmod(0o644)
    print(json.dumps({k:report[k] for k in ("status","changed_functions","added_functions","highest_SSA_slot","native_compilation_executed")}),flush=True)
if __name__=="__main__":main()
