"""Ordinary ABI checks plus independent fixed-Torch metadata, without Owner capture."""
import copy,math,struct
import common,cases,protocol,wire
from abi_engine import Observer as ABIObserver

METADATA_FIELDS=("dtype","element_size","incarnation","is_leaf","is_view")
TORCH_FIELDS=("dtype","element_size","shape","strides","numel","storage_bytes","storage_offset",
              "version","requires_grad","is_leaf","is_view","logical_hex")
SCOPE=dict(protocol="HTINSP01",version=1,cases=172,abi_cases=156,leaf_graphs=16,independent_leaf_snapshots=56,
    payload_fields=list(METADATA_FIELDS),independent_Torch_compared_fields=list(TORCH_FIELDS),
    legacy_request="HTORCH03",old_query2_refusal_required=True,normal_public_stdio_only=True,
    raw_memory_access=False,original14_qualification=False,Owner_qualification=False,full35_qualification=False,
    Storage_serialization_qualification=False,Torch_reference_executed=False,
    HIA_fields_used_to_generate_Torch_expectations=False)

def population(leaf_cases,reference):
    common.need(len(leaf_cases)==len(reference["rows"])==16 and reference["snapshots"]==56,
                "complete independent16 reference population")
    plans=[dict(kind="abi",index=i,spec=c) for i,c in enumerate(cases.population())]
    rows=copy.deepcopy(plans)
    for index,(spec,capture) in enumerate(zip(leaf_cases,reference["rows"],strict=True)):
        common.need(spec==capture["spec"] and spec["index"]==index and capture["status"]=="PASS_COMPLETE_REFERENCE_OBSERVATION",
                    "exact frozen independent graph and actual reference")
        common.need(spec["dtype"] in (0,4) and len(spec["shape"]) in (0,1,2,4) and
                    type(spec["requires_grad"]) is bool and
                    spec["node_order"]==["input","clone1","clone2"]+([] if spec["requires_grad"] else ["view"]),
                    "entire declared normal public graph domain")
        plans.append(dict(kind="leaf",index=156+index,spec=copy.deepcopy(spec)))
        rows.append(dict(kind="leaf",index=156+index,capture=copy.deepcopy(capture)))
    common.need(len(plans)==len(rows)==172 and len({p["index"] for p in plans})==172,"complete ordinary population")
    return plans,rows

class Observer(ABIObserver):
    def typed_input(self,spec):
        shape=spec["shape"];raw=bytes.fromhex(spec["logical_hex"])
        self.check("literal input byte extent",len(raw),math.prod(shape)*cases.WIDTH[spec["dtype"]])
        dims=shape+[0]*(4-len(shape))
        descriptor=struct.pack("<8Q",len(shape),int(spec["requires_grad"]),*dims,160,len(raw))
        row=self.one(97,spec["dtype"],wire.Payload(descriptor+raw))
        common.need(row["value"]>0 and row["payload"]==b"","actual ordinary typed Tensor constructor")
        return row["value"]

    def semantic_snapshot(self,name,handle,expected):
        before=self.snapshot(handle)
        status,rows=self.request(protocol.inspection(handle))
        self.check("explicit versioned metadata acceptance",status,0)
        self.check("single whole metadata response",[r["opcode"] for r in rows],[96])
        row=rows[0]
        self.check("complete five-word metadata extent",len(row["payload"]),40)
        values=list(struct.unpack("<5Q",row["payload"]))
        self.check("actual dtype result",row["value"],expected["dtype"])
        common.need(values[2]>0 and values[3] in (0,1) and values[4] in (0,1),"actual incarnation and direct boolean words")
        # These expectations are retained actual Torch fields, never derived from the HIA descriptor or legacy query.
        self.check("independent Torch dtype width leaf view",[values[0],values[1],bool(values[3]),bool(values[4])],
                   [expected["dtype"],expected["element_size"],expected["is_leaf"],expected["is_view"]])
        self.check("ordinary descriptor incarnation stability",values[2],before["typed"][2])
        q=before["query"];rank=q[2]
        actual=dict(dtype=values[0],element_size=values[1],shape=q[14:14+rank],strides=q[14+rank:],numel=q[3],
                    storage_bytes=q[5]*values[1],storage_offset=q[4],version=q[8],requires_grad=bool(q[9]),
                    is_leaf=bool(values[3]),is_view=bool(values[4]),logical_hex=before["logical_hex"])
        self.check("all twelve declared ordinary fields versus complete frozen Torch row",actual,{k:expected[k] for k in TORCH_FIELDS})
        self.check("all ordinary data and identities unchanged after inspection",self.snapshot(handle),before)
        return dict(name=name,handle=handle,metadata=dict(zip(METADATA_FIELDS,values)),public_snapshot=before,
                    independent_Torch_fields=actual,reference_original14_fields=expected)

    def leaf_case(self,row,declared):
        capture=row["capture"];spec=declared["spec"]
        self.check("unchanged complete graph declaration",capture["spec"],spec)
        self.check("actual graph node order",capture["node_order"],spec["node_order"])
        handles={"input":self.typed_input(spec)}
        observations=[]
        observations.append(self.semantic_snapshot("input",handles["input"],capture["nodes"]["input"]))
        for name,parent in (("clone1","input"),("clone2","clone1")):
            response=self.one(18,handles[parent]);handle=response["value"]
            common.need(handle>0 and handle not in handles.values() and not response["payload"],"distinct ordinary public clone handle")
            handles[name]=handle
            observations.append(self.semantic_snapshot(name,handle,capture["nodes"][name]))
        snapshots={r["name"]:r["public_snapshot"] for r in observations}
        self.check("three independently owned clone Storage tokens",len({s["query"][6] for s in snapshots.values()}),3)
        self.check("three independently owned clone Version tokens",len({s["query"][7] for s in snapshots.values()}),3)
        if "view" in spec["node_order"]:
            response=self.one(159,1,1,handles["input"],0,max(0,len(spec["shape"])-1),0,0)
            common.need(response["value"]>0 and response["value"] not in handles.values() and not response["payload"],
                        "actual distinct ordinary transpose view")
            handles["view"]=response["value"]
            observations.append(self.semantic_snapshot("view",handles["view"],capture["nodes"]["view"]))
            self.check("view shares actual Storage and Version identities",observations[-1]["public_snapshot"]["query"][6:9],
                       snapshots["input"]["query"][6:9])
        for name in reversed(spec["node_order"]):self.release(handles[name])
        self.check("all complete independent snapshots",len(observations),spec["expected_snapshot_count"])
        return dict(kind="leaf",index=declared["index"],name=spec["name"],snapshot_count=len(observations),
                    nodes=observations,all_expected_fields_from_actual_Torch=True,checks=self.checks)

    def case(self,row,declared):
        self.check("ordinary declared kind and index",[row["kind"],row["index"]],[declared["kind"],declared["index"]])
        if declared["kind"]=="abi":
            self.check("unchanged complete ABI declaration",row,declared)
            result=super().case(declared["spec"])
            return dict(result,kind="abi")
        common.need(declared["kind"]=="leaf","only the independently frozen graph family")
        return self.leaf_case(row,declared)
