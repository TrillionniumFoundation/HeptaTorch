"""Read saved MSE workers through the unchanged original Owner parser.

No producer, Tensor operation, native process or Torch function is executed here.
Every portable native observation is tied to complete public13/96/98 replies.
"""
from pathlib import Path

POPULATIONS = ("mse", "shared")
NATIVE_ORDINALS = tuple(range(5, 19)) + (20,)
OBSERVATION_FIELDS = {
    "dtype", "shape", "stride", "storage_offset_decimal", "version_decimal",
    "numel", "element_size", "requires_grad", "is_leaf", "logical_contiguous_raw_hex",
    "complete_native_metadata", "complete_native_wire",
}
WIRE_FIELDS = {"owner_root", "tensor_identity", "query_first_frame", "query_last_frame"}


def portable(value):
    """Lossless JSON representation for the original reader's raw byte values."""
    if type(value) is bytes:
        return dict(encoding="hex", bytes=len(value), complete_hex=value.hex())
    if type(value) in (list, tuple):
        return [portable(item) for item in value]
    if type(value) is dict:
        return {key: portable(item) for key, item in value.items()}
    if value is None or type(value) in (str, int, float, bool):
        return value
    raise TypeError("unexpected original Owner reader value")


def _saved_report(C, inputs, root, population, backend, side):
    root = Path(root).resolve(strict=True)
    report = C.decode(inputs.read(root/"report.json"))
    C.need(population in POPULATIONS and backend in ("native", "reference"),
           "exact independent new population and backend")
    C.need(report["schema"] == "heptatorch.f64-mse.actual-worker.v1"
        and report["status"] == "PASS_COMPLETE_MSE_"+population.upper()+"_"+backend.upper()
        and report["population"] == population and report["backend"] == backend
        and report["side"] == side and report["primary_present"] is False
        and report["secondary"] == []
        and report["actual_native_executed"] is (backend == "native")
        and report["actual_Torch_executed"] is (backend == "reference"),
        "complete exact actual worker terminal")
    receipt = report["complete_result_receipt"]
    C.need(receipt["path"] == str(root/"complete-observation.json")
        and C.whole(receipt["path"], receipt["identity"])[1] == receipt
        and C.decode(inputs.read(receipt["path"], receipt["identity"]))
            == report["complete_component_result"],
        "the entire observer result was physically saved and read back")
    C.need(report["complete_inputs_after"] == report["complete_inputs"],
           "all worker source/installation inputs were rechecked")
    for path, fact in report["complete_inputs"].items():
        C.need(C.whole(path, fact["identity"])[1] == fact,
               "complete worker physical input remains unchanged")
    C.need(report["old_image_qualification_transferred"] is False
        and report["original_135_or_126_populations_replaced"] is False,
        "these workers do not replace original populations or transfer an image")
    return report


def _bind_observation(C, original, value, owners):
    metadata, wire = value["complete_native_metadata"], value["complete_native_wire"]
    C.need(type(metadata) is dict and type(wire) is dict and set(wire) == WIRE_FIELDS,
           "exact full native metadata and wire locator")
    code = metadata["dtype_code"]
    C.need(code in (0, 4) and set(value) == OBSERVATION_FIELDS | ({"words"} if code == 4 else set()),
           "all observation fields must be completely bound")
    raw = bytes.fromhex(value["logical_contiguous_raw_hex"])
    C.need(raw.hex() == value["logical_contiguous_raw_hex"]
        and value["dtype"] == {0: "torch.float32", 4: "torch.float64"}[code]
        and value["shape"] == metadata["shape"]
        and value["stride"] == metadata["strides"]
        and value["storage_offset_decimal"] == str(metadata["storage_offset"])
        and value["version_decimal"] == str(metadata["version"])
        and value["numel"] == metadata["numel"]
        and value["element_size"] == metadata["dtype_width"]
        and type(value["requires_grad"]) is bool
        and value["requires_grad"] == bool(metadata["requires_grad"])
        and type(value["is_leaf"]) is bool
        and value["is_leaf"] == metadata["is_leaf"],
        "every semantic value is the original complete native metadata or bytes")
    if code == 4:
        C.need(value["words"] == [format(int.from_bytes(raw[i:i+8], "little"), "016x")
                                 for i in range(0, len(raw), 8)],
               "all binary64 words are the exact raw logical bytes")
    row = dict(dtype=value["dtype"].removeprefix("torch."), shape=value["shape"],
        strides=value["stride"], numel=value["numel"], offset=metadata["storage_offset"],
        requires_grad=value["requires_grad"], leaf=value["is_leaf"], version=metadata["version"],
        tensor_identity=wire["tensor_identity"], storage_identity=str(metadata["storage"]),
        version_identity=str(metadata["version_handle"]),
        logical_hex=value["logical_contiguous_raw_hex"], complete_native_metadata=metadata,
        owner_root=wire["owner_root"], query_first_frame=wire["query_first_frame"],
        query_last_frame=wire["query_last_frame"])
    return original.bind_full_snapshot(C, row, owners)


def _walk(C, original, value, owners, path, bindings):
    if type(value) is dict:
        if "complete_native_metadata" in value:
            C.need("complete_native_wire" in value, "no unlocated native snapshot")
            binding = _bind_observation(C, original, value, owners)
            bindings.append(dict(path=list(path), complete_observation=value,
                                 complete_original_binding=binding))
            return
        C.need("complete_native_wire" not in value, "no orphan wire locator")
        for key, child in value.items():
            _walk(C, original, child, owners, (*path, key), bindings)
    elif type(value) is list:
        for index, child in enumerate(value):
            _walk(C, original, child, owners, (*path, index), bindings)



def _bind_saved_failures(C, original, complete, owners):
    rows=[row for row in complete["complete_observations"]
          if row["ordinal"] in (16,17,18)]
    C.need([row["ordinal"] for row in rows]==[16,17,18],
           "all three original MSE Saved-refusal cases retain their order")
    bindings=[]
    for row in rows:
        error=row["backward_error"]
        C.need(row["status"]=="OBSERVED_SAVED_VERSION_ERROR" and type(error) is dict
            and error["native_status"]==6 and error["native_opcodes"]==[57],
            "only the exact original native backward refusal is a Saved error")
        proof=original.bind_expected_native_error(C,error,owners,(6,))
        window=error["complete_native_failure_window"]
        output_wire=row["forward"]["complete_native_wire"]
        seed_wire=row["seed"]["complete_native_wire"]
        C.need(output_wire["owner_root"]==seed_wire["owner_root"]==window["owner_root"]
            and window["first_frame"]==seed_wire["query_last_frame"]+1
            and output_wire["query_last_frame"]<window["first_frame"],
               "loss, seed and the immediately following failure window belong to the same complete Owner")
        frame=owners[window["owner_root"]]["rows"][window["last_frame"]-1]
        wanted=(57,int(output_wire["tensor_identity"]),int(seed_wire["tensor_identity"]),0,0,0,0,0)
        C.need(frame["commands"]==[wanted],
               "the complete original57 record names this case's loss and explicit seed with retain_graph false")
        bindings.append(dict(ordinal=row["ordinal"],id=row["id"],
            complete_error=error,complete_original_binding=proof,
            complete_backward_command=list(wanted)))
    return bindings

def read_native(C, inputs, original, J, W, root, population, side, expected_source, expected_native):
    report = _saved_report(C, inputs, root, population, "native", side)
    C.need(report["source"] == expected_source and report["native"] == expected_native
        and len(report["complete_Owner_journals"]) == 1,
        "one original Owner of the exact newly admitted image")
    journal, = report["complete_Owner_journals"]
    expected_root = Path(root).resolve(strict=True)/"native/owner-0"
    C.need(journal["root"] == str(expected_root), "the exact worker-owned session directory")
    owner = original.read_owner(C, inputs, J, W, expected_root, expected_native, expected_source)
    C.need(owner["runtime"] == journal["runtime"] and owner["state"] == journal["terminal"]
        and owner["events"] == journal["complete_event_readback"],
        "complete child and independently reconstructed Owner receipts are identical")
    owners = {owner["root"]: owner}
    complete = report["complete_component_result"]
    C.need(complete["complete"] is True and complete["native_source"] == expected_source
        and complete["native_image"] == expected_native,
        "the complete observation belongs to this source and image")
    if population == "mse":
        C.need(complete["schema"] == "heptatorch.f64-mse.native-observations.v1"
            and complete["status"] == "COMPLETE_NATIVE_OBSERVATIONS_ONLY"
            and complete["fatal_error"] is None
            and tuple(row["ordinal"] for row in complete["complete_observations"]) == NATIVE_ORDINALS,
            "the complete unchanged fifteen native MSE cases")
        for row in complete["complete_observations"]:
            if row["ordinal"] != 20:
                C.need(set(row["native_source_stability"]) == {"complete_after"},
                       "entire source post-forward observation is retained")
                before, after = row["complete_before"], row["native_source_stability"]["complete_after"]
                C.need(set(before) == set(after) == {"input", "target"},
                       "both source observations present")
                for name in ("input", "target"):
                    C.need({k: v for k, v in before[name].items() if k != "complete_native_wire"}
                        == {k: v for k, v in after[name].items() if k != "complete_native_wire"},
                        "all source values and metadata unchanged; only frame locators differ")
        minimum_defaults = 32
    else:
        C.need(complete["schema"] == "heptatorch.f64-mse.shared-linear-observation.v1"
            and complete["original_fixed21_changed"] is False
            and complete["complete_population"]["case_count"] == 1
            and len(complete["complete_observation"]["complete_steps"]) == 2
            and complete["cleanup"] == [],
            "the entire independent shared-Parameter two-step case")
        minimum_defaults = 4
    refusals = _bind_saved_failures(C, original, complete, owners) if population == "mse" else []
    bindings = []
    _walk(C, original, complete, owners, (), bindings)
    C.need(bindings, "at least one complete original-wire observation")
    defaults = []
    for frame_index, frame in enumerate(owner["rows"], 1):
        for command, response in zip(frame["commands"], frame["records"]):
            if command[0] in (60080, 60081):
                C.need(frame["status"] == 0 and not response["payload"]
                    and (command[0] == 60081 and response["value"] == 0
                         or command[0] == 60080 and command[1] == 0 and response["value"] == 1),
                    "all observed native scalar defaults stay float32")
                if command[0] == 60081:
                    defaults.append(dict(frame=frame_index, request=frame["request"], response=frame["response"]))
    C.need(len(defaults) >= minimum_defaults
        and report["native_default_before"] == report["native_default_after"] == "float32",
        "fresh family process plus complete per-case native default readbacks")
    return report, dict(schema="heptatorch.f64-mse.complete-wire-readback.v1",
        population=population, side=side, source=expected_source, native=expected_native,
        complete_snapshot_bindings=bindings, complete_default_bindings=defaults,
        complete_Saved_refusal_bindings=refusals,
        complete_original_Owner=portable(owner), native_executed_by_reader=False,
        Torch_executed_by_reader=False, numeric_qualification_granted=False)


def read_reference(C, inputs, root, population):
    report = _saved_report(C, inputs, root, population, "reference", "a")
    C.need(report["complete_Owner_journals"] == [] and report["source"] is None
        and report["native"] is None, "reference worker never constructs a native Owner")
    result = report["complete_component_result"]
    wanted = "heptatorch.f64-mse.profiled-reference.v1" if population == "mse" else \
             "heptatorch.f64-mse.profiled-shared-reference.v1"
    C.need(result["schema"] == wanted and result["complete"] is True
        and result["defaults_restored"] is True,
        "complete fixed reference observer and default restoration")
    profile = result["profile"]
    C.need(profile["profile_id"] == "x86-avx2-f64-sum-ilp4-serial-v1"
        and profile["reported_CPU_capability"] == "AVX2"
        and profile["effective_sum_lanes"] == 4 and profile["num_threads"] == 1
        and profile["scalar_step_default"] == "torch.float32"
        and profile["original_custody_ATEN_CPU_CAPABILITY"] == "avx2"
        and profile["complete_original_provenance_requirements"] == 11
        and profile["fixed_source_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
        "exact immutable source-derived CPU reduction and scalar-step profile")
    return report
