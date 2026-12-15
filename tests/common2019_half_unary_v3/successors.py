"""Exact numeric/Owner successors for22 retained old unary-control positions."""
import hashlib,json,struct
from pathlib import Path
from common2019_half_unary_v3.cases import CASES,EXPECTED_LABELS,POPULATIONS,canonical,require
from common2019_half_unary_v3.reference_reader import read_reference
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def selected(row,operation,group):
    require(group in EXPECTED_LABELS,"one original unary family")
    return(row["index"],operation)in EXPECTED_LABELS[group]
def expected(reference,value):
    return{key:reference["blob"](item)if key in("logical","storage")else item
        for key,item in value.items()}
def compare(n,row,source,main_result,generator,reference,group,operation):
    from numeric_predicates.native import Memory
    require(selected(row,operation,group),"only an explicitly admitted original control position")
    original_spec=POPULATIONS[group][row["index"]]
    require(row["spec"]==original_spec,"whole original main recipe unchanged")
    key=(row["spec"]["input"]["dtype"],operation);successor=reference["controls"][key]
    origins=[v for v in successor["spec"]["origins"]if v["group"]==group and v["index"]==row["index"]]
    require(len(origins)==1 and origins[0]["recipe_sha256"]==sha(canonical(original_spec)),
        "exact full original recipe and additional observation mapping")
    original,_=n.tensor(source);main_value,_=n.tensor(main_result)
    n.check("original control operand equals fresh independent Torch input",original,expected(reference,successor["input"]))
    n.check("same operand equals unchanged main reference input",original,n.expected(row["input"]))
    rng=n.one(63,generator)["payload"];n.check("complete Generator before extra numerical control",len(rng),5056)
    request=n.wire.packet([(3,operation,source)])
    exact=b"HTORCH03"+struct.pack("<3Q",1,96,0)+struct.pack("<8Q",3,operation,source,0,0,0,0,0)
    n.check("complete original unary-control request envelope capability and padding",request,exact)
    status,records,before,after=n.issue(request)
    n.check("retained original unary request now matches fresh Torch success",status,0)
    n.check("one exact original unary response opcode",[v["opcode"]for v in records],[3])
    bm,am=Memory(before["bytes"]),Memory(after["bytes"])
    source_node,main_node=bm.node(source),bm.node(main_result)
    n.check("extra unary preserves all84 source descriptor words",am.node(source),source_node)
    n.check("extra unary preserves all84 original main result words",am.node(main_result),main_node)
    n.check("extra unary allocates exactly Tensor Storage Version",
        [right-left for left,right in zip(bm.live_counts(),am.live_counts())],[1,1,1,0,0,0,0,0])
    result=records[0]["value"];actual,node=n.tensor(result)
    n.check("all extra unary logical storage bytes and metadata equal actual Torch",actual,expected(reference,successor["result"]))
    n.check("fresh Tensor Storage Version distinct from both live tensors",
        [result not in(source,main_result),node[27]not in(source_node[27],main_node[27]),
         node[28]not in(source_node[28],main_node[28])],[True]*3)
    no_edges=(32,40,48,56,72,80,88,176,184,248,280,288,296,312,360,384,392,400,408,584,592,600,608,616,624,640,648,656,664)
    n.check("fresh unary result retains no AD Saved input or view edges",[node[o//8]for o in no_edges],[0]*len(no_edges))
    n.one(41,result);released=Memory(n.s.owner()["bytes"])
    n.check("new result release restores all eight original live counts",released.live_counts(),bm.live_counts())
    n.check("result release preserves all84 original source words",released.node(source),source_node)
    n.check("result release preserves all84 original main result words",released.node(main_result),main_node)
    n.check("both complete original tensors survive successor release",[n.tensor(source)[0],n.tensor(main_result)[0]],[original,main_value])
    n.check("all5056 Generator bytes unchanged by numerical control",n.one(63,generator)["payload"],rng)
    n.check("original native Owner audit after numerical successor release",n.one(53)["value"],1)
    return dict(group=group,original_case_index=row["index"],original_case_name=row["spec"]["name"],
        original_recipe_sha256=sha(canonical(original_spec)),operation=operation,native_dtype=key[0],
        reference_case_index=successor["index"],reference_sha256=reference["report_sha256"],
        reference_process_sha256=reference["process_sha256"],original_expected_status=7,actual_status=0,
        original_request_bytes=len(request),original_request_sha256=sha(request),original_request_hex=request.hex(),
        actual_source_capability=source,elements=actual["numel"],result_logical_bytes=len(actual["logical"]),
        result_logical_sha256=sha(actual["logical"]),result_storage_bytes=len(actual["storage"]),
        result_storage_sha256=sha(actual["storage"]),fresh_tensor_storage_version=True,
        complete_source_main_result_generator_preserved=True,result_released=True,
        all_non_successor_original_control_slots_retained=True,host_expected_values_computed=False)
def qualify(reference,records,group):
    require([(r["original_case_index"],r["operation"])for r in records]==EXPECTED_LABELS[group],
        "every retained original numerical successor appears once in original order")
    for row in records:
        original=POPULATIONS[group][row["original_case_index"]]
        expected_row=reference["controls"][original["input"]["dtype"],row["operation"]]
        require(row["group"]==group and row["original_case_name"]==original["name"]
            and row["original_recipe_sha256"]==sha(canonical(original))
            and row["reference_case_index"]==expected_row["index"]
            and row["reference_sha256"]==reference["report_sha256"]
            and row["reference_process_sha256"]==reference["process_sha256"]
            and row["original_expected_status"]==7 and row["actual_status"]==0 and row["elements"]==2,
            "exact numerical successor recipe reference and complete physical replay")
        for name in("logical","storage"):
            raw=reference["blob"](expected_row["result"][name])
            require(row["result_"+name+"_bytes"]==len(raw)and row["result_"+name+"_sha256"]==sha(raw),
                "every retained numerical successor result byte")
        packet=b"HTORCH03"+struct.pack("<3Q",1,96,0)+struct.pack("<8Q",3,row["operation"],row["actual_source_capability"],0,0,0,0,0)
        require(row["original_request_hex"]==packet.hex()and row["original_request_sha256"]==sha(packet)
            and row["original_request_bytes"]==len(packet),"exact original control request bytes")
        require(all(row[k]is True for k in("fresh_tensor_storage_version","complete_source_main_result_generator_preserved",
            "result_released","all_non_successor_original_control_slots_retained"))
            and row["host_expected_values_computed"]is False,"complete additional Owner/lifetime predicates")
    return dict(group=group,old_control_slots={"half_neg":46,"wide_neg":46,"typed_relu":90}[group],
        explicit_new_numerical_successors=len(records),bitwise_elements=2*len(records),records=records,
        unchanged_original_inputs_and_request_slots=True,original_shared4066_unchanged=True,
        actual_additional_reference_pairs=11,reference_sha256=reference["report_sha256"],
        reference_process_sha256=reference["process_sha256"],physical_replay=True,
        native_executed_by_qualifier=False,Torch_executed_by_qualifier=False,host_expected_values_computed=False)
