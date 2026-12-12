#!/usr/bin/env python3
"""Full-reference nonzero159 metadata, lifetime and complete Owner observation predicates."""
import hashlib,importlib.util,json,math,struct,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
p=HERE/"native.py";raw=p.read_bytes()
if hashlib.sha256(raw).hexdigest()!="74979d2767638b7582de64f42200c63c3f654e07676202b6d3627d786abbcbcc":raise AssertionError("whole native capture support")
s=importlib.util.spec_from_file_location("dims152_capture_support",p);native=importlib.util.module_from_spec(s)
sys.modules[s.name]=native;exec(compile(raw,str(p),"exec",dont_inherit=True,optimize=0),native.__dict__)
need=native.need;sha=native.sha;digest=native.digest
ACTIONS={"nonzero":1}
SNAPSHOT_FIELDS={"shape","strides","numel","storage_offset","storage_bytes","version","requires_grad","is_leaf",
 "grad_fn","physical_hex","logical_hex","contiguous","channels_last","dtype","element_width","is_view","base_is_none"}
MASK=(1<<64)-1
arena=native.module(HERE/"arena.py","dims152_exact_descriptor_arena","9efe7ca7aa7a99db8fd4e3799866218a1aa60ea8a81b8f8c4afcec4bd275ad45")
ARENA_SOURCE=arena.verify_source(HERE)
def counters():
    return dict(geometries=0,cases=0,success=0,rejected=0,output_elements=0,successful_batches=0,
        input_witness_checks=0,complete_snapshot_comparisons=0,full_owner_refusals=0,output_releases=0,
        input_releases=0,protocol_refusals=0,late_failure_transactions=0,by_error_type={},
        output_layout_categories=dict(scalar_input=0,empty_input=0,nnz_zero=0,nnz_one=0,nnz_multiple=0,
            zero_output_elements=0,noncontiguous_output=0),output_initial_versions={},
        by_operation={x:dict(success=0,rejected=0) for x in ACTIONS})
def command(wire,spec,handle):
    need(spec["operation"]=="nonzero" and spec["as_tuple"]is False
         and "dim"not in spec and "keepdim"not in spec,"fixed nonzero(as_tuple=False) domain")
    return (159,1,1,handle,0,0,0,0)
def reference_refusal_status(row):
    """There is no presumed axis-error mapping for nonzero."""
    need(row["status"]=="REJECTED" and isinstance(row["message"],str),"actual complete exception observation")
    raise AssertionError(("unclassified actual nonzero reference rejection; freeze its exact ABI mapping before any native run",
                          row["spec"]["index"],row["error_type"],row["message"]))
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
            need(value["opcode"]==159 and value["payload"]==b"","exact159 result response")
            out=value["value"];q=run.metadata(query,read,out,wire_expected(row["output"]),label+"-result")
            cap,seen=capture(memory,out);compare_capture(cap,row["output"],label+"-case-%d"%row["spec"]["index"])
            need(row["same_tensor"]is False and row["same_storage"]is False,"actual independent Torch result identity")
            need(cap["version"]==row["output"]["version"] and cap["storage_offset"]==row["output"]["storage_offset"]
                 and cap["requires_grad"]==0 and cap["is_leaf"] and cap["grad_fn"]is None
                 and not cap["is_view"] and cap["base_is_none"],"fresh noAD result with actually observed Version and byte offset")
            need(len(cap["shape"])==2 and cap["shape"][1]==state["geometry"]["rank"],
                 "actual nonzero coordinate matrix; no C-stride or Version-zero assumption")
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
            categories=totals["output_layout_categories"];nnz=cap["shape"][0]
            categories["scalar_input"]+=int(state["geometry"]["rank"]==0)
            categories["empty_input"]+=int(state["geometry"]["numel"]==0)
            categories["nnz_zero"if nnz==0 else"nnz_one"if nnz==1 else"nnz_multiple"]+=1
            categories["zero_output_elements"]+=int(cap["numel"]==0)
            categories["noncontiguous_output"]+=int(cap["contiguous"]is False)
            version=str(cap["version"]);totals["output_initial_versions"][version]=totals["output_initial_versions"].get(version,0)+1
        for field in("token","storage","version_handle","node"):
            values=[x[field]for x in identities]
            need(len(values)==len(set(values)) and input_tensor[field]not in values,(label,"fresh distinct "+field))
        geometry_holds=[x["geometry_hold"]for x in identities if x["rank"]>4]
        need(len(set(geometry_holds))==len(geometry_holds) and input_tensor["geometry_hold"]not in geometry_holds,
             "each extended output owns distinct geometry")
        release=run.call([(147,1,5,out)for out in handles],label=label+"-release-results")
        need(all(r["value"]==1 and not r["payload"]for r in release),"all independent output references released")
        reclaimed=audit(run,label+"-reclaimed",state["tables"])
        need(reclaimed["geometry_holds"]==state["holds"],"only initial geometry hold remains")
        rememory=run.observe.Memory(run.owner(label+"-post-release-input",True)["bytes"])
        need(native.input_witness(rememory,handle)==state["witness"],"releasing outputs preserves the full input")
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
    def request(handle,version=1,action=1,reserved=(0,0,0,0)):
        need(len(reserved)==4,"all four159 reserved words")
        return (159,version,action,handle,*reserved)
    def refuse(commands,label,status=7,late=False):
        run.call(commands,label=label,error=status);totals["protocol_refusals"]+=1
        if late:totals["late_failure_transactions"]+=1
    refusal_start=totals["protocol_refusals"];late_start=totals["late_failure_transactions"]
    for version in(0,2,MASK):refuse([request(source,version=version)],"bad-version-%d"%version)
    for action in(0,2,3,4,5,MASK):refuse([request(source,action=action)],"bad-action-%d"%action)
    for field in range(4):
        for value in(1,MASK):
            reserved=[0,0,0,0];reserved[field]=value
            refuse([request(source,reserved=reserved)],"bad-reserved-%d-%d"%(field,value))
    for i,bad in enumerate((0,MASK,q[6],q[7],q[12],wire.reference(1))):
        refuse([request(bad)],"bad-handle-%d"%i,1)
    for label,cmd in(
      ("version-before-handle",request(0,version=0)),("action-before-handle",request(0,action=0)),
      ("reserved0-before-handle",request(0,reserved=(1,0,0,0))),
      ("reserved1-before-handle",request(0,reserved=(0,1,0,0))),
      ("reserved2-before-handle",request(0,reserved=(0,0,1,0))),
      ("reserved3-before-handle",request(0,reserved=(0,0,0,1)))):
        refuse([cmd],label)
    good=wire.packet([request(source)])
    for field,at in enumerate((64,72,80,88)):
        changed=bytearray(good);struct.pack_into("<Q",changed,at,MASK)
        run.raw_refusal(bytes(changed),label="raw-nonzero-reserved-%d"%field,error=7)
        totals["protocol_refusals"]+=1
    wrong=[]
    for rank in(0,5,64):
        base=next(g for g in geometries if g["rank"]==rank and g["numel"]and g["layout"]=="C")
        for dtype,width,bits in((0,4,0x3f800000),(1,1,1),(4,8,0x3ff0000000000000),(5,2,0x3c00),(6,2,0x3f80)):
            row=dict(base,dtype=dtype,physical_hex=(bits.to_bytes(width,"little")*base["storage_elements"]).hex())
            handle=run.call([run.create(row)],label="wrong-dtype-create-%d-%d"%(rank,dtype))[0]["value"];wrong.append(handle)
            refuse([request(handle)],"wrong-dtype-%d-%d"%(rank,dtype))
    legacy=run.call([wire.tensor((2,),(2,-3),requires=1)],label="controls-gradient-leaf")[0]["value"]
    refuse([request(legacy)],"gradient-refusal")
    empty_geometry=next(g for g in geometries if g["rank"]==5 and not g["numel"])
    empty=run.call([run.create(empty_geometry)],label="controls-empty")[0]["value"]
    high=next(g for g in geometries if g["rank"]==64 and g["numel"]and g["layout"]=="transpose")
    late=(
     ("high-output-invalid-action",[run.create(high),request(wire.reference(1)),request(source,action=0)],7),
     ("alias-output-invalid-version",[run.alias(source,sample),request(wire.reference(1)),request(source,version=2)],7),
     ("result-release-wrong-dtype",[request(source),(147,1,5,wire.reference(1)),request(wrong[0])],7),
     ("mutation-result-invalid-reserved",[(12,legacy,0,wire.bits(9)),request(source),request(source,reserved=(1,0,0,0))],7),
     ("result-empty-invalid-reserved",[request(source),request(empty,reserved=(0,0,1,0))],7),
     ("result-stale-handle",[request(source),request(0)],1),
     ("release-then-use",[(147,1,5,source),request(source)],1),
     ("result-invalid-reserved",[request(source),request(source,reserved=(0,0,0,1))],7))
    for label,cmds,status in late:refuse(cmds,"late-"+label,status,True)
    refuse([request(wire.reference(2)),run.create(sample)],"forward-local-handle",1)
    run.call([(147,1,2,source),(147,1,3,source)],label="input-survives-all-controls",readonly=True)
    release=run.call([(147,1,5,handle)for handle in wrong+[legacy,empty,source]],label="controls-release-all")
    need(all(x["value"]==1 and not x["payload"]for x in release),"control references all released")
    refuse([request(source)],"released-input-stale",1)
    need(totals["protocol_refusals"]-refusal_start==59 and totals["late_failure_transactions"]-late_start==8,
         "exact159 protocol59 total, including8 late transactional refusals; no inherited156-axis count claim")
    return audit(run,"controls-all-tables-empty")
