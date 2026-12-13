#!/usr/bin/env python3
"""Exact fixed38472 three-input masked_scatter observations; complete Owner transactions and lifetimes."""
import hashlib,importlib.util,json,math,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
p=HERE/"native.py";raw=p.read_bytes()
if hashlib.sha256(raw).hexdigest()!="42b85bd4d24b4e48dd90dc43ba18ef21884dfc1f6da3576a585336b96d49f883":raise AssertionError("whole native capture support")
s=importlib.util.spec_from_file_location("dims152_capture_support",p);native=importlib.util.module_from_spec(s)
sys.modules[s.name]=native;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),native.__dict__)
need=native.need;sha=native.sha;digest=native.digest
DTYPES={0:("torch.float32",4),1:("torch.bool",1),2:("torch.int64",8),
        4:("torch.float64",8),5:("torch.float16",2),6:("torch.bfloat16",2)}
NAME_DTYPES={name:(code,width)for code,(name,width)in DTYPES.items()}
FILL_TWO={0:0x40000000,1:1,2:2,4:0x4000000000000000,5:0x4000,6:0x4000}
ACTIONS={"masked_scatter":1}
ROLES=("self","mask","source")
REFUSAL_BYTES=(HERE/"fixed-reference-messages.json").read_bytes()
need(sha(REFUSAL_BYTES)=="e0aadd785609695b406460c7021395a237eca9dd1a7b2157e7714ffa081565f8",
     "complete actual112 unmodified reference message classes")
REFUSALS=json.loads(REFUSAL_BYTES)
need(set(REFUSALS)=={"category_counts","messages"}and len(REFUSALS["messages"])==112,
     "complete original census message schema")
ERROR_MESSAGES={row["message"]:row["category"]for row in REFUSALS["messages"]}
need(len(ERROR_MESSAGES)==112 and sum(row["cases"]for row in REFUSALS["messages"])==8008,
     "every original refusal retained with its exact original message")
SNAPSHOT_FIELDS={"shape","strides","numel","storage_offset","storage_bytes","version","requires_grad","is_leaf",
 "grad_fn","physical_hex","logical_hex","contiguous","channels_last","dtype","element_width","is_view","base_is_none"}
MASK=(1<<64)-1
arena=native.module(HERE/"arena.py","masked160_exact_descriptor_arena","9efe7ca7aa7a99db8fd4e3799866218a1aa60ea8a81b8f8c4afcec4bd275ad45")
# This is the whole published parent source proof. Admission additionally proves
# its complete allocation closure is byte-identical in the new candidate.
ARENA_SOURCE=arena.verify_source(HERE.parent/"rankn_i64_count_nonzero_qualification_v1")

def counters():
    return dict(groups=0,input_triples=0,cases=0,success=0,rejected=0,output_elements=0,
        successful_batches=0,input_witness_checks=0,complete_snapshot_comparisons=0,
        full_owner_refusals=0,output_releases=0,input_releases=0,protocol_refusals=0,
        late_failure_transactions=0,mutation_aliases=0,mutation_alias_releases=0,
        output_mutations=0,input_version_aliases=0,input_version_alias_releases=0,
        input_version_mutations=0,empty_outputs=0,raw_bool_characterization_cases=0,
        mutation_proxy_aliases=0,mutation_proxy_alias_releases=0,mutation_proxy_mutations=0,
        mutation_proxy_snapshot_comparisons=0,mutation_proxy_input_witness_checks=0,
        mutation_proxy_lifetime_audits=0,mutation_proxy_frames=0,mutation_proxy_owner_observations=0,
        by_error_type={},by_error_category={},by_operation={"masked_scatter":dict(success=0,rejected=0)},
        by_bindings={},by_release_order={name:0 for name in("alias_then_output","output_then_alias")})

def command(wire,spec,self_handle,mask_handle,source_handle):
    need(spec["operation"]=="masked_scatter" and set(spec)=={"index","operation","category","self","mask","source","bindings","construction","details"},
         "exact frozen three-input masked_scatter specification")
    need(set(spec["bindings"])==set(spec["construction"])==set(ROLES),"all original role bindings and constructors")
    return (161,1,1,self_handle,mask_handle,source_handle,0,0)

def reference_refusal_status(row):
    need(row["status"]=="REJECTED" and row["stage"]=="operator" and row["error_type"]=="RuntimeError"
         and isinstance(row["message"],str),"complete original actual masked_scatter operator exception")
    spec=row["spec"];need(spec["operation"]=="masked_scatter","exact rejected operator")
    need(row["message"]in ERROR_MESSAGES,"unknown actual exception stops qualification")
    category=ERROR_MESSAGES[row["message"]]
    if category=="mask_dtype":
        need(spec["mask"]["dtype"]!=1,"original mask dtype refusal has an actual non-Bool mask")
        return 7
    need(spec["mask"]["dtype"]==1,"remaining original exceptions have a real Bool mask")
    if category=="source_dtype":
        need(spec["self"]["dtype"]!=spec["source"]["dtype"],"actual original self/source dtype mismatch")
        return 2
    need(spec["self"]["dtype"]==spec["source"]["dtype"],"remaining original exceptions have matching input dtypes")
    need(category in("broadcast","source_short","canonical_stride_overflow"),"complete measured exception mapping")
    if category=="broadcast":
        left=spec["self"]["shape"];right=spec["mask"]["shape"];rank=max(len(left),len(right))
        left=[1]*(rank-len(left))+left;right=[1]*(rank-len(right))+right
        need(any(a!=b and a!=1 and b!=1 for a,b in zip(left,right)),"actual incompatible broadcast dimension")
    elif category=="source_short":
        need(row["message"]=="Number of elements of source < number of ones in mask",
             "original short-source message is retained without normalizing it")
    else:
        need(spec["category"]=="huge_empty_stride_boundary" and row["message"]=="Stride calculation overflowed",
             "actual canonical-stride overflow fixture and original message")
    return 2

def batches(rows):
    pending=[]
    for row in rows:
        need(row["status"]in("SUCCESS","REJECTED"),"fixed reference status")
        if row["status"]=="SUCCESS":
            pending.append(row)
            if len(pending)==24:yield pending;pending=[]
        else:
            if pending:yield pending;pending=[]
            yield [row]
    if pending:yield pending

def wire_expected(expected):
    need(set(expected)==SNAPSHOT_FIELDS and expected["dtype"]in NAME_DTYPES,
         "complete17-field actual fixed six-dtype reference snapshot")
    _,width=NAME_DTYPES[expected["dtype"]]
    need(expected["element_width"]==width and expected["storage_offset"]%width==0,
         "exact width and aligned Torch byte offset")
    return dict(expected,offset=expected["storage_offset"]//width)

def contiguous(shape,strides):
    if math.prod(shape)==0:return True
    z=1
    for size,stride in zip(reversed(shape),reversed(strides)):
        if size!=1:
            if stride!=z:return False
            z*=size
    return True
def channels_last(shape,strides):
    if len(shape)!=4:return False
    z=1
    for axis in(1,3,2,0):
        size=shape[axis]
        if size!=1:
            if strides[axis]!=z:return False
            z*=size
    return True

def capture(memory,handle):
    seen=memory.tensor(handle);node=memory.node(seen["node"])
    need(seen["dtype"]in DTYPES,"one of six public physical dtypes")
    name,width=DTYPES[seen["dtype"]];need(seen["width"]==width,"exact physical dtype width")
    result=dict(shape=seen["shape"],strides=seen["strides"],numel=seen["numel"],
      storage_offset=seen["offset"]*width,storage_bytes=seen["storage_bytes"],version=seen["version"],
      requires_grad=int(node[4]),is_leaf=node[3]==0,grad_fn=None if node[3]==0 else int(node[3]),
      physical_hex=seen["physical_hex"],logical_hex=seen["logical_hex"],
      contiguous=contiguous(seen["shape"],seen["strides"]),channels_last=channels_last(seen["shape"],seen["strides"]),
      dtype=name,element_width=width,is_view=bool(node[51]),base_is_none=node[83]==0)
    need(set(result)==SNAPSHOT_FIELDS,"all observable snapshot fields")
    return result,seen

def compare_capture(actual,expected,label):
    need(set(actual)==set(expected)==SNAPSHOT_FIELDS,(label,"complete snapshot schema"))
    for key in sorted(SNAPSHOT_FIELDS):
        need(actual[key]==expected[key],(label,key,actual[key],expected[key]))
def table_counts(memory):
    return {str(kind):sum(memory.q(139264+128+((kind-1)*memory.slots+slot-1)*64+8)==1
                         for slot in range(1,memory.slots+1)) for kind in range(1,9)}
def audit(run,label,expected_counts=None):
    owner=run.owner(label,True);memory=run.observe.Memory(owner["bytes"])
    counts=table_counts(memory);holds=memory.geometry_holds()
    arena_identity=arena.inspect(memory,reclaimed=expected_counts is None)
    if expected_counts is not None:
        need(arena_identity["non_arena_live_tables"]==expected_counts,
             (label,"exact non-arena eight-table baseline after all page identities are proven",
              arena_identity["non_arena_live_tables"],expected_counts))
    return dict(owner_sha256=sha(owner["bytes"]),owner_bytes=owner["length"],live_tables=counts,
                geometry_holds={str(k):v for k,v in sorted(holds.items())},descriptor_arena=arena_identity)

def triple_relation(triple,physical):
    result={}
    for left,right in(("self","mask"),("self","source"),("mask","source")):
        result[left+"--"+right]=dict(same_tensor=triple[left]==triple[right],
          same_storage=physical[left]["storage"]==physical[right]["storage"],
          left_version=physical[left]["version"],right_version=physical[right]["version"])
    return result

def compare_identity(query,physical,label):
    need(query[6]==physical["storage"]and query[7]==physical["version_handle"]
         and query[12]==physical["geometry_hold"]and query[13]==physical["geometry_bytes"],
         (label,"all queried identities match the actual complete Owner"))

def triple_witness(memory,triple):
    return {role:native.input_witness(memory,triple[role])for role in ROLES}

def compare_triple_witness(memory,triple,original,label,*,version_only=False):
    actual=triple_witness(memory,triple)
    if version_only:
        # Only the observed counter word may differ. Generation, live flag,
        # refs, every other Version word and every other owned byte are exact.
        for role in ROLES:
            actual[role]["version_row"][2]=original[role]["version_row"][2]
    need(actual==original,(label,"complete input-owned regions unchanged except explicitly witnessed Version counter"))

def compare_triple(run,memory,triple,expected,label,totals,queries=None):
    need(set(expected)==set(ROLES),(label,"complete three-input observation"))
    caps={};physical={}
    for ordinal,role in enumerate( ROLES):
        cap,seen=capture(memory,triple[role]);compare_capture(cap,expected[role],label+"-"+role)
        caps[role]=cap;physical[role]=seen;totals["complete_snapshot_comparisons"]+=1
        if queries is not None:
            q=run.metadata(queries[ordinal*2],queries[ordinal*2+1],triple[role],wire_expected(expected[role]),label+"-"+role)
            compare_identity(q,seen,label+"-"+role)
    return caps,physical

def read_triples(run,triples,expected,label,totals):
    commands=[]
    for index,triple in triples.items():
        for role in ROLES:
            commands.extend([(147,1,2,triple[role]),(147,1,3,triple[role])])
    records=run.call(commands,label=label+"-query",readonly=True)
    owner=run.owner(label+"-whole-owner",True);memory=run.observe.Memory(owner["bytes"])
    captures={};physical={}
    for ordinal,(index,triple)in enumerate(triples.items()):
        caps,seen=compare_triple(run,memory,triple,expected[index],label+"-%d"%index,totals,records[ordinal*6:ordinal*6+6])
        captures[index]=caps;physical[index]=seen
    return owner,memory,captures,physical

def alias_geometry(expected,*,empty=False):
    dtype,width=NAME_DTYPES[expected["dtype"]]
    need(expected["storage_bytes"]%width==0,"exact alias Storage extent")
    return dict(dtype=dtype,shape=[0]if empty else expected["shape"],
      strides=[1]if empty else expected["strides"],offset=0 if empty else expected["storage_offset"]//width,
      storage_elements=expected["storage_bytes"]//width)

def released(memory,token,label):
    slot=token&0xffffff;kind=(token>>24)&255
    need(kind==1 and 0<slot<=memory.slots,(label,"released public Tensor identity"))
    at=139264+128+(slot-1)*64
    need(memory.q(at)==token>>32 and memory.q(at+8)==0,(label,"exact released Tensor slot is no longer live"))

def begin_geometry(run,group,totals):
    need(group and len(group)<=24,"at most24 independent reference triples per process")
    indices=[row["spec"]["index"]for row in group]
    need(indices==list(range(indices[0],indices[0]+len(group))),"complete ordered group")
    commands=[];positions={};creation=[]
    for row in group:
        spec=row["spec"];index=spec["index"];roles={}
        need(row["stage"]=="operator" and set(row["before"])==set(ROLES),
             "all fixed actual constructors succeeded before this original operator observation")
        for role in ROLES:
            g=spec[role];binding=spec["bindings"][role];kind=binding["kind"]
            if kind=="new":
                need(set(binding)=={"kind"},"exact independent construction declaration")
                actual=dict(g)
                if spec["construction"][role]=="expand":
                    # The frozen Torch constructor expands a stride-one all-one
                    # base. Singleton axes retain stride1; other axes become0.
                    actual["strides"]=[1 if n==1 else 0 for n in actual["shape"]]
                else:need(spec["construction"][role]=="as_strided","exact original constructor")
                commands.append(run.create(actual));ordinal=len(commands);creation.append(ordinal)
            else:
                need(kind in("same","detached")and set(binding)=={"kind","of"}and binding["of"]in roles,
                     "declared alias refers to one already created role in this same case")
                parent=binding["of"]
                if kind=="same":
                    need(row["before"][role]==row["before"][parent],"same Tensor complete observable identity")
                    ordinal=roles[parent]
                else:
                    commands.append(run.alias(run.wire.reference(roles[parent]),g))
                    ordinal=len(commands);creation.append(ordinal)
            roles[role]=ordinal
        positions[index]={role:ordinal-1 for role,ordinal in roles.items()}
    label="group-%04d"%(indices[0]//24)
    records=run.call(commands,label=label+"-create-independent-triples")
    need(all(row["opcode"]==147 and not row["payload"]for row in records),"all actual public triple constructions")
    triples={index:{role:records[ordinal]["value"]for role,ordinal in roles.items()}for index,roles in positions.items()}
    owned=[records[i-1]["value"]for i in creation]
    need(len(owned)==len(set(owned)),"each newly constructed Tensor owns exactly one public reference")
    expected={row["spec"]["index"]:row["before"]for row in group}
    owner,memory,caps,physical=read_triples(run,triples,expected,label+"-initial-inputs",totals)
    witnesses={}
    for row in group:
        spec=row["spec"];index=spec["index"];seen=physical[index]
        relationship=triple_relation(triples[index],seen)
        need(relationship==row["input_relationship"]==row["relationship_after"],
             "all actual fixed three-input Tensor/Storage/Version relationships")
        for left,right in(("self","mask"),("self","source"),("mask","source")):
            shared=relationship[left+"--"+right]["same_storage"]
            need((seen[left]["version_handle"]==seen[right]["version_handle"])==shared,
                 "independent input Versions or truly shared detached Version")
            need((seen[left]["node"]==seen[right]["node"])==relationship[left+"--"+right]["same_tensor"],
                 "actual same Tensor or distinct detached descriptor")
        for role in ROLES:
            need(caps[index][role]["physical_hex"]==spec[role]["physical_hex"],"all original input physical bytes")
        by_node={value["node"]:value for value in seen.values()}
        holds=[value["geometry_hold"]for value in by_node.values()if value["rank"]>4]
        need(all(holds)and len(holds)==len(set(holds)),"each distinct extended descriptor owns separate geometry")
        witnesses[index]=triple_witness(memory,triples[index])
        binding_key=json.dumps(spec["bindings"],sort_keys=True,separators=(",",":"))
        totals["by_bindings"][binding_key]=totals["by_bindings"].get(binding_key,0)+1
    # Different reference cases are independently constructed. Shared identity
    # is allowed only within one case's explicitly frozen three-role bindings.
    prior={field:set()for field in("token","node","storage","version_handle","geometry_hold")}
    for index in indices:
        seen=physical[index]
        for field in prior:
            current={seen[role][field]for role in ROLES}
            if field=="geometry_hold":current.discard(0)
            need(not(current&prior[field]),("case inputs never alias another case",index,field))
            prior[field].update(current)
    totals["groups"]+=1;totals["input_triples"]+=len(group)
    return dict(group_index=indices[0]//24,triples=triples,owned=owned,witnesses=witnesses,
      original_queries=None,expected=expected,physical=physical,
      tables=arena.inspect(memory)["non_arena_live_tables"],
      holds={str(k):v for k,v in sorted(memory.geometry_holds().items())},last_index=indices[0]-1,
      group_indices=indices,initial_owner_sha256=sha(owner["bytes"]))

def mutation_proxy_expected(expected):
    # This is only a shape view of already-frozen reference bytes, never a
    # numerical expectation computed from candidate data.
    need(set(expected)==SNAPSHOT_FIELDS,"proxy starts from all17 original reference fields")
    wire_expected(expected)
    count=expected["numel"];width=expected["element_width"]
    need(isinstance(count,int)and not isinstance(count,bool)and 0<=count<=262144,
         "one legal rank1 proxy dimension within the existing147 limit")
    need(len(expected["shape"])==len(expected["strides"])
         and math.prod(expected["shape"])==count and expected["contiguous"]is True
         and contiguous(expected["shape"],expected["strides"])
         and expected["storage_offset"]==0 and expected["storage_bytes"]==count*width
         and expected["physical_hex"]==expected["logical_hex"]
         and len(bytes.fromhex(expected["physical_hex"]))==count*width,
         "proxy spans exactly the fresh canonical output Storage without padding or offset")
    need(expected["requires_grad"]==0 and expected["is_leaf"]is True
         and expected["grad_fn"]is None and expected["is_view"]is False
         and expected["base_is_none"]is True,"proxy source has the original noAD ownership domain")
    return dict(expected,shape=[count],strides=[1],contiguous=True,channels_last=False)

def mutation_proxy_references(memory,identities,original,retain_delta,version_delta,label):
    need(set(identities)==set(original)and type(retain_delta)is int and type(version_delta)is int
         and retain_delta in(0,1)and version_delta in(0,1),
         "exact proxy reference-accounting domain")
    for index,identity in identities.items():
        storage=list(original[index]["storage"]);version=list(original[index]["version"])
        need(len(storage)==len(version)==8 and storage[5]==version[3]==2 and version[2]==0,
             "original output plus original detached alias each owns one Storage and Version reference")
        storage[5]+=retain_delta;version[3]+=retain_delta;version[2]+=version_delta
        need(tuple(memory.row(2,identity["storage"]))==tuple(storage)
             and tuple(memory.row(3,identity["version_handle"]))==tuple(version),
             (label,index,"all Storage/Version words exact; only one declared retain and one declared fill"))

def create_mutation_proxies(state,run,rows,outputs,aliases,identities,totals,label):
    first_frame=run.session.frames;first_owner=len(run.owners)
    before=run.owner(label+"-proxy-baseline",True);memory=run.observe.Memory(before["bytes"])
    baseline=arena.inspect(memory,reclaimed=False)["non_arena_live_tables"]
    holds={str(k):v for k,v in sorted(memory.geometry_holds().items())}
    original={index:dict(storage=list(memory.row(2,value["storage"])),
                         version=list(memory.row(3,value["version_handle"])))
              for index,value in identities.items()}
    mutation_proxy_references(memory,identities,original,0,0,label+"-proxy-baseline")
    commands=[]
    for row in rows:
        index=row["spec"]["index"];expected=mutation_proxy_expected(row["output_alias_before_mutation"])
        ordinal=len(commands)+1
        commands.extend([run.alias(aliases[index],alias_geometry(expected)),
            (147,1,2,run.wire.reference(ordinal)),(147,1,3,run.wire.reference(ordinal))])
    records=run.call(commands,label=label+"-create-rank1-mutation-proxies")
    owner=run.owner(label+"-proxy-identities",True);memory=run.observe.Memory(owner["bytes"])
    current=arena.inspect(memory,reclaimed=False)["non_arena_live_tables"]
    expected_tables=dict(baseline);expected_tables["1"]+=len(rows)
    need(current==expected_tables,"proxy creates only the exact additional publicTensor population")
    need({str(k):v for k,v in sorted(memory.geometry_holds().items())}==holds,
         "inline rank1 proxy creates no geometry hold or geometry Storage")
    mutation_proxy_references(memory,identities,original,1,0,label+"-proxy-created")
    handles={};captures={};nodes=set()
    forbidden=set(state["owned"])|set(outputs.values())|set(aliases.values())
    forbidden_nodes={value["node"]for triple in state["physical"].values()for value in triple.values()}
    forbidden_nodes.update(memory.tensor(handle)["node"]for handle in list(outputs.values())+list(aliases.values()))
    for ordinal,row in enumerate(rows):
        index=row["spec"]["index"];value,query,read=records[ordinal*3:ordinal*3+3];handle=value["value"]
        need(value["opcode"]==147 and not value["payload"]and handle not in forbidden
             and handle not in handles.values(),"one independently owned temporary proxy per original result")
        expected=mutation_proxy_expected(row["output_alias_before_mutation"]);cap,seen=capture(memory,handle)
        compare_capture(cap,expected,label+"-proxy-before")
        q=run.metadata(query,read,handle,wire_expected(expected),label+"-proxy-before");compare_identity(q,seen,label)
        need(seen["storage"]==identities[index]["storage"]
             and seen["version_handle"]==identities[index]["version_handle"]
             and seen["rank"]==1 and seen["shape"]==[row["output"]["numel"]]
             and seen["strides"]==[1]and seen["offset"]==0
             and seen["geometry_hold"]==seen["geometry_bytes"]==0,
             "legal inline proxy shares the original full-rank output Storage and Version")
        need(seen["node"]not in nodes and seen["node"]not in forbidden_nodes,
             "proxy has its own descriptor independent of all inputs and original outputs")
        nodes.add(seen["node"]);handles[index]=handle;captures[index]=cap
        compare_triple_witness(memory,state["triples"][index],state["witnesses"][index],label+"-proxy-created")
        totals["mutation_proxy_snapshot_comparisons"]+=1;totals["complete_snapshot_comparisons"]+=1
        totals["mutation_proxy_input_witness_checks"]+=1
    need(run.session.frames-first_frame==1 and len(run.owners)-first_owner==4,
         "proxy construction retains exactly one full frame and four complete Owner observations")
    totals["mutation_proxy_frames"]+=run.session.frames-first_frame
    totals["mutation_proxy_owner_observations"]+=len(run.owners)-first_owner
    totals["mutation_proxy_aliases"]+=len(rows)
    return dict(handles=handles,before=captures,reference_rows=original,baseline_tables=baseline,
                geometry_holds=holds,before_owner_sha256=sha(before["bytes"]),created_owner_sha256=sha(owner["bytes"]))

def release_mutation_proxies(state,run,rows,outputs,aliases,identities,proxy,totals,label):
    first_frame=run.session.frames;first_owner=len(run.owners)
    commands=[]
    for row in rows:
        handle=proxy["handles"][row["spec"]["index"]]
        commands.extend([(147,1,2,handle),(147,1,3,handle)])
    records=run.call(commands,label=label+"-read-mutated-proxies",readonly=True)
    owner=run.owner(label+"-mutated-proxy-Owner",True);memory=run.observe.Memory(owner["bytes"])
    mutation_proxy_references(memory,identities,proxy["reference_rows"],1,1,label+"-proxy-mutated")
    after={}
    for ordinal,row in enumerate(rows):
        index=row["spec"]["index"];handle=proxy["handles"][index]
        expected=mutation_proxy_expected(row["output_alias_after_mutation"]);cap,seen=capture(memory,handle)
        compare_capture(cap,expected,label+"-proxy-after")
        q=run.metadata(records[ordinal*2],records[ordinal*2+1],handle,wire_expected(expected),label+"-proxy-after")
        compare_identity(q,seen,label)
        need(cap["version"]==row["output"]["version"]+1
             and seen["storage"]==identities[index]["storage"]
             and seen["version_handle"]==identities[index]["version_handle"],
             "one original reference fill propagates through the true shared Version")
        after[index]=cap;totals["mutation_proxy_snapshot_comparisons"]+=1
        totals["complete_snapshot_comparisons"]+=1
    dropped=run.call([(147,1,5,proxy["handles"][row["spec"]["index"]])for row in rows],
                     label=label+"-release-rank1-mutation-proxies")
    need(all(value["value"]==1 and not value["payload"]for value in dropped),
         "each temporary proxy public reference released exactly once")
    reclaimed=audit(run,label+"-proxies-reclaimed",proxy["baseline_tables"])
    need(reclaimed["geometry_holds"]==proxy["geometry_holds"],
         "proxy cleanup retains exactly the original full-rank geometry owners")
    final_owner=run.owner(label+"-after-proxy-release",True);memory=run.observe.Memory(final_owner["bytes"])
    mutation_proxy_references(memory,identities,proxy["reference_rows"],0,1,label+"-proxy-released")
    result={}
    for row in rows:
        index=row["spec"]["index"];handle=proxy["handles"][index]
        released(memory,handle,label+"-proxy-released")
        survivor_caps={}
        for key,original_handle in(("output_after_mutation",outputs[index]),("output_alias_after_mutation",aliases[index])):
            cap,seen=capture(memory,original_handle);compare_capture(cap,row[key],label+"-proxy-released-"+key)
            need(seen["storage"]==identities[index]["storage"]
                 and seen["version_handle"]==identities[index]["version_handle"],
                 "both original full-rank results retain the exact shared Storage and Version after proxy release")
            survivor_caps[key]=cap;totals["mutation_proxy_snapshot_comparisons"]+=1
            totals["complete_snapshot_comparisons"]+=1
        compare_triple_witness(memory,state["triples"][index],state["witnesses"][index],label+"-proxy-released")
        totals["mutation_proxy_input_witness_checks"]+=1
        result[index]=dict(handle=handle,source_alias_handle=aliases[index],rank=1,
            before=proxy["before"][index],after=after[index],original_results_after_proxy_release=survivor_caps,
            Storage=identities[index]["storage"],Version=identities[index]["version_handle"],
            baseline_owner_sha256=proxy["before_owner_sha256"],created_owner_sha256=proxy["created_owner_sha256"],
            mutated_owner_sha256=sha(owner["bytes"]),released_owner_sha256=sha(final_owner["bytes"]),
            baseline_non_arena_tables=proxy["baseline_tables"],reclaimed_non_arena_tables=reclaimed["descriptor_arena"]["non_arena_live_tables"],
            all_original_geometry_holds_retained=True,released=True)
    need(run.session.frames-first_frame==2 and len(run.owners)-first_owner==7,
         "proxy verification and cleanup retain exactly two full frames and seven complete Owner observations")
    totals["mutation_proxy_frames"]+=run.session.frames-first_frame
    totals["mutation_proxy_owner_observations"]+=len(run.owners)-first_owner
    totals["mutation_proxy_alias_releases"]+=len(rows);totals["mutation_proxy_mutations"]+=len(rows)
    totals["mutation_proxy_lifetime_audits"]+=1
    return result

def execute_batch(state,run,rows,totals):
    need(rows and len(rows)<=24,"at most24 result owners per batch")
    indices=[row["spec"]["index"]for row in rows]
    need(indices==list(range(state["last_index"]+1,state["last_index"]+1+len(rows))),"every original case in order")
    triples={index:state["triples"][index]for index in indices}
    label="cases-%06d-%06d"%(indices[0],indices[-1]);results=[]
    before=run.owner(label+"-inputs-before",True);memory=run.observe.Memory(before["bytes"])
    for row in rows:
        index=row["spec"]["index"]
        need(state["expected"][index]==row["before"]==row["input_after"],"fresh independent case input state")
        compare_triple_witness(memory,triples[index],state["witnesses"][index],label)
        totals["input_witness_checks"]+=1
    if rows[0]["status"]=="REJECTED":
        need(len(rows)==1,"every original reference rejection executes in its own transaction")
        row=rows[0];index=indices[0];triple=triples[index];status=reference_refusal_status(row)
        run.call([command(run.wire,row["spec"],triple["self"],triple["mask"],triple["source"])],label=label,error=status)
        after=run.owner(label+"-inputs-after-refusal",True);need(before==after,"complete original Owner and pointer rollback")
        _,after_memory,caps,seen=read_triples(run,triples,{index:row["input_after"]},label+"-refused-inputs",totals)
        compare_triple_witness(after_memory,triple,state["witnesses"][index],label)
        need(triple_relation(triple,seen[index])==row["input_relationship"],"all three input identities survive refusal")
        results.append(dict(index=index,group_index=state["group_index"],spec_sha256=digest(row["spec"]),
          reference_status=row["status"],native_status=status,reference_error_type=row["error_type"],reference_message=row["message"],
          input_handles=triple,inputs_after=caps[index],input_relationship=triple_relation(triple,seen[index]),
          input_regions_sha256=digest(state["witnesses"][index]),before_owner_sha256=sha(before["bytes"]),
          after_owner_sha256=sha(after["bytes"]),frame=run.session.frames,status="PASS"))
        totals["rejected"]+=1;totals["full_owner_refusals"]+=1
        totals["by_error_type"][row["error_type"]]=totals["by_error_type"].get(row["error_type"],0)+1
        category=ERROR_MESSAGES[row["message"]]
        totals["by_error_category"][category]=totals["by_error_category"].get(category,0)+1
        totals["by_operation"]["masked_scatter"]["rejected"]+=1
    else:
        need(all(row["status"]=="SUCCESS"for row in rows),"success-only operation batch")
        commands=[]
        for row in rows:
            triple=triples[row["spec"]["index"]];ordinal=len(commands)+1
            commands.extend([command(run.wire,row["spec"],triple["self"],triple["mask"],triple["source"]),
                             (147,1,2,run.wire.reference(ordinal)),(147,1,3,run.wire.reference(ordinal))])
        records=run.call(commands,label=label+"-scatter")
        after=run.owner(label+"-complete-result-Owner",True);memory=run.observe.Memory(after["bytes"])
        outputs={};identities={};aliases={};result_by_index={}
        for ordinal,row in enumerate(rows):
            index=row["spec"]["index"];triple=triples[index];value,query,read=records[ordinal*3:ordinal*3+3]
            need(value["opcode"]==161 and not value["payload"],"exact161 result response")
            output=value["value"];q=run.metadata(query,read,output,wire_expected(row["output"]),label+"-output")
            cap,seen=capture(memory,output);compare_capture(cap,row["output"],label+"-output-%d"%index)
            compare_identity(q,seen,label);totals["complete_snapshot_comparisons"]+=1
            input_caps,input_seen=compare_triple(run,memory,triple,row["input_after"],label,totals)
            compare_triple_witness(memory,triple,state["witnesses"][index],label)
            relationship={role:dict(same_tensor=output==triple[role],
              same_storage=seen["storage"]==input_seen[role]["storage"])for role in ROLES}
            need(relationship==row["output_relationship"]and not any(value for item in relationship.values()for value in item.values()),
                 "fresh independent output Tensor and Storage against all three inputs")
            need(cap["version"]==0 and cap["storage_offset"]==0 and cap["requires_grad"]==0 and cap["is_leaf"]
                 and cap["grad_fn"]is None and not cap["is_view"]and cap["base_is_none"],"actual fresh output including empty")
            need(cap["shape"]==row["output"]["shape"]and cap["strides"]==row["output"]["strides"]
                 and cap["contiguous"]==row["output"]["contiguous"],"actual full-rank fixed broadcast output layout")
            outputs[index]=output;identities[index]=seen
            result=dict(index=index,group_index=state["group_index"],spec_sha256=digest(row["spec"]),
              reference_status="SUCCESS",native_status=0,input_handles=triple,output_handle=output,query=list(q),
              output_capture=cap,input_after=input_caps,input_relationship=triple_relation(triple,input_seen),output_relationship=relationship,
              input_regions_sha256=digest(state["witnesses"][index]),before_owner_sha256=sha(before["bytes"]),
              after_owner_sha256=sha(after["bytes"]),frame=run.session.frames,status="PASS")
            results.append(result);result_by_index[index]=result
            totals["success"]+=1;totals["by_operation"]["masked_scatter"]["success"]+=1
            totals["output_elements"]+=cap["numel"];totals["empty_outputs"]+=int(cap["numel"]==0)
        all_input=[x for seen in state["physical"].values()for x in seen.values()]
        for field in("token","storage","version_handle","node"):
            values=[seen[field]for seen in identities.values()]
            need(len(values)==len(set(values))and not(set(values)&{x[field]for x in all_input}),"each output has distinct "+field)
        output_holds=[value["geometry_hold"]for value in identities.values()if value["geometry_hold"]]
        need(len(output_holds)==len(set(output_holds))and not(set(output_holds)&{x["geometry_hold"]for x in all_input}),
             "every extended output owns geometry independent from every input and other output")
        alias_commands=[]
        for row in rows:
            index=row["spec"]["index"];ordinal=len(alias_commands)+1
            alias_commands.extend([run.alias(outputs[index],alias_geometry(row["output"])),
              (147,1,2,run.wire.reference(ordinal)),(147,1,3,run.wire.reference(ordinal))])
        alias_records=run.call(alias_commands,label=label+"-output-detached-aliases")
        alias_owner=run.owner(label+"-alias-identities",True);alias_memory=run.observe.Memory(alias_owner["bytes"])
        for ordinal,row in enumerate(rows):
            index=row["spec"]["index"];value,query,read=alias_records[ordinal*3:ordinal*3+3]
            alias=value["value"];cap,seen=capture(alias_memory,alias)
            need(value["opcode"]==147 and not value["payload"],"public detached output alias created")
            compare_capture(cap,row["output_alias_before_mutation"],label+"-alias-before")
            q=run.metadata(query,read,alias,wire_expected(row["output_alias_before_mutation"]),label);compare_identity(q,seen,label)
            relationship=dict(same_tensor=alias==outputs[index],same_storage=seen["storage"]==identities[index]["storage"])
            need(relationship==row["output_alias_relationship"]=={"same_tensor":False,"same_storage":True},"original detached alias relation")
            need(seen["version_handle"]==identities[index]["version_handle"],"true shared output Version through detached alias")
            need(seen["node"]!=identities[index]["node"],"detached output alias has a distinct physical descriptor")
            if seen["rank"]>4:
                need(seen["geometry_hold"]and seen["geometry_hold"]!=identities[index]["geometry_hold"],
                     "extended detached output alias owns a distinct geometry object")
            else:need(seen["geometry_hold"]==0,"inline output alias has no extended geometry")
            original,_=capture(alias_memory,outputs[index]);compare_capture(original,row["output"],label+"-output-before-fill")
            compare_triple_witness(alias_memory,triples[index],state["witnesses"][index],label)
            aliases[index]=alias;totals["complete_snapshot_comparisons"]+=2
            result_by_index[index].update(output_alias_handle=alias,output_alias_before_mutation=cap,output_alias_relationship=relationship)
        need(len(set(aliases.values()))==len(aliases)and not(set(aliases.values())&set(list(outputs.values())+state["owned"])),
             "all new aliases own distinct public references")
        alias_physical=[alias_memory.tensor(handle)for handle in aliases.values()]
        alias_nodes=[value["node"]for value in alias_physical]
        need(len(alias_nodes)==len(set(alias_nodes))and not(set(alias_nodes)&{x["node"]for x in all_input})
             and not(set(alias_nodes)&{x["node"]for x in identities.values()}),
             "every detached output alias has its own descriptor independent from all inputs and outputs")
        alias_holds=[value["geometry_hold"]for value in alias_physical if value["geometry_hold"]]
        need(len(alias_holds)==len(set(alias_holds))and not(set(alias_holds)&set(output_holds))
             and not(set(alias_holds)&{x["geometry_hold"]for x in all_input}),
             "every extended detached output alias owns geometry independent from all live descriptors")
        proxy=create_mutation_proxies(state,run,rows,outputs,aliases,identities,totals,label)
        fill=run.call([(100,proxy["handles"][row["spec"]["index"]],FILL_TWO[row["spec"]["self"]["dtype"]],1)for row in rows],
                      label=label+"-fill-two-through-rank1-proxy-of-output-alias")
        need(all(value["value"]==1 and not value["payload"]for value in fill),"legacy typed fill exact scalar success response")
        read_commands=[]
        for row in rows:
            index=row["spec"]["index"]
            for handle in(outputs[index],aliases[index]):read_commands.extend([(147,1,2,handle),(147,1,3,handle)])
        mutation_records=run.call(read_commands,label=label+"-mutated-results",readonly=True)
        mutated=run.owner(label+"-mutated-Owner",True);mutated_memory=run.observe.Memory(mutated["bytes"])
        for ordinal,row in enumerate(rows):
            index=row["spec"]["index"];result=result_by_index[index]
            need(row["fill_returns_same_alias"]is True,"actual fixed fill retained alias identity")
            for position,(handle,key)in enumerate(((outputs[index],"output_after_mutation"),(aliases[index],"output_alias_after_mutation"))):
                cap,seen=capture(mutated_memory,handle);compare_capture(cap,row[key],label+"-"+key)
                q=run.metadata(mutation_records[ordinal*4+position*2],mutation_records[ordinal*4+position*2+1],handle,wire_expected(row[key]),label)
                compare_identity(q,seen,label);need(cap["version"]==row["output"]["version"]+1,"one actual output Version increment including empty")
                for field in("storage","version_handle"):
                    need(seen[field]==identities[index][field],"mutation retains shared output "+field)
                result[key]=cap;totals["complete_snapshot_comparisons"]+=1
            caps,_=compare_triple(run,mutated_memory,triples[index],row["inputs_after_output_mutation"],label,totals)
            compare_triple_witness(mutated_memory,triples[index],state["witnesses"][index],label)
            result.update(inputs_after_output_mutation=caps,mutated_owner_sha256=sha(mutated["bytes"]))
        proxy_results=release_mutation_proxies(state,run,rows,outputs,aliases,identities,proxy,totals,label)
        for row in rows:
            index=row["spec"]["index"];result_by_index[index]["mutation_proxy"]=proxy_results[index]
        first=[];survivors={}
        for row in rows:
            index=row["spec"]["index"];order=row["release_order"]
            need(order==("alias_then_output"if index%2 else"output_then_alias"),"original interleaved result release order")
            released_handle=aliases[index]if order=="alias_then_output"else outputs[index]
            survivors[index]=outputs[index]if order=="alias_then_output"else aliases[index]
            first.append((147,1,5,released_handle));totals["by_release_order"][order]+=1
        dropped=run.call(first,label=label+"-first-result-release")
        need(all(value["value"]==1 and not value["payload"]for value in dropped),"first independently owned result references released")
        survivor_commands=[]
        for handle in survivors.values():survivor_commands.extend([(147,1,2,handle),(147,1,3,handle)])
        survivor_records=run.call(survivor_commands,label=label+"-survivors",readonly=True)
        survivor_owner=run.owner(label+"-survivor-Owner",True);survivor_memory=run.observe.Memory(survivor_owner["bytes"])
        for ordinal,row in enumerate(rows):
            index=row["spec"]["index"];handle=survivors[index]
            cap,seen=capture(survivor_memory,handle);compare_capture(cap,row["output_survivor"],label+"-survivor")
            q=run.metadata(survivor_records[ordinal*2],survivor_records[ordinal*2+1],handle,wire_expected(row["output_survivor"]),label)
            compare_identity(q,seen,label);released(survivor_memory,first[ordinal][3],label)
            need(seen["storage"]==identities[index]["storage"]and seen["version_handle"]==identities[index]["version_handle"],
                 "survivor retains actual Storage and Version after other public owner released")
            result_by_index[index].update(release_order=row["release_order"],output_survivor=cap,
              survivor_handle=handle,survivor_owner_sha256=sha(survivor_owner["bytes"]))
            totals["complete_snapshot_comparisons"]+=1
        dropped=run.call([(147,1,5,handle)for handle in survivors.values()],label=label+"-second-result-release")
        need(all(value["value"]==1 and not value["payload"]for value in dropped),"remaining output references released")
        reclaimed=audit(run,label+"-results-reclaimed",state["tables"])
        need(reclaimed["geometry_holds"]==state["holds"],"exact original input geometry ownership after output releases")
        _,post_memory,caps,_=read_triples(run,triples,{row["spec"]["index"]:row["inputs_after_output_release"]for row in rows},
                                       label+"-inputs-after-output-release",totals)
        for row in rows:
            index=row["spec"]["index"];compare_triple_witness(post_memory,triples[index],state["witnesses"][index],label)
            result_by_index[index]["inputs_after_output_release"]=caps[index]
            result_by_index[index]["input_version_witnesses"]=[]
        totals["mutation_aliases"]+=len(rows);totals["mutation_alias_releases"]+=len(rows)
        totals["output_mutations"]+=len(rows);totals["output_releases"]+=len(rows)
        for witness_ordinal,role in enumerate(ROLES):
            witness_commands=[]
            for row in rows:
                index=row["spec"]["index"];w=row["input_version_witnesses"][witness_ordinal]
                need(w["target"]==role and w["fill_returns_same_tensor"]is True,"original ordered empty Version witness")
                ordinal=len(witness_commands)+1
                witness_commands.extend([run.alias(triples[index][role],alias_geometry(w["alias_before"],empty=True)),
                  (147,1,2,run.wire.reference(ordinal)),(147,1,3,run.wire.reference(ordinal))])
            witness_records=run.call(witness_commands,label=label+"-empty-version-alias-"+role)
            witness_owner=run.owner(label+"-version-alias-Owner-"+role,True);witness_memory=run.observe.Memory(witness_owner["bytes"])
            witness_handles={};witness_results={}
            for ordinal,row in enumerate(rows):
                index=row["spec"]["index"];w=row["input_version_witnesses"][witness_ordinal]
                value,query,read=witness_records[ordinal*3:ordinal*3+3];handle=value["value"]
                need(value["opcode"]==147 and not value["payload"]and handle not in state["owned"],"new empty detached Version witness")
                cap,seen=capture(witness_memory,handle);compare_capture(cap,w["alias_before"],label+"-empty-alias-before")
                q=run.metadata(query,read,handle,wire_expected(w["alias_before"]),label);compare_identity(q,seen,label)
                target=witness_memory.tensor(triples[index][role])
                need(seen["storage"]==target["storage"]and seen["version_handle"]==target["version_handle"]
                     and seen["numel"]==0 and seen["shape"]==[0]and seen["strides"]==[1]and seen["offset"]==0,
                     "empty witness shares real Storage and Version without data access")
                witness_handles[index]=handle;witness_results[index]=dict(target=role,handle=handle,alias_before=cap)
                totals["complete_snapshot_comparisons"]+=1
            need(len(set(witness_handles.values()))==len(rows),"all temporary witness handles independently owned")
            filled=run.call([(100,witness_handles[row["spec"]["index"]],FILL_TWO[row["spec"][role]["dtype"]],1)for row in rows],
                            label=label+"-empty-Version-increment-"+role)
            need(all(value["value"]==1 and not value["payload"]for value in filled),"actual empty fill returns exact success")
            read_commands=[]
            for handle in witness_handles.values():read_commands.extend([(147,1,2,handle),(147,1,3,handle)])
            witness_after=run.call(read_commands,label=label+"-empty-alias-after-"+role,readonly=True)
            post_owner,post_memory,caps,physical=read_triples(run,triples,
              {row["spec"]["index"]:row["input_version_witnesses"][witness_ordinal]["inputs_after"]for row in rows},
              label+"-three-input-Versions-after-"+role,totals)
            for ordinal,row in enumerate(rows):
                index=row["spec"]["index"];w=row["input_version_witnesses"][witness_ordinal]
                cap,seen=capture(post_memory,witness_handles[index]);compare_capture(cap,w["alias_after"],label+"-empty-alias-after")
                q=run.metadata(witness_after[ordinal*2],witness_after[ordinal*2+1],witness_handles[index],wire_expected(w["alias_after"]),label)
                compare_identity(q,seen,label)
                relationship=triple_relation(triples[index],physical[index]);need(relationship==w["relationship_after"],"actual shared or independent Version propagation")
                witness_results[index].update(alias_after=cap,inputs_after=caps[index],relationship_after=relationship,
                  after_owner_sha256=sha(post_owner["bytes"]),fill_returns_same_tensor=True)
                totals["complete_snapshot_comparisons"]+=1
            dropped=run.call([(147,1,5,handle)for handle in witness_handles.values()],label=label+"-release-empty-witnesses-"+role)
            need(all(value["value"]==1 and not value["payload"]for value in dropped),"every empty witness independently released")
            reclaimed=audit(run,label+"-witnesses-reclaimed-"+role,state["tables"])
            need(reclaimed["geometry_holds"]==state["holds"],"no witness geometry or Storage leaked")
            restored_memory=run.observe.Memory(run.owner(label+"-released-witness-inputs-"+role,True)["bytes"])
            for row in rows:
                index=row["spec"]["index"]
                compare_triple_witness(restored_memory,triples[index],state["witnesses"][index],label,version_only=True)
                witness_results[index]["release_owner_sha256"]=reclaimed["owner_sha256"]
                result_by_index[index]["input_version_witnesses"].append(witness_results[index])
                totals["input_witness_checks"]+=1
            totals["input_version_aliases"]+=len(rows);totals["input_version_alias_releases"]+=len(rows);totals["input_version_mutations"]+=len(rows)
        _,final_memory,caps,_=read_triples(run,triples,
          {row["spec"]["index"]:row["inputs_after_all_witness_releases"]for row in rows},label+"-final-input-states",totals)
        for row in rows:
            index=row["spec"]["index"]
            compare_triple_witness(final_memory,triples[index],state["witnesses"][index],label,version_only=True)
            state["expected"][index]=row["inputs_after_all_witness_releases"]
            result_by_index[index]["inputs_after_all_witness_releases"]=caps[index]
        totals["successful_batches"]+=1
    for row in rows:
        if row["spec"]["category"]=="rawBool_layout_tail_cross":
            totals["raw_bool_characterization_cases"]+=1
    totals["cases"]+=len(rows);state["last_index"]=indices[-1]
    return results

def finish_geometry(state,run,totals):
    need(state["last_index"]==state["group_indices"][-1],"all fixed group cases completed")
    owner,memory,caps,_=read_triples(run,state["triples"],state["expected"],"group-final-inputs",totals)
    for index,triple in state["triples"].items():
        compare_triple_witness(memory,triple,state["witnesses"][index],"group-final-inputs",version_only=True)
        totals["input_witness_checks"]+=1
    records=run.call([(147,1,5,handle)for handle in reversed(state["owned"])],label="group-release-unique-public-inputs")
    need(all(row["value"]==1 and not row["payload"]for row in records),"each actual input public reference released once")
    result=audit(run,"group-all-non-arena-objects-empty");totals["input_releases"]+=len(state["owned"])
    return dict(group_index=state["group_index"],cases=state["group_indices"],input_public_references=len(state["owned"]),
      final_inputs_sha256=digest(caps),before_release_owner_sha256=sha(owner["bytes"]),**result)

def protocol_plan(wire,handles,queries):
    x,mask,source=(handles[role]for role in ROLES)
    plan=[]
    def request(left=x,middle=mask,right=source,version=1,action=1,reserved=(0,0)):
        return(161,version,action,left,middle,right,*reserved)
    def add(label,commands,status=7,late=False):
        need(label not in{row["label"]for row in plan},"unique explicit protocol control label")
        plan.append(dict(label=label,commands=commands,status=status,late=late))
    for value in(0,2,MASK):
        add("invalid-version-%d"%value,[request(version=value)])
        add("version-before-invalid-handles-%d"%value,[request(0,0,0,version=value)])
    for value in(0,2,3,MASK):
        add("invalid-action-%d"%value,[request(action=value)])
        add("action-before-invalid-handles-%d"%value,[request(0,0,0,action=value)])
    # Word5 is now the source handle. Only the two actual reserved words are
    # refused; the former masked_select third-reserved test is not misapplied.
    for slot in range(2):
        for value in(1,MASK):
            reserved=[0,0];reserved[slot]=value
            add("reserved-%d-%d"%(slot,value),[request(reserved=reserved)])
            add("reserved-before-invalid-handles-%d-%d"%(slot,value),[request(0,0,0,reserved=reserved)])
    for role in ROLES:
        q=queries[role]
        for ordinal,value in enumerate((0,MASK,q[6],q[7],q[12],wire.reference(1))):
            args=[x,mask,source];args[ROLES.index(role)]=value
            add("invalid-%s-handle-%d"%(role,ordinal),[request(*args)],1)
    for dtype in(0,2,4,5,6):
        add("mask-dtype-%d"%dtype,[request(x,handles["wrong-mask-%d"%dtype],source)])
        add("mask-dtype-before-broadcast-%d"%dtype,
            [request(handles["incompatible-self"],handles["wrong-mask-%d"%dtype],source)])
    for dtype in(1,2,4,5,6):
        add("source-dtype-%d"%dtype,[request(x,mask,handles["wrong-source-%d"%dtype])],2)
        add("source-dtype-before-empty-%d"%dtype,
            [request(handles["empty-self"],handles["empty-mask"],handles["wrong-source-%d"%dtype])],2)
    add("self-requires-grad",[request(handles["gradient"],handles["vector-mask"],source)])
    add("self-history",[request(handles["gradient-result"],handles["vector-mask"],source)])
    add("source-requires-grad",[request(x,mask,handles["gradient"])])
    add("source-history",[request(x,mask,handles["gradient-result"])])
    add("non-Bool-gradient-mask",[request(handles["gradient"],handles["gradient"],source)])
    add("incompatible-nonempty-broadcast",[request(handles["incompatible-self"],handles["incompatible-mask"],source)],2)
    add("source-one-short",[request(x,mask,handles["short-source"])],2)
    add("source-empty-selected",[request(x,mask,handles["empty-source"])],2)
    add("self-lookup-before-invalid-mask-source",[request(0,0,0)],1)
    add("mask-lookup-before-invalid-source",[request(x,0,0)],1)
    add("source-lookup-before-mask-dtype",[request(x,handles["wrong-mask-0"],0)],1)
    add("forward-local-self-reference",[request(wire.reference(2),mask,source),handles["create-self"]],1)
    add("forward-local-mask-reference",[request(x,wire.reference(2),source),handles["create-mask"]],1)
    add("forward-local-source-reference",[request(x,mask,wire.reference(2)),handles["create-source"]],1)
    # Each prefix has an actual semantic effect. All effects must be rolled
    # back by the same original public step transaction on the final error.
    late=(
      ("new-self-output-format",[handles["create-self"],request(wire.reference(1),mask,source),request(version=0)],7),
      ("alias-output-mask-dtype",[handles["alias-self"],request(wire.reference(1),mask,source),
        request(x,handles["wrong-mask-0"],source)],7),
      ("output-release-stale",[request(),(147,1,5,wire.reference(1)),request(0,mask,source)],1),
      ("mutation-output-broadcast",[(100,handles["gradient"],0x40000000,1),request(),
        request(handles["incompatible-self"],handles["incompatible-mask"],source)],2),
      ("release-self-use",[(147,1,5,x),request()],1),
      ("result-reserved",[request(),request(reserved=(0,1))],7),
      ("same-three-Tensor-output-action",[request(handles["bool-self"],handles["bool-self"],handles["bool-self"]),request(action=0)],7),
      ("empty-output-mask-type",[request(handles["empty-self"],handles["empty-mask"],source),
        request(x,handles["wrong-mask-2"],source)],7))
    for label,commands,status in late:add("late-"+label,commands,status,True)
    need(len(plan)==82 and sum(row["late"]for row in plan)==8,"82 protocol transactions include all eight late failures")
    return plan

def protocol_controls(run,recipes,totals):
    fixed=recipes.rows();wire=run.wire;owned=[];handles={}
    def choose(predicate):
        values=[row for row in fixed if predicate(row)]
        need(values,"fixed protocol fixture exists in the original full38472 corpus")
        return values[0]
    def create(geometry,label):
        record=run.call([run.create(geometry)],label=label)[0]
        need(record["opcode"]==147 and not record["payload"],"protocol fixture public Tensor created")
        owned.append(record["value"]);return record["value"]
    good=choose(lambda row:row["category"]=="source_length_and_layout"
      and row["self"]["rank"]==row["mask"]["rank"]==row["source"]["rank"]==5
      and row["self"]["dtype"]==0 and row["mask"]["dtype"]==1 and row["source"]["dtype"]==0
      and row["self"]["shape"]==row["mask"]["shape"]and row["self"]["numel"]>0
      and row["self"]["layout"]==row["mask"]["layout"]==row["source"]["layout"]=="C"
      and row["mask"]["pattern"]=="true" and row["details"]["source_policy"]=="exact")
    for role in ROLES:
        handles[role]=create(good[role],"controls-"+role)
        handles["create-"+role]=run.create(good[role])
    handles["alias-self"]=run.alias(handles["self"],good["self"])
    queries={role:native.words(run.call([(147,1,2,handles[role])],label="controls-query-"+role,readonly=True)[0]["payload"])
             for role in ROLES}
    need(all(queries[role][12]for role in ROLES),"all three control inputs have real extended-geometry handles")
    for dtype in(0,2,4,5,6):
        row=choose(lambda row:row["details"].get("parent160_category")=="non_bool_mask"
          and row["mask"]["dtype"]==dtype and row["mask"]["rank"]==5)
        handles["wrong-mask-%d"%dtype]=create(row["mask"],"controls-non-Bool-mask-%d"%dtype)
    for dtype in(1,2,4,5,6):
        row=choose(lambda row:row["category"]=="source_dtype_mismatch" and row["self"]["dtype"]==0
          and row["self"]["rank"]==5 and row["source"]["dtype"]==dtype)
        handles["wrong-source-%d"%dtype]=create(row["source"],"controls-wrong-source-dtype-%d"%dtype)
    mismatch=choose(lambda row:row["details"].get("parent160_category")=="all_ranks_incompatible_nonempty"
      and row["self"]["rank"]==5 and row["self"]["dtype"]==0 and row["mask"]["pattern"]=="true")
    handles["incompatible-self"]=create(mismatch["self"],"controls-incompatible-self")
    handles["incompatible-mask"]=create(mismatch["mask"],"controls-incompatible-mask")
    empty=choose(lambda row:row["self"]["rank"]==5 and not row["self"]["numel"]
      and row["details"].get("parent160_category","").startswith("all_ranks_empty_one_")
      and row["self"]["dtype"]==0 and row["mask"]["pattern"]=="true")
    handles["empty-self"]=create(empty["self"],"controls-empty-self")
    handles["empty-mask"]=create(empty["mask"],"controls-empty-mask")
    for policy,label in(("one_short","short-source"),("empty","empty-source")):
        row=choose(lambda row:row["category"]=="source_length_and_layout"
          and row["self"]==good["self"] and row["mask"]==good["mask"]
          and row["details"]["source_policy"]==policy and row["source"]["layout"]=="C")
        handles[label]=create(row["source"],"controls-"+label)
    boolean=choose(lambda row:row["self"]["rank"]==5 and row["self"]["dtype"]==1
      and row["self"]["numel"]and row["self"]["layout"]=="C"and row["self"]["pattern"]=="true")
    handles["bool-self"]=create(boolean["self"],"controls-same-three-Bool-Tensor")
    vector=choose(lambda row:row["self"]["shape"]==[2]and row["mask"]["shape"]==[2]
      and row["mask"]["dtype"]==1 and row["mask"]["pattern"]=="true")
    handles["vector-mask"]=create(vector["mask"],"controls-gradient-vector-mask")
    values=run.call([wire.tensor((2,),(2,-3),requires=1),(6,wire.reference(1))],label="controls-gradient-and-history")
    need(all(not row["payload"]for row in values),"two real public AD control handles")
    handles["gradient"]=values[0]["value"];handles["gradient-result"]=values[1]["value"]
    owned.extend([handles["gradient"],handles["gradient-result"]])
    plan=protocol_plan(wire,handles,queries)
    for row in plan:
        run.call(row["commands"],label=row["label"],error=row["status"])
        totals["protocol_refusals"]+=1;totals["late_failure_transactions"]+=int(row["late"])
    survival=[]
    for role in ROLES:survival.extend([(147,1,2,handles[role]),(147,1,3,handles[role])])
    run.call(survival,label="controls-all-three-inputs-survive",readonly=True)
    dropped=run.call([(147,1,5,value)for value in reversed(owned)],label="controls-release-all-inputs")
    need(all(row["value"]==1 and not row["payload"]for row in dropped),"every protocol fixture reference released")
    for label,args in(("all-three-stale",[handles[role]for role in ROLES]),
      ("stale-self-zero-mask-source",[handles["self"],0,0]),("zero-self-stale-mask-source",[0,handles["mask"],handles["source"]])):
        run.call([(161,1,1,*args,0,0)],label=label,error=1);totals["protocol_refusals"]+=1
    return dict(protocol_plan=[dict(label=row["label"],status=row["status"],late=row["late"],
      request_sha256=sha(wire.packet(row["commands"])))for row in plan],
      post_release_refusals=3,**audit(run,"controls-all-non-arena-objects-empty"))
