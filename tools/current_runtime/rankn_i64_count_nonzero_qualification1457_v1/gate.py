#!/usr/bin/env python3
"""Exact reference-driven opcode158 numerical and physical Owner predicates."""
import hashlib,importlib.util,json,math,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
p=HERE/"native.py";raw=p.read_bytes()
if hashlib.sha256(raw).hexdigest()!="74979d2767638b7582de64f42200c63c3f654e07676202b6d3627d786abbcbcc":raise AssertionError("whole native capture support")
s=importlib.util.spec_from_file_location("dims152_capture_support",p);native=importlib.util.module_from_spec(s)
sys.modules[s.name]=native;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),native.__dict__)
need=native.need;sha=native.sha;digest=native.digest
ACTIONS={"count_nonzero":1}
SNAPSHOT_FIELDS={"shape","strides","numel","storage_offset","storage_bytes","version","requires_grad","is_leaf",
 "grad_fn","physical_hex","logical_hex","contiguous","channels_last","dtype","element_width","is_view","base_is_none"}
MASK=(1<<64)-1
arena=native.module(HERE/"arena.py","dims152_exact_descriptor_arena","9efe7ca7aa7a99db8fd4e3799866218a1aa60ea8a81b8f8c4afcec4bd275ad45")
ARENA_SOURCE=arena.verify_source(HERE)
def counters():
    return dict(geometries=0,cases=0,success=0,rejected=0,output_elements=0,successful_batches=0,
        input_witness_checks=0,complete_snapshot_comparisons=0,full_owner_refusals=0,output_releases=0,
        input_releases=0,protocol_refusals=0,late_failure_transactions=0,mutation_aliases=0,mutation_alias_releases=0,output_mutations=0,
        empty_outputs=0,by_error_type={"IndexError":0,"RuntimeError":0},
        by_operation={x:dict(success=0,rejected=0) for x in ACTIONS})
def command(wire,spec,handle):
    dimension=spec["dim"];axes=dimension["axes"];kind=dimension["kind"]
    need(spec["operation"]=="count_nonzero" and "keepdim"not in spec,"fixed optional-axis count domain")
    need(kind in("none","int","tuple","list") and len(axes)<=64,"fixed dimension representations")
    need((kind!="none"or not axes)and(kind!="int"or len(axes)==1),"exact optional/scalar dimension shape")
    need(all(type(x)is int and -(1<<63)<=x<(1<<63)for x in axes),"all full signed axis words")
    payload=wire.Payload(struct.pack("<"+"q"*len(axes),*axes),alignment=8)if axes else 0
    return (158,1,1,handle,payload,len(axes),0 if kind=="none"else 1,0)
def reference_refusal_status(row):
    """Actual axis IndexError or duplicate-axis RuntimeError maps to status2."""
    need(row["status"]=="REJECTED" and isinstance(row["message"],str),"complete actual fixed exception")
    spec=row["spec"];dimension=spec["dim"];axes=dimension["axes"];kind=dimension["kind"]
    need(spec["operation"]=="count_nonzero"and "keepdim"not in spec,"fixed count refusal domain")
    need(kind in("int","tuple","list")and (kind!="int"or len(axes)==1),"explicit actual rejected dimensions")
    extent=max(spec["geometry"]["rank"],1);seen=set();reason=None
    for value in axes:
        need(type(value)is int and -(1<<63)<=value<(1<<63),"complete signed I64 axis")
        if value < -extent or value >= extent:reason="IndexError";break
        axis=value+extent if value<0 else value
        if axis in seen:reason="RuntimeError";break
        seen.add(axis)
    need(reason is not None and row["error_type"]==reason,"actual axis/duplicate exception retains its exact class")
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

def execute_batch(state,run,rows,totals):
    need(rows and len(rows)<=24,"at most24 outputs per physical batch")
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
        commands=[]
        for row in rows:
            ordinal=len(commands)+1
            commands.extend([command(run.wire,row["spec"],handle),(147,1,2,run.wire.reference(ordinal)),(147,1,3,run.wire.reference(ordinal))])
        commands.extend([(147,1,2,handle),(147,1,3,handle)])
        records=run.call(commands,label=label);after=run.owner(label+"-witness-after",True)
        memory=run.observe.Memory(after["bytes"])
        need(list(run.metadata(records[-2],records[-1],handle,wire_expected(state["snapshot"]),label+"-unchanged-input"))==state["query"],
             "input protocol metadata is exactly unchanged")
        need(native.input_witness(memory,handle)==state["witness"],"all input bytes remain unchanged after all outputs")
        input_cap,input_tensor=capture(memory,handle);compare_capture(input_cap,state["snapshot"],label+"-input-after")
        totals["complete_snapshot_comparisons"]+=1
        handles=[];identities=[]
        for index,row in enumerate(rows):
            value,query,read=records[index*3:index*3+3]
            need(value["opcode"]==158 and value["payload"]==b"","exact158 result response")
            out=value["value"];q=run.metadata(query,read,out,wire_expected(row["output"]),label+"-result")
            cap,seen=capture(memory,out);compare_capture(cap,row["output"],label+"-case-%d"%row["spec"]["index"])
            need(row["same_tensor"]is False and row["same_storage"]is False,"actual independent Torch result identity")
            need(cap["version"]==0 and cap["storage_offset"]==0 and cap["requires_grad"]==0 and cap["is_leaf"]
                 and cap["grad_fn"]is None and not cap["is_view"] and cap["base_is_none"],"fresh noAD result")
            need(q[6]==seen["storage"] and q[7]==seen["version_handle"] and q[12]==seen["geometry_hold"]
                 and q[13]==seen["geometry_bytes"],"all protocol identities equal physical objects")
            handles.append(out);identities.append(seen)
            results.append(dict(index=row["spec"]["index"],geometry_index=state["geometry"]["index"],spec_sha256=digest(row["spec"]),
              reference_status=row["status"],native_status=0,input_handle=handle,output_handle=out,
              query=list(q),output_capture=cap,input_regions_sha256=state["witness_sha256"],
              before_owner_sha256=sha(before["bytes"]),after_owner_sha256=sha(after["bytes"]),frame=run.session.frames,status="PASS"))
            totals["success"]+=1;totals["output_elements"]+=cap["numel"]
            totals["complete_snapshot_comparisons"]+=1
            totals["by_operation"][row["spec"]["operation"]]["success"]+=1
        for field in("token","storage","version_handle","node"):
            values=[x[field]for x in identities]
            need(len(values)==len(set(values)) and input_tensor[field]not in values,(label,"fresh distinct "+field))
        geometry_holds=[x["geometry_hold"]for x in identities if x["rank"]>4]
        need(len(set(geometry_holds))==len(geometry_holds) and input_tensor["geometry_hold"]not in geometry_holds,
             "each extended output owns distinct geometry")
        aliases=[];alias_geometry=[]
        for index,row in enumerate(rows):
            expected=row["output"]
            need(row["fill_returns_same_tensor"]is True,"actual Torch fill returns the same output Tensor")
            geometry=dict(dtype=2,shape=[expected["numel"]],strides=[1],offset=0,
                          storage_elements=expected["storage_bytes"]//8)
            alias_geometry.append(geometry)
        alias_results=run.call([run.alias(out,g)for out,g in zip(handles,alias_geometry)],label=label+"-mutation-aliases")
        alias_owner=run.owner(label+"-alias-identities",True);alias_memory=run.observe.Memory(alias_owner["bytes"])
        for index,record in enumerate(alias_results):
            alias=record["value"];seen=alias_memory.tensor(alias);output=alias_memory.tensor(handles[index])
            need(record["opcode"]==147 and not record["payload"]and alias!=handles[index],"independent detached mutation Tensor")
            need(seen["storage"]==output["storage"]and seen["version_handle"]==output["version_handle"]
                 and seen["shape"]==alias_geometry[index]["shape"]and seen["strides"]==[1]
                 and seen["offset"]==0 and seen["geometry_hold"]==0,"true shared Storage/Version rank1 mutation alias")
            aliases.append(alias)
            results[index]["mutation_alias_handle"]=alias
            results[index]["mutation_alias_storage"]=seen["storage"]
            results[index]["mutation_alias_version_handle"]=seen["version_handle"]
            original_cap,_=capture(alias_memory,handles[index])
            compare_capture(original_cap,rows[index]["output"],label+"-alias-keeps-output")
            totals["complete_snapshot_comparisons"]+=1
        need(len(aliases)==len(set(aliases))and not(set(aliases)&set(handles+[handle])),"all mutation aliases are independent public handles")
        need(native.input_witness(alias_memory,handle)==state["witness"],"alias construction preserves every input-owned byte")
        mutated=run.call([(100,alias,9,1)for alias in aliases],label=label+"-fill-nine-through-shared-version")
        need(all(x["value"]==1 and not x["payload"]for x in mutated),"actual legacy typed fill successful scalar response")
        post=run.owner(label+"-after-output-mutations",True);post_memory=run.observe.Memory(post["bytes"])
        mutation_queries=[]
        for out in handles:mutation_queries.extend([(147,1,2,out),(147,1,3,out)])
        mutation_records=run.call(mutation_queries,label=label+"-mutated-output-readback",readonly=True)
        for index,row in enumerate(rows):
            actual,seen=capture(post_memory,handles[index])
            compare_capture(actual,row["output_after_mutation"],label+"-complete-mutated-output")
            q=run.metadata(mutation_records[index*2],mutation_records[index*2+1],handles[index],
                wire_expected(row["output_after_mutation"]),label+"-mutated-query")
            need(actual["version"]==row["output"]["version"]+1,"one real output Version increment including empty results")
            for field in("token","node","storage","version_handle","geometry_hold","geometry_bytes"):
                need(seen[field]==identities[index][field],(label,"mutation preserves output identity",field))
            input_capture,_=capture(post_memory,handle)
            compare_capture(input_capture,row["input_after_output_mutation"],label+"-input-after-mutation")
            need(native.input_witness(post_memory,handle)==state["witness"],"all input-owned bytes remain unchanged after output mutation")
            results[index].update(output_after_mutation=actual,input_after_output_mutation=input_capture,
                mutation_query=list(q),mutated_owner_sha256=sha(post["bytes"]))
            totals["complete_snapshot_comparisons"]+=2
            totals["empty_outputs"]+=int(row["output"]["numel"]==0)
        alias_release=run.call([(147,1,5,alias)for alias in aliases],label=label+"-release-mutation-aliases")
        need(all(x["value"]==1 and not x["payload"]for x in alias_release),"each mutation alias released independently")
        survivor=run.owner(label+"-outputs-survive-alias-release",True);survivor_memory=run.observe.Memory(survivor["bytes"])
        for index,row in enumerate(rows):
            actual,seen=capture(survivor_memory,handles[index]);compare_capture(actual,row["output_after_mutation"],label+"-surviving-output")
            need(seen["storage"]==identities[index]["storage"]and seen["version_handle"]==identities[index]["version_handle"],"release keeps original Storage and Version identities")
            results[index]["after_alias_release_owner_sha256"]=sha(survivor["bytes"])
            totals["complete_snapshot_comparisons"]+=1
        need(native.input_witness(survivor_memory,handle)==state["witness"],"alias release preserves complete input")
        totals["mutation_aliases"]+=len(aliases);totals["mutation_alias_releases"]+=len(aliases);totals["output_mutations"]+=len(aliases)
        release=run.call([(147,1,5,out)for out in handles],label=label+"-release-results")
        need(all(r["value"]==1 and not r["payload"]for r in release),"all independent output references released")
        reclaimed=audit(run,label+"-reclaimed",state["tables"])
        need(reclaimed["geometry_holds"]==state["holds"],"only initial geometry hold remains")
        rememory=run.observe.Memory(run.owner(label+"-post-release-input",True)["bytes"])
        need(native.input_witness(rememory,handle)==state["witness"],"releasing outputs preserves the full input")
        released_input,_=capture(rememory,handle)
        for reference,result in zip(rows,results):
            compare_capture(released_input,reference["input_after_output_release"],label+"-input-after-result-release")
            result["input_after_output_release"]=released_input
            totals["complete_snapshot_comparisons"]+=1
        for row in results:row["released_owner_sha256"]=reclaimed["owner_sha256"]
        totals["output_releases"]+=len(handles);totals["successful_batches"]+=1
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
    def request(handle,axes=(),mode=0,version=1,action=1,reserved=0):
        payload=wire.Payload(struct.pack("<"+"q"*len(axes),*axes),alignment=8)if axes else 0
        return (158,version,action,handle,payload,len(axes),mode,reserved)
    def refuse(commands,label,status=7,late=False):
        run.call(commands,label=label,error=status);totals["protocol_refusals"]+=1
        if late:totals["late_failure_transactions"]+=1
    for version in(0,2,MASK):refuse([request(source,version=version)],"bad-version-%d"%version)
    for action in(0,2,3,4,5,MASK):refuse([request(source,action=action)],"bad-action-%d"%action)
    for mode in(2,MASK):refuse([request(source,mode=mode)],"bad-mode-%d"%mode)
    for count in(65,MASK):refuse([(158,1,1,source,0,count,1,0)],"bad-count-%d"%count)
    for reserved in(1,MASK):refuse([request(source,reserved=reserved)],"bad-reserved-%d"%reserved)
    for offset in(1,96,MASK):refuse([(158,1,1,source,offset,0,1,0)],"empty-list-offset-%d"%offset)
    for axes in((0,),(0,1)):refuse([request(source,axes,0)],"none-with-count-%d"%len(axes))
    representations=(((),0),((),1),((0,),1),((-1,),1))
    for ordinal,(axes,mode)in enumerate(representations):
        for i,bad in enumerate((0,MASK,q[6],q[7],q[12],wire.reference(1))):
            refuse([request(bad,axes,mode)],"bad-handle-%d-%d"%(ordinal,i),1)
    for label,cmd in(
      ("version-before-handle",request(0,version=0)),("action-before-handle",request(0,action=0)),
      ("mode-before-handle",request(0,mode=2)),("count-before-handle",(158,1,1,0,0,65,1,0)),
      ("reserved-before-handle",request(0,reserved=1)),("offset-before-handle",(158,1,1,0,1,0,1,0)),
      ("none-count-before-handle",request(0,(0,),0)),("range-before-handle",(158,1,1,0,MASK,1,1,0))):
        refuse([cmd],label)
    good=wire.packet([request(source,(0,),1)])
    for label,at,value in(("unaligned-dims",64,97),("dims-before-floor",64,32),
                          ("dims-outside-request",64,MASK),("truncated-dims",72,2)):
        changed=bytearray(good);struct.pack_into("<Q",changed,at,value)
        run.raw_refusal(bytes(changed),label=label,error=7);totals["protocol_refusals"]+=1
    wrong=[]
    for rank in(0,5,64):
        base=next(g for g in geometries if g["rank"]==rank and g["numel"] and g["layout"]=="C")
        for dtype,width,bits in((0,4,0x3f800000),(1,1,1),(4,8,0x3ff0000000000000),(5,2,0x3c00),(6,2,0x3f80)):
            row=dict(base,dtype=dtype,physical_hex=(bits.to_bytes(width,"little")*base["storage_elements"]).hex())
            handle=run.call([run.create(row)],label="wrong-dtype-create-%d-%d"%(rank,dtype))[0]["value"];wrong.append(handle)
            for ordinal,(axes,mode)in enumerate(representations):
                refuse([request(handle,axes,mode)],"wrong-dtype-%d-%d-%d"%(rank,dtype,ordinal))
            refuse([request(handle,(65,),1)],"dtype-before-axis-%d-%d"%(rank,dtype))
    legacy=run.call([wire.tensor((2,),(2,-3),requires=1)],label="controls-gradient-leaf")[0]["value"]
    for ordinal,(axes,mode)in enumerate(representations):
        refuse([request(legacy,axes,mode)],"gradient-refusal-%d"%ordinal)
    for dimension in(5,-6,-(1<<63),(1<<63)-1):
        refuse([request(source,(dimension,),1)],"invalid-axis-%d"%dimension,2)
    for axes in((0,0),(0,-5)):refuse([request(source,axes,1)],"duplicate-axis-"+str(axes),2)
    empty_geometry=next(g for g in geometries if g["rank"]==5 and not g["numel"])
    empty=run.call([run.create(empty_geometry)],label="controls-empty")[0]["value"]
    high=next(g for g in geometries if g["rank"]==64 and g["numel"] and g["layout"]=="transpose")
    late=(
     ("high-output-invalid-action",[run.create(high),request(wire.reference(1),(0,),1),request(source,action=0)],7),
     ("alias-output-invalid-version",[run.alias(source,sample),request(wire.reference(1)),request(source,version=2)],7),
     ("result-release-wrong-dtype",[request(source),(147,1,5,wire.reference(1)),request(wrong[0])],7),
     ("mutation-result-duplicate-axis",[(12,legacy,0,wire.bits(9)),request(source),request(source,(0,0),1)],2),
     ("result-empty-invalid-axis",[request(source),request(empty,(5,),1)],2),
     ("result-stale-handle",[request(source),request(0)],1),
     ("release-then-use",[(147,1,5,source),request(source)],1),
     ("result-invalid-mode",[request(source),request(source,mode=2)],7))
    for label,cmds,status in late:refuse(cmds,"late-"+label,status,True)
    refuse([request(wire.reference(2)),run.create(sample)],"forward-local-handle",1)
    run.call([(147,1,2,source),(147,1,3,source)],label="input-survives-all-controls",readonly=True)
    release=run.call([(147,1,5,h)for h in wrong+[legacy,empty,source]],label="controls-release-all")
    need(all(x["value"]==1 and not x["payload"]for x in release),"control references all released")
    refuse([request(source)],"released-input-stale",1)
    return audit(run,"controls-all-tables-empty")
