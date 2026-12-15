"""Literal60003 select_backward, independent whole-eight-table observations and rollback."""
import importlib.util
import struct
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("select_backward_fixed72", HERE / "cases.py")
cases = importlib.util.module_from_spec(spec); spec.loader.exec_module(cases)
MASK = (1 << 64)-1

def need(ok, message):
    if not ok:
        raise AssertionError(message)

def operation(source, sample, *, wire, version=None):
    shape=sample["input_sizes"]
    payload=struct.pack("<"+"Q"*len(shape),*(n&MASK for n in shape))
    if sample.get("malformed_shape")=="before-floor":argument=0
    elif sample.get("malformed_shape")=="short":argument=wire.Payload(payload[:-8])
    else:argument=wire.Payload(payload)
    return (cases.WIRE,sample.get("version",1) if version is None else version,
            sample.get("action",1),source,len(shape),sample["dim"]&MASK,sample["index"]&MASK,argument)

def create(wire, row):
    values = [row["dtype"],len(row["shape"]),row["offset"],row["storage_elements"],*row["shape"],*row["strides"]]
    shape=struct.pack("<"+"Q"*len(values),*values);raw=bytes.fromhex(row["physical_hex"])
    return (147,1,1,wire.Payload(shape),len(shape),wire.Payload(raw),len(raw),0)

def snapshot(tensor):
    # Every semantic constant below is established by the unchanged reader's
    # complete84-word noAD descriptor and whole-eight-table census.
    row={k:tensor[k] for k in ("shape","strides","offset","numel","width","storage_bytes","physical_hex","logical_hex","version","is_view","requires_grad")}
    row.update(dtype=cases.DTYPES[tensor["dtype"]][1],is_leaf=True,grad_fn=None,has_grad=False,device="cpu",layout="torch.strided")
    need(set(row)==set(cases.FIELDS),"complete literal17 snapshot")
    return row

def observe(run, stage, handles, expected, query_results, history):
    memory=run.observer.Memory(run.owner(stage)["bytes"])
    tokens=list(handles.values());memory.population(tokens,tokens)
    values={}; identities={}
    need(len(query_results)==2*len(handles),"all actual query/read responses")
    for i,(name,handle) in enumerate(handles.items()):
        actual=memory.tensor(handle);value=snapshot(actual)
        need(value==expected[name],(stage,name,"entire17 expected result",value,expected[name]))
        q,r=query_results[2*i:2*i+2]
        need(q["opcode"]==r["opcode"]==147 and q["value"]==r["value"]==handle,"actual query result binding")
        words=struct.unpack("<"+"Q"*(len(q["payload"])//8),q["payload"])
        expected_query=(1,actual["dtype"],actual["rank"],actual["numel"],actual["offset"],
            actual["storage_bytes"]//actual["width"],actual["storage"],actual["version_handle"],
            actual["version"],0,0,0,actual["geometry_hold"],actual["geometry_bytes"],*actual["shape"],*actual["strides"])
        need(words==expected_query and r["payload"].hex()==actual["logical_hex"],"entire actual protocol metadata and logical bytes")
        values[name]=value
        identities[name]={k:actual[k] for k in ("token","node","incarnation","storage","version_handle","geometry_hold","geometry_storage")}
    if len(handles)==2:
        a,b=identities.values()
        need(all(a[k]!=b[k] for k in ("token","node","incarnation","storage","version_handle")),"independent actual Tensor/Storage/Version ownership")
    history.append(dict(stage=stage,snapshots=values,identities=identities))
    return memory

def queries(handles):
    return [command for h in handles for command in ((147,1,2,h),(147,1,3,h))]

def execute(run, sample, order):
    need(order in cases.RELEASE_ORDERS,"fixed independent release order")
    history=[];row=sample["input"];source_expect=cases.snapshot(row,0)
    outrow=cases.expected_output(sample);out_expect=cases.snapshot(outrow,0)
    run.call([],label="initialize")
    initial=run.observer.Memory(run.owner("initial-empty")["bytes"])
    need(initial.q(8)==1 and all(not initial.live_rows(k) for k in range(1,9))
         and all(initial.q(base+i*8)==0 for base in (4096,6144) for i in range(256)),
         "initial sentinel descriptor with no allocated page and all eight Owner tables empty")
    records=run.call([create(run.wire,row),*queries([run.wire.reference(1)])],label="create-source")
    source=records[0]["value"];need(source!=0 and records[0]["payload"]==b"","actual source creation")
    memory=observe(run,"source-created",{"source":source},{"source":source_expect},records[1:],history)
    source_witness=run.observer.source_witness(memory,source)
    records=run.call([operation(source,sample,wire=run.wire),*queries([source,run.wire.reference(1)])],label="copy")
    output=records[0]["value"];need(output not in (0,source) and records[0]["payload"]==b"","fresh actual select_backward output")
    handles={"source":source,"output":output};expected={"source":source_expect,"output":out_expect}
    memory=observe(run,"copied",handles,expected,records[1:],history)
    need(run.observer.source_witness(memory,source)==source_witness,"entire original source witness unchanged by copy")
    output_witness=run.observer.source_witness(memory,output)
    records=run.call([(163,1,1,source,0,0,0,0),*queries(handles.values())],label="fill-source-zero")
    expected["source"]=cases.snapshot(cases.zeroed(row),1)
    memory=observe(run,"source-mutated",handles,expected,records[1:],history)
    need(run.observer.source_witness(memory,output)==output_witness,"source mutation cannot alter independent copy")
    source_witness=run.observer.source_witness(memory,source)
    records=run.call([(163,1,1,output,0,0,0,0),*queries(handles.values())],label="fill-output-zero")
    expected["output"]=cases.snapshot(cases.zeroed(outrow),1)
    memory=observe(run,"output-mutated",handles,expected,records[1:],history)
    need(run.observer.source_witness(memory,source)==source_witness,"output mutation cannot alter original source")
    for refusal in cases.refusals(sample):
        run.call([operation(source,refusal,wire=run.wire)],label="refuse-"+refusal["name"],error=refusal["status"])
    run.call([operation(source,sample,wire=run.wire),operation(source,sample,wire=run.wire,version=2)],label="late-valid-copy-then-invalid-header",error=7)
    first,last=("source","output") if order=="source_then_output" else ("output","source")
    survivor_witness=run.observer.source_witness(memory,handles[last])
    run.call([(147,1,5,handles[first])],label="release-"+first)
    memory=run.observer.Memory(run.owner("after-first-release")["bytes"])
    memory.population([handles[last]],[handles[last]])
    need(run.observer.source_witness(memory,handles[last])==survivor_witness,"whole independent survivor after opposite release")
    records=run.call(queries([handles[last]]),label="query-survivor")
    memory2=observe(run,"survivor",{last:handles[last]},{last:expected[last]},records,history)
    need(memory2.raw==memory.raw,"successful protocol observations preserve complete Owner bytes")
    run.call([operation(handles[first],sample,wire=run.wire)],label="refuse-released-token",error=1)
    run.call([(147,1,5,handles[last])],label="release-"+last)
    run.observer.Memory(run.owner("final-reclaimed")["bytes"]).population([],[])
    need(len(history)==5 and sum(len(x["snapshots"]) for x in history)==8,"complete8 snapshots/136 fields")
    return dict(input=sample,input_sha256=cases.digest(sample),release_order=order,observations=history,
        snapshots=8,fields=136,refusals=len(cases.refusals(sample)),late_rollback=1,stale_refusal=1,
        all_owners_reclaimed=True,status="PASS_LITERAL_NATIVE_MODEL_ONLY")

