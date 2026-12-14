"""Complete clone1888 admission and literal fill48 semantics on the implemented domain."""
import hashlib
import itertools
import json
import math
from pathlib import Path
import struct
import types

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
REFERENCE_SHA="c3d27515bfe6543c0f466558d1a8673f0a132658ba53f91fe212c5d57a99f1e6"
SUPPORT_SHA="5532413f1e3121e76a9786c2fdbab23385b9e4d98c3e924bf1738deb48c8b98c"
REPLAY_SHA="40665cce304da46d58f6d2a648a5474803c5a4a27e7464a079b2eff1a8777f63"
READER=ROOT/"tools/current_runtime/rankn_clone_common_v1/check_build.py"
READER_SHA="c7f53ca67983c8e98dae7d6209d30b07037b9bfb1d5797f86c9650051156ba44"
PROFILE_SHA="8e04304152d22de48e81a7e1c39162e11be9743b9f89fd6ec8dfcd1fd30cd4a2"
SOURCE_SHA="2dccbac588322b938b8751412b8c9ef5e68ce7ca25ff233bff4764b3f8bdac4a"
NATIVE_SHA="d39f5c06df064e300fc11ddf31fa150cc3c2f330d8fdc4c4f6d732618c05433d"
ABI_PINS={"original-fill-README.md":"6e7a9c0784fbff4bb444b0be72ec2f4dddbc4101d30463fcf99ba4d94735f1bf",
          "original-fill-scope.json":"1f702d7126f651e2309f8f85b3877bf05033678331db12ad7c05e815cbf4e5b8"}
ROLES=("input","alias_a","alias_b","control")
FIELDS=set("shape strides numel storage_offset storage_bytes version requires_grad is_leaf grad_fn physical_hex logical_hex contiguous channels_last dtype element_width is_view base_is_none".split())
HOLDS={36:"autograd view with AsStridedBackward0 is not implemented",
       37:"autograd view with AsStridedBackward0 is not implemented",
       38:"autograd view with AsStridedBackward0 is not implemented",
       39:"autograd view with AsStridedBackward0 is not implemented",
       42:"Python scalar int64 positive overflow occurs before encoded-word wire input"}


def load(path,name,pin=None):
    raw=path.read_bytes()
    if pin is not None and hashlib.sha256(raw).hexdigest()!=pin:raise AssertionError("whole source "+str(path))
    module=types.ModuleType(name);module.__file__=str(path)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    return module


reference=load(HERE/"reference.py","fill_complete_reference_binding",REFERENCE_SHA)
q=reference.q
s=load(ROOT/"tests/rankn_index_views/support.py","fill_original_native_transport",SUPPORT_SHA)


def environment():
    s.pin_helpers();reference.fixed()
    wire=s.load("tests/differentiable_view_native_review/protocol.py","fill_fixed_wire")
    cas=s.load("tests/rankn_views/owner_cas.py","fill_fixed_raw_owner_cas")
    physical=load(HERE/"physical.py","fill_explicit_physical_domain").reader()
    replay=load(ROOT/"tests/rankn_shape_views/native_replay.py","fill_fixed_full_traffic_replay",REPLAY_SHA)
    return wire,cas,physical,replay


def bind(build_report,binary):
    module=load(READER,"fill_complete_clone1888_reader",READER_SHA)
    reader=module.reader(ROOT)
    result,report,profile,inputs=reader._bind_build(Path(build_report).resolve(strict=True),Path(binary).resolve(strict=True))
    q.need(profile["source_sha256"]==SOURCE_SHA and profile["native_sha256"]==NATIVE_SHA
           and profile["functions"]==1888 and profile["units"]==35
           and result["complete_common1877_inverse"] is True
           and result["parent_native_acceptance_inherited"] is False,
           "complete distinct clone1888 build; no transferred prior native acceptance")
    q.read(READER.parent/"profile.json",PROFILE_SHA)
    result["all_bound_inputs"]={str(path):dict(bytes=size,sha256=digest)
        for path,(digest,size,_) in sorted(inputs.records.items())}
    return result


def source_paths():
    return sorted(set(reference.source_paths()) | {HERE/name for name in ("adapter.py","native.py","physical.py","matrix.py")}
                  | {HERE/"abi_inputs"/name for name in ABI_PINS}
                  | {ROOT/p for p in s.PINS} | {ROOT/"tests/rankn_index_views/support.py",
                    ROOT/"tests/rankn_shape_views/native_replay.py",READER,READER.parent/"profile.json"})


def retain(output,previous=None):
    result={}
    for path in source_paths():
        name=str(path.relative_to(ROOT));raw=q.read(path)
        result[name]=dict(bytes=len(raw),sha256=q.sha(raw))
        destination=output/"producer"/name
        if previous is None:
            destination.parent.mkdir(parents=True,exist_ok=True);destination.open("xb").write(raw)
        else:
            q.need(previous.get(name)==result[name] and q.read(destination)==raw,"whole native producer file unchanged: "+name)
    q.need(previous is None or set(previous)==set(result),"complete native producer source set")
    return result


def scope(rows):
    q.need(len(rows)==48 and [r["spec"]["index"] for r in rows]==list(range(48)),"entire fixed 48-case denominator")
    ledger=[]
    for row in rows:
        index=row["spec"]["index"]
        ledger.append(dict(index=index,label=row["spec"]["label"],calls=len(row["fill_steps"]),
            original_statuses=[x["status"] for x in row["fill_steps"]],
            disposition="HOLD" if index in HOLDS else "IMPLEMENTED_NATIVE_GATE",
            reason=HOLDS.get(index),original_record_sha256=q.sha((json.dumps(row,sort_keys=True,separators=(",",":"))+"\n").encode())))
    selected=[r for r in rows if r["spec"]["index"] not in HOLDS]
    q.need(len(selected)==43 and sum(len(r["fill_steps"]) for r in selected)==107
           and sum(x["status"]=="SUCCESS" for r in selected for x in r["fill_steps"])==105
           and sum(x["status"]=="REJECTED" for r in selected for x in r["fill_steps"])==2,
           "complete implemented population with explicit five original holds")
    return selected,ledger


def scalar_word(dtype,scalar):
    """Independent host encoding of declared input scalar; no observed output is input."""
    kind,text=scalar["kind"],scalar["text"]
    q.need(kind in ("bool","int","float"),"literal scalar kind")
    if kind=="bool":
        q.need(text in ("true","false"),"literal bool input");value=text=="true"
    elif kind=="int":value=int(text)
    else:value=float(text)
    if dtype==1:return int(value!=0)
    if dtype==2:
        integer=int(value)
        q.need(-(1<<63)<=integer<(1<<63),"int64 host conversion domain; positive overflow remains HOLD")
        return integer & ((1<<64)-1)
    q.need(dtype in (0,4,5,6),"six dtype scalar encoding")
    if dtype==0:raw=struct.pack("<f",float(value))
    elif dtype==4:raw=struct.pack("<d",float(value))
    elif dtype==5:
        try:raw=struct.pack("<e",float(value))
        except OverflowError:raw=struct.pack("<H",0xfc00 if value<0 else 0x7c00)
    else:
        bits=struct.unpack("<I",struct.pack("<f",float(value)))[0]
        raw=struct.pack("<H",((bits+0x7fff+((bits>>16)&1))>>16)&0xffff)
    return int.from_bytes(raw,"little")


def contiguous(shape,strides,order,empty_is_contiguous=True):
    if empty_is_contiguous and math.prod(shape)==0:return True
    expected=1
    for axis in order:
        if shape[axis]!=1:
            if strides[axis]!=expected:return False
            expected*=shape[axis]
    return True


def snapshot(actual):
    shape,strides=actual["shape"],actual["strides"]
    inverse={v:k for k,v in s.DTYPE.items()}
    return dict(shape=shape,strides=strides,numel=actual["numel"],
        storage_offset=actual["offset"]*actual["width"],storage_bytes=actual["storage_bytes"],
        version=actual["version"],requires_grad=int(actual["requires_grad"]),is_leaf=True,grad_fn=None,
        physical_hex=actual["physical_hex"],logical_hex=actual["logical_hex"],
        contiguous=contiguous(shape,strides,reversed(range(len(shape)))),
        channels_last=len(shape)==4 and contiguous(shape,strides,(1,3,2,0),False),
        dtype=inverse[actual["dtype"]],element_width=actual["width"],
        is_view=actual["is_view"],base_is_none=actual["base_handle"]==0)


def observe(memory,handle,expected,query,read,opcode):
    actual=memory.tensor(handle)
    q.need(set(expected)==FIELDS and snapshot(actual)==expected,
           ("all seventeen literal original snapshot fields",handle,
            {k:(snapshot(actual).get(k),expected.get(k)) for k in FIELDS if snapshot(actual).get(k)!=expected.get(k)}))
    values=[1,actual["dtype"],actual["rank"],actual["numel"],actual["offset"],
        actual["storage_bytes"]//actual["width"],actual["storage"],actual["version_handle"],
        actual["version"],int(actual["requires_grad"]),int(actual["is_view"]),actual["base_handle"],
        actual["geometry_hold"],actual["geometry_bytes"],*actual["shape"],*actual["strides"]]
    q.need(query["opcode"]==read["opcode"]==opcode and query["value"]==read["value"]==handle
           and query["payload"]==struct.pack("<"+"Q"*len(values),*values)
           and read["payload"].hex()==expected["logical_hex"],"all public metadata and logical bytes bind actual physical identities")
    return actual


def relations(actual,expected):
    keys=[(a,b) for a,b in itertools.combinations(ROLES,2) if a in actual and b in actual]
    result={a+"--"+b:dict(same_tensor=actual[a]["token"]==actual[b]["token"],
        same_storage=actual[a]["storage"]==actual[b]["storage"],
        left_version=actual[a]["version"],right_version=actual[b]["version"]) for a,b in keys}
    q.need(result==expected,"all actual Tensor, Storage and Version relations")
    for a,b in keys:
        shared=a!="control" and b!="control"
        q.need((actual[a]["version_handle"]==actual[b]["version_handle"])==shared,
               "exact shared alias Version identity and independent control Version")


def alias_command(wire,recipe,source,strict):
    geometry=s.geometry(recipe)
    if strict:return (202,1,5,source,wire.Payload(geometry),len(geometry),0,0)
    return (147,1,6,source,wire.Payload(geometry),len(geometry),0,0)


def expected_fill_bytes(tensor,word):
    result=bytearray.fromhex(tensor["physical_hex"])
    encoded=word.to_bytes(8,"little")[:tensor["width"]]
    for coordinates in itertools.product(*(range(size) for size in tensor["shape"])):
        offset=(tensor["offset"]+sum(i*stride for i,stride in zip(coordinates,tensor["strides"])))*tensor["width"]
        q.need(0<=offset<=len(result)-len(encoded),"independent admitted Cartesian fill address")
        result[offset:offset+len(encoded)]=encoded
    return bytes(result)


def mutation_only(observer,before,after,handle,word):
    tensor=before.tensor(handle)
    physical=expected_fill_bytes(tensor,word)
    storage,old=before.storage(tensor["storage"])
    q.need(len(old)==len(physical)==storage[3],"whole destination Storage extent")
    expected=bytearray(before.raw);start=before.start+storage[2]
    expected[start:start+len(physical)]=physical
    at=observer.base.BASE+128+(2*before.slots+(tensor["version_handle"]&0xffffff)-1)*64+16
    struct.pack_into("<Q",expected,at,tensor["version"]+1)
    q.need(bytes(expected)==after.raw,
           "whole Owner may change only all independently addressed destination bytes and one shared Version word")


def enable_only(observer,before,after,handle):
    tensor=before.tensor(handle);index=tensor["node"]
    page=before.q(4096+(index>>8)*8)
    at=before.start+(page&(observer.base.TAG-1))+(index&255)*672+32
    expected=bytearray(before.raw);struct.pack_into("<Q",expected,at,1)
    q.need(bytes(expected)==after.raw,"strict leaf enable changes exactly one requires-grad descriptor word")


def execute(run,row):
    spec=row["spec"];number=spec["index"];label=f"fill-{number:02d}"
    q.need(number not in HOLDS,"held original records cannot enter native qualification")
    recipe=spec["input"];strict=spec["autograd"]=="leaf"
    q.need(spec["autograd"] in ("none","leaf"),"explicit no-history input domain")
    root_response=run.call([s.create(run.wire,recipe)],label=label+"/create")[0]
    root=root_response["value"]
    q.need(root_response["payload"]==b"","one original input public handle")
    created=run.observer.Memory(run.owner(label+"/created")["bytes"])
    created.population([root],[root])
    actual=created.tensor(root)
    for key,expected in (("dtype",recipe["dtype"]),("shape",recipe["shape"]),("strides",recipe["strides"]),
                         ("offset",recipe["offset"]),("physical_hex",recipe["physical_hex"])):
        q.need(actual[key]==expected,("actual input comes only from original recipe",key))
    q.need(actual["version"]==0 and actual["requires_grad"] is False,"new noAD input")
    clone=run.call([(185,1,1,root,0,0,0,0)],label=label+"/independent-control-clone")[0]
    control=clone["value"]
    q.need(clone["payload"]==b"" and control!=root,"new independent control clone handle")
    cloned=run.observer.Memory(run.owner(label+"/control-created")["bytes"])
    cloned.population([root,control],[root,control])
    q.need(run.observer.source_witness(created,root)==run.observer.source_witness(cloned,root),
           "control clone preserves every complete source-owned byte")
    if strict:
        enabled=run.call([(202,1,1,root,0,0,0,0)],label=label+"/strict-leaf-enable")[0]
        q.need(enabled["value"]==root and enabled["payload"]==b"","strict leaf enable preserves original handle")
        changed=run.observer.Memory(run.owner(label+"/strict-leaf-enabled")["bytes"])
        enable_only(run.observer,cloned,changed,root)
        changed.population([root,control],[root,control])
    aliases=run.call([alias_command(run.wire,recipe,root,strict) for _ in range(2)],label=label+"/detached-aliases")
    q.need(all(x["payload"]==b"" for x in aliases),"two detached alias handle responses")
    handles=dict(input=root,alias_a=aliases[0]["value"],alias_b=aliases[1]["value"],control=control)
    q.need(len(set(handles.values()))==4,"four distinct Tensor identities")
    total_snapshots=0

    def inspect(stage,expected,expected_relations):
        nonlocal total_snapshots
        q.need(set(expected)==set(handles),"all and only live original named tensors")
        names=[name for name in ROLES if name in handles]
        before=run.observer.Memory(run.owner(label+"/"+stage+"/before-query")["bytes"])
        before.population(list(handles.values()),list(handles.values()))
        commands=[]
        for name in names:
            opcode=202 if strict and name=="input" else 147
            commands.extend([(opcode,1,2,handles[name]),(opcode,1,3,handles[name])])
        replies=run.call(commands,label=label+"/"+stage+"/query")
        after=run.observer.Memory(run.owner(label+"/"+stage+"/after-query")["bytes"])
        q.need(before.raw==after.raw,"all public queries and logical reads preserve the complete Owner")
        after.population(list(handles.values()),list(handles.values()))
        actual={}
        for i,name in enumerate(names):
            opcode=202 if strict and name=="input" else 147
            actual[name]=observe(after,handles[name],expected[name],replies[2*i],replies[2*i+1],opcode)
        relations(actual,expected_relations)
        total_snapshots+=len(names)
        return after,actual

    current,initial=inspect("before",row["before"],row["initial_relations"])
    successes=refusals=0;words=[]
    for index,step in enumerate(row["fill_steps"]):
        q.need(step["index"]==index and step["spec"]==spec["steps"][index],"every original ordered fill input")
        before,tensors=inspect(f"step-{index}/before",step["before"],step["relations_before"])
        word=scalar_word(recipe["dtype"],step["spec"]["scalar"])
        words.append(dict(index=index,word=word,encoded_hex=word.to_bytes(8,"little")[:recipe["element_width"]].hex(),
                          source="independent encoding of original scalar input"))
        error=0
        if step["status"]=="REJECTED":
            q.need(strict and not step["spec"]["no_grad"] and step["error_type"]=="RuntimeError"
                   and number in (32,34),"the two exact strict-leaf reference refusals")
            error=5;refusals+=1
        else:q.need(step["status"]=="SUCCESS","literal original fill status");successes+=1
        replies=run.call([(201,1,1,root,word,int(step["spec"]["no_grad"]),0,0)],
                         label=label+f"/step-{index}/fill",error=error)
        changed=run.observer.Memory(run.owner(label+f"/step-{index}/changed")["bytes"])
        changed.population(list(handles.values()),list(handles.values()))
        if error:q.need(changed.raw==before.raw and not replies,"strict refusal whole-Owner rollback")
        else:
            q.need(replies[0]["value"]==1 and replies[0]["payload"]==b"" and step["return_is_input"] is True,
                   "declared closure fill wire acknowledgment; original input identity is checked in whole Owner")
            mutation_only(run.observer,before,changed,root,word)
        current,after=inspect(f"step-{index}/after",step["after"],step["relations_after"])
        q.need(current.raw==changed.raw,"snapshot step preserves exact changed state")
        for name in ROLES:
            q.need(after[name]["version"]-tensors[name]["version"]==step["version_delta_by_name"][name]
                   and (after[name]["physical_hex"]==tensors[name]["physical_hex"])==
                       step["physical_unchanged_by_name"][name],
                   "literal original alias/control Version and physical-change semantics")
        first=step["observed_first_element_word_hex"]
        logical=bytes.fromhex(after["input"]["logical_hex"])
        q.need((logical[:recipe["element_width"]].hex() if logical else None)==first,
               "original actual first-element observation is output comparison only")
    current,final=inspect("after-all",row["after_all_fills"],row["final_relations"])
    q.need(len(row["release_events"])==4,"whole original release schedule")
    stale=0
    for index,event in enumerate(row["release_events"]):
        name=event["released"];handle=handles.pop(name)
        leaf=strict and name=="input";opcode=202 if leaf else 147;action=4 if leaf else 5
        release=run.call([(opcode,1,action,handle)],label=label+f"/release-{index}/{name}")[0]
        q.need(release["value"]==1 and release["payload"]==b"","actual successful public release")
        current,survivors=inspect(f"release-{index}/survivors",event["survivors"],event["survivor_relations"])
        q.need(event["tensor_wrapper_alive"]=={n:n in handles for n in ROLES},
               "actual native public population follows all original wrapper-lifetime observations")
        run.call([(opcode,1,2,handle)],label=label+f"/release-{index}/stale-query",error=1)
        stale+=1
    q.need(not handles and all(row["all_tensor_wrappers_released_observed"].values()),
           "all four original wrapper-release observations and actual native owners reclaimed")
    current.population([],[])
    q.need(total_snapshots==14+8*len(row["fill_steps"]),"every implemented original seventeen-field snapshot")
    return dict(index=number,label=spec["label"],status="PASS_IMPLEMENTED_FILL_NATIVE",
        fill_calls=len(row["fill_steps"]),successful_fills=successes,strict_leaf_refusals=refusals,
        full17_snapshots=total_snapshots,strict_leaf_case=strict,
        independent_encoded_input_words=words,stale_handle_refusals=stale,
        wire_response_is_scalar_acknowledgment=True,direct_wire_tensor_return=False,
        inplace_identity_proved_by_complete_owner_delta=True,
        whole_owner_fill_mutation_and_refusal_checked=True,
        all_original_alias_version_control_lifetime_predicates_checked=True,
        native_python_weakref_objects_claimed=False,all_owners_reclaimed=True)


def abi_contract():
    for name,digest in ABI_PINS.items():q.read(HERE/"abi_inputs"/name,digest)
    rule=q.document(q.read(HERE/"abi_inputs/original-fill-scope.json"))
    q.need(rule["schema"]=="heptatorch.rankn-fill163.inactive-scope.v1"
           and rule["opcode"]==163 and rule["protocol_version"]==rule["action"]==1
           and rule["request_words"]==["163","1","1","input_handle","encoded_fill_word","no_grad_0_or_1","0","0"]
           and rule["success_words"]==["163","0","1","0"]
           and rule["result_ownership"]=="Scalar acknowledgment 1, matching old wire100 typed_fill; no new Tensor handle or public reference.",
           "complete original closure fill protocol and result ownership")
    return dict(schema="heptatorch.clone-fill.explicit-protocol-binding.v1",
        original_opcode=163,current_opcode=201,success_words=[201,0,1,0],
        original_complete_scope_sha256=ABI_PINS["original-fill-scope.json"],
        original_complete_readme_sha256=ABI_PINS["original-fill-README.md"],
        original_doc_static_qualification_labels_preserved=True,
        wire_value_is_scalar_acknowledgment=True,wire_value_is_tensor_handle=False,
        input_identity_rule="Complete Owner can change only addressed data and shared Version; no new, retained, replaced or released Tensor identity.",
        float_branch_separate_opcode163_handle_return_contract_applied=False,
        python_scalar_conversion_and_python_tensor_object_api_implemented=False)


def framing_preflight(rows,wire,replay):
    contract=abi_contract();selected,ledger=scope(rows);checked=[]
    source=(1<<32)|(1<<24)|1
    for row in selected:
        recipe=row["spec"]["input"];strict=row["spec"]["autograd"]=="leaf";geometry=s.geometry(recipe)
        pairs=[("create",[s.create(wire,recipe)],[replay.creation(recipe)]),
               ("detached-alias",[alias_command(wire,recipe,source,strict)],
                [(202 if strict else 147,1,5 if strict else 6,source,replay.Payload(geometry),len(geometry),0,0)]),
               ("control-clone",[(185,1,1,source,0,0,0,0)],[(185,1,1,source,0,0,0,0)])]
        if strict:
            pairs.append(("strict-enable",[(202,1,1,source,0,0,0,0)],[(202,1,1,source,0,0,0,0)]))
        for index,step in enumerate(row["spec"]["steps"]):
            word=scalar_word(recipe["dtype"],step["scalar"])
            command=(201,1,1,source,word,int(step["no_grad"]),0,0)
            pairs.append((f"fill-{index}",[command],[command]))
        for name,commands,expected in pairs:
            actual=wire.packet(commands);independent=replay.encode(expected)
            q.need(actual==independent,"complete independently encoded request before any native call")
            checked.append(dict(case=row["spec"]["index"],operation=name,bytes=len(actual),sha256=q.sha(actual)))
    q.need(len(checked)==240,"all fixed population construction, alias, fill and strict-leaf frame recipes")
    return dict(schema="heptatorch.clone-fill.protocol-preflight.v1",status="PASS_ALL_COMPLETE_REQUEST_FRAMING",
        cases=43,requests=len(checked),request_identities=checked,contract=contract,
        native_executed=False,torch_executed=False)
