#!/usr/bin/env python3
"""Source-only inverse, actual allocator identity, budget and original pressure predicate controls."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
import lzma
from pathlib import Path
import struct
import sys
from types import SimpleNamespace
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
B=ROOT.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(value,message):
    if not value:raise AssertionError(message)
def load(path,name):
    raw=path.read_bytes();ast.parse(raw)
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);sys.modules[name]=m
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def inverse(raw,row):
    need(len(raw)==row["after_bytes"] and sha(raw)==row["after_sha256"],"complete exact derived source")
    text=raw.decode()
    for edit in reversed(row["edits"]):
        need(text.count(edit["after"])==edit["count"],"one declared derivative replacement")
        text=text.replace(edit["after"],edit["before"])
    need(text==row["before_full_text"] and len(text.encode())==row["before_bytes"]
         and sha(text.encode())==row["before_sha256"],"whole file inverse")
    need(Path(row["original_path"]).read_bytes()==text.encode(),"actual original resource file unchanged")
    return text.encode()
def framework_inverse(raw,row):
    need(sha(raw)==row["after_sha256"] and len(raw)==row["after_bytes"],"complete framework derivative identity")
    before=row["before_full_text"].encode();need(sha(before)==row["before_sha256"],"complete original framework bytes")
    cursor=0;forward=[]
    for edit in row["segments"]:
        need(edit["before_start"]==cursor,"all old framework bytes covered in order")
        piece=before[edit["before_start"]:edit["before_end"]]
        need(piece.hex()==edit["before_hex"],"every original framework segment exact")
        forward.append(bytes.fromhex(edit["after_hex"]));cursor=edit["before_end"]
    need(cursor==len(before) and b"".join(forward)==raw,"whole declared forward derivative")
    need(Path(row["original_path"]).read_bytes()==before,"original framework unchanged")
    need(b"".join(bytes.fromhex(x["before_hex"]) for x in row["segments"])==before,"whole framework inverse")
    return before
def run(args):
    need(sys.version_info[:2]==(3,12) and __debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode
         and not sys.flags.optimize and "torch" not in sys.modules,"isolated CPython3.12 source-only controls")
    raw=(HERE/"source-contract.json").read_bytes()
    need(sha(raw)==args.expected_source_contract_sha256,"externally pinned complete fixture contract")
    contract=json.loads(raw)
    for name,pin in contract["local_inputs"].items():
        need(sha((HERE/name).read_bytes())==pin,"complete local production source")
        if name.endswith(".py"):ast.parse((HERE/name).read_bytes())
    cap=load(HERE/"capacity.py","capacity_control_accounting")
    support=load(HERE/"support.py","capacity_control_support")
    need(support.fixture(args.expected_source_contract_sha256)==contract,"whole new and original admission")
    inverse_rows=json.loads((HERE/"derivation.json").read_bytes())
    need(inverse_rows["schema"]=="heptatorch.rsqrt-f32.capacity-resource-whole-file-derivation.v1"
         and len(inverse_rows["files"])==3 and inverse_rows["budget_algorithm_changed"] is False
         and inverse_rows["original_pressure_limit"]==128
         and inverse_rows["original_successful_pressure_required"] is True
         and inverse_rows["original_Owner_rollback_comparison_unchanged"] is True,
         "three entire source inverses, fixed budget and bounded original pressure")
    refusals=[];positives=[]
    def reject(label,fn):
        try:fn()
        except (AssertionError,ValueError,TypeError,KeyError,IndexError,struct.error):
            refusals.append(label);return
        raise AssertionError("source control unexpectedly accepted: "+label)
    def initial_inverse(actual,row):
        need(sha(actual)==row["derived_sha256"],"complete frozen resource derivative")
        text=actual.decode()
        for edit in reversed(row["edits"]):
            need(text.count(edit["after"])==edit.get("count",1),"exact resource inverse site")
            text=text.replace(edit["after"],edit["before"])
        restored=text.encode()
        need(sha(restored)==row["original_sha256"]
             and restored==Path(row["original_path"]).read_bytes(),"whole original resource source inverse")
        return support.restore_initial(row["derived"],actual)
    for row in inverse_rows["files"]:
        actual=(HERE/row["derived"]).read_bytes();before=initial_inverse(actual,row)
        positives.append("full-inverse:"+row["derived"])
        reject("extra-byte:"+row["derived"],lambda a=actual,r=row:initial_inverse(a+b"\n",r))
        if row["derived"]=="capacity.py":
            old_functions={x.name:ast.get_source_segment(before.decode(),x) for x in ast.parse(before).body if isinstance(x,ast.FunctionDef)}
            new_functions={x.name:ast.get_source_segment(actual.decode(),x) for x in ast.parse(actual).body if isinstance(x,ast.FunctionDef)}
            same=set(old_functions)-{"authority","derive"}
            need(len(same)==12 and all(old_functions[n]==new_functions[n] for n in same),
                 "all twelve original accounting and physical-record functions byte-identical")
            new_derive=new_functions["derive"]
            guard='    need(type(NATIVE) is str and len(NATIVE) == 64 and type(ALLOCATOR_OFFSET) is int\n         and type(FREE_OFFSET) is int and FREE_OFFSET == ALLOCATOR_OFFSET + len(ALLOCATOR_CODE),\n         "complete actual image authority bound before any capacity arithmetic")\n'
            need(new_derive.count(guard)==1 and new_derive.replace(guard,"")==old_functions["derive"],
                 "entire original derive arithmetic except explicit unbound-image rejection")
            positives.append("all-original-budget-arithmetic-and-twelve-functions-byte-identical")
        if row["derived"]=="forward_resources.py":
            for label,old,new in (("skip-held","bool(held)","True"),("loop129","range(1,129)","range(1,130)"),
                                  ("weaken-owner","native.owner()==before","native.owner()[\"bytes\"]==before[\"bytes\"]")):
                need(old.encode() in actual,"original pressure gate exists")
                reject(label+":"+row["derived"],lambda a=actual,r=row,o=old,n=new:initial_inverse(a.replace(o.encode(),n.encode(),1),r))
    framework=json.loads((HERE/"framework-derivation.json").read_bytes())
    need(set(framework["files"])=={"support.py","qualify.py","read_record.py","source_controls.py"},
         "every whole resource framework derivative present")
    for name,row in framework["files"].items():
        actual=(HERE/name).read_bytes();before=support.restore_framework(name,actual)
        reject("framework-extra-byte:"+name,lambda n=name,a=actual:support.restore_framework(n,a+b"\n"))
        if name=="read_record.py":
            old=before.decode();new=actual.decode()
            old_functions={x.name:ast.get_source_segment(old,x) for x in ast.parse(old).body if isinstance(x,ast.FunctionDef)}
            new_functions={x.name:ast.get_source_segment(new,x) for x in ast.parse(new).body if isinstance(x,ast.FunctionDef)}
            need(all(old_functions[n]==new_functions[n] for n in ("need","sha","load","dump","census","pure_audit")),
                 "all original complete pure physical/audit/census helpers unchanged")
            custody=old[old.index("        custody = load(ROOT"):old.index('        dump(output/"evidence-files.json"')]
            need(new.count(custody)==1,"entire original whole-custody and post-replay byte verification tail unchanged")
    reference=support.resource_reference(support.stable,Path(contract["fixed_resource_reference_directory"]),
                                        contract["fixed_resource_reference_report_sha256"])
    need(reference["resource_cases"]==4 and reference["native_executed"] is False,
         "all four actually measured reference roles without native credit")
    b1=B/"integrated-activation1173/cold-v1/two-cold/native-1"
    b2=B/"integrated-activation1173/cold-v1/two-cold/native-2"
    original_cap_path=HERE.parent/"activation1173_resource_capacity_v2/capacity.py"
    need(sha(original_cap_path.read_bytes())=="511f8c60064329a16d8fb48fee9c61809dd7cc26a954d16a8b447cbdc07d7549",
         "frozen complete original allocator source authority")
    old_cap=load(original_cap_path,"expm_original_capacity_source_control")
    profile=dict(source_sha256=old_cap.SOURCE,native_sha256=old_cap.NATIVE,functions=1173,
                 build_directory=str(b1),second_build_directory=str(b2),
                 build_sha256="41f03e9e3584f94b794c2493bb13bdf7afb85f1420d9101a0a1494e31a29beb2",
                 second_build_sha256="5802a49fb1d287f20f55f02e343a799a2f87f36a22e1de34a43f90db68d79774")
    authority=old_cap.authority(profile)
    need(cap.BUFFER_HEADER_BYTES==16 and cap.FIXED_MARGIN==65536 and cap.SCRATCH_BYTES==5056
         and len(cap.ALLOCATOR_CODE)==149 and len(cap.FREE_CODE)==47
         and cap.ALLOCATOR_CODE==old_cap.ALLOCATOR_CODE and cap.FREE_CODE==old_cap.FREE_CODE,
         "same complete original emitted allocator, free and fixed payload domain")
    need(cap.NATIVE is cap.ALLOCATOR_OFFSET is cap.FREE_OFFSET is None,"unbound new candidate is not a wildcard")
    reject("derive-before-real-authority",lambda:cap.derive(None,None,None,0,None))
    reject("missing-external-actual-image-pin",lambda:cap.authority({},None))
    reject("old1173-profile-is-not-the-repaired1197",lambda:cap.authority(profile,old_cap.NATIVE))
    native=old_cap.read(b1/"heptatorch",old_cap.NATIVE)
    need(old_cap.read(b2/"heptatorch",old_cap.NATIVE)==native,"both original emitted allocator bytes independently pinned")
    actual_placement=cap.locate_native(native)
    need(actual_placement==(old_cap.ALLOCATOR_OFFSET,old_cap.FREE_OFFSET),
         "unique complete149+47+196 search equals both original proven offsets")
    positives.append("old1173-both-real-ELFs-source-model-only-not-new-native-admission")
    def changed_native(offset,value,fmt=None):
        altered=bytearray(native)
        if fmt is None:altered[offset:offset+len(value)]=value
        else:struct.pack_into(fmt,altered,offset,value)
        return bytes(altered)
    phoff=struct.unpack_from("<Q",native,32)[0]
    phsize,phnum=struct.unpack_from("<HH",native,54)
    reject("ELF-magic",lambda:cap.locate_native(changed_native(0,b"!")))
    reject("ELF-truncation",lambda:cap.locate_native(native[:63]))
    reject("ELF-machine",lambda:cap.locate_native(changed_native(18,3,"<H")))
    reject("ELF-program-header-size",lambda:cap.locate_native(changed_native(54,55,"<H")))
    reject("ELF-program-table-outside-file",lambda:cap.locate_native(changed_native(32,len(native),"<Q")))
    reject("duplicate-complete196",lambda:cap.locate_native(native+cap.ALLOCATOR_CODE+cap.FREE_CODE))
    reject("duplicate-allocator149",lambda:cap.locate_native(native+cap.ALLOCATOR_CODE))
    reject("duplicate-free47",lambda:cap.locate_native(native+cap.FREE_CODE))
    reject("changed-allocator-body",lambda:cap.locate_native(changed_native(actual_placement[0],b"!")))
    reject("changed-free-body",lambda:cap.locate_native(changed_native(actual_placement[1],b"!")))
    executable=[]
    for index in range(phnum):
        kind,flags,offset,va,pa,filesz,memsz,align=struct.unpack_from("<IIQQQQQQ",native,phoff+index*phsize)
        if kind==1 and flags&1 and offset<=actual_placement[0] and actual_placement[1]+47<=offset+filesz:
            executable.append((index,offset,filesz,memsz,flags))
    need(len(executable)==1,"one original executable file-backed interval")
    index,offset,filesz,memsz,flags=executable[0];entry=phoff+index*phsize
    reject("allocator-segment-not-executable",lambda:cap.locate_native(changed_native(entry+4,flags&~1,"<I")))
    reject("allocator-crosses-file-backed-segment",lambda:cap.locate_native(changed_native(entry+32,actual_placement[1]+46-offset,"<Q")))
    reject("segment-file-range-overflow",lambda:cap.locate_native(changed_native(entry+32,len(native)+1,"<Q")))
    reject("segment-memory-smaller-than-file",lambda:cap.locate_native(changed_native(entry+40,filesz-1,"<Q")))
    duplicate=bytearray(native)
    struct.pack_into("<Q",duplicate,32,len(native));struct.pack_into("<H",duplicate,56,2)
    duplicate.extend(native[entry:entry+phsize]*2)
    reject("ambiguous-executable-covering-segments",lambda:cap.locate_native(bytes(duplicate)))
    # This separate SOURCE-ONLY process models the fixed arithmetic with the original actual image.
    # Production and pure admission below never use this assignment; both call strict new-image authority.
    cap.NATIVE=old_cap.NATIVE;cap.ALLOCATOR_OFFSET,cap.FREE_OFFSET=actual_placement
    D=B/"gelu1173-forward-resource-first-failure-v1"
    diagnosis_raw=cap.read(D/"report.json","62ae588cce61362293f8bc787770347af988b2275611270185246ea8bfd2390e")
    diagnosis=json.loads(diagnosis_raw);event=diagnosis["pressure_frames"][0]["before"]
    compressed=cap.read(D/Path(event["path"]).name,event["compressed_sha256"]);owner_raw=lzma.decompress(compressed)
    need(sha(owner_raw)==event["sha256"] and len(owner_raw)==event["bytes"]==699024,"whole original failed native Owner bytes")
    owner=dict(bytes=owner_raw,pointer=event["pointer"],length=event["length"],live=event["live"])
    status=cap.read(D/"resource-status-before.txt");before=cap.read(D/"resource-limits-before.txt")
    pid=diagnosis["native_terminal"]["pid"]
    # Explicit source-control model only. Native must capture its own entire real auxiliary vector.
    auxv=struct.pack("<"+"QQ"*4,3,0x400040,6,4096,9,0x4000b0,0,0)
    budget=cap.derive(owner,status,auxv,pid,before)
    need(budget["slots"]==64 and budget["pool_bytes"]==524288 and budget["object_size_bytes"]==699024
         and budget["trial_mapping_request_bytes"]==699040 and budget["scratch_mapping_request_bytes"]==5072
         and budget["trial_page_aligned_bytes"]==700416 and budget["scratch_page_aligned_bytes"]==8192
         and budget["additional_virtual_bytes"]==774144,"explicit source-derived header and page arithmetic")
    def limits(soft,hard):
        return ("Limit                     Soft Limit           Hard Limit           Units\n"
                "Max address space         %s %s bytes\n"%("unlimited" if soft==-1 else soft,"unlimited" if hard==-1 else hard)).encode()
    evidence=dict(before_limits=before,restricted_limits=limits(budget["native_limit_bytes"],cap.parse_limits(before)[1]),
                  after_limits=before,before_status=status,before_auxv=auxv)
    need(cap.verify_record(owner,pid,budget,evidence)==budget,"complete valid modeled capacity record")
    positives.append("actual-full699024-Owner-with-explicit-synthetic-auxv-and-limit-model")
    for key in sorted(budget):
        altered=copy.deepcopy(budget);v=altered[key]
        altered[key]=not v if type(v) is bool else v+1 if type(v) is int else v+"!" if isinstance(v,str) else {}
        reject("changed-budget-field:"+key,lambda a=altered:cap.verify_record(owner,pid,a,evidence))
    for key in ("slots","pool_bytes","native_limit_bytes","allocator_sha256"):
        altered=copy.deepcopy(budget);del altered[key]
        reject("deleted-budget-field:"+key,lambda a=altered:cap.verify_record(owner,pid,a,evidence))
    altered=copy.deepcopy(budget);altered["unknown_capacity_override"]=True
    reject("unknown-budget-field",lambda:cap.verify_record(owner,pid,altered,evidence))
    for extra in (1,4096,65536,1048576):
        altered=copy.deepcopy(budget);altered["native_limit_bytes"]+=extra
        ev=copy.deepcopy(evidence);ev["restricted_limits"]=limits(altered["native_limit_bytes"],-1)
        reject("independently-enlarged-window:"+str(extra),lambda a=altered,e=ev:cap.verify_record(owner,pid,a,e))
    for label,change in (
        ("pointer",lambda o:o.update(pointer=o["pointer"]+16)),
        ("length",lambda o:o.update(length=o["length"]-8)),
        ("live",lambda o:o.update(live=0)),
        ("contents",lambda o:o.update(bytes=o["bytes"][:128]+bytes([o["bytes"][128]^1])+o["bytes"][129:]))):
        o=dict(owner);change(o)
        reject("owner-misreport:"+label,lambda o=o:cap.verify_record(o,pid,budget,evidence))
    for offset in (139280,139288):
        b=bytearray(owner_raw);struct.pack_into("<Q",b,offset,struct.unpack_from("<Q",b,offset)[0]+16);o=dict(owner,bytes=bytes(b))
        reject("capacity-header-misreport:"+str(offset),lambda o=o:cap.verify_record(o,pid,budget,evidence))
    ev=copy.deepcopy(evidence);ev["before_auxv"]=struct.pack("<QQQQ",6,8192,0,0)
    reject("wrong-page-size",lambda:cap.verify_record(owner,pid,budget,ev))
    ev=copy.deepcopy(evidence);ev["before_auxv"]=auxv[:-16]
    reject("truncated-auxv",lambda:cap.verify_record(owner,pid,budget,ev))
    reject("wrong-native-PID",lambda:cap.verify_record(owner,pid+1,budget,evidence))
    ev=copy.deepcopy(evidence);ev["after_limits"]=limits(budget["native_limit_bytes"],-1)
    reject("RLIMIT-not-restored",lambda:cap.verify_record(owner,pid,budget,ev))
    ev=copy.deepcopy(evidence);ev["restricted_limits"]=limits(budget["native_limit_bytes"],budget["native_limit_bytes"])
    reject("hard-limit-changed",lambda:cap.verify_record(owner,pid,budget,ev))
    ev=copy.deepcopy(evidence);ev["after_limits"]=before+b"\n"
    reject("whole-limits-file-not-restored",lambda:cap.verify_record(owner,pid,budget,ev))
    class PhysicalModel:
        def __init__(self,events,mutation=None):
            self.events=events;self.frames=0;self.phase="initial";self.mutation=mutation;self.value=dict(owner)
        def owner(self):return dict(self.value)
        def exchange(self,packet):
            need(self.frames<len(self.events),"bounded model event stream")
            result=self.events[self.frames];self.frames+=1
            if result[0] and self.mutation:self.mutation(self.value)
            return result
    wire=SimpleNamespace(parse=lambda value:value)
    state=dict(ctx=dict(wire=wire),project=SimpleNamespace(need=need))
    success=lambda n:(0,[dict(opcode=3,value=n)])
    refusal=(3,[])
    for operator in ("rsqrt",):
        controls=load(HERE/"forward_resources.py","rsqrt_actual_frozen_pressure_controls")
        for count in (1,127):
            native=PhysicalModel([success(i+1) for i in range(count)]+[refusal])
            held,got=controls.resource_pressure(state,native,b"source-model",count+1)
            need(len(held)==count and got==dict(attempt=count+1,frame=count+1,status=3),"unchanged original pressure boundary")
            positives.append(operator+":actual-original-pressure-predicate:"+str(count))
        tests=[
            ("first-refusal-is-not-enough",[refusal],None,None),
            ("128-successes-without-refusal",[success(i) for i in range(128)],None,None),
            ("wrong-status",[success(1),(1,[])],None,None),
            ("refusal-with-record",[success(1),(3,[dict(opcode=3,value=1)])],None,None),
            ("whole-Owner-byte-rollback",[success(1),refusal],lambda o:o.update(bytes=o["bytes"][:-1]+b"!"),None),
            ("whole-Owner-pointer-rollback",[success(1),refusal],lambda o:o.update(pointer=o["pointer"]+16),None),
            ("bad-success-opcode",[(0,[dict(opcode=4,value=1)]),refusal],None,None),
            ("empty-success-records",[(0,[]),refusal],None,None),
            ("two-success-records",[(0,[dict(opcode=3,value=1),dict(opcode=3,value=2)]),refusal],None,None),
            ("wrong-recorded-attempt",[success(1),refusal],None,3)]
        for label,events,mutation,expected in tests:
            reject(operator+":"+label,lambda e=events,m=mutation,n=expected,c=controls:c.resource_pressure(state,PhysicalModel(e,m),b"source-model",n))
    class BaseReplay:
        def __init__(self):self.phase="initial";self.pid=pid;self.frames=0
        def owner(self):return dict(owner)
        def exchange(self,body):self.frames+=1;return body
    guarded=cap.replay_guard(BaseReplay,budget,evidence)()
    guarded.exchange(b"create");need(guarded.capacity_checks==0,"capacity not checked at unrelated frame")
    guarded.phase="rsqrt-f32-forward-resource-pressure";guarded.exchange(b"pressure");guarded.exchange(b"pressure2")
    need(guarded.capacity_checks==1 and guarded.frames==3,"exactly one capacity check with all frames retained")
    changed=copy.deepcopy(budget);changed["native_limit_bytes"]+=4096
    bad=cap.replay_guard(BaseReplay,changed,evidence)();bad.phase="rsqrt-f32-backward-resource-pressure"
    reject("pure-replay-window-tamper",lambda:bad.exchange(b"backward"))
    need(bad.frames==0,"invalid capacity rejected before original request accepted")
    need(not any(n=="torch" or n.startswith("torch.") for n in sys.modules),"source controls never import Torch")
    out=args.output;out.mkdir(parents=True,exist_ok=False)
    result=dict(schema="heptatorch.rsqrt-f32.capacity-resource-source-controls.v1",
        status="PASS_SOURCE_INVERSES_ALLOCATOR_IDENTITIES_AND_NEGATIVE_MODELS_ONLY",
        fixture_contract_sha256=args.expected_source_contract_sha256,
        positive_controls=positives,negative_controls=refusals,negative_controls_count=len(refusals),
        complete_original1173_allocator_authority=authority,actual_new_ELF_binding_checked=False,
        actual_original_failure_owner_sha256=sha(owner_raw),
        modeled_capacity_record=budget,auxv_and_restricted_limits_in_source_model_are_synthetic=True,
        three_resource_files_and_four_framework_files_whole_inverse=True,
        original_comparisons_loops_and_recovery_unchanged=True,four_fixed_C_F_references_verified=True,
        new_ELF_binding_required_by_producer_and_reader=True,
        native_executed=False,Torch_executed=False,actual_new_resource_pressure_performed=False,
        original_window_failure_reclassified=False)
    (out/"report.json").write_text(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+"\n")
    print(json.dumps(dict(status=result["status"],negative_controls=len(refusals),positive_controls=len(positives),
         report_sha256=sha((out/"report.json").read_bytes())),sort_keys=True),flush=True)
if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected-source-contract-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    run(parser.parse_args())
