"""Complete retained original comparisons and the new public-entry receipt join."""
import base64
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ENVIRONMENT = {"PATH": "/usr/bin:/bin", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8", "TZ": "UTC"}
SECONDS = 180


def need(ok, reason):
    if not ok:
        raise ValueError("public dtype complete join: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def load(path, name, raw=None):
    path = Path(path).resolve(strict=True)
    raw = path.read_bytes() if raw is None else raw
    specification = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(specification)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(path.read_bytes() == raw, "complete source unchanged while loading")
    return module


def context(legacy_root, installation):
    legacy_root, installation = Path(legacy_root).resolve(strict=True), Path(installation).resolve(strict=True)
    source_contract = json.loads((ROOT / "tools/public_dtype_frontend_v1/source-contract.json").read_bytes())
    for relative, expected in source_contract["production_files"].items():
        need(identity((ROOT / relative).read_bytes()) == expected, "complete current source pin: " + relative)
    installed = json.loads(installation.read_bytes())
    need(installed["schema"] == "heptatorch.public.dtype-installation.v1"
         and installed["status"] == "ADMITTED_ORIGINAL_TWO_COLD_RUNTIME_PUBLIC_ENTRY_STILL_UNEXECUTED"
         and installed["original_root"] == str(legacy_root) and installed["frontend_root"] == str(ROOT)
         and installed["source_package_profile_unchanged"] is True
         and installed["original_sources_unchanged"] is True
         and installed["complete_profile_inverse"] is True
         and installed["exactly_activation_and_artifacts_changed"] is True
         and all(installed[key] is False for key in ("native_executed", "Torch_executed",
             "application_reexecuted", "public_entry_executed", "full_frontend_qualified",
             "acceptance_registry_changed")), "the full original source-owned installation")
    installer = load(ROOT / "tools/public_dtype_frontend_v1/profile.py", "public_dtype_fixed_installer")
    inputs_before = {}
    for path, fact in installed["complete_original_input_custody"].items():
        need(installer.hash_whole(path, fact["original_expected"]) == fact, "all original input custody remains exact")
        inputs_before[path] = fact["original_expected"]
    for relative, fact in installed["installed_package"].items():
        need(installer.whole(legacy_root / relative, fact["identity"])[1] == fact,
             "every installed package/profile file remains whole")
    active_raw = (legacy_root / "heptatorch/profiles/public_dtype_object_v1.json").read_bytes()
    need(active_raw == installed["complete_activated_profile"].encode("ascii"),
         "the exact source-owned activated profile bytes")
    profile = json.loads(active_raw)
    original = json.loads(installer.whole(installed["producer"]["path"], installed["producer"]["identity"])[0])
    pure = json.loads(installer.whole(installed["qualification"]["path"], installed["qualification"]["identity"])[0])
    need(profile["activation"]["producer"] == installed["producer"]["identity"]
         and profile["activation"]["qualification"] == installed["qualification"]["identity"]
         and profile["activation"]["admitter"] == identity((ROOT / "tools/public_dtype_frontend_v1/profile.py").read_bytes()),
         "the actual complete original receipts and source-owned installer own the binary identities")
    base_path = legacy_root / "tools/current_runtime/public_dtype_sysv_v1/build.py"
    base_raw = base_path.read_bytes()
    need(identity(base_raw) == dict(bytes=19879, sha256="c439f8354c0c2f94f2b3d32d0f7d8590ca5047c5ee5806db47861840c8adf19f"),
         "the complete original process/input helper")
    base = load(base_path, "public_dtype_original_builder", base_raw)
    inputs = base.Inputs()
    modules = {}
    for name, relative in (
        ("cases", "tests/public_dtype_object_v1/cases.py"),
        ("capture", "tests/public_dtype_object_v1/capture.py"),
        ("object_capture", "tests/public_dtype_object_v1/object_capture.py"),
        ("surface", "tests/public_dtype_object_v1/surface.py"),
        ("observations", "tests/public_dtype_object_v1/observations.py"),
        ("loader", "tests/public_dtype_object_v1/loader.py"),
        ("traces", "tests/public_dtype_object_v1/traces.py"),
        ("argument_cases", "tests/public_dtype_arguments_v1/cases.py"),
        ("elf", "tests/public_dtype_shared_linker_v1/elf.py"),
        ("shared", "tests/public_dtype_shared_linker_v1/readback.py"),
    ):
        path = legacy_root / relative
        need(str(path) in inputs_before, "each original receiving dependency belongs to complete original qualification")
        inputs.read(path, inputs_before[str(path)])
        modules[name] = base.module(path, "public_dtype_" + name, inputs)
    route = load(HERE / "route.py", "public_dtype_join_route")
    modules["compare"], argument_edit = route.derived_reader(legacy_root, "arguments")
    modules["object_readback"], object_edit = route.derived_reader(legacy_root, "objects")
    application = Path(installed["application"])
    def original_input(name):
        path = application / name
        need(str(path) in inputs_before, "whole original expected-data file is qualified")
        return inputs.read(path, inputs_before[str(path)])
    reference_rows = json.loads(original_input("actual-reference-rows.json"))
    primary_rows = json.loads(original_input("actual-primary-rows.json"))
    words = modules["traces"].expectations(original_input("actual-property-reference-packed.raw"),
        original_input("actual-object-reference-packed.raw"))
    need(len(reference_rows) == 30186 and len(primary_rows) == 4418,
         "the entire original independently observed expectation population")
    return dict(root=legacy_root, installation=installed, installation_path=installation,
        source_contract=source_contract, profile=profile, original=original, pure=pure,
        base=base, inputs=inputs, modules=modules, route=route,
        reference_rows=reference_rows, primary_rows=primary_rows, words=words,
        reader_edits=dict(arguments=argument_edit, objects=object_edit),
        installer=installer, original_input_pins=inputs_before)


def public_receipts(ctx, kind, directory, receipt):
    directory = Path(directory).resolve(strict=True)
    inputs, route, installed = ctx["inputs"], ctx["route"], ctx["installation"]
    entry = inputs.json(directory / "entry.json")
    runtime = Path(receipt["runtime"])
    expected_argv = route.command(kind, ctx["root"], runtime, directory, full=True)
    need(entry["schema"] == "heptatorch.public.dtype-entry-execution.v1"
         and entry["status"] == "OBSERVED_COMPLETE_PUBLIC_DTYPE_ENTRY_" + kind.upper()
         and entry["kind"] == kind and entry["process"]["argv"] == expected_argv
         and entry["process"]["pid"] == receipt["actual"]["qualification_pid"]
         and type(entry["process"]["ppid"]) is int and entry["process"]["ppid"] > 0
         and entry["completed_ns"] >= entry["started_ns"]
         and entry["current_entry_source"] == identity(inputs.read(HERE / "observe.py"))
         and entry["route_source"] == identity(inputs.read(HERE / "route.py"))
         and entry["complete_profile"] == ctx["profile"]
         and entry["installed_sources"] == {relative: fact["identity"]
             for relative, fact in installed["installed_package"].items()}
         and all(entry[key] is True for key in ("original_observation_bodies_unchanged",
             "all_public_load_calls_recorded", "no_global_namespace_owner_cache", "no_Torch_module_left_installed"))
         and entry["actual_Torch_executed"] is False
         and entry["original_case_objects_or_expected_values_changed"] is False,
         "the complete source/command/native-Owner entry record")
    if kind != "pickle":
        key = "capture" if kind == "arguments" else "object_capture"
        path, pin = route.SOURCES[key]
        need(entry["original_observer"] == dict(path=str(ctx["root"] / path), **pin),
             "the exact entire original observation body remains the executed function")
    expected_directories = [directory]
    if kind == "objects":
        expected_directories += [directory / "lifetimes" / name
            for name in ("instance", "type", "descriptor", "bound-method")]
    calls = entry["public_load_calls"]
    need(len(calls) == len(expected_directories), "all original load sites have complete public receipts")
    rows = []
    spec = installed["original_source_spec"]
    for declared, target in zip(calls, expected_directories):
        path = target.with_name(target.name + ".public-loader.json")
        raw = inputs.read(path)
        need(declared == dict(directory=str(target), public_loader=str(path),
            identity=identity(raw), returned_original_namespace=True),
            "every original load returns through the public loader")
        value = json.loads(raw)
        need(value["schema"] == "heptatorch.public.dtype-load.v1"
             and value["status"] == "LOADED_SOURCE_OWNED_NATIVE_DTYPE_PROFILE"
             and value["profile"] == "public_dtype_object_v1"
             and value["runtime"] == str(runtime) and value["receipts"] == str(target)
             and value["profile_file"] == installed["installed_package"]["heptatorch/profiles/public_dtype_object_v1.json"]
             and value["source_spec"] == ctx["profile"]["spec"]
             and value["process"] == entry["process"]
             and all(value[key] is True for key in ("original_bridge_unchanged",
                 "returned_original_namespace", "native_owner_not_cached_globally",
                 "actual_native_library_loaded", "adapter_transport_is_CPython", "dtype_decisions_remain_HIA"))
             and all(value[key] is False for key in ("caller_hashes_accepted", "complete_frontend_qualified",
                 "pickle_context_entered", "registry_changed")),
             "the full source-owned public admission scope and actual process identity")
        binary_roles = {role: dict(path=str(runtime / item["relative_path"]),
            identity={key: item[key] for key in ("bytes", "sha256")})
            for role, item in ctx["profile"]["artifacts"].items()}
        need(value["binary_roles"] == binary_roles, "all three exact binary roles come from the fixed profile")
        expected = {}
        for relative in ("heptatorch/profiles/dtype-spec.json", "heptatorch/profiles/public_dtype_object_v1.json"):
            fact = installed["installed_package"][relative]
            expected[fact["path"]] = fact["identity"]
        expected.update({str(ctx["root"] / relative): pin for relative, pin in spec["sources"].items()})
        expected.update({row["path"]: row["identity"] for row in binary_roles.values()})
        facts = value["complete_inputs"]
        need(len(facts) == len(expected) and len({row["path"] for row in facts}) == len(facts)
             and {row["path"]: row["identity"] for row in facts} == expected,
             "the entire public source/profile/binary input census")
        for fact in facts:
            need(ctx["installer"].whole(fact["path"], fact["identity"])[1] == fact,
                 "complete public load custody remains unchanged")
        rows.append(value)
    return dict(entry=entry, complete_loader_receipts=rows,
        original_observer_input_scope_retained=True,
        extra_public_source_profile_and_runtime_inputs_all_bound=True)


def pickle_readback(ctx, directory, library, inspection):
    inputs, modules, words = ctx["inputs"], ctx["modules"], ctx["words"]
    value = inputs.json(directory / "pickle.json")
    need(value["schema"] == "heptatorch.public.dtype-pickle-observation.v1"
         and value["status"] == "OBSERVED_COMPLETE_NATIVE_DTYPE_SCOPED_PICKLE_ROUNDTRIPS"
         and value["actual_names"] == 57 and value["actual_singletons"] == 47
         and value["actual_value_protocol_pairs"] == 342 and value["actual_type_protocol_pairs"] == 6
         and value["protocols"] == list(range(6))
         and all(value[key] is True for key in ("nested_context_restored", "original_body_exception_preserved",
             "foreign_module_refused_without_mutation", "final_torch_module_absent", "original_reducers_unchanged",
             "actual_native_executed"))
         and all(value[key] is False for key in ("custom_reducers_registered", "actual_Torch_executed",
             "reference_pickle_byte_parity_claimed", "global_torch_installation_qualified",
             "complete_frontend_qualified")),
         "the complete bounded actual serialization scope")
    expected_names = {}
    for scalar in range(47):
        def text(field):
            length = words[(1, field * 2, scalar, 0)]
            need(length >> 32 == 0 and length <= 16, "actual independent metadata length")
            return bytes(words[(1, field * 2 + 1, scalar, i)] for i in range(length)).decode("ascii")
        primary, alias = text(0), text(1)
        expected_names[primary] = (scalar, primary)
        if alias:
            expected_names[alias] = (scalar, primary)
    names = sorted(expected_names)
    need(len(names) == 57 and len(value["rows"]) == 342 and len(value["type_rows"]) == 6,
         "all aliases and protocol pairs derive from the complete independent old reference")
    plan = modules["traces"].initial(words, False)
    for index, row in enumerate(value["rows"]):
        protocol, name = index // 57, names[index % 57]
        scalar, primary = expected_names[name]
        first = len(plan)
        plan += modules["traces"].text(0, scalar, index, words) * 2
        raw = base64.b64decode(row["payload_base64"], validate=True)
        need(base64.b64encode(raw).decode("ascii") == row["payload_base64"]
             and row == dict(index=index, name=name, primary=primary, protocol=protocol,
                 payload_base64=row["payload_base64"], payload=identity(raw),
                 returned_original_singleton=True, trace_extent=dict(first=first, after=len(plan)))
             and raw, "each complete actual pickle payload, protocol and original reduction identity")
    for protocol, row in enumerate(value["type_rows"]):
        raw = base64.b64decode(row["payload_base64"], validate=True)
        need(base64.b64encode(raw).decode("ascii") == row["payload_base64"]
             and row == dict(index=342+protocol, protocol=protocol,
                 payload_base64=row["payload_base64"], payload=identity(raw),
                 returned_original_type=True, trace_extent=dict(first=len(plan), after=len(plan))) and raw,
             "all six full heap-type pickle observations and their zero native-call intervals")
    trace = modules["traces"].read(directory, library, inputs, words, expected=plan)
    need(value["native_close"] == trace["native_close"], "the exact final serialization native lifetime")
    need(value["files"] == {name: identity(inputs.read(directory / name)) for name in
        ("native-calls.raw", "object-calls.raw", "native-close.json",
         "maps-before.txt", "maps-loaded.txt", "maps-after.txt")}
         and value["public_admission"] == dict(path=str(directory.with_name(directory.name + ".public-loader.json")),
             **identity(inputs.read(directory.with_name(directory.name + ".public-loader.json")))),
         "all complete serialization journals, mappings and the external public receipt")
    need(not [line for line in inputs.read(directory / "maps-before.txt").decode().splitlines()
              if str(library) in line]
         and not [line for line in inputs.read(directory / "maps-after.txt").decode().splitlines()
              if str(library) in line], "no native mappings before loading or after original close")
    return dict(complete_observation=value, complete_original_native_trace=trace,
        all_actual_native_words_compared_to_original_independent_reference=True,
        reference_pickle_byte_parity_claimed=False, observed_roundtrip_identity=True)


def review_case(ctx, record, upstream):
    kind, runtime, directory, process = record["kind"], Path(record["runtime"]), Path(record["output"]), Path(record["process_directory"])
    modules, inputs, base = ctx["modules"], ctx["inputs"], ctx["base"]
    argv = ctx["route"].command(kind, ctx["root"], runtime, directory, full=True)
    need(record["actual_argv"] == argv and record["qualification_seconds"] == SECONDS,
         "the exact public observation invocation and unchanged per-process deadline")
    stdout = modules["shared"].owned(process, record["actual"], inputs, base, argv, runtime,
        SECONDS, upstream, environment=ENVIRONMENT)
    need(identity(stdout) == record["actual_stdout"], "the entire actual owned process stdout")
    source = inputs.json(runtime.parent / "report.json")
    name = runtime.name
    need(name in ("first", "second"), "one of the two original cold directories")
    cold = source["cold"][0 if name == "first" else 1]
    need(cold["directory"] == str(runtime), "exact original cold")
    library = runtime / "libheptatorch_dtype_object.so"
    library_raw = inputs.read(library)
    object_raw = inputs.read(runtime / "public-dtype-object.o")
    inspection = modules["elf"].shared_library(library_raw, object_raw)
    need(canonical(inspection) == canonical(cold["library"]["inspection"]), "whole original ELF inspection remains exact")
    call_binary, object_binary = cold["call_adapter"]["binary"], cold["object_adapter"]["binary"]
    if kind == "arguments":
        conclusion = modules["compare"].bridge(directory, library, inspection,
            ctx["reference_rows"], ctx["primary_rows"], modules["argument_cases"],
            modules["loader"], modules["capture"], inputs, call_binary, object_binary, ctx["words"], modules["traces"])
    elif kind == "objects":
        conclusion = modules["object_readback"].read(directory, library, inspection,
            ctx["pure"]["object_reference_directory"], ctx["pure"]["complete_object_reference_readback"],
            ctx["words"], modules, inputs, call_binary, object_binary)
    else:
        need(kind == "pickle", "only the separate serialization extension")
        conclusion = pickle_readback(ctx, directory, library, inspection)
    if kind != "pickle":
        original_pid = (conclusion["observed_report"]["pid"] if kind == "arguments" else
            conclusion["complete_actual_report"]["process"]["pid"])
        need(original_pid == record["actual"]["qualification_pid"],
             "the full original observer belongs to the same actual owned child")
    public = public_receipts(ctx, kind, directory, record)
    need(public["entry"]["original_report_status"] == (
        conclusion["observed_report"]["status"] if kind == "arguments" else
        conclusion["complete_actual_report"]["status"] if kind == "objects" else
        conclusion["complete_observation"]["status"]),
        "the public receipt joins the complete original/raw observation result")
    return dict(kind=kind, runtime=str(runtime), output=str(directory),
        original_complete_semantic_readback=conclusion, complete_public_entry=public,
        owned_process_receipt=record["actual"])


def finish(ctx):
    for path, fact in ctx["installation"]["complete_original_input_custody"].items():
        need(ctx["installer"].hash_whole(path, fact["original_expected"]) == fact,
             "every complete original input retained unchanged after the public regression")
    for relative, expected in ctx["source_contract"]["production_files"].items():
        need(identity((ROOT / relative).read_bytes()) == expected, "all current source unchanged")
    for relative, fact in ctx["installation"]["installed_package"].items():
        need(ctx["installer"].whole(ctx["root"] / relative, fact["identity"])[1] == fact,
             "the complete installed public source/profile remains unchanged")
    return ctx["inputs"].recheck()


def join(ctx, records, conclusions):
    wanted = [(side, kind) for side in ("first", "second")
              for kind in ("arguments", "objects", "pickle")]
    need(len(records) == len(conclusions) == 6
         and [(row["cold"], row["kind"]) for row in records] == wanted,
         "all complete source-owned cold/process identities in original order")
    rows = {(record["cold"], record["kind"]): (record, result)
        for record, result in zip(records, conclusions)}
    native_counts = []
    preservation = []
    for side in ("first", "second"):
        for kind in ("arguments", "objects"):
            record, result = rows[(side, kind)]
            current, original = Path(record["output"]), Path(record["runtime"]) / kind
            streams = ["native-calls.raw", "object-calls.raw"]
            if kind == "objects":
                streams += [str(Path("lifetimes") / owner / name)
                    for owner in ("instance", "type", "descriptor", "bound-method")
                    for name in ("native-calls.raw", "object-calls.raw")]
            complete = {}
            for relative in streams:
                raw = ctx["inputs"].read(current / relative)
                need(raw == ctx["inputs"].read(original / relative),
                     "every original HIA journal byte is unchanged through the normal public entry")
                complete[relative] = identity(raw)
            preservation.append(dict(cold=side, kind=kind, complete_original_journals_equal=complete))
        args = rows[(side, "arguments")][1]["original_complete_semantic_readback"]
        objects = rows[(side, "objects")][1]["original_complete_semantic_readback"]
        serial = rows[(side, "pickle")][1]["original_complete_semantic_readback"]
        need(args["actual_public_cases"] == 30186 and args["actual_native_calls"] == 361866
             and objects["actual_property_observations"] == 329
             and objects["actual_owner_modes"] == 4
             and serial["complete_observation"]["actual_value_protocol_pairs"] == 342
             and serial["complete_observation"]["actual_type_protocol_pairs"] == 6,
             "complete original populations and separate actual serialization population")
        native_counts.append(args["complete_object_native_trace"]["actual_object_native_calls"] +
            objects["actual_object_native_calls"] + serial["complete_original_native_trace"]["actual_object_native_calls"])
    for kind in ("arguments", "objects", "pickle"):
        left = Path(rows[("first", kind)][0]["output"])
        right = Path(rows[("second", kind)][0]["output"])
        for name in ("native-calls.raw", "object-calls.raw"):
            need(ctx["inputs"].read(left / name) == ctx["inputs"].read(right / name),
                 "both cold public entry journals retain every byte")
    left = rows[("first", "pickle")][1]["original_complete_semantic_readback"]["complete_observation"]
    right = rows[("second", "pickle")][1]["original_complete_semantic_readback"]["complete_observation"]
    need(left["rows"] == right["rows"] and left["type_rows"] == right["type_rows"],
         "both exact complete native serialization populations agree")
    need(native_counts[0] == native_counts[1], "all actual object callbacks agree across both cold runs")
    return dict(actual_owned_processes=6, qualification_seconds_per_process=SECONDS,
        actual_public_argument_rows=60372, actual_original_argument_calls=723732,
        actual_property_observations=658, actual_object_controls=2504,
        actual_surviving_owner_modes=8, actual_partial_construction_controls=12,
        actual_pickle_value_protocol_pairs=684, actual_pickle_type_protocol_pairs=12,
        actual_native_dlopen_calls=14, actual_native_dlclose_calls=14,
        actual_object_callbacks=sum(native_counts), complete_original_journal_preservation=preservation,
        original_30186_recipes_329_properties_1252_controls_and_4_lifetimes_per_cold_unchanged=True,
        all_original_raw_words_and_refusals_retained=True,
        complete_actual_native_and_host_binary_identities=ctx["profile"]["artifacts"],
        caller_supplied_hashes=False, original_sources_modified=False, Python_dtype_tables_added=False,
        custom_pickle_reducers_added=False, global_torch_installation_qualified=False,
        complete_Tensor_frontend_qualified=False, acceptance_registry_changed=False,
        canonical_runtime_changed=False)
