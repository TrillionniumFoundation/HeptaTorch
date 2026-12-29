#!/usr/bin/env python3
"""Prepare the frozen Module80 HIA successor with complete original source gates."""
import copy, gc, gzip, hashlib, json, os, resource, stat, sys, time, traceback, types
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path, PurePosixPath

BASE = {"bytes":22935,"sha256":"2c09dfcb6810f219cc2f601c61cc36bfee7dedd26a78875dec8ab3f3a74a118e"}
BUILDER = {"bytes":18797,"sha256":"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46"}
COMPOSER = {"bytes":18007,"sha256":"7427830c29584c67b1777fbe84938f3bdd21a68c76c6c1fc83e0b8ee2403aa5d"}
COMPOSER_PRESERVATION = {"bytes":39800,"sha256":"51dadeefd0b6d8dd95d095eb4df84dc1d8c7e1c16ba8307db86a631cfe2c667e"}
PRESERVING_COMPOSER = {"bytes":18573,"sha256":"3cb6dc4ac737a04d158cdf361f5293d532122505a19fa307ac81ad06b42bad26"}
EMPTY_DIAGNOSTIC = {"bytes":117080,"sha256":"48257633172dfb33d55f5883181051882ebe5c642047b873114cd4ea26dfd556"}
PATCH = {"bytes":336073,"sha256":"31f2be96492caac9c450790aebad324620dc187e1e3ce9d9eccae8df7b6fc81e"}
RESOURCE = {"cpu_seconds":60,"timeout_seconds":90,"memory_max_bytes":2147483648}
COUNTS = {"functions":4470,"blocks":44361,"instructions":211340}
SUPPORT_NAMES = ["native_float_empty_byte_offset_live","object_address","owned_rankn_adam_basic","private_hold","rankn_geometry_count","rankn_stride_base","so_f64_empty_offset_live","so_slot_at"]
LIMITS = {"source_bytes":1048576,"object_bytes":1048576,"functions":256,"blocks":2560,
 "blocks_per_function":256,"instructions":8192,"parameters":16,"results":3,"objects":64,
 "link_bytes":33554432,"image_bytes":16777216,"stack_path_bytes":8384512,
 "stack_bytes":8388608,"stack_reserve_bytes":4096}
PREFIX = "source82/tools/current_runtime/source/"
RUNTIME = PREFIX+"runtime.hepta"
MANIFEST = PREFIX+"manifest.json"
BUILDER_NAME = "source82/tools/current_runtime/build.py"

def need(ok, why):
    if not ok: raise ValueError(why)

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def enc(value):
    return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()

def unique(pairs):
    value={}
    for key,item in pairs:
        need(key not in value,"duplicate JSON key: "+key); value[key]=item
    return value

def parse(raw):
    return json.loads(raw,object_pairs_hook=unique,
        parse_constant=lambda x: (_ for _ in ()).throw(ValueError(x)))

def record(raw):
    return {**pin(raw),"text":raw.decode()}

def asset(value):
    need(set(value)=={"bytes","sha256","text"},"complete inline source asset")
    raw=value["text"].encode()
    need(pin(raw)=={k:value[k] for k in ("bytes","sha256")},"whole inline asset pin")
    return raw

def read(row):
    need(set(row)=={"path","bytes","sha256"},"complete physical read row")
    p=Path(row["path"]); need(p.is_absolute(),"absolute physical read")
    before=p.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"regular single-link input")
    with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW),"rb") as stream:
        a=os.fstat(stream.fileno()); raw=stream.read(row["bytes"]+1); z=os.fstat(stream.fileno())
    stable=lambda s:(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
    need(stable(before)==stable(a)==stable(z),"stable complete read: "+str(p))
    need(pin(raw)=={k:row[k] for k in ("bytes","sha256")},"whole physical pin: "+str(p))
    return raw

def put(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
    with os.fdopen(fd,"wb") as stream:
        stream.write(raw); stream.flush(); os.fsync(stream.fileno())
    directory=os.open(path.parent,os.O_RDONLY|os.O_DIRECTORY)
    try: os.fsync(directory)
    finally: os.close(directory)
    row={"path":str(path),**pin(raw)}
    need(read(row)==raw,"create-only fsync whole output readback")
    return row

def tree(root,files):
    need(root.is_dir() and not root.is_symlink(),"actual source directory")
    found=set()
    for p in root.rglob("*"):
        need(not p.is_symlink(),"source symlink rejected")
        if p.is_dir(): continue
        need(p.is_file(),"regular source member")
        found.add(p.relative_to(root).as_posix())
    need(found==set(files) and len(found)==110,"closed complete110 actual directory")
    for name in found:
        q=PurePosixPath(name)
        need(not q.is_absolute() and ".." not in q.parts and str(q)==name,"safe source relative member")
    need([sum(n.startswith(g+"/") for n in found)
          for g in ("source82","client14","canonical-client14")]==[82,14,14],"original source82 and both client14")

def module(name,path,raw):
    result=types.ModuleType(name); result.__file__=str(path)
    exec(compile(raw,str(path),"exec"),result.__dict__)
    return result

def pack(value):
    if isinstance(value,bytes): return {"__bytes_hex__":value.hex()}
    if isinstance(value,tuple): return {"__tuple__":[pack(v) for v in value]}
    if isinstance(value,list): return [pack(v) for v in value]
    if isinstance(value,dict):
        need(set(value) not in ({"__bytes_hex__"},{"__tuple__"}),"reserved proof tag")
        return {k:pack(v) for k,v in value.items()}
    need(value is None or type(value) in (str,int,float,bool),"lossless proof leaf")
    return value

def unpack(value):
    if isinstance(value,list): return [unpack(v) for v in value]
    if isinstance(value,dict):
        if set(value)=={"__bytes_hex__"}: return bytes.fromhex(value["__bytes_hex__"])
        if set(value)=={"__tuple__"}: return tuple(unpack(v) for v in value["__tuple__"])
        return {k:unpack(v) for k,v in value.items()}
    return value

def proof(out,name,value):
    raw=enc(pack(value))
    need(unpack(parse(raw))==value,"whole proof bytes/tuple inverse")
    packed=gzip.compress(raw,mtime=0)
    row=put(out/(name+".json.gz"),packed)
    need(gzip.decompress(read(row))==raw,"complete compressed proof inverse")
    return {"compressed":row,"decoded":pin(raw)}

def bind_preserving_composer(B, Original, composer_raw, adaptation, diagnostic_raw, before, out):
    need(pin(enc(adaptation))==COMPOSER_PRESERVATION,"complete frozen two-edit composer preservation")
    need(asset(adaptation["before"])==composer_raw and len(adaptation["edits"])==2,
         "whole original composer and exact two complete edits")
    derived=composer_raw
    for edit in adaptation["edits"]:
        need(set(edit)=={"offset","before_fragment","after_fragment","before","after"},
             "closed complete composer edit")
        old=edit["before_fragment"].encode(); new=edit["after_fragment"].encode(); at=edit["offset"]
        need(type(at) is int and at>=0 and pin(derived)==edit["before"]
             and derived.count(old)==1 and derived[at:at+len(old)]==old,"complete composer forward preimage")
        derived=derived[:at]+new+derived[at+len(old):]
        need(pin(derived)==edit["after"],"complete composer forward postimage")
    need(derived==asset(adaptation["after"]) and pin(derived)==PRESERVING_COMPOSER,
         "whole derived composer identity")
    restored=derived
    for edit in reversed(adaptation["edits"]):
        old=edit["before_fragment"].encode(); new=edit["after_fragment"].encode(); at=edit["offset"]
        need(pin(restored)==edit["after"] and restored[at:at+len(new)]==new,"complete composer inverse preimage")
        restored=restored[:at]+old+restored[at+len(new):]
        need(pin(restored)==edit["before"],"complete composer inverse postimage")
    need(restored==composer_raw,"entire original18007 composer inverse")
    diagnostic=parse(diagnostic_raw)
    need(pin(diagnostic_raw)==EMPTY_DIAGNOSTIC and diagnostic["status"]=="PASS_COMPLETE_READONLY_DIAGNOSTIC"
         and diagnostic["original_files"]==110 and diagnostic["changed_file_count"]==3
         and diagnostic["all110_original_inputs_equal"] is True and diagnostic["compiler_executed"] is False
         and diagnostic["native_executed"] is False and diagnostic["source_candidate_qualified"] is False,
         "actual complete original empty-compose diagnostic, without qualification transfer")
    original_empty,*original_details=Original.compose(B,before,{"native_functions":{},"owner_moves":{},"client_files":{}})
    differences={n:pin(raw) for n,raw in original_empty.items() if raw!=before[n]}
    expected={item["name"]:{k:item["after"][k] for k in ("bytes","sha256")} for item in diagnostic["changes"]}
    need(len(expected)==3 and differences==expected,"all110 original empty-compose differences exactly reproduced")
    for item in diagnostic["changes"]:
        name=item["name"]; a=before[name]; z=original_empty[name]
        need(pin(a)=={k:item["before"][k] for k in ("bytes","sha256")},"complete observed original preimage")
        if item["kind"]=="hia":
            old=B.parse_source(a,unit=True); new=B.parse_source(z,unit=True)
            need(old["definitions"]==new["definitions"] and old["signatures"]==new["signatures"]
                 and old["calls"]==new["calls"] and item["complete_definition_population_equal"] is True
                 and item["complete_ABIs_equal"] is True and item["complete_calls_equal"] is True,
                 "all complete observed functions, ABI and calls unchanged")
            for raw,parsed,key in ((a,old,"full_before_declaration_prefix"),(z,new,"full_after_declaration_prefix")):
                first=next(iter(parsed["definitions"].values())); prefix=raw[:raw.index(first)]
                need(record(prefix)==item[key],"entire observed declaration prefix")
        else:
            need(record(a)==item["full_before"] and record(z)==item["full_after"],
                 "entire observed manifest before and after")
    del original_empty,original_details; gc.collect()
    Derived=module("r54_module80_preserving_composer",out/"frozen-controls"/"compose_preserving.py",derived)
    need(Derived.LIMITS==Original.LIMITS==LIMITS and Derived.CHECKERS==Original.CHECKERS,
         "whole original limits and original guard population retained")
    return Derived,{"schema":"r54.module80.complete-original-composer-preservation-proof.v1",
        "original_composer":pin(composer_raw),"derived_composer":pin(derived),
        "complete_adaptation":adaptation,"actual_original_empty_diagnostic":diagnostic,
        "all110_original_empty_differences_reproduced":True,
        "whole_original_composer_inverse_equal":True}

def complete_header_preservation_controls(C,B,before):
    name=PREFIX+"units/scan3920v1_22.hepta"
    old=b"fn f64zero3143_zero_grad(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) external()\n"
    need(before[name].count(old)==1,"whole actual differing external declaration")
    rows=[]
    for case,new in (("external_parameter_ABI_change",old.replace(b"v1:u64",b"v1:f64")),
                     ("external_effect_ABI_change",old.replace(b"effects(read,write,trap)",b"effects(read,trap)"))):
        raw=before[name].replace(old,new,1); changed=dict(before); changed[name]=raw; error=None
        try:
            C.compose(B,changed,{"native_functions":{},"owner_moves":{},"client_files":{}})
        except ValueError as exc:
            error={"type":type(exc).__name__,"text":str(exc)}
        need(error is not None and error["text"]==
             "all complete original physical external declarations preserve exact ABIs",
             "preservation rejects a changed complete external ABI: "+case)
        rows.append({"name":case,"complete_source_member":name,"complete_before":pin(before[name]),
            "complete_mutated_member":pin(raw),"full_before_header":record(old),"full_mutated_header":record(new),
            "rejected":True,"error":error})
        del changed; gc.collect()
    return {"status":"PASS_COMPLETE_EXTERNAL_HEADER_ABI_NEGATIVES","negative_controls":rows}

def complete_negative_controls(C,B,before,patch):
    first=next(n for n,c in patch["native_functions"].items() if c["before"] is not None)
    added=next(n for n,c in patch["native_functions"].items() if c["before"] is None)
    controls=[]
    for case in ("wrong_complete_preimage","new_name_claimed_existing","missing_new_owner",
                 "wrong_owner_preimage","support_owner","unknown_owner","existing_ABI_change","unknown_callee"):
        mutated=copy.deepcopy(patch)
        if case=="wrong_complete_preimage":
            mutated["native_functions"][first]["before"]["sha256"]="0"*64
        elif case=="new_name_claimed_existing":
            mutated["native_functions"][added]["before"]=mutated["native_functions"][added]["after"]
        elif case=="missing_new_owner":
            del mutated["owner_moves"][added]
        elif case=="wrong_owner_preimage":
            mutated["owner_moves"][added]["before"]="scan3920v1_03"
        elif case=="support_owner":
            mutated["owner_moves"][added]["after"]="rng03"
        elif case=="unknown_owner":
            mutated["owner_moves"][added]["after"]="module80_missing_unit"
        elif case=="existing_ABI_change":
            text=mutated["native_functions"][first]["after"]["text"]
            need(":mutbuf" in text.split("\n",1)[0],"mutation targets actual original ABI")
            mutated["native_functions"][first]["after"]=record(text.replace(":mutbuf",":readbuf",1).encode())
        else:
            import re
            text=mutated["native_functions"][added]["after"]["text"]
            changed,count=re.subn(r'\{"function":"[A-Za-z_][A-Za-z_0-9]*"\}',
                '{"function":"module80_missing_callee"}',text,count=1)
            need(count==1,"mutation targets actual complete call")
            mutated["native_functions"][added]["after"]=record(changed.encode())
        error=None
        try:
            C.compose(B,before,mutated)
        except (ValueError,KeyError) as exc:
            error={"type":type(exc).__name__,"text":str(exc)}
        need(error is not None,"original composer rejected "+case)
        controls.append({"name":case,"complete_mutated_patch":pin(enc(mutated)),"rejected":True,"error":error})
        del mutated; gc.collect()
    return {"status":"PASS_ORIGINAL_COMPOSER_EIGHT_NEGATIVES","negative_controls":controls}

def main():
    started=time.monotonic(); cpu=time.process_time(); out=None
    report={"schema":"r54.module80.current110-candidate-preparation.result.v5","status":"PREPARING",
        "actual_cold":None,"actual_native":None,"native_executed":False,"compiler_executed":False,
        "original_SOURCE_gate_executed":False,"original_SOURCE_gate_qualified":False,
        "runtime_qualified":False,"full_pytorch_rewrite_complete":False}
    try:
        resource.setrlimit(resource.RLIMIT_CPU,(60,60))
        resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
        need(sys.version_info>=(3,12) and sys.flags.isolated and sys.flags.no_site
             and sys.flags.dont_write_bytecode and not sys.flags.optimize,"original isolated unoptimized Python")
        request_raw=sys.stdin.buffer.read(1048577); need(len(request_raw)<=1048576,"bounded complete request")
        q=parse(request_raw)
        need(set(q)=={"schema","controller","base_index","base_candidate","output","resource",
            "composer","composer_preservation","empty_compose_diagnostic","guards","patch","predicted_source_counts","current_readback"},"closed request fields")
        need(q["schema"]=="r54.module80.create-current110-candidate.request.v5" and q["resource"]==RESOURCE,"fixed request/resource")
        need(q["predicted_source_counts"]==COUNTS,"frozen whole candidate prediction")
        controller=read(q["controller"])
        need(Path(q["controller"]["path"])==Path(__file__),"actual original controller path")
        base=Path(q["base_candidate"]); target=Path(q["output"])
        need(base.is_absolute() and target.is_absolute() and not target.exists() and base!=target
             and base not in target.parents and target not in base.parents,"fresh independent candidate output")
        target.mkdir(mode=0o700); out=target
        request_row=put(out/"REQUEST.actual.json",request_raw)
        index_raw=read(q["base_index"]); need(pin(index_raw)==BASE,"fixed full current2c09 index")
        index=parse(index_raw)
        need(index["limits"]==LIMITS and index["unit_count"]==64,"all original fourteen limits and 64 units")
        prior_raw=read(q["current_readback"]); previous=parse(prior_raw)
        need(previous["status"]=="PASS_CURRENT110_ORIGINAL64_COMPLETE_SOURCE_READBACK_ONLY"
             and previous["source_index"]==q["base_index"] and previous["original_fourteen_limits"]==LIMITS,
             "actual complete current110 source-readback provenance")
        files=index["files"]; tree(base,files)
        before_rows={n:{"path":str(base/n),**v} for n,v in files.items()}
        with ThreadPoolExecutor(max_workers=4) as pool:
            original_values=list(pool.map(read,before_rows.values()))
        before=dict(zip(before_rows,original_values)); del original_values
        need(sum(len(v) for v in before.values())==32994530,"entire fixed source110 byte population")
        need(pin(before[BUILDER_NAME])==BUILDER,"whole unchanged original builder")
        B=module("r54_module80_original_builder",base/BUILDER_NAME,before[BUILDER_NAME])
        need(B.LIMITS==LIMITS,"unchanged builder fourteen limits")
        composer_raw=asset(q["composer"]); need(pin(composer_raw)==COMPOSER,"whole original18007 composer")
        C=module("r54_module80_original_composer",out/"frozen-controls"/"compose.py",composer_raw)
        need(C.LIMITS==LIMITS,"unchanged original composer resource limits")
        guards={n:asset(v) for n,v in q["guards"].items()}
        need(set(guards)==set(C.CHECKERS) and len(guards)==5
             and all(pin(v)==index["components"][n] for n,v in guards.items()),"all five original full guards")
        patch=q["patch"]
        need(pin(enc(patch))==PATCH and set(patch)=={"native_functions","owner_moves","client_files","manifest_name"},
             "entire frozen reviewed patch")
        need(len(patch["native_functions"])==23 and len(patch["owner_moves"])==4 and patch["client_files"]=={},
             "19 changed functions, four added helpers, unchanged entire clients")
        diagnostic_raw=read(q["empty_compose_diagnostic"])
        need(parse(diagnostic_raw)["source_index"]==q["base_index"]
             and q["composer_preservation"]["actual_diagnostic"]==q["empty_compose_diagnostic"],
             "actual full110 diagnostic belongs to the selected fixed source")
        C,preservation=bind_preserving_composer(B,C,composer_raw,q["composer_preservation"],diagnostic_raw,before,out)
        canonical,*_=C.compose(B,before,{"native_functions":{},"owner_moves":{},"client_files":{}})
        need(canonical==before,"empty original composer preserves complete110 bytes"); del canonical,_
        preservation.update(status="PASS_COMPLETE_EXISTING_EXTERNAL_DECLARATION_PRESERVATION",
                            all110_empty_patch_bytes_equal=True)
        preservation_row=put(out/"COMPLETE_COMPOSER_PRESERVATION.json",enc(preservation))
        after,manifest,old,final,old_units,physical=C.compose(B,before,patch)
        need({k:old[k] for k in ("functions","blocks","instructions")}==
             {"functions":4466,"blocks":44268,"instructions":211833},"actual complete original function population")
        need({k:final[k] for k in COUNTS}==COUNTS,"actual whole new function population")
        need(all(after[n]==raw for n,raw in before.items() if not n.startswith(PREFIX)),
             "all28 complete client modules and other non-HIA files unchanged")
        need(final["definitions"]["ranknshared3230_assign_finish"]==old["definitions"]["ranknshared3230_assign_finish"]
             and final["definitions"]["finish_command"]==old["definitions"]["finish_command"],
             "original full command completion and collection boundary unchanged")
        inverse=C.inverse(B,after,before)
        candidate=out/"candidate"
        def write_member(item):
            name,raw=item
            return name,put(candidate/name,raw)
        with ThreadPoolExecutor(max_workers=4) as pool:
            after_rows=dict(pool.map(write_member,after.items()))
        tree(candidate,after); C.tree(candidate,after)
        def bound_read(path,expected=None):
            name=path.relative_to(candidate).as_posix()
            need(name in after_rows and (expected is None or after_rows[name]["sha256"]==expected),
                 "original builder exact new member binding")
            raw=read(after_rows[name]); need(raw==after[name],"full new member identity")
            return raw
        runtime,units,summary=B.check_sources(manifest,candidate/PREFIX,bound_read)
        need(runtime==after[RUNTIME] and len(units)==64,"original full64 source checks")
        G=module("r54_module80_ssa",out/"frozen-controls"/"NATIVE_SSA_CAPACITY_GUARD.py",guards[C.CHECKERS[0]])
        U=module("r54_module80_declarations",out/"frozen-controls"/"SSA_DECLARATION_UNIQUENESS.py",guards[C.CHECKERS[1]])
        O=module("r54_module80_operands",out/"frozen-controls"/"ssa_uses.py",guards[C.USES])
        proofs={}
        ssa=G.verify(B,runtime,units,guards[C.CHECKERS[2]],guards[C.CHECKERS[3]])
        need(ssa["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY" and ssa["limit_highest_slot"]==2047
             and ssa["maximum_highest_slot"]<=2047,"complete original native SSA2047 gate")
        maximum_ssa_slot=ssa["maximum_highest_slot"]
        proofs["native_ssa"]=proof(out,"NATIVE_SSA",ssa); del ssa; gc.collect()
        declaration_controls=U.negative_controls()
        declarations=U.scan(B,runtime,units)
        need(declarations["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS","all declarations unique")
        proofs["declarations"]=proof(out,"DECLARATIONS",declarations); del declarations; gc.collect()
        operand_controls=O.controls()
        operands=O.scan(B,runtime,units)
        need(operands["status"]=="PASS_COMPLETE_OPERAND_BINDING","whole aggregate/all64 CFG operands and call signatures")
        proofs["operand_binding"]=proof(out,"OPERAND_BINDING",operands); del operands; gc.collect()
        composition_controls=complete_negative_controls(C,B,before,patch)
        header_controls=complete_header_preservation_controls(C,B,before)
        controls={"declaration_controls":declaration_controls,"operand_controls":operand_controls,
                  "composition_controls":composition_controls,"external_header_controls":header_controls}
        control_row=put(out/"COMPLETE_CONTROLS.json",enc(controls))
        proofs["whole110_inverse"]=proof(out,"COMPLETE_SOURCE110_INVERSE",inverse)
        proofs["physical_units"]=proof(out,"COMPLETE_PHYSICAL_COMPOSITION",physical)
        graph={"schema":"r54.module80.complete-new-function-abi-callgraph.v1",
            "source_counts":COUNTS,"original_abi_count":len(old["signatures"]),
            "all_existing_abis_equal":all(final["signatures"][n]==v for n,v in old["signatures"].items()),
            "functions":{n:{"definition":pin(raw),"signature":final["signatures"][n],
                       "calls":sorted(final["calls"][n])} for n,raw in final["definitions"].items()},
            "physical_units":{entry["name"]:{"source":after_rows[PREFIX+entry["path"]],
                 "definitions":list(parsed["definitions"]),"imports":parsed["imports"],
                 "signatures":parsed["signatures"],"exports":parsed["exports"],
                 "functions":parsed["functions"],"blocks":parsed["blocks"],"instructions":parsed["instructions"]}
                 for entry,raw,parsed in units}}
        proofs["full_abi_callgraph"]=proof(out,"COMPLETE_FUNCTION_ABI_CALLGRAPH",graph); del graph; gc.collect()
        readonly_supports={}
        for name in SUPPORT_NAMES:
            need(name in old["definitions"] and name in final["definitions"]
                 and old["definitions"][name]==final["definitions"][name]
                 and old["signatures"][name]==final["signatures"][name]
                 and old["calls"][name]==final["calls"][name],
                 "complete unchanged selected readonly support: "+name)
            readonly_supports[name]={"original":record(old["definitions"][name]),
                "current":record(final["definitions"][name]),"signature":final["signatures"][name],
                "calls":sorted(final["calls"][name]),
                "physical_definitions":[entry["name"] for entry,raw,parsed in units
                                        if name in parsed["definitions"]]}
        readonly_support_payload={
            "schema":"r54.module32.complete-eight-selected-supports.v1",
            "base_index":q["base_index"],"complete_current_patch":pin(enc(patch)),
            "functions":readonly_supports,"all_complete_original_and_current_bytes_equal":True,
            "native_executed":False,"recursive_no_write_proof_claimed":False}
        readonly_support_raw=enc(pack(readonly_support_payload))
        readonly_support_restored=unpack(parse(readonly_support_raw))
        def support_typed_equal(a,b):
            need(type(a) is type(b),"complete support roundtrip exact Python type")
            if isinstance(a,dict):
                need(set(a)==set(b),"complete support roundtrip all dictionary keys")
                for key in a: support_typed_equal(a[key],b[key])
            elif isinstance(a,(list,tuple)):
                need(len(a)==len(b),"complete support roundtrip sequence length")
                for old_value,new_value in zip(a,b): support_typed_equal(old_value,new_value)
            else:
                need(a==b,"complete support roundtrip exact bytes/integer/value")
        support_typed_equal(readonly_support_payload,readonly_support_restored)
        need(readonly_support_restored==readonly_support_payload,
             "complete eight support byte/tuple encoding inverse")
        readonly_support_row=put(out/"COMPLETE_SELECTED_SUPPORT_FUNCTIONS.json",readonly_support_raw)
        patch_row=put(out/"MODULE80_SOURCE_PATCH.json",enc(patch))
        for name,row in before_rows.items(): need(read(row)==before[name],"all110 original final read: "+name)
        for name,row in after_rows.items(): need(read(row)==after[name],"all110 successor final read: "+name)
        need(read(q["base_index"])==index_raw and read(q["current_readback"])==prior_raw
             and read(q["controller"])==controller and read(q["empty_compose_diagnostic"])==diagnostic_raw,
             "complete input receipts, actual diagnostic and controller stable")
        tree(base,files); tree(candidate,after)
        source_index=copy.deepcopy(index)
        source_index.update(status="PASS_INTEGRATED_SOURCE_ONLY",extension="module80_hia_gradient_r54_v6",
            files={n:pin(v) for n,v in after.items()},source=manifest["runtime"],unit_count=64,limits=LIMITS,
            parent_index=pin(index_raw),composition_recipe=pin(enc(patch)),composition_controller=pin(controller),
            components={n:pin(v) for n,v in guards.items()},actual_source=True,actual_cold=None,actual_native=None,
            runtime_qualified=False,original_SOURCE_gate_qualified=False,full_pytorch_rewrite_complete=False)
        source_index_row=put(out/"SOURCE_INDEX.json",enc(source_index))
        report.update(status="PASS_CURRENT110_ORIGINAL64_SOURCE_CANDIDATE_ONLY",request=request_row,
            controller=q["controller"],base_index=q["base_index"],current_source_readback=q["current_readback"],
            complete_composer_preservation=preservation_row,actual_empty_diagnostic=q["empty_compose_diagnostic"],
            original_composer=COMPOSER,preserving_composer=PRESERVING_COMPOSER,
            source_index=source_index_row,candidate=str(candidate),all110_before=before_rows,all110_after=after_rows,
            all110_inverse_exact=True,whole_input_and_output_readbacks=True,source=summary,
            original_fourteen_limits=LIMITS,maximum_ssa_slot=maximum_ssa_slot,
            native_functions_changed=19,native_functions_added=4,owner_moves=patch["owner_moves"],
            source_instruction_delta=final["instructions"]-old["instructions"],
            complete_client_files_unchanged=28,patch=patch_row,proofs=proofs,controls=control_row,
            complete_selected_supports=readonly_support_row,
            resource=RESOURCE,elapsed_seconds=time.monotonic()-started,cpu_seconds=time.process_time()-cpu,
            maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
        row=put(out/"REPORT.json",enc(report))
        print(json.dumps({"status":report["status"],"report":row,"source_index":source_index_row,
            "source":{k:summary[k] for k in ("functions","blocks","instructions")},
            "maximum_ssa_slot":maximum_ssa_slot,"proofs":proofs},sort_keys=True),flush=True)
    except BaseException as exc:
        report.update(status="FAIL_CURRENT110_ORIGINAL64_SOURCE_CANDIDATE_ONLY",
            error={"type":type(exc).__name__,"text":str(exc)},elapsed_seconds=time.monotonic()-started,
            cpu_seconds=time.process_time()-cpu)
        if out is not None:
            put(out/"FAILURE_REPORT.json",enc(report)); put(out/"FAILURE.txt",traceback.format_exc().encode())
        raise

if __name__=="__main__":
    main()
