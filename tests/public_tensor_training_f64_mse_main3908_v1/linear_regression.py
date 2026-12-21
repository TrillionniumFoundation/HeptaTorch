"""Actual observation adapter for the newly admitted unified3991 image.

The caller must use the complete original supervised worker/custody and saved
wire reader. A returned observation is not an image or numerical qualification.
"""
import hashlib
import json

SOURCE={"bytes":13219091,"sha256":"af33a965d94e5757474dcc3d7c523d9b8066f699be9efd10f6551329c08f6e54"}


def observe(backend, original_module_cases, linear_cases, persist):
    if backend.kind not in ("native","pinned-Torch"):
        raise ValueError("this adapter requires an actual supervised backend")
    if len(original_module_cases.CASE_NAMES)!=27 or len(linear_cases.CASE_NAMES)!=43:
        raise ValueError("all27 original Module and all43 F32/Float64 Linear/Generator cases are mandatory")
    if backend.kind=="native":
        if backend.runtime._spec["source"]!=SOURCE:
            raise ValueError("Linear requires its exact unified3991 Runtime admission")
        image=backend.runtime._spec["native"]
        if not isinstance(image,dict) or type(image.get("bytes")) is not int or image["bytes"]<=0 \
                or len(image.get("sha256",""))!=64:
            raise ValueError("the real Runtime must already admit the exact native image")
    complete=[];written=[]
    for phase,module,expected in (
        ("original-module",original_module_cases,"PASS_FINITE_ACTUAL_MODULE_SCENARIO"),
        ("linear-generator",linear_cases,"PASS_FINITE_ACTUAL_LINEAR_GENERATOR_SCENARIO")):
        for local,name in enumerate(module.CASE_NAMES):
            observed=module.scenario(backend,name)
            if observed["status"]!=expected or observed["id"]!=name \
                    or not all(row["passed"] is True for row in observed["assertions"]):
                raise ValueError("complete actual scenario predicates: "+phase+"/"+name)
            # The enclosing caller writes and fully reads this result before
            # returning a pin. A storage exception stops before the next case.
            receipt=persist(phase,local,name,observed)
            raw=(json.dumps(observed,sort_keys=True,indent=2,allow_nan=False)+"\n").encode("utf-8")
            expected_identity=dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
            if not isinstance(receipt,dict) or type(receipt.get("path")) is not str \
                    or not receipt["path"] or receipt.get("identity")!=expected_identity:
                raise ValueError("complete durable per-case path and exact original result identity")
            physical=receipt.get("physical")
            fields=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")
            if not isinstance(physical,dict) or set(physical)!=set(fields) \
                    or not all(type(physical[key]) is int for key in fields) \
                    or physical["st_size"]!=len(raw):
                raise ValueError("all seven original whole-readback physical fields")
            complete.append(dict(phase=phase,local_ordinal=local,complete_result=observed))
            written.append(receipt)
            backend.collect()
    if len(complete)!=70 or len(written)!=70:
        raise ValueError("all70 complete observations are required")
    return dict(schema="heptatorch.training-unified.original-linear.actual-observations.v1",
        status="COMPLETE70_OBSERVATIONS_REQUIRE_INDEPENDENT_WIRE_AND_TORCH_JOIN",
        backend=backend.kind,complete_cases=complete,complete_durable_case_receipts=written,
        native_source=SOURCE if backend.kind=="native" else None,
        original_Module_cases=27,new_Linear_Generator_cases=43,
        native_image_qualified=False,Linear_Torch_qualified=False)


def compare_observations(native,reference,original_module_cases,linear_cases):
    if native["backend"]!="native" or reference["backend"]!="pinned-Torch":
        raise ValueError("one actual native and one pinned reference observation")
    result=[]
    expected=[(phase,ordinal,name) for phase,module in
        (("original-module",original_module_cases),("linear-generator",linear_cases))
        for ordinal,name in enumerate(module.CASE_NAMES)]
    if len(expected)!=70 or any(
        [(row["phase"],row["local_ordinal"],row["complete_result"]["id"]) for row in value["complete_cases"]]!=expected
        for value in (native,reference)):
        raise ValueError("all original27 and new43 observations in the exact source-owned order")
    if len(native["complete_cases"])!=70 or len(reference["complete_cases"])!=70:
        raise ValueError("complete70 native and reference observations")
    for a,b in zip(native["complete_cases"],reference["complete_cases"]):
        if a["phase"]!=b["phase"] or a["local_ordinal"]!=b["local_ordinal"]:
            raise ValueError("ordered original Module and Linear phases")
        module=original_module_cases if a["phase"]=="original-module" else linear_cases
        left,right=module.comparison_view(a["complete_result"]),module.comparison_view(b["complete_result"])
        if left!=right:
            raise ValueError("complete finite comparison differs: "+a["phase"]+"/"+left["id"])
        result.append(dict(phase=a["phase"],local_ordinal=a["local_ordinal"],
            complete_native=a["complete_result"],complete_reference=b["complete_result"],
            complete_compared_view=left,exact=True))
    return result
