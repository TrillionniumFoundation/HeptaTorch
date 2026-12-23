"""Original population observer with explicit durable phase callbacks for native optimizer30.
This module orchestrates public calls only; no tensor arithmetic is implemented here.
"""
import types

COUNTS = {"optimizer": 30, "linear": 70, "cumsum": 30, "training": 5}
OWNER_COUNTS = {"optimizer": 4, "linear": 2, "cumsum": 2, "training": 1}


def names(population, modules):
    if population == "optimizer":
        result = list(modules["optimizer_cases"].CASE_NAMES)
    elif population == "linear":
        result = (list(modules["module_cases"].CASE_NAMES)
                  + list(modules["linear_cases"].CASE_NAMES))
    elif population == "cumsum":
        result = [row["name"] for row in modules["cumsum_population"].cases()]
    elif population == "training":
        result = list(modules["training_cases"].CASE_NAMES)
    else:
        raise ValueError("unknown complete public training population")
    if len(result) != COUNTS[population] or len(set(result)) != len(result):
        raise ValueError("complete unique source-owned population")
    return result


def legacy_cumsum_value(row):
    metadata = row["complete_native_metadata"]
    if row["dtype"] != "float32" or metadata["dtype_code"] != 0 or metadata["dtype_width"] != 4:
        raise ValueError("original cumsum population is genuine binary32")
    return dict(dtype=0,element_size=4,shape=row["shape"],strides=row["strides"],
        numel=row["numel"],storage_offset=row["offset"],
        storage_bytes=4*metadata["storage_numel"],version=row["version"],
        requires_grad=row["requires_grad"],is_leaf=row["leaf"],logical_hex=row["logical_hex"])


def cumsum_native(actions, backend):
    class Native(actions.Native):
        def snapshot(self, value):
            row = backend.snapshot(value)
            result = legacy_cumsum_value(row)
            self.snapshots.append(dict(first_frame=row["query_first_frame"]-1,
                last_frame=row["query_last_frame"],handle=int(row["tensor_identity"]),
                metadata=row["complete_native_metadata"],value=result,
                typed_metadata=row["complete_native_metadata"]["native_dtype_query"],
                complete_typed_snapshot=row))
            return result
    return Native(backend.runtime)


def observe(population, backend, modules, persist, C, report, progress):
    expected = names(population, modules)
    complete = []
    report["complete_population_progress"] = complete
    def saved(ordinal, name, value):
        C.need(type(ordinal) is int and ordinal == len(complete)
            and expected[ordinal] == name,
            "each original case is saved in fixed order before the next case")
        row = dict(ordinal=ordinal,id=name,status="RETURNED_STORAGE_PENDING",
                   complete_result=value,complete_durable_case_receipt=None)
        complete.append(row)
        receipt = persist(ordinal,name,value)
        expected_raw = C.encode(value)
        C.need(type(receipt) is dict and set(receipt) == {"path","identity","physical"}
            and receipt["identity"] == C.identity(expected_raw)
            and type(receipt["path"]) is str and receipt["path"]
            and type(receipt["physical"]) is dict and set(receipt["physical"]) == set(C.FIELDS)
            and all(type(receipt["physical"][key]) is int for key in C.FIELDS)
            and receipt["physical"]["st_size"] == len(expected_raw)
            and C.whole(receipt["path"],receipt["identity"])[1] == receipt,
            "whole result has an exact identity and complete physical readback before proceeding")
        row.update(status="COMPLETE_CASE_SAVED",complete_durable_case_receipt=receipt)
        return receipt
    if population in ("optimizer","training"):
        Q = modules[population+"_cases"]
        expected_status = ("PASS_FINITE_ACTUAL_MODULE_OPTIMIZER_SCENARIO"
                           if population == "optimizer" else
                           "PASS_FINITE_ACTUAL_SHARED_TRAINING_SCENARIO")
        for ordinal,name in enumerate(expected):
            progress.case_begin(ordinal, name)
            value = Q.scenario(backend,name)
            C.need(value["status"] == expected_status and value["id"] == name
                and all(row["passed"] is True for row in value["assertions"]),
                "all source-owned public assertions actually returned")
            saved(ordinal,name,value)
            progress.case_saved(ordinal, name)
            backend.collect()
            progress.case_end(ordinal, name)
    elif population == "linear":
        Q,L,G = (modules[key] for key in ("module_cases","linear_cases","linear_regression"))
        def keep(phase,ordinal,name,value):
            expected_phase = "original-module" if len(complete) < 27 else "linear-generator"
            expected_local = len(complete) if len(complete) < 27 else len(complete)-27
            C.need(phase == expected_phase and ordinal == expected_local,
                   "original27/43 phase labels and local ordinal remain exact")
            return saved(len(complete),name,value)
        report["complete_original_linear_regression"] = G.observe(backend,Q,L,keep)
    else:
        P,A = modules["cumsum_population"],modules["cumsum_actions"]
        specs = P.cases()
        C.need(P.validate(specs)["cases"] == 30,"all original cumsum specifications")
        cb = cumsum_native(A,backend) if backend.kind == "native" else A.Torch(backend.torch)
        report["complete_original_cumsum_census"] = P.validate(specs)
        for ordinal,spec in enumerate(specs):
            first = backend.frame_position() if backend.kind == "native" else None
            snapshots_before = len(cb.snapshots) if backend.kind == "native" else 0
            try:
                value = A.observe(cb,spec)
                wrapped = dict(schema="heptatorch.training-unified.original-cumsum-case.v1",
                    status="OBSERVED",id=spec["name"],spec=spec,complete_observed=value,
                    first_frame=first,last_frame=backend.frame_position() if backend.kind == "native" else None,
                    complete_snapshots=cb.snapshots[snapshots_before:] if backend.kind == "native" else [])
            except BaseException:
                report["complete_failed_cumsum_case"] = dict(spec=spec,
                    complete_observed=getattr(cb,"last_case",None),first_frame=first,
                    last_frame=backend.frame_position() if backend.kind == "native" else None,
                    complete_snapshots=cb.snapshots[snapshots_before:] if backend.kind == "native" else [])
                raise
            saved(ordinal,spec["name"],wrapped)
        if backend.kind == "native":
            foreign = backend._new_owner()
            modules["cumsum_host"].host_controls(C,backend.ht,backend.runtime,foreign,report)
            C.need([row["name"] for row in report["host_controls"]] == [
                "bool-axis","string-axis","axis-overflow-positive","axis-overflow-negative",
                "closed-source","foreign-Owner-seed"],
                "all six original actual public cumsum host refusals")
    C.need(len(complete) == COUNTS[population]
        and all(row["status"] == "COMPLETE_CASE_SAVED" for row in complete)
        and [row["id"] for row in complete] == expected,
        "complete fixed population reached durable confirmation")
    return dict(population=population,cases=len(complete),
        complete_original_cases=complete,
        actual_native=backend.kind == "native",actual_Torch=backend.kind == "pinned-Torch",
        full_training_qualified=False)
