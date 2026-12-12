#!/usr/bin/env python3
"""Exact fixed-reference opcode157 paired-output and physical Owner predicates."""
import hashlib,importlib.util,json,math,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
p=HERE/"native.py";raw=p.read_bytes()
if hashlib.sha256(raw).hexdigest()!="74979d2767638b7582de64f42200c63c3f654e07676202b6d3627d786abbcbcc":raise AssertionError("whole native capture support")
s=importlib.util.spec_from_file_location("dims152_capture_support",p);native=importlib.util.module_from_spec(s)
sys.modules[s.name]=native;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),native.__dict__)
need=native.need;sha=native.sha;digest=native.digest
ACTIONS={"cummax":1,"cummin":2}
SNAPSHOT_FIELDS={"shape","strides","numel","storage_offset","storage_bytes","version","requires_grad","is_leaf",
 "grad_fn","physical_hex","logical_hex","contiguous","channels_last","dtype","element_width","is_view","base_is_none"}
MASK=(1<<64)-1
arena=native.module(HERE/"arena.py","dims152_exact_descriptor_arena","9efe7ca7aa7a99db8fd4e3799866218a1aa60ea8a81b8f8c4afcec4bd275ad45")
ARENA_SOURCE=arena.verify_source(HERE)
def counters():
    return dict(geometries=0,cases=0,success=0,rejected=0,output_elements=0,successful_batches=0,
        input_witness_checks=0,complete_snapshot_comparisons=0,full_owner_refusals=0,output_releases=0,
        input_releases=0,protocol_refusals=0,late_failure_transactions=0,values_releases=0,indices_releases=0,
        paired_version_witnesses=0,survivor_snapshot_comparisons=0,by_error_type={"IndexError":0},
        by_operation={x:dict(success=0,rejected=0) for x in ACTIONS})
def command(wire,spec,handle):
    dimension=spec["dim"]
    need(spec["operation"]in ACTIONS and "keepdim"not in spec,"fixed required-axis cumulative-extrema pair domain")
    need(dimension["kind"]=="int","required single signed dimension representation")
    value=dimension["value"]
    need(type(value)is int and -(1<<63)<=value<(1<<63),"complete signed I64 dimension word")
    return (157,1,ACTIONS[spec["operation"]],handle,value&MASK,0,0,0)
def reference_refusal_status(row):
    """Map the actual fixed required-axis IndexError to status2."""
    need(row["status"]=="REJECTED" and isinstance(row["message"],str),"actual complete exception observation")
    spec=row["spec"];dimension=spec["dim"]
    need(spec["operation"]in ACTIONS and "keepdim"not in spec,"fixed cumulative-extrema refusal domain")
    need(row["error_type"]=="IndexError" and dimension["kind"]=="int"
         and type(dimension["value"])is int and -(1<<63)<=dimension["value"]<(1<<63),
         "only explicit signed-axis IndexError maps to the axis status")
    extent=max(spec["geometry"]["rank"],1)
    need(dimension["value"] < -extent or dimension["value"] >= extent,
         "actual IndexError has an out-of-domain signed axis")
    return 2
def batches(rows):
    pending=[]
    for row in rows:
        need(row["status"]in("SUCCESS","REJECTED"),"fixed reference status")
        if row["status"]=="SUCCESS":
            pending.append(row)
            if len(pending)==12:yield pending;pending=[]
        else:
            if pending:yield pending;pending=[]
            yield [row]
    if pending:yield pending
def wire_expected(expected):
    need(set(expected)==SNAPSHOT_FIELDS and expected["dtype"]=="torch.int64" and expected["element_width"]==8,
         "complete17-field real I64 reference snapshot")
    need(expected["storage_offset"]%8==0,"Torch byte offset is aligned")
    return dict(expected,offset=expected["storage_offset"]//8)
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
    need(seen["dtype"]==2 and seen["width"]==8,"physical I64 dtype/width")
    result=dict(shape=seen["shape"],strides=seen["strides"],numel=seen["numel"],
      storage_offset=seen["offset"]*8,storage_bytes=seen["storage_bytes"],version=seen["version"],
      requires_grad=int(node[4]),is_leaf=node[3]==0,grad_fn=None if node[3]==0 else int(node[3]),
      physical_hex=seen["physical_hex"],logical_hex=seen["logical_hex"],
      contiguous=contiguous(seen["shape"],seen["strides"]),channels_last=channels_last(seen["shape"],seen["strides"]),
      dtype="torch.int64",element_width=8,is_view=bool(node[51]),base_is_none=node[83]==0)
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
def begin_geometry(run,first,totals):
    spec=first["spec"];geometry=spec["geometry"];label="geometry-%04d"%geometry["index"]
    records=run.call([run.create(geometry),(147,1,2,run.wire.reference(1)),(147,1,3,run.wire.reference(1))],label=label+"-create")
    need(records[0]["opcode"]==147 and not records[0]["payload"],"physical create result")
    handle=records[0]["value"]
    query=run.metadata(records[1],records[2],handle,wire_expected(first["before"]),label+"-input")
    owner=run.owner(label+"-input-witness",True);memory=run.observe.Memory(owner["bytes"])
    cap,physical=capture(memory,handle);compare_capture(cap,first["before"],label)
    need(physical["physical_hex"]==geometry["physical_hex"],"all original Storage bytes")
    original=native.input_witness(memory,handle)
    totals["geometries"]+=1;totals["complete_snapshot_comparisons"]+=1
    return dict(geometry=geometry,handle=handle,query=list(query),snapshot=first["before"],witness=original,
      witness_sha256=digest(original),tables=arena.inspect(memory)["non_arena_live_tables"],
      holds={str(k):v for k,v in sorted(memory.geometry_holds().items())},last_index=spec["index"]-1)

def expected_after_versions(row,phase):
    evidence=row["version_independence"]
    need(set(evidence)=={"before","after_values_add_zero","after_indices_add_zero",
         "all_three_complete_non_version_snapshots_unchanged","input_after_both",
         "values_version_delta","indices_version_delta","values_mutation_changes_only_values",
         "indices_mutation_changes_only_indices"},"complete actual Version-independence observation")
    need(evidence["all_three_complete_non_version_snapshots_unchanged"]is True
         and evidence["values_mutation_changes_only_values"]is True
         and evidence["indices_mutation_changes_only_indices"]is True
         and evidence["values_version_delta"]==evidence["indices_version_delta"]==1,
         "fixed actual single Version increments without any non-Version change")
    initial=dict(input=row["before"]["version"],values=row["values"]["version"],indices=row["indices"]["version"])
    need(evidence["before"]==initial and evidence["input_after_both"]==row["before"],
         "initial and final actual input Version and all17 fields")
    need(phase in("after_values_add_zero","after_indices_add_zero"),"one actual recorded mutation phase")
    need(all(type(v)is int and 0<=v<(1<<64)-1 for v in initial.values()),"three finite actual Version counters")
    after_values=dict(initial,values=initial["values"]+1)
    after_indices=dict(after_values,indices=initial["indices"]+1)
    need(evidence["after_values_add_zero"]==after_values and evidence["after_indices_add_zero"]==after_indices,
         "entire actually observed first-only and second-only Version transitions")
    versions=evidence[phase]
    need(set(versions)=={"input","values","indices"} and versions["input"]==initial["input"],
         "all three Version counters are actually observed")
    return {name:dict(row[name],version=versions[name])for name in("values","indices")}

def owning_pair(result):
    pair=native.words(result["payload"])
    need(result["opcode"]==157 and len(pair)==2 and result["value"]==pair[0]
         and pair[0] and pair[1] and pair[0]!=pair[1]
         and all((h>>24&255)==1 for h in pair),
         "exact157 two owning public Tensor payload handles and nonowning header duplicate")
    return pair

def empty_version_alias(run,handle,expected):
    # This existing empty rank1 alias shares the target Version but has no data elements.
    # The actual no-grad typed_fill increments it once, including empty Storage.
    # This is a Version-independence witness equivalent to the reference's zero-add
    # observations, not an implementation or qualification of Tensor.add_.
    row=dict(dtype=2,shape=[0],strides=[1],offset=0,storage_elements=expected["storage_bytes"]//8)
    return [run.alias(handle,row),(100,run.wire.reference(1),0,1),(147,1,5,run.wire.reference(1))]

def inspect_pair(state,run,pair,expecteds,label,totals):
    commands=[]
    for handle in pair:commands.extend([(147,1,2,handle),(147,1,3,handle)])
    records=run.call(commands,label=label,readonly=True)
    owner=run.owner(label+"-physical",True);memory=run.observe.Memory(owner["bytes"])
    need(native.input_witness(memory,state["handle"])==state["witness"],"every pair observation preserves the complete input witness")
    snapshots={};identities={};queries={}
    for i,name in enumerate(("values","indices")):
        handle=pair[i];expected=expecteds[name]
        q=run.metadata(records[2*i],records[2*i+1],handle,wire_expected(expected),label+"-"+name)
        cap,seen=capture(memory,handle);compare_capture(cap,expected,label+"-"+name)
        need(q[6]==seen["storage"] and q[7]==seen["version_handle"]
             and q[12]==seen["geometry_hold"] and q[13]==seen["geometry_bytes"],
             "all query identities equal complete physical objects")
        snapshots[name]=cap;identities[name]=seen;queries[name]=list(q)
        totals["complete_snapshot_comparisons"]+=1
    cap,_=capture(memory,state["handle"]);compare_capture(cap,state["snapshot"],label+"-input")
    totals["complete_snapshot_comparisons"]+=1;totals["input_witness_checks"]+=1
    return dict(snapshots=snapshots,identities=identities,queries=queries,
                owner_sha256=sha(owner["bytes"]),frame=run.session.frames)

def execute_batch(state,run,rows,totals):
    need(rows and len(rows)<=12,"at most12 pairs and24 public output Tensors per physical batch")
    ids=[row["spec"]["index"]for row in rows]
    need(ids==list(range(state["last_index"]+1,state["last_index"]+1+len(rows))),"all fixed cases retain original order")
    for row in rows:
        need(row["spec"]["geometry"]==state["geometry"] and row["before"]==row["input_after"]==state["snapshot"],
             "one unchanged real geometry/reference input")
    label="cases-%06d-%06d"%(ids[0],ids[-1]);handle=state["handle"];results=[]
    before=run.owner(label+"-witness-before",True);before_memory=run.observe.Memory(before["bytes"])
    need(native.input_witness(before_memory,handle)==state["witness"],"all original input-owned regions before operation")
    totals["input_witness_checks"]+=1
    if rows[0]["status"]=="REJECTED":
        need(len(rows)==1,"each reference refusal executes independently")
        row=rows[0];expected_status=reference_refusal_status(row)
        run.call([command(run.wire,row["spec"],handle)],label=label,error=expected_status)
        after=run.owner(label+"-witness-after",True)
        need(before==after,"every refused transaction retains complete Owner and pointer")
        memory=run.observe.Memory(after["bytes"]);cap,_=capture(memory,handle)
        compare_capture(cap,row["input_after"],label+"-input-after")
        need(native.input_witness(memory,handle)==state["witness"],"full refusal input witness")
        results.append(dict(index=ids[0],geometry_index=state["geometry"]["index"],spec_sha256=digest(row["spec"]),
          reference_status=row["status"],native_status=expected_status,reference_error_type=row["error_type"],reference_message=row["message"],
          input_handle=handle,input_capture=cap,input_regions_sha256=state["witness_sha256"],
          before_owner_sha256=sha(before["bytes"]),after_owner_sha256=sha(after["bytes"]),frame=run.session.frames,status="PASS"))
        totals["rejected"]+=1;totals["full_owner_refusals"]+=1
        totals["by_error_type"][row["error_type"]]+=1
        totals["by_operation"][row["spec"]["operation"]]["rejected"]+=1
        totals["complete_snapshot_comparisons"]+=1
    else:
        need(all(row["status"]=="SUCCESS"for row in rows),"success-only physical batch")
        records=run.call([command(run.wire,row["spec"],handle)for row in rows],label=label)
        after=run.owner(label+"-witness-after",True);memory=run.observe.Memory(after["bytes"])
        need(native.input_witness(memory,handle)==state["witness"],"all input bytes remain unchanged after all pairs")
        input_cap,input_tensor=capture(memory,handle);compare_capture(input_cap,state["snapshot"],label+"-input-after")
        totals["complete_snapshot_comparisons"]+=1
        pairs=[];identities=[]
        for i,row in enumerate(rows):
            result=records[i];pair=owning_pair(result)
            need(row["same_tensor"]==dict(values_input=False,indices_input=False,values_indices=False)
                 and row["same_storage"]==dict(values_input=False,indices_input=False,values_indices=False),
                 "actual independent Torch Tensor and Storage relationships")
            seen_pair=[]
            for handle_out,name in zip(pair,("values","indices")):
                cap,seen=capture(memory,handle_out);compare_capture(cap,row[name],label+"-"+name+"-%d"%row["spec"]["index"])
                need(cap["storage_offset"]==0 and cap["requires_grad"]==0 and cap["is_leaf"]
                     and cap["grad_fn"]is None and not cap["is_view"] and cap["base_is_none"],
                     "fresh noAD output; its actual reference Version is not presumed zero")
                identities.append(seen);seen_pair.append(seen);totals["complete_snapshot_comparisons"]+=1
            pairs.append(tuple(pair))
        for field in("token","storage","version_handle","node"):
            values=[x[field]for x in identities]
            need(len(values)==len(set(values)) and input_tensor[field]not in values,(label,"fresh distinct "+field))
        geometry_holds=[x["geometry_hold"]for x in identities if x["rank"]>4]
        need(len(set(geometry_holds))==len(geometry_holds) and input_tensor["geometry_hold"]not in geometry_holds,
             "each extended output owns independent geometry")
        for i,(row,pair)in enumerate(zip(rows,pairs)):
            case_label=label+"-case-%d"%row["spec"]["index"]
            initial=inspect_pair(state,run,pair,{name:row[name]for name in("values","indices")},case_label+"-initial",totals)
            after_values_expected=expected_after_versions(row,"after_values_add_zero")
            mutated=run.call(empty_version_alias(run,pair[0],row["values"]),label=case_label+"-values-version-witness")
            need(mutated[0]["value"] and mutated[2]["value"]==1 and not mutated[2]["payload"],
                 "temporary Version witness alias released exactly once")
            after_values=inspect_pair(state,run,pair,after_values_expected,case_label+"-after-values",totals)
            after_indices_expected=expected_after_versions(row,"after_indices_add_zero")
            mutated=run.call(empty_version_alias(run,pair[1],row["indices"]),label=case_label+"-indices-version-witness")
            need(mutated[0]["value"] and mutated[2]["value"]==1 and not mutated[2]["payload"],
                 "second temporary Version witness alias released exactly once")
            after_indices=inspect_pair(state,run,pair,after_indices_expected,case_label+"-after-indices",totals)
            for phase in(after_values,after_indices):
                for name in("values","indices"):
                    for field in("token","storage","version_handle","node","geometry_hold","geometry_bytes"):
                        need(phase["identities"][name][field]==initial["identities"][name][field],
                             "Version witness preserves all actual output identities")
            first=0 if row["spec"]["operation"]=="cummax" else 1;other=1-first
            release=run.call([(147,1,5,pair[first])],label=case_label+"-release-first")
            need(release[0]["value"]==1 and not release[0]["payload"],"first owning payload reference released")
            survivor_name=("values","indices")[other];survivor_expected=after_indices_expected[survivor_name]
            observations=run.call([(147,1,2,pair[other]),(147,1,3,pair[other])],label=case_label+"-survivor",readonly=True)
            survivor_q=run.metadata(observations[0],observations[1],pair[other],wire_expected(survivor_expected),case_label+"-survivor")
            survivor_owner=run.owner(case_label+"-survivor-physical",True)
            survivor_memory=run.observe.Memory(survivor_owner["bytes"]);survivor_cap,survivor_seen=capture(survivor_memory,pair[other])
            compare_capture(survivor_cap,survivor_expected,case_label+"-survivor")
            need(native.input_witness(survivor_memory,handle)==state["witness"],"independent release preserves the full input")
            for field in("token","storage","version_handle","node","geometry_hold","geometry_bytes"):
                need(survivor_seen[field]==initial["identities"][survivor_name][field],"surviving output retains complete identity")
            release=run.call([(147,1,5,pair[other])],label=case_label+"-release-second")
            need(release[0]["value"]==1 and not release[0]["payload"],"second owning payload reference released")
            results.append(dict(index=row["spec"]["index"],geometry_index=state["geometry"]["index"],spec_sha256=digest(row["spec"]),
              reference_status=row["status"],native_status=0,input_handle=handle,output_handles=list(pair),
              initial=initial,after_values_version_witness=after_values,after_indices_version_witness=after_indices,
              released_first=("values","indices")[first],survivor_capture=survivor_cap,survivor_query=list(survivor_q),
              survivor_owner_sha256=sha(survivor_owner["bytes"]),input_regions_sha256=state["witness_sha256"],
              before_owner_sha256=sha(before["bytes"]),after_owner_sha256=sha(after["bytes"]),frame=run.session.frames,status="PASS"))
            totals["success"]+=1;totals["output_elements"]+=row["values"]["numel"]+row["indices"]["numel"]
            totals["by_operation"][row["spec"]["operation"]]["success"]+=1
            totals["values_releases"]+=1;totals["indices_releases"]+=1;totals["output_releases"]+=2
            totals["paired_version_witnesses"]+=2;totals["survivor_snapshot_comparisons"]+=1
            totals["complete_snapshot_comparisons"]+=1
        reclaimed=audit(run,label+"-reclaimed",state["tables"])
        need(reclaimed["geometry_holds"]==state["holds"],"only initial geometry hold remains")
        rememory=run.observe.Memory(run.owner(label+"-post-release-input",True)["bytes"])
        need(native.input_witness(rememory,handle)==state["witness"],"releasing both outputs preserves the full input")
        for result in results:result["released_owner_sha256"]=reclaimed["owner_sha256"]
        totals["successful_batches"]+=1
    totals["cases"]+=len(rows);state["last_index"]=ids[-1]
    return results
def finish_geometry(state,run,totals):
    handle=state["handle"];owner=run.owner("geometry-final-input",True)
    memory=run.observe.Memory(owner["bytes"]);need(native.input_witness(memory,handle)==state["witness"],"final complete input witness")
    rows=run.call([(147,1,5,handle)],label="geometry-release-input")
    need(rows[0]["value"]==1 and not rows[0]["payload"],"input reference released")
    result=audit(run,"geometry-all-tables-empty");totals["input_releases"]+=1
    return dict(geometry_index=state["geometry"]["index"],input_regions_sha256=state["witness_sha256"],**result)

def protocol_controls(run,geometries,totals):
    wire=run.wire
    sample=next(g for g in geometries if g["rank"]==5 and g["numel"]and g["layout"]=="C")
    source=run.call([run.create(sample)],label="controls-source")[0]["value"]
    q=native.words(run.call([(147,1,2,source)],label="controls-source-query",readonly=True)[0]["payload"])
    def request(handle,dim=0,version=1,action=1,reserved=(0,0,0)):
        return (157,version,action,handle,dim&MASK,*reserved)
    def refuse(commands,label,status=7,late=False):
        run.call(commands,label=label,error=status);totals["protocol_refusals"]+=1
        if late:totals["late_failure_transactions"]+=1
    for version in(0,2,MASK):refuse([request(source,version=version)],"bad-version-%d"%version)
    for action in(0,3,4,5,MASK):refuse([request(source,action=action)],"bad-action-%d"%action)
    for field in range(3):
        for value in(1,MASK):
            reserved=[0,0,0];reserved[field]=value
            refuse([request(source,reserved=reserved)],"bad-reserved-%d-%d"%(field,value))
    modes=(0,-1,4,-5)
    for mode,dim in enumerate(modes):
        for i,bad in enumerate((0,MASK,q[6],q[7],q[12],wire.reference(1))):
            refuse([request(bad,dim)],"bad-handle-%d-%d"%(mode,i),1)
    for label,cmd in(
      ("version-before-handle",request(0,version=0)),("action-before-handle",request(0,action=0)),
      ("reserved0-before-handle",request(0,reserved=(1,0,0))),
      ("reserved1-before-handle",request(0,reserved=(0,1,0))),
      ("reserved2-before-handle",request(0,reserved=(0,0,1)))):
        refuse([cmd],label)
    good=wire.packet([request(source)])
    for field,at in enumerate((72,80,88)):
        changed=bytearray(good);struct.pack_into("<Q",changed,at,MASK)
        run.raw_refusal(bytes(changed),label="raw-nonzero-reserved-%d"%field,error=7)
        totals["protocol_refusals"]+=1
    wrong=[]
    for rank in(0,5,64):
        base=next(g for g in geometries if g["rank"]==rank and g["numel"] and g["layout"]=="C")
        for dtype,width,bits in((0,4,0x3f800000),(1,1,1),(4,8,0x3ff0000000000000),(5,2,0x3c00),(6,2,0x3f80)):
            row=dict(base,dtype=dtype,physical_hex=(bits.to_bytes(width,"little")*base["storage_elements"]).hex())
            handle=run.call([run.create(row)],label="wrong-dtype-create-%d-%d"%(rank,dtype))[0]["value"];wrong.append(handle)
            for mode,dim in enumerate(modes):
                refuse([request(handle,dim)],"wrong-dtype-%d-%d-%d"%(rank,dtype,mode))
            refuse([request(handle,65)],"dtype-before-axis-%d-%d"%(rank,dtype))
    legacy=run.call([wire.tensor((2,),(2,-3),requires=1)],label="controls-gradient-leaf")[0]["value"]
    for mode,dim in enumerate(modes):
        refuse([request(legacy,dim)],"gradient-refusal-%d"%mode)
    for dimension in(5,-6,-(1<<63),(1<<63)-1):
        refuse([request(source,dimension)],"invalid-axis-%d"%dimension,2)
    empty_geometry=next(g for g in geometries if g["rank"]==5 and not g["numel"])
    empty=run.call([run.create(empty_geometry)],label="controls-empty")[0]["value"]
    high=next(g for g in geometries if g["rank"]==64 and g["numel"] and g["layout"]=="transpose")
    late=(
     ("high-output-invalid-action",[run.create(high),request(wire.reference(1)),request(source,action=0)],7),
     ("alias-output-invalid-version",[run.alias(source,sample),request(wire.reference(1)),request(source,version=2)],7),
     ("result-release-wrong-dtype",[request(source),(147,1,5,wire.reference(1)),request(wrong[0])],7),
     ("mutation-result-invalid-axis",[(12,legacy,0,wire.bits(9)),request(source),request(source,5)],2),
     ("result-empty-invalid-axis",[request(source),request(empty,5)],2),
     ("result-stale-handle",[request(source),request(0)],1),
     ("release-then-use",[(147,1,5,source),request(source)],1),
     ("result-invalid-reserved",[request(source),request(source,reserved=(0,1,0))],7))
    for label,cmds,status in late:refuse(cmds,"late-"+label,status,True)
    refuse([request(wire.reference(2)),run.create(sample)],"forward-local-handle",1)
    run.call([(147,1,2,source),(147,1,3,source)],label="input-survives-all-controls",readonly=True)
    release=run.call([(147,1,5,h)for h in wrong+[legacy,empty,source]],label="controls-release-all")
    need(all(x["value"]==1 and not x["payload"]for x in release),"control references all released")
    refuse([request(source)],"released-input-stale",1)
    return audit(run,"controls-all-tables-empty")
