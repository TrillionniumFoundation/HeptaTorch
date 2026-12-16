"""Pure complete object/property/ownership readback; never starts a retained process."""
import hashlib
import json
from pathlib import Path
import sys


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def same(left, right):
    return json.dumps(left, sort_keys=True, separators=(",", ":"), allow_nan=False) == \
           json.dumps(right, sort_keys=True, separators=(",", ":"), allow_nan=False)


def read(directory, library, inspection, reference, reference_proof, words, modules,
         inputs, call_adapter, object_adapter):
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "the independent object reader imports no Torch and loads no candidate extension")
    directory, library, reference = [Path(path).resolve(strict=True)
                                     for path in (directory, library, reference)]
    capture, surface, observer = modules["object_capture"], modules["surface"], modules["observations"]
    traces, loader = modules["traces"], modules["loader"]
    report = inputs.json(directory / "report.json")
    need(report["schema"] == "heptatorch.public-dtype-object.candidate-observation.v1"
         and report["status"] == "OBSERVED_COMPLETE329_PROPERTIES_57_NAMES_1252_OBJECT_CONTROLS_AND_LIFETIMES"
         and report["actual_property_observations"] == 329 and report["actual_object_names"] == 57
         and report["actual_canonical_objects"] == 47 and report["actual_object_controls"] == 1252
         and report["actual_owner_modes"] == 4 and report["actual_Torch_executed"] is False
         and report["actual_native_executed"] is True
         and report["host_C_API_object_allocation_and_reference_counting"] is True
         and report["dtype_values_and_names_supplied_by_HIA"] is True
         and report["expected_values_loaded_by_candidate"] is False
         and report["pure_HIA_CPython_frontend_qualified"] is False
         and report["complete_dtype_object_API_qualified"] is False
         and report["global_torch_installation_or_pickle_qualified"] is False
         and report["public_acceptance_promoted"] is False
         and report["all_complete_inputs_unchanged"] is True
         and type(report["started_ns"]) is type(report["finished_ns"]) is int
         and report["finished_ns"] >= report["started_ns"],
         "the entire actual object observation and exact bounded host/HIA scope")
    wanted = [str(Path(sys.executable).resolve()), "-I", "-S", "-B",
        str(Path(capture.__file__).resolve()), "--library", str(library),
        "--sha256", identity(inputs.read(library))["sha256"],
        "--call-adapter", call_adapter["path"], "--call-adapter-sha256", call_adapter["sha256"],
        "--object-adapter", object_adapter["path"], "--object-adapter-sha256", object_adapter["sha256"],
        "--output", str(directory)]
    process = report["process"]
    need(process["argv"] == wanted and type(process["pid"]) is int and process["pid"] > 0
         and type(process["ppid"]) is int and process["ppid"] > 0
         and process["executable"] == wanted[0] and process["version"] == sys.version
         and report["Python"] == identity(inputs.read(wanted[0]))
         and report["source"] == identity(inputs.read(capture.__file__)),
         "whole original child argv, exact interpreter/source and real process identity")
    need(report["sources"] == capture.SOURCE_PINS,
         "candidate read every source and no reference outcome file")
    for path, expected in capture.SOURCE_PINS.items():
        inputs.read(capture.ROOT / path, expected)
    binaries = {str(path): identity(inputs.read(path)) for path in
                (library, call_adapter["path"], object_adapter["path"])}
    need(report["binaries"] == binaries, "all three whole candidate native/host binaries")
    need(reference_proof["status"] == "READ_COMPLETE329_PROPERTIES_AND_OBJECT_SURFACE_WITH_FULL_PURE_MAIN"
         and reference_proof["object_observation_population"] == dict(names=57, canonical_objects=47, controls=1252),
         "the independent complete fresh actual Torch reference and all original custody predicates ran")
    expected_raw = inputs.read(reference / "observed/rows.jsonl")
    actual_raw = inputs.read(directory / "rows.jsonl")
    expected_lines, actual_lines = expected_raw.splitlines(keepends=True), actual_raw.splitlines(keepends=True)
    need(len(expected_lines) == len(actual_lines) == 329
         and all(line.endswith(b"\n") for line in expected_lines+actual_lines),
         "all329 complete ordered property records through exact EOF")
    for index, (left, right) in enumerate(zip(expected_lines, actual_lines)):
        need(left == right, "complete literal property result/exception differs at " + str(index) +
             ": " + json.dumps(dict(reference=json.loads(left), candidate=json.loads(right)),
                               sort_keys=True, separators=(",", ":"), allow_nan=False))
    need(inputs.read(reference / "observed/dtype-bindings.json") ==
         inputs.read(directory / "dtype-bindings.json")
         and report["member_counts"] == reference_proof["population"]["member_counts"],
         "every actual canonical property binding and complete member outcome census")
    original_surface = surface.read_surface(reference / "observed/object-surface.json", inputs, observer)
    candidate_surface = surface.read_surface(directory / "object-surface.json", inputs, observer)
    need(same(original_surface, reference_proof["complete_actual_object_surface"]),
         "whole authenticated actual object surface remains byte-bound")
    surface_proof = surface.compare_surfaces(original_surface, candidate_surface)
    partial = inputs.json(directory / "partial-construction.json")
    need(same(partial, report["partial_construction"])
         and partial["controls_are_host_C_API_infrastructure"] is True
         and partial["controls_are_Torch_observations"] is False,
         "complete partial-construction receipt keeps its separate host-infrastructure denominator")
    rows = [json.loads(line) for line in expected_lines]
    plan = traces.object_plan(rows, original_surface, words, partial)
    main_trace = traces.read(directory, library, inputs, words, expected=plan)
    need(report["native_close"] == main_trace["native_close"],
         "whole public object process and every native callback agree with the final close receipt")
    mapping = loader.verify_bridge(directory, library, inspection, report, inputs)
    need(report["output_files"] == {name: identity(inputs.read(directory / name)) for name in
        ("dtype-bindings.json", "rows.jsonl", "object-surface.json", "partial-construction.json",
         "lifetime-controls.json", "native-calls.raw", "object-calls.raw", "native-close.json",
         "maps-before.txt", "maps-loaded.txt", "maps-after.txt")},
         "every complete top-level native stream, map, property and object observation is retained")
    lifetime = inputs.json(directory / "lifetime-controls.json")
    need(same(lifetime, report["lifetime_controls"])
         and lifetime["schema"] == "heptatorch.public-dtype-object.lifetime-controls.v1"
         and lifetime["actual_owner_modes"] == 4
         and lifetime["actual_dlopen_calls"] == lifetime["actual_dlclose_calls"] == 4
         and lifetime["actual_dlsym_export_calls"] == 28
         and lifetime["actual_GC_controls_executed"] is True
         and lifetime["ordinary_CPython_ownership_scope"] is True
         and lifetime["pure_HIA_CPython_frontend_qualified"] is False,
         "all four separate actually exercised object graphs and native handle lifetimes")
    life_rows = []
    for index, mode in enumerate(("instance", "type", "descriptor", "bound-method")):
        selected = directory / "lifetimes" / mode
        current = inputs.json(selected / "report.json")
        need(same(current, lifetime["every_complete_owner_record"][index])
             and current["mode"] == mode
             and current["survived_namespace_reference_drop"] is True
             and current["survived_collection_with_external_owner"] is True
             and current["complete_context_and_backend_released"] is True
             and current["actual_native_value_calls_before_final_owner_release"] is True
             and current["controls_are_host_C_API_infrastructure"] is True
             and current["static_type_or_immortal_reference_count_parity_qualified"] is False
             and len(current["first_collections"]) == len(current["last_collections"]) == 3,
             "each complete live retained-owner test and final graph collection was required")
        actual = current["actual"]
        item = words[(0, 3, 6, 0)]
        need(actual["conversion_identity"] is True
             and actual["reduction"] == original_surface["bindings"][
                 next(i for i, row in enumerate(original_surface["bindings"])
                      if row["requested_dtype"] == 6)]["name"]
             and actual["property"] == dict(python_type=dict(module="builtins", name="int", qualname="int"),
                 repr=str(item), value_kind="integer", decimal=str(item)),
             "retained-owner property, conversion identity and reduction match independently observed values")
        if mode == "instance":
            need(actual["repr"] == "torch." + actual["reduction"], "complete retained singleton representation")
        trace = traces.read(selected, library, inputs, words, expected=traces.owner_plan(mode, words))
        need(current["native_close"] == trace["native_close"], "same complete actual lifetime-close record")
        maps = loader.verify_bridge(selected, library, inspection, current, inputs)
        kept = [row for row in loader.maps(inputs.read(selected / "maps-retained-owner.txt"))
                if row["path"].startswith(str(library))]
        need(kept == maps["loaded"], "the entire same live library mapping survived collection with an owner")
        need({path.name for path in selected.iterdir()} == {
            "report.json", "native-close.json", "native-calls.raw", "object-calls.raw",
            "maps-before.txt", "maps-loaded.txt", "maps-retained-owner.txt", "maps-after.txt"},
            "complete exact ownership evidence inventory")
        life_rows.append(dict(mode=mode, complete_actual_record=current, native_trace=trace, actual_maps=maps))
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "the complete reader executed no Torch or retained candidate code")
    return dict(schema="heptatorch.public-dtype-object.object-readback.v1",
        status="PASS_COMPLETE329_PROPERTIES_57_NAMES_1252_OBJECT_CONTROLS_AND_4_LIFETIMES",
        actual_property_observations=329, all329_complete_property_rows_byte_equal=True,
        full_property_tracebacks_and_exception_fields_compared_without_normalization=True,
        complete_object_surface=surface_proof, complete_main_native_trace=main_trace,
        complete_main_mapping=mapping, complete_partial_construction=partial,
        complete_lifetimes=life_rows, actual_object_native_calls=main_trace["actual_object_native_calls"]+
            sum(row["native_trace"]["actual_object_native_calls"] for row in life_rows),
        actual_CPython_object_contexts=5, actual_partial_construction_attempts=6,
        actual_owner_modes=4, actual_dlopen_calls=5, actual_dlclose_calls=5,
        actual_dlsym_export_calls=35, complete_actual_report=report, actual_argv=wanted,
        current_reader_native_executed=False, current_reader_Torch_executed=False,
        complete_dtype_object_API_qualified=False, global_torch_installation_or_pickle_qualified=False,
        pure_HIA_CPython_frontend_qualified=False, public_acceptance_promoted=False)
