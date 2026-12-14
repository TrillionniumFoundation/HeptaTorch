#!/usr/bin/env python3
"""Exact fixed20640 two-input masked_select observations, complete Owner transactions and lifetimes."""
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
ACTIONS={"masked_select":1}
SNAPSHOT_FIELDS={"shape","strides","numel","storage_offset","storage_bytes","version","requires_grad","is_leaf",
 "grad_fn","physical_hex","logical_hex","contiguous","channels_last","dtype","element_width","is_view","base_is_none"}
MASK=(1<<64)-1
arena=native.module(HERE/"arena.py","masked160_exact_descriptor_arena","9efe7ca7aa7a99db8fd4e3799866218a1aa60ea8a81b8f8c4afcec4bd275ad45")
# This is the whole published parent source proof. Admission additionally proves
# its complete allocation closure is byte-identical in the new candidate.
ARENA_SOURCE=arena.verify_source(HERE.parent/"rankn_i64_count_nonzero_qualification_v1")

def counters():
    return dict(groups=0,input_pairs=0,cases=0,success=0,rejected=0,output_elements=0,
        successful_batches=0,input_witness_checks=0,complete_snapshot_comparisons=0,
        full_owner_refusals=0,output_releases=0,input_releases=0,protocol_refusals=0,
        late_failure_transactions=0,mutation_aliases=0,mutation_alias_releases=0,
        output_mutations=0,input_version_aliases=0,input_version_alias_releases=0,
        input_version_mutations=0,empty_outputs=0,raw_bool_characterization_cases=0,
        by_error_type={},by_operation={"masked_select":dict(success=0,rejected=0)},
        by_relation={name:0 for name in("independent","same_tensor","detached_alias")},
        by_release_order={name:0 for name in("alias_then_output","output_then_alias")})

def command(wire,spec,input_handle,mask_handle):
    need(spec["operation"]=="masked_select" and set(spec)=={"index","operation","category","input","mask","relation"},
         "exact frozen two-input masked_select specification")
    need(spec["relation"]in("independent","same_tensor","detached_alias"),"declared input relation")
    return (160,1,1,input_handle,mask_handle,0,0,0)

def reference_refusal_status(row):
    need(row["status"]=="REJECTED" and row["error_type"]=="RuntimeError" and isinstance(row["message"],str),
         "complete original actual masked_select exception")
    spec=row["spec"];need(spec["operation"]=="masked_select","exact rejected operator")
    if spec["mask"]["dtype"]!=1:return 7
    left=spec["input"]["shape"];right=spec["mask"]["shape"];rank=max(len(left),len(right))
    left=[1]*(rank-len(left))+left;right=[1]*(rank-len(right))+right
    need(any(a!=b and a!=1 and b!=1 for a,b in zip(left,right)),
         "original Bool-mask rejection has an actual incompatible broadcast dimension")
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

def pair_relation(pair,physical):
    return dict(same_tensor=pair["input"]==pair["mask"],
      same_storage=physical["input"]["storage"]==physical["mask"]["storage"],
      input_version=physical["input"]["version"],mask_version=physical["mask"]["version"])

def compare_identity(query,physical,label):
    need(query[6]==physical["storage"]and query[7]==physical["version_handle"]
         and query[12]==physical["geometry_hold"]and query[13]==physical["geometry_bytes"],
         (label,"all queried identities match the actual complete Owner"))

def pair_witness(memory,pair):
    return {role:native.input_witness(memory,pair[role])for role in("input","mask")}

def compare_pair_witness(memory,pair,original,label,*,version_only=False):
    actual=pair_witness(memory,pair)
    if version_only:
        # Only the observed counter word may differ. Generation, live flag,
        # refs, every other Version word and every other owned byte are exact.
        for role in("input","mask"):
            actual[role]["version_row"][2]=original[role]["version_row"][2]
    need(actual==original,(label,"complete input-owned regions unchanged except explicitly witnessed Version counter"))

def compare_pair(run,memory,pair,expected,label,totals,queries=None):
    need(set(expected)=={"input","mask"},(label,"complete two-input observation"))
    caps={};physical={}
    for ordinal,role in enumerate(("input","mask")):
        cap,seen=capture(memory,pair[role]);compare_capture(cap,expected[role],label+"-"+role)
        caps[role]=cap;physical[role]=seen;totals["complete_snapshot_comparisons"]+=1
        if queries is not None:
            q=run.metadata(queries[ordinal*2],queries[ordinal*2+1],pair[role],wire_expected(expected[role]),label+"-"+role)
            compare_identity(q,seen,label+"-"+role)
    return caps,physical

def read_pairs(run,pairs,expected,label,totals):
    commands=[]
    for index,pair in pairs.items():
        for role in("input","mask"):
            commands.extend([(147,1,2,pair[role]),(147,1,3,pair[role])])
    records=run.call(commands,label=label+"-query",readonly=True)
    owner=run.owner(label+"-whole-owner",True);memory=run.observe.Memory(owner["bytes"])
    captures={};physical={}
    for ordinal,(index,pair)in enumerate(pairs.items()):
        caps,seen=compare_pair(run,memory,pair,expected[index],label+"-%d"%index,totals,records[ordinal*4:ordinal*4+4])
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
    need(group and len(group)<=24,"at most24 independent input pairs per native child")
    indices=[row["spec"]["index"]for row in group]
    need(indices==list(range(indices[0],indices[0]+len(group)))and indices[0]%24==0,
         "fixed consecutive24-case partition")
    commands=[];positions={};creation=[]
    for row in group:
        spec=row["spec"];index=spec["index"];relation=spec["relation"]
        commands.append(run.create(spec["input"]));left=len(commands);creation.append(left)
        if relation=="same_tensor":
            need(spec["mask"]==spec["input"],"same Tensor has the exact same geometry and bytes")
            right=left
        elif relation=="detached_alias":
            commands.append(run.alias(run.wire.reference(left),spec["mask"]));right=len(commands);creation.append(right)
        else:
            need(relation=="independent","fixed input relation")
            commands.append(run.create(spec["mask"]));right=len(commands);creation.append(right)
        positions[index]={"input":left-1,"mask":right-1}
    label="group-%04d"%(indices[0]//24)
    records=run.call(commands,label=label+"-create-independent-pairs")
    need(all(row["opcode"]==147 and not row["payload"]for row in records),"all actual public pair constructions")
    pairs={index:{role:records[ordinal]["value"]for role,ordinal in roles.items()}for index,roles in positions.items()}
    owned=[records[i-1]["value"]for i in creation]
    need(len(owned)==len(set(owned)),"each constructed input has exactly one independently owned public reference")
    expected={row["spec"]["index"]:row["before"]for row in group}
    owner,memory,caps,physical=read_pairs(run,pairs,expected,label+"-initial-inputs",totals)
    witnesses={}
    for row in group:
        spec=row["spec"];index=spec["index"];seen=physical[index]
        need(pair_relation(pairs[index],seen)==row["input_relationship"],"actual fixed pair Tensor/Storage/Version relation")
        shared=spec["relation"]!="independent"
        need((seen["input"]["version_handle"]==seen["mask"]["version_handle"])==shared,
             "independent input Versions or truly shared detached Version")
        for role in("input","mask"):
            need(caps[index][role]["physical_hex"]==spec[role]["physical_hex"],"all original input physical bytes")
        if spec["relation"]=="detached_alias":
            need(seen["input"]["node"]!=seen["mask"]["node"],"distinct detached descriptors")
            holds=[seen[role]["geometry_hold"]for role in("input","mask")if seen[role]["rank"]>4]
            need(len(holds)==len(set(holds)),"detached extended inputs own separate geometry")
        witnesses[index]=pair_witness(memory,pairs[index])
        totals["by_relation"][spec["relation"]]+=1
    # Separate reference cases are separately constructed, including when their
    # bytes happen to match. Only the explicitly shared pair may share identity.
    prior={field:set()for field in("token","node","storage","version_handle","geometry_hold")}
    for index in indices:
        seen=physical[index]
        for field in prior:
            current={seen[role][field]for role in("input","mask")}
            if field=="geometry_hold":current.discard(0)
            need(not(current&prior[field]),("case inputs never alias another case",index,field))
            prior[field].update(current)
    totals["groups"]+=1;totals["input_pairs"]+=len(group)
    return dict(group_index=indices[0]//24,pairs=pairs,owned=owned,witnesses=witnesses,
      original_queries=None,expected=expected,physical=physical,
      tables=arena.inspect(memory)["non_arena_live_tables"],
      holds={str(k):v for k,v in sorted(memory.geometry_holds().items())},last_index=indices[0]-1,
      group_indices=indices,initial_owner_sha256=sha(owner["bytes"]))

def execute_batch(state,run,rows,totals):
    need(rows and len(rows)<=24,"at most24 result owners per batch")
    indices=[row["spec"]["index"]for row in rows]
    need(indices==list(range(state["last_index"]+1,state["last_index"]+1+len(rows))),"every original case in order")
    pairs={index:state["pairs"][index]for index in indices}
    label="cases-%06d-%06d"%(indices[0],indices[-1]);results=[]
    before=run.owner(label+"-inputs-before",True);memory=run.observe.Memory(before["bytes"])
    for row in rows:
        index=row["spec"]["index"]
        need(state["expected"][index]==row["before"]==row["input_after"],"fresh independent case input state")
        compare_pair_witness(memory,pairs[index],state["witnesses"][index],label)
        totals["input_witness_checks"]+=1
    if rows[0]["status"]=="REJECTED":
        need(len(rows)==1,"every original reference rejection executes in its own transaction")
        row=rows[0];index=indices[0];pair=pairs[index];status=reference_refusal_status(row)
        run.call([command(run.wire,row["spec"],pair["input"],pair["mask"])],label=label,error=status)
        after=run.owner(label+"-inputs-after-refusal",True);need(before==after,"complete original Owner and pointer rollback")
        _,after_memory,caps,seen=read_pairs(run,pairs,{index:row["input_after"]},label+"-refused-inputs",totals)
        compare_pair_witness(after_memory,pair,state["witnesses"][index],label)
        need(pair_relation(pair,seen[index])==row["input_relationship"],"both input identities survive refusal")
        results.append(dict(index=index,group_index=state["group_index"],spec_sha256=digest(row["spec"]),
          reference_status=row["status"],native_status=status,reference_error_type=row["error_type"],reference_message=row["message"],
          input_handles=pair,inputs_after=caps[index],input_relationship=pair_relation(pair,seen[index]),
          input_regions_sha256=digest(state["witnesses"][index]),before_owner_sha256=sha(before["bytes"]),
          after_owner_sha256=sha(after["bytes"]),frame=run.session.frames,status="PASS"))
        totals["rejected"]+=1;totals["full_owner_refusals"]+=1
        totals["by_error_type"][row["error_type"]]=totals["by_error_type"].get(row["error_type"],0)+1
        totals["by_operation"]["masked_select"]["rejected"]+=1
    else:
        need(all(row["status"]=="SUCCESS"for row in rows),"success-only operation batch")
        commands=[]
        for row in rows:
            pair=pairs[row["spec"]["index"]];ordinal=len(commands)+1
            commands.extend([command(run.wire,row["spec"],pair["input"],pair["mask"]),
                             (147,1,2,run.wire.reference(ordinal)),(147,1,3,run.wire.reference(ordinal))])
        records=run.call(commands,label=label+"-select")
        after=run.owner(label+"-complete-result-Owner",True);memory=run.observe.Memory(after["bytes"])
        outputs={};identities={};aliases={};result_by_index={}
        for ordinal,row in enumerate(rows):
            index=row["spec"]["index"];pair=pairs[index];value,query,read=records[ordinal*3:ordinal*3+3]
            need(value["opcode"]==160 and not value["payload"],"exact160 result response")
            output=value["value"];q=run.metadata(query,read,output,wire_expected(row["output"]),label+"-output")
            cap,seen=capture(memory,output);compare_capture(cap,row["output"],label+"-output-%d"%index)
            compare_identity(q,seen,label);totals["complete_snapshot_comparisons"]+=1
            input_caps,input_seen=compare_pair(run,memory,pair,row["input_after"],label,totals)
            compare_pair_witness(memory,pair,state["witnesses"][index],label)
            relationship=dict(same_tensor_input=output==pair["input"],same_tensor_mask=output==pair["mask"],
              same_storage_input=seen["storage"]==input_seen["input"]["storage"],
              same_storage_mask=seen["storage"]==input_seen["mask"]["storage"])
            need(relationship==row["output_relationship"]and not any(relationship.values()),"fresh independent output Tensor and Storage")
            need(cap["version"]==0 and cap["storage_offset"]==0 and cap["requires_grad"]==0 and cap["is_leaf"]
                 and cap["grad_fn"]is None and not cap["is_view"]and cap["base_is_none"],"actual fresh output including empty")
            need(cap["shape"]==[cap["numel"]]and cap["strides"]==[1]and cap["contiguous"],"actual fixed rank1 canonical output")
            outputs[index]=output;identities[index]=seen
            result=dict(index=index,group_index=state["group_index"],spec_sha256=digest(row["spec"]),
              reference_status="SUCCESS",native_status=0,input_handles=pair,output_handle=output,query=list(q),
              output_capture=cap,input_after=input_caps,input_relationship=pair_relation(pair,input_seen),output_relationship=relationship,
              input_regions_sha256=digest(state["witnesses"][index]),before_owner_sha256=sha(before["bytes"]),
              after_owner_sha256=sha(after["bytes"]),frame=run.session.frames,status="PASS")
            results.append(result);result_by_index[index]=result
            totals["success"]+=1;totals["by_operation"]["masked_select"]["success"]+=1
            totals["output_elements"]+=cap["numel"];totals["empty_outputs"]+=int(cap["numel"]==0)
        all_input=[x for seen in state["physical"].values()for x in seen.values()]
        for field in("token","storage","version_handle","node"):
            values=[seen[field]for seen in identities.values()]
            need(len(values)==len(set(values))and not(set(values)&{x[field]for x in all_input}),"each output has distinct "+field)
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
            need(seen["version_handle"]==identities[index]["version_handle"]and seen["geometry_hold"]==0,"true shared Version rank1 alias")
            original,_=capture(alias_memory,outputs[index]);compare_capture(original,row["output"],label+"-output-before-fill")
            compare_pair_witness(alias_memory,pairs[index],state["witnesses"][index],label)
            aliases[index]=alias;totals["complete_snapshot_comparisons"]+=2
            result_by_index[index].update(output_alias_handle=alias,output_alias_before_mutation=cap,output_alias_relationship=relationship)
        need(len(set(aliases.values()))==len(aliases)and not(set(aliases.values())&set(list(outputs.values())+state["owned"])),
             "all new aliases own distinct public references")
        fill=run.call([(100,aliases[row["spec"]["index"]],FILL_TWO[row["spec"]["input"]["dtype"]],1)for row in rows],
                      label=label+"-fill-two-through-output-alias")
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
            caps,_=compare_pair(run,mutated_memory,pairs[index],row["inputs_after_output_mutation"],label,totals)
            compare_pair_witness(mutated_memory,pairs[index],state["witnesses"][index],label)
            result.update(inputs_after_output_mutation=caps,mutated_owner_sha256=sha(mutated["bytes"]))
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
        _,post_memory,caps,_=read_pairs(run,pairs,{row["spec"]["index"]:row["inputs_after_output_release"]for row in rows},
                                       label+"-inputs-after-output-release",totals)
        for row in rows:
            index=row["spec"]["index"];compare_pair_witness(post_memory,pairs[index],state["witnesses"][index],label)
            result_by_index[index]["inputs_after_output_release"]=caps[index]
            result_by_index[index]["input_version_witnesses"]=[]
        totals["mutation_aliases"]+=len(rows);totals["mutation_alias_releases"]+=len(rows)
        totals["output_mutations"]+=len(rows);totals["output_releases"]+=len(rows)
        for witness_ordinal,role in enumerate(("input","mask")):
            witness_commands=[]
            for row in rows:
                index=row["spec"]["index"];w=row["input_version_witnesses"][witness_ordinal]
                need(w["target"]==role and w["fill_returns_same_tensor"]is True,"original ordered empty Version witness")
                ordinal=len(witness_commands)+1
                witness_commands.extend([run.alias(pairs[index][role],alias_geometry(w["alias_before"],empty=True)),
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
                target=witness_memory.tensor(pairs[index][role])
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
            post_owner,post_memory,caps,physical=read_pairs(run,pairs,
              {row["spec"]["index"]:row["input_version_witnesses"][witness_ordinal]["inputs_after"]for row in rows},
              label+"-two-input-Versions-after-"+role,totals)
            for ordinal,row in enumerate(rows):
                index=row["spec"]["index"];w=row["input_version_witnesses"][witness_ordinal]
                cap,seen=capture(post_memory,witness_handles[index]);compare_capture(cap,w["alias_after"],label+"-empty-alias-after")
                q=run.metadata(witness_after[ordinal*2],witness_after[ordinal*2+1],witness_handles[index],wire_expected(w["alias_after"]),label)
                compare_identity(q,seen,label)
                relationship=pair_relation(pairs[index],physical[index]);need(relationship==w["relationship_after"],"actual shared or independent Version propagation")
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
                compare_pair_witness(restored_memory,pairs[index],state["witnesses"][index],label,version_only=True)
                witness_results[index]["release_owner_sha256"]=reclaimed["owner_sha256"]
                result_by_index[index]["input_version_witnesses"].append(witness_results[index])
                totals["input_witness_checks"]+=1
            totals["input_version_aliases"]+=len(rows);totals["input_version_alias_releases"]+=len(rows);totals["input_version_mutations"]+=len(rows)
        _,final_memory,caps,_=read_pairs(run,pairs,
          {row["spec"]["index"]:row["inputs_after_all_witness_releases"]for row in rows},label+"-final-input-states",totals)
        for row in rows:
            index=row["spec"]["index"]
            compare_pair_witness(final_memory,pairs[index],state["witnesses"][index],label,version_only=True)
            state["expected"][index]=row["inputs_after_all_witness_releases"]
            result_by_index[index]["inputs_after_all_witness_releases"]=caps[index]
        totals["successful_batches"]+=1
    for row in rows:
        if row["spec"]["category"]=="noncanonical_bool_data"or(row["spec"]["category"]=="raw_words_and_mask_bytes"and row["spec"]["mask"]["pattern"]=="noncanonical"):
            totals["raw_bool_characterization_cases"]+=1
    totals["cases"]+=len(rows);state["last_index"]=indices[-1]
    return results

def finish_geometry(state,run,totals):
    need(state["last_index"]==state["group_indices"][-1],"all fixed group cases completed")
    owner,memory,caps,_=read_pairs(run,state["pairs"],state["expected"],"group-final-inputs",totals)
    for index,pair in state["pairs"].items():
        compare_pair_witness(memory,pair,state["witnesses"][index],"group-final-inputs",version_only=True)
        totals["input_witness_checks"]+=1
    records=run.call([(147,1,5,handle)for handle in reversed(state["owned"])],label="group-release-unique-public-inputs")
    need(all(row["value"]==1 and not row["payload"]for row in records),"each actual input public reference released once")
    result=audit(run,"group-all-non-arena-objects-empty");totals["input_releases"]+=len(state["owned"])
    return dict(group_index=state["group_index"],cases=state["group_indices"],input_public_references=len(state["owned"]),
      final_inputs_sha256=digest(caps),before_release_owner_sha256=sha(owner["bytes"]),**result)

def protocol_plan(wire,handles,queries):
    source,mask=handles["source"],handles["mask"]
    plan=[]
    def request(left=source,right=mask,version=1,action=1,reserved=(0,0,0)):
        return(160,version,action,left,right,*reserved)
    def add(label,commands,status=7,late=False):
        need(label not in{row["label"]for row in plan},"unique explicit protocol control label")
        plan.append(dict(label=label,commands=commands,status=status,late=late))
    for value in(0,2,MASK):
        add("invalid-version-%d"%value,[request(version=value)])
        add("version-before-invalid-handles-%d"%value,[request(0,0,version=value)])
    for value in(0,2,3,MASK):
        add("invalid-action-%d"%value,[request(action=value)])
        add("action-before-invalid-handles-%d"%value,[request(0,0,action=value)])
    for slot in range(3):
        for value in(1,MASK):
            reserved=[0,0,0];reserved[slot]=value
            add("reserved-%d-%d"%(slot,value),[request(reserved=reserved)])
            add("reserved-before-invalid-handles-%d-%d"%(slot,value),[request(0,0,reserved=reserved)])
    for role in("source","mask"):
        q=queries[role]
        for ordinal,value in enumerate((0,MASK,q[6],q[7],q[12],wire.reference(1))):
            add("invalid-%s-handle-%d"%(role,ordinal),
                [request(value,mask)if role=="source"else request(source,value)],1)
    for dtype in(0,2,4,5,6):
        add("mask-dtype-%d"%dtype,[request(source,handles["wrong-mask-%d"%dtype])])
        add("mask-dtype-before-broadcast-%d"%dtype,[request(handles["incompatible-input"],handles["wrong-mask-%d"%dtype])])
    add("input-requires-grad",[request(handles["gradient"],handles["vector-mask"])])
    add("input-history",[request(handles["gradient-result"],handles["vector-mask"])])
    add("non-Bool-gradient-mask",[request(handles["gradient"],handles["gradient"])])
    add("incompatible-nonempty-broadcast",[request(handles["incompatible-input"],handles["incompatible-mask"])],2)
    add("input-lookup-before-invalid-mask",[request(0,0)],1)
    add("forward-local-input-reference",[request(wire.reference(2),mask),handles["create-source"]],1)
    add("forward-local-mask-reference",[request(source,wire.reference(2)),handles["create-mask"]],1)
    # Each prefix has an actual semantic effect. All effects must be rolled back
    # by the existing public step transaction when the final request fails.
    late=(
      ("new-input-output-format",[handles["create-source"],request(wire.reference(1),mask),request(version=0)],7),
      ("alias-output-mask-dtype",[handles["alias-source"],request(wire.reference(1),mask),request(source,handles["wrong-mask-0"])],7),
      ("output-release-stale",[request(),(147,1,5,wire.reference(1)),request(0,mask)],1),
      ("mutation-output-broadcast",[(100,handles["gradient"],0x40000000,1),request(),
        request(handles["incompatible-input"],handles["incompatible-mask"])],2),
      ("release-input-use",[(147,1,5,source),request()],1),
      ("result-reserved",[request(),request(reserved=(0,1,0))],7),
      ("same-Tensor-output-action",[request(handles["bool-source"],handles["bool-source"]),request(action=0)],7),
      ("empty-output-mask-type",[request(handles["empty-input"],handles["empty-mask"]),request(source,handles["wrong-mask-2"])],7))
    for label,commands,status in late:add("late-"+label,commands,status,True)
    return plan

def protocol_controls(run,recipes,totals):
    fixed=recipes.rows();wire=run.wire;owned=[];handles={}
    def choose(predicate):
        values=[row for row in fixed if predicate(row)]
        need(values,"fixed protocol fixture exists in the original corpus")
        return values[0]
    def create(geometry,label):
        record=run.call([run.create(geometry)],label=label)[0]
        need(record["opcode"]==147 and not record["payload"],"protocol fixture public Tensor created")
        owned.append(record["value"]);return record["value"]
    good=choose(lambda row:row["input"]["rank"]==5 and row["mask"]["rank"]==5
      and row["input"]["dtype"]==0 and row["mask"]["dtype"]==1
      and row["input"]["shape"]==row["mask"]["shape"]and row["input"]["numel"]>0
      and row["input"]["layout"]==row["mask"]["layout"]=="C"and row["mask"]["pattern"]=="true")
    handles["source"]=create(good["input"],"controls-source")
    handles["mask"]=create(good["mask"],"controls-mask")
    handles["create-source"]=run.create(good["input"]);handles["create-mask"]=run.create(good["mask"])
    handles["alias-source"]=run.alias(handles["source"],good["input"])
    queries={role:native.words(run.call([(147,1,2,handles[role])],label="controls-query-"+role,readonly=True)[0]["payload"])
             for role in("source","mask")}
    for dtype in(0,2,4,5,6):
        row=choose(lambda row:row["category"]=="non_bool_mask"and row["mask"]["dtype"]==dtype and row["mask"]["rank"]==5)
        handles["wrong-mask-%d"%dtype]=create(row["mask"],"controls-non-Bool-mask-%d"%dtype)
    mismatch=choose(lambda row:row["category"]=="all_ranks_incompatible_nonempty"and row["input"]["rank"]==5
      and row["input"]["dtype"]==0 and row["mask"]["pattern"]=="true")
    handles["incompatible-input"]=create(mismatch["input"],"controls-incompatible-input")
    handles["incompatible-mask"]=create(mismatch["mask"],"controls-incompatible-mask")
    empty=choose(lambda row:row["input"]["rank"]==5 and not row["input"]["numel"]
      and row["category"].startswith("all_ranks_empty_one_")and row["input"]["dtype"]==0 and row["mask"]["pattern"]=="true")
    handles["empty-input"]=create(empty["input"],"controls-empty-input")
    handles["empty-mask"]=create(empty["mask"],"controls-empty-mask")
    boolean=choose(lambda row:row["input"]["rank"]==5 and row["input"]["dtype"]==1
      and row["input"]["numel"]and row["input"]["layout"]=="C"and row["input"]["pattern"]=="true")
    handles["bool-source"]=create(boolean["input"],"controls-same-Bool-Tensor")
    vector=choose(lambda row:row["input"]["shape"]==[2]and row["mask"]["shape"]==[2]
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
    run.call([(147,1,2,handles["source"]),(147,1,3,handles["source"]),
              (147,1,2,handles["mask"]),(147,1,3,handles["mask"])],label="controls-inputs-survive",readonly=True)
    dropped=run.call([(147,1,5,value)for value in reversed(owned)],label="controls-release-all-inputs")
    need(all(row["value"]==1 and not row["payload"]for row in dropped),"every protocol fixture reference released")
    for label,left,right in(("both-stale",handles["source"],handles["mask"]),
      ("stale-input-zero-mask",handles["source"],0),("zero-input-stale-mask",0,handles["mask"])):
        run.call([(160,1,1,left,right,0,0,0)],label=label,error=1);totals["protocol_refusals"]+=1
    return dict(protocol_plan=[dict(label=row["label"],status=row["status"],late=row["late"],
      request_sha256=sha(wire.packet(row["commands"])))for row in plan],
      post_release_refusals=3,**audit(run,"controls-all-non-arena-objects-empty"))
