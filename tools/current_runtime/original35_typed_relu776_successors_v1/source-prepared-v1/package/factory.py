"""Exact original factory requests with independent Tensor, gradient and lifetime comparisons."""
import hashlib
import json
from pathlib import Path
import re
import stat
import struct
from numeric_predicates.native import Memory

HERE = Path("/var/tmp/HeptaTorch-original35-half-factory2-reference-preparation-v1/actual-v1/candidate/tests/original35_half_grad_factory_control")
sha = lambda raw:hashlib.sha256(raw).hexdigest()

def need(ok, message):
    if not ok:
        raise ValueError("original primary_result factory control: " + message)

def admit_source(source_path, inputs):
    lock = json.loads(inputs.bind(HERE / "source-lock.json"))
    for name, pin in lock["files"].items():
        path = HERE / name
        raw = inputs.bind(path, pin["sha256"])
        need(len(raw) == pin["bytes"] and stat.S_IMODE(path.stat().st_mode) == pin["mode"],
             "complete separately frozen source: " + name)
    contract_raw = inputs.bind(HERE / "source-contract.json")
    contract = json.loads(contract_raw)
    raw = inputs.bind(Path(source_path), contract["source_sha256"])
    need(len(raw) == contract["source_bytes"], "complete exact actual source")
    text = raw.decode()
    marks = list(re.finditer(r"(?m)^fn ([A-Za-z_][A-Za-z_0-9]*)\(", text))
    need(len(marks) == 3632, "whole retained800 projected function census")
    bodies = {m[1]:text[m.start():marks[i+1].start() if i+1<len(marks) else len(text)]
              for i,m in enumerate(marks)}
    for name, row in contract["source_functions"].items():
        data = bodies[name].encode()
        need(data == row["text"].encode() and len(data) == row["bytes"]
             and sha(data) == row["sha256"], "whole actual constructor/gradient body: " + name)
    return dict(schema="heptatorch.original35.neg-factory-control-source.v1",
                status="PASS_COMPLETE_CURRENT_SOURCE_PINS_ONLY", source_sha256=sha(raw),
                native_sha256=contract["native_sha256"], functions=3632,
                source_contract_sha256=sha(contract_raw), native_executed=False,
                Torch_executed=False, source_proof_is_numerical_qualification=False,
                original_expected_factory_status=5, old_refusal_counted_as_pass=False)

def expected(reference, value):
    return {key:reference["blob"](item) if key in ("logical", "storage") else item
            for key,item in value.items()}

def compare(n, row, source, primary_result, generator, request, reference, group):
    """Execute one unchanged old slot; the caller supplies a fully admitted real reference."""
    slots = {
        ("typed_relu",774):(5,"relu-successor-unsupported-half5-neg","003c0080"),
        ("typed_relu",775):(6,"relu-successor-unsupported-half6-neg","803f0080"),
        ("typed_relu",404):(4,"relu-successor-unsupported-F64-neg","000000000000f03f0000000000000080"),
    }
    need((group,row["index"]) in slots, "one of the three complete original factory slots")
    dtype, name, raw_hex = slots[group,row["index"]]
    original_spec = row["spec"]
    raw = bytes.fromhex(raw_hex)
    width = 2 if dtype in (5,6) else 8
    literal = dict(dtype=dtype,shape=[2],strides=None,offset=0,storage_count=2,
                   words=[int.from_bytes(raw[i:i+width],"little") for i in (0,width)])
    need(original_spec["name"] == name and original_spec["operation"] == "relu"
         and original_spec["controls"] is True and original_spec["input"] == literal,
         "every complete unchanged primary_result input field")
    need(reference["custody"]["original_eleven_checks_recomputed_from_raw_inputs"] is True,
         "full original fixed-wheel custody reader must execute before this comparison")
    matching = [r for r in reference["report"]["rows"] if r["factory"] ==
                dict(native_dtype=dtype,shape=[2],requires_grad=True,raw_hex=raw_hex)]
    need(len(matching) == 1, "one actual observed identical factory input")
    observed = matching[0]
    need(observed["original_expected_status"] == 5 and observed["Torch_accepted"] is True
         and observed["all_public_handles_released"] is True
         and observed["host_expected_values_computed"] is False,
         "actual independently observed constructor and release, without old refusal credit")
    stage, released_stage = observed["stages"]
    need(stage["label"] == "base" and released_stage["label"] == "release-public-root"
         and stage["actual_Torch_Tensor_liveness"] == {"root":True}
         and released_stage["actual_Torch_Tensor_liveness"] == {"root":False}
         and released_stage["tensors"] == {}, "complete real weak Tensor lifetime")
    exact = (b"HTORCH03"+struct.pack("<3Q",1,160+len(raw),0)
             +struct.pack("<8Q",97,dtype,96,0,0,0,0,0)
             +struct.pack("<8Q",1,1,2,0,0,0,160,len(raw))+raw)
    n.check("all original requires-grad request bytes remain exact",request,exact)
    original = n.tensor(source)[0]
    primary_value = n.tensor(primary_result)[0]
    rng = n.one(63,generator)["payload"]
    n.check("complete Generator state before original factory slot",len(rng),5056)
    status, records, before, after = n.issue(request)
    n.check("original factory request matches independently observed Torch construction",status,0)
    n.check("one original typed-factory response opcode",[r["opcode"] for r in records],[97])
    n.check("typed factory has no synthetic response payload",records[0]["payload"],b"")
    bm, am = Memory(before["bytes"]), Memory(after["bytes"])
    source_node, primary_result_node = bm.node(source), bm.node(primary_result)
    n.check("factory preserves all84 source words",am.node(source),source_node)
    n.check("factory preserves all84 primary_result words",am.node(primary_result),primary_result_node)
    n.check("factory owns one independent Tensor Storage and Version",
            [new-old for old,new in zip(bm.live_counts(),am.live_counts())],[1,1,1,0,0,0,0,0])
    token = records[0]["value"]
    actual, node = n.tensor(token)
    n.check("complete actual factory bytes and metadata equal real Torch",
            actual,expected(reference,stage["tensors"]["root"]))
    n.check("new Tensor Storage and Version are independent of both live operands",
            [token not in (source,primary_result),node[27] not in (source_node[27],primary_result_node[27]),
             node[28] not in (source_node[28],primary_result_node[28])],[True,True,True])
    n.check("new leaf has no history or private gradient binding",
            [node[i] for i in (5,45,48,49,75,80,81,82,83)],[0]*9)
    grad = n.one(91,token)
    n.check("public gradient absence equals actual Torch",
            grad["value"] == 0,stage["gradient_is_none"]["root"])
    n.check("public absent gradient returns no payload",grad["payload"],b"")
    retained = n.one(94,token)
    n.check("public retained flag equals actual Torch",
            bool(retained["value"]),stage["tensors"]["root"]["retains_grad"])
    n.check("public retained query returns no payload",retained["payload"],b"")
    n.one(41,token)
    released = Memory(n.s.owner()["bytes"])
    n.check("release restores every original live object count",released.live_counts(),bm.live_counts())
    n.check("release preserves all84 source words",released.node(source),source_node)
    n.check("release preserves all84 primary_result words",released.node(primary_result),primary_result_node)
    n.check("both complete original tensors survive the extra constructor and release",
            [n.tensor(source)[0],n.tensor(primary_result)[0]],[original,primary_value])
    stale, stale_rows, _, _ = n.issue(n.wire.packet([(13,token)]))
    n.check("released public Tensor is actually stale",stale,1)
    n.check("stale released Tensor has no result rows",stale_rows,[])
    n.check("all complete Generator bytes survive constructor and release",n.one(63,generator)["payload"],rng)
    n.check("full public owner audit after successful constructor release",n.one(53)["value"],1)
    return dict(group=group,original_case_index=row["index"],original_case_name=name,
                original_expected_status=5,actual_status=status,original_request_unchanged=True,
                original_request_bytes=len(request),original_request_sha256=sha(request),
                original_request_hex=request.hex(),reference_sha256=reference["report_sha256"],
                reference_case_name=observed["name"],native_dtype=dtype,
                complete_Tensor_Storage_Version_identity_and_release_checked=True,
                actual_gradient_absence_and_retain_flag_checked=True,
                complete_source_primary_result_and_generator_preserved=True,
                other_original_control_slots_executed_here=False,
                requires_full_original_group_and_pure_reader=True,
                original_refusal_counted_as_pass=False,host_expected_values_computed=False,
                backward_numerical_qualification_claimed=False)
