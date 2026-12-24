#!/usr/bin/env python3
"""Two fresh cold53 builds of the exact operator union; complete SOURCE and stopped readback."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import traceback
import types

PREFIX = "continuation/current_operator_union_v1/cold-workflow-v1/"
CORE_INPUT = {"blob_sha":"0d89198c3438083a80cfe930809101643e752a42","bytes":84792,"path":"continuation/current_operator_union_v1/input.json","sha256":"bec8bfa5845ccb6e06d85cf5b19ee0a6159ee429a642fbbd9304821b3be92fe0"}
CORE_APPLY = {"blob_sha":"26fc0dbe6e56687206e0f6adb43c6b34cf1b305c","bytes":46399,"path":"continuation/current_operator_union_v1/apply_composition.py","sha256":"335d6009e07c98267aea365d40ae2f3b4cc781c315aeeee264f00dda34888b1e"}
SOURCE_READER = {"blob_sha":"af752f199689908cb717a7d5ce8a940362514f43","bytes":32166,"path":"continuation/current_operator_union_v1/source-workflow-v1/run_source.py","sha256":"5d96c6e509fa6bd88c57b3d556ee69ae5203035a956c7682c5b5ea74e360e9f5"}
SOURCE_WORKFLOW_INPUT = {"blob_sha":"8e00e333b3735c80d8bc979faa9c473b575bc64e","bytes":105276,"path":"continuation/current_operator_union_v1/source-workflow-v1/workflow-input.json","sha256":"2f75508046ce1188cdd2cfa178152c71ae7616222d41860bc699380592e8811f"}
STAGES = ("cold-a", "cold-b")


def bootstrap(args):
    root, path = Path(args.repository).absolute(), Path(args.input).absolute()
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != args.input_sha256:
        raise ValueError("whole caller-bound operator union cold input")
    J = json.loads(raw)
    program = root / CORE_APPLY["path"]
    body = program.read_bytes()
    actual = dict(blob_sha=hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest(),
                  bytes=len(body), sha256=hashlib.sha256(body).hexdigest())
    if actual != {key: CORE_APPLY[key] for key in actual}:
        raise ValueError("whole unchanged operator union source module")
    A = types.ModuleType("operator_union_cold_core")
    A.__file__ = str(program)
    exec(compile(body, str(program), "exec", dont_inherit=True, optimize=0), A.__dict__)
    custody = A.Custody()
    _, I, compiled = A.bind_input(root, root / CORE_INPUT["path"], CORE_INPUT["sha256"], custody)
    A.need(path == root / PREFIX / "cold-input.json" and Path.cwd() == root
           and J["schema"] == "heptatorch.current-operator-union.cold-input.v1"
           and A.same(A.decode(custody.read(path, limit=2 << 20)), J)
           and A.same(J["source_input"], CORE_INPUT)
           and A.same(J["programs"]["apply"], CORE_APPLY)
           and A.same(J["programs"]["source_reader"], SOURCE_READER)
           and A.same(J["source_workflow_input"], SOURCE_WORKFLOW_INPUT),
           "entire original union program/input and exact stopped SOURCE reader")
    files, python = {}, []
    for pin in J["files"]:
        A.need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
               and type(pin["bytes"]) is int and pin["bytes"] >= 0 and pin["path"] not in files,
               "one complete typed cold dependency")
        data = custody.read(A.relative(root, pin["path"]), pin, 1 << 20)
        files[pin["path"]] = pin
        if pin["path"].endswith(".py"):
            compile(data, str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)
            python.append(pin["path"])
    A.need(list(files) == sorted(files) and len(files) == J["file_count"]
           and len(python) == J["python_count"]
           and sum(pin["bytes"] for pin in files.values()) == J["full_file_bytes"]
           and all(A.same(files.get(pin["path"]), pin) for pin in I["files"])
           and all(A.same(files.get(pin["path"]), pin) for pin in J["programs"].values())
           and A.same(files.get(CORE_INPUT["path"]), CORE_INPUT),
           "entire union closure and every cold Python body compiled")
    own = J["programs"]["cold"]
    A.need(root / own["path"] == Path(__file__).absolute(), "exact executing cold program")
    custody.read(Path(__file__).absolute(), own, 1 << 20)
    A.need(J["cold_count"] == 2 and J["processes_each"] == 53 and J["products_each"] == 56
           and J["builder_seconds"] == 330 and J["tool_seconds"] == 120
           and J["complete_report_bytes"] == 64 << 20 and J["process_receipt_bytes"] == 4 << 20
           and J["output_tree_bytes"] == 1 << 30 and J["numeric_qualification"] is False
           and J["external_source_call_sites"] == I["external_source_call_sites"] == 22179
           and J["unchanged_object_count"] == I["unchanged_original_object_sources"] == 48
           and J["changed_owner_units"] == list(A.CURRENT_UNITS)
           and A.same(J["runtime_counts"], I["runtime_counts"]),
           "two unchanged bounded cold53 builds of the exact current operator union")
    custody.stable()
    return A, custody, root, J, I


def client14_contract(A, original, derived, original_expected, derived_expected):
    for label, actual, expected, keys in (
            ("recovered original", original, original_expected, {"bytes", "sha256"}),
            ("derived build", derived, derived_expected, {"blob_sha", "bytes", "sha256"})):
        A.need(type(actual) is dict and type(expected) is dict
               and len(actual) == len(expected) == 14 and set(actual) == set(expected),
               label + " exact fourteen canonical module names")
        for name, row in actual.items():
            A.need(type(name) is str and name.startswith("heptatorch/") and name.endswith(".py")
                   and type(row) is dict and set(row) == {"blob_sha", "bytes", "sha256"}
                   and type(row["bytes"]) is int and row["bytes"] > 0
                   and all(type(row[key]) is str and len(row[key]) == width
                           and all(char in "0123456789abcdef" for char in row[key])
                           for key, width in (("blob_sha", 40), ("sha256", 64)))
                   and type(expected[name]) is dict and set(expected[name]) == keys,
                   label + " complete typed module identity")
        projected = {name: {key: row[key] for key in keys} for name, row in actual.items()}
        A.need(A.same(projected, expected), label + " exact independently fixed client14")
    return dict(schema="heptatorch.operator-union.two-client14-contract.v1",
        status="PASS_EXACT_ORIGINAL_AND_DERIVED_CLIENT14_SOURCE_ONLY",
        original_client14=original, derived_build_client14=derived,
        original_and_derived_domains_checked_separately=True,
        public_client14_qualification_transferred=False, native_numeric_qualification=False)


def client14_source_controls(A, original, derived, original_expected, derived_expected):
    def clone(value):
        return A.decode(A.encode(value))
    baseline = client14_contract(A, original, derived, original_expected, derived_expected)
    controls = [dict(id="complete-original-and-derived14", expected_rejection=False,
                     accepted=True)]
    legacy = A.same({name: {key: row[key] for key in ("bytes", "sha256")}
                     for name, row in derived.items()}, original_expected)
    differences = sorted(name for name in original
        if not A.same({key: original[name][key] for key in ("bytes", "sha256")},
                      {key: derived[name][key] for key in ("bytes", "sha256")}))
    A.need(legacy is False and differences == ["heptatorch/__init__.py",
           "heptatorch/_functional_binary.py", "heptatorch/_tensor.py"],
           "actual fixed derived14 reproduces the original wrong-domain rejection")
    controls.append(dict(id="historical-derived14-against-original14",
                         expected_rejection=True, rejected=True,
                         original_comparison_result=legacy, different_modules=differences))
    mutations = []
    mutations.append(("swapped-client-domains", clone(derived), clone(original)))
    mutations.append(("original-used-as-derived", clone(original), clone(original)))
    mutations.append(("derived-used-as-original", clone(derived), clone(derived)))
    for side in ("original", "derived"):
        left, right = clone(original), clone(derived)
        target = left if side == "original" else right
        target.pop("heptatorch/_tensor.py")
        mutations.append(("missing-" + side + "-module", left, right))
        left, right = clone(original), clone(derived)
        target = left if side == "original" else right
        target["heptatorch/_unexpected.py"] = clone(target["heptatorch/_tensor.py"])
        mutations.append(("extra-" + side + "-module", left, right))
    for side, field, replacement in (
            ("original", "sha256", "0" * 64),
            ("derived", "sha256", "0" * 64),
            ("derived", "blob_sha", "0" * 40),
            ("original", "bytes", True)):
        left, right = clone(original), clone(derived)
        target = left if side == "original" else right
        target["heptatorch/_tensor.py"][field] = replacement
        mutations.append(("wrong-" + side + "-" + field, left, right))
    left, right = clone(original), clone(derived)
    right["heptatorch/_tensor.py"]["extra"] = None
    mutations.append(("extra-derived-identity-field", left, right))
    A.need(len(mutations) == 12, "all twelve distinct client14 refusals")
    for name, left, right in mutations:
        try:
            client14_contract(A, left, right, original_expected, derived_expected)
        except ValueError as error:
            controls.append(dict(id=name, expected_rejection=True, rejected=True,
                                 error_type=type(error).__name__, error_message=str(error)))
        else:
            raise ValueError("client14 mutation accepted: " + name)
    A.need(len(controls) == 14 and len({row["id"] for row in controls}) == 14,
           "complete one positive, historical failure and twelve mutation observations")
    A.need(A.same(baseline, client14_contract(A, original, derived,
                                            original_expected, derived_expected)),
           "all original complete client identities unchanged after mutation controls")
    return dict(schema="heptatorch.operator-union.client14-contract-source-controls.v1",
        status="PASS_COMPLETE_SEPARATE_CLIENT14_SOURCE_CONTROLS",
        total=14, accepted=1, historical_wrong_domain_rejection=1, mutation_refusals=12,
        controls=controls, complete_client14_admission=baseline,
        actual_CPython_source_execution=True, actual_HIA_compilation=False,
        actual_HIA_execution=False, actual_Torch_execution=False,
        native_numeric_qualification=False, full_PyTorch_qualification=False)


def source_state(A, custody, repository, I, repair, J):
    root, repair = Path(repository), Path(repair).absolute()
    scope = repair.parent
    modules = {}
    for key in ("source_reader", "phase_reader", "outer"):
        pin = J["programs"][key]
        modules[key] = A.load_module(custody.read(root / pin["path"], pin, 1 << 20),
                                    root / pin["path"], "union_cold_fixed_" + key)
    U, R, S = (modules[key] for key in ("source_reader", "phase_reader", "outer"))
    original_W = A.decode(custody.read(root / SOURCE_WORKFLOW_INPUT["path"], SOURCE_WORKFLOW_INPUT, 1 << 20))
    A.need(A.same(original_W["core_input"], CORE_INPUT)
           and A.same(original_W["core_program"], CORE_APPLY)
           and A.same(original_W["programs"]["runner"], SOURCE_READER)
           and all(A.same(original_W["programs"][key], J["programs"][key])
                   for key in ("outer", "phase_reader", "supervisor")),
           "whole original pure stopped SOURCE reader contract")
    environment = S.source_parent_environment()
    context = {name: environment[name] for name in U.PUBLIC_FIELDS}
    A.need(set(environment) == {"PATH", "LANG", "LC_ALL"} | set(U.PUBLIC_FIELDS)
           and context["GITHUB_ACTIONS"] == "true"
           and context["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch"
           and context["GITHUB_REF"] == "refs/heads/hia/continuation-20261215"
           and context["GITHUB_JOB"] == "operator-union-cold"
           and root == Path(context["GITHUB_WORKSPACE"]) / ".operator-union-cold-current"
           and scope.parent == Path(context["RUNNER_TEMP"])
           and scope.name == "heptatorch-operator-union-cold-" + context["GITHUB_RUN_ID"]
               + "-" + context["GITHUB_RUN_ATTEMPT"]
           and not scope.is_relative_to(Path(context["GITHUB_WORKSPACE"]))
           and custody.read(root / ".git/HEAD") == (context["GITHUB_SHA"] + "\n").encode()
           and A.same(A.decode(custody.read(scope / "current-job.json", limit=1 << 20)), context),
           "actual same job, detached head, context and fresh current scope")
    executable = Path(sys.executable).resolve(strict=True)
    phases = {}
    for mode, name in (("run", "apply"), ("read", "read")):
        argv = [str(executable), "-I", "-S", "-B", str(root / CORE_APPLY["path"]), mode,
                "--repository", str(root), "--input", str(root / CORE_INPUT["path"]),
                "--input-sha256", CORE_INPUT["sha256"],
                "--source", str(scope / "recovered/source70"),
                "--client", str(scope / "recovered/hardsigmoid-client14"),
                "--output", str(repair)]
        directory = scope / (name + "-process")
        saved = A.decode(custody.read(directory / "runner.json", limit=4 << 20))
        phases[name] = R.stopped(A, custody, S, directory, argv, 600, saved, {0}, True)
    recovered = U.recovered_source(A, custody, R, scope)
    complete = U.read_source(A, custody, R, root, scope, original_W, I)
    complete = A.decode(A.encode(complete))
    original_report = complete["original_report"]
    report, pin = original_report["value"], original_report["fact"]
    metadata_I = A.decode(custody.read(root / I["inputs"]["metadata_owner"]["path"],
                                      I["inputs"]["metadata_owner"], 1 << 20))
    contract_pin = metadata_I["original_contract"]
    C = A.decode(custody.read(root / contract_pin["path"], contract_pin, 1 << 20))
    candidate, client = repair / "candidate", repair / "metadata-stage/client14"
    A.need(A.same(report["runtime"], I["final_runtime"])
           and A.same(report["runtime_counts"], dict(functions=4211, blocks=43201, instructions=198514))
           and report["external_source_call_sites"] == 22179
           and report["unchanged_original_object_sources"] == 48
           and report["exact_changed_object_sources"] == list(A.CURRENT_UNITS)
           and A.same(report["original_all14_limits"], C["limits"])
           and len(C["limits"]) == 14 and C["counts"]["external_calls"] == 22154
           and report["build_client14"] == str(client)
           and report["candidate_source"] == str(candidate),
           "exact final union aggregate, original build client and all fourteen limits")
    metadata_pin = report["complete_evidence_reports"]["metadata-source.json"]["pin"]
    metadata = A.decode(custody.read(repair / "metadata-source.json", metadata_pin, 64 << 20))
    joint_pin = metadata_I["fixed"]["joint_input"]
    joint_I = A.decode(custody.read(root / joint_pin["path"], joint_pin, 1 << 20))
    original_client = scope / "recovered/hardsigmoid-client14"
    original_bytes = A.whole_tree(custody, original_client, C["after_client14"])
    derived_bytes = A.whole_tree(custody, client, metadata["after_client14"])
    original_identities = {name: A.identity(raw) for name, raw in original_bytes.items()}
    derived_identities = {name: A.identity(raw) for name, raw in derived_bytes.items()}
    A.need(metadata["parent_client14"] == report["parent_client14"] == str(original_client)
           and metadata["client14"] == str(client)
           and A.same(metadata["original_client14"], original_identities)
           and A.same(metadata["after_client14"], derived_identities),
           "whole metadata producer binds both separate original and derived client roots")
    client_controls = client14_source_controls(A, original_identities, derived_identities,
                                               C["after_client14"], joint_I["expected_client14"])
    hia_pin = report["complete_evidence_reports"]["final-hia-source.json"]["pin"]
    hia = A.decode(custody.read(repair / "final-hia-source.json", hia_pin, 64 << 20))
    actual = A.whole_tree(custody, candidate, hia["complete_source70"])
    A.need(len(actual) == 70 and A.same(A.identity(actual[A.RUNTIME]), I["final_runtime"])
           and A.same(A.identity(actual[A.OWNER]), I["metadata_support"]["owner"])
           and A.same(A.identity(actual[A.BUILDER]), I["metadata_support"]["builder"])
           and A.same(A.identity(actual[A.MANIFEST]), {key: I["manifest"][key]
                                                    for key in ("blob_sha", "bytes", "sha256")}),
           "whole final965 runtime,4d470 Owner,75f310 builder and809c manifest")
    source_report = dict(after_source70=hia["complete_source70"], external_call_sites=22179,
        summary=hia["summary"], runtime_counts=I["runtime_counts"],
        changed_owner_units=list(A.CURRENT_UNITS), unchanged_object_source_units=48,
        complete_stopped_source=complete, complete_source_phases=phases,
        complete_original_recovery=recovered, actual_context=context, original_contract=contract_pin,
        parent_source=report["parent_source"], parent_client14=report["parent_client14"],
        complete_client14_contract_SOURCE_controls=client_controls,
        derived_client14_fixed_input=joint_pin,
        public_client14=report["public_client14"], build_client14=str(client),
        original64MiB_reports_and4MiB_receipts_unchanged=True,
        same_job_fresh_run_and_read=True, numeric_qualification=False)
    custody.stable()
    return C, candidate, client, source_report, pin


def run_process(A, custody, supervisor, argv, directory, seconds, cwd, allowed_exits, empty_stderr):
    directory.mkdir(mode=0o700)
    with (directory / "supervisor-mirror.stdout").open("x", encoding="utf-8") as mirror:
        with contextlib.redirect_stdout(mirror):
            returned = supervisor.execute(argv, directory, seconds, cwd=cwd, mirror_stderr=False)
    raw = custody.read(directory / "runner.json", limit=4 << 20)
    value = A.decode(raw)
    A.need(A.same(value, returned), "entire original supervisor return and saved receipt")
    A.need(value["argv"] == [str(x) for x in argv] and type(value["timeout_seconds"]) is int
           and value["timeout_seconds"] == seconds and value["started"] is True,
           "exact supervised command and original timeout")
    A.need(value["stdout_EOF"] is True and value["stderr_EOF"] is True
           and value["forced_cleanup"] is False and value["stderr_mirrored"] is False
           and not value.get("timed_out") and not value.get("execution_error")
           and not value["cleanup_errors"] and not value["terminated_process_groups"]
           and not value["running_descendants_after_cleanup"], "stopped complete child and exact cleanup")
    A.need(type(value["exit_code"]) is int and value["exit_code"] in allowed_exits,
           "original child exit rule")
    A.need(type(value["pid"]) is int and value["pid"] > 0
           and any(row["pid"] == value["pid"] and type(row["start_ticks"]) is int
                   for row in value["tracked_processes"]), "actual original runner incarnation")
    streams = {}
    for role in ("stdout", "stderr"):
        data = custody.read(directory / ("runner." + role),
            dict(bytes=value[role + "_bytes"], sha256=value[role + "_sha256"]), 64 << 20)
        streams[role] = dict(path=str(directory / ("runner." + role)), **A.identity(data))
    mirror_raw = custody.read(directory / "supervisor-mirror.stdout", limit=64 << 20)
    A.need(mirror_raw == custody.read(directory / "runner.stdout"), "complete original mirrored stdout")
    if empty_stderr:
        A.need(value["stderr_bytes"] == 0, "original empty stderr requirement")
    return dict(receipt=dict(path=str(directory / "runner.json"), **A.identity(raw)),
                value=value, complete_streams=streams)

def elf_header(A, raw, expected_kind):
    A.need(len(raw) >= 64 and raw[:6] == b"\x7fELF\x02\x01"
           and struct.unpack_from("<H", raw, 18)[0] == 62
           and struct.unpack_from("<H", raw, 16)[0] == expected_kind, "complete x86-64 ELF header")

def verify_cold(A, custody, C, candidate, directory, source_report, *, changed_units):
    B = A.decode(custody.read(directory / "build.json", limit=4 << 20))
    A.need(B["schema"] == "heptatorch.complete-runtime-build.v1"
           and B["status"] == "PASS_NATIVE_BUILD_ONLY" and B["objects_reused"] is False
           and B["all_inputs_unchanged"] is True and B["link_exit"] == 0,
           "actual fresh complete native build")
    for key, value in C["build_counts"].items():
        A.need(type(B[key]) is int and B[key] == value, "all fixed build counts")
    A.need(A.same(B["limits"], C["limits"]) and len(B["limits"]) == 14, "all14 unchanged limits")
    A.need(B["compiler_sha256"] == C["compiler"]["sha256"]
           and B["linker_sha256"] == C["linker"]["sha256"], "unchanged original toolchain")
    A.need(B["source_sha256"] == source_report["after_source70"][A.RUNTIME]["sha256"]
           and B["manifest_sha256"] == source_report["after_source70"][A.MANIFEST]["sha256"],
           "exact transformed aggregate and manifest")
    manifest_raw = custody.read(candidate / A.MANIFEST, source_report["after_source70"][A.MANIFEST])
    manifest = A.decode(manifest_raw)
    units = {u["name"]: u for u in B["units"]}
    A.need(len(units) == len(B["units"]) == 52
           and [u["name"] for u in B["units"]] == [u["name"] for u in manifest["units"]],
           "all52 units in exact original order")
    A.need(len(B["processes"]) == 53
           and [p["name"] for p in B["processes"]] == [u["name"] for u in manifest["units"]] + ["link"],
           "all53 original compiler and linker process records")
    for path, pin in B["inputs"].items():
        custody.read(Path(path), pin)
    products, objects, relocations = {}, {}, 0
    for p in B["processes"]:
        name = p["name"]
        A.need(p["started"] is True and p["exit_code"] == 0
               and p["stdout_EOF"] is True and p["stderr_EOF"] is True
               and not p.get("timed_out"), "all53 complete successful tool processes")
        ip = directory / ("link.request.bin" if name == "link" else name + ".hepta")
        op = directory / ("heptatorch" if name == "link" else name + ".o")
        data = custody.read(ip, dict(bytes=p["input_bytes"], sha256=p["input_sha256"]))
        image = custody.read(op, dict(bytes=p["stdout_bytes"], sha256=p["stdout_sha256"]))
        err = custody.read(directory / (name + ".stderr"),
                           dict(bytes=p["stderr_bytes"], sha256=p["stderr_sha256"]))
        A.need(not err, "all original tool stderr remains empty")
        elf_header(A, image, 2 if name == "link" else 1)
        products[op.name] = dict(path=str(op), **A.identity(image))
        if name == "link":
            A.need(len(image) <= C["limits"]["image_bytes"]
                   and B["native_bytes"] == len(image) and B["native_sha256"] == A.identity(image)["sha256"],
                   "whole observed native image and unchanged image cap")
            continue
        u = units[name]
        A.need(u["compiler_exit"] == 0 and u["compiler_stderr_bytes"] == 0
               and u["source_sha256"] == p["input_sha256"]
               and u["object_bytes"] == len(image) and u["object_sha256"] == A.identity(image)["sha256"],
               "complete unit process/object/source correspondence")
        expected_source = candidate / A.SOURCE_ROOT / "units" / (name + ".hepta")
        A.need(data == custody.read(expected_source), "exact whole compiler source input")
        A.need(len(image) <= C["limits"]["object_bytes"], "original object cap")
        if name not in changed_units:
            original = C["products"][name + ".o"]
            A.need(A.identity(image)["bytes"] == original["bytes"]
                   and A.identity(image)["sha256"] == original["sha256"], "all unchanged original object bytes")
        objects[name] = image
        offset = struct.unpack_from("<Q", image, 40)[0]
        entry_size, count = struct.unpack_from("<HH", image, 58)
        A.need(entry_size == 64 and 0 < count and offset + entry_size * count <= len(image),
               "complete ELF section table")
        for index in range(count):
            h = struct.unpack_from("<IIQQQQIIQQ", image, offset + index * entry_size)
            if h[1] == 4:
                A.need(h[9] == 24 and h[5] % 24 == 0 and h[4] + h[5] <= len(image),
                       "complete exact relocation table")
                relocations += h[5] // 24
    A.need(C["counts"]["external_calls"] == 22154
           and type(source_report["external_call_sites"]) is int
           and 0 < relocations == source_report["external_call_sites"] < 32768,
           "all current source external relocations equal actual physical ELF tables; original22154 retained separately")
    packet = b"HIACGS01" + struct.pack("<3Q", 52, 4, 0) + b"step"
    packet += b"".join(struct.pack("<Q", len(objects[u["name"]])) + objects[u["name"]]
                       for u in manifest["units"])
    A.need(len(packet) <= C["limits"]["link_bytes"]
           and custody.read(directory / "link.request.bin") == packet, "entire exact ordered link packet")
    A.need(custody.read(directory / "runtime.hepta") == custody.read(candidate / A.RUNTIME)
           and custody.read(directory / "manifest.json") == manifest_raw, "whole compiler aggregate and manifest")
    for name in ("link.request.bin", "runtime.hepta", "manifest.json"):
        raw = custody.read(directory / name)
        products[name] = dict(path=str(directory / name), **A.identity(raw))
    A.need(len(products) == 56, "all56 whole build products")
    for role, name in (("compiler", "stack-module-compiler"), ("linker", "stack-linker-session")):
        custody.read(directory / "toolchain" / name, C[role])
    A.need(B["stack"]["maximum_path_bytes"] <= C["limits"]["stack_path_bytes"],
           "original complete native stack bound")
    custody.stable()
    return dict(report=dict(path=str(directory / "build.json"), **A.identity(custody.read(directory / "build.json"))),
                products=products, original_counts=C["counts"],
                current_counts=dict(C["counts"], external_calls=source_report["external_call_sites"]),
                limits=C["limits"], stack=B["stack"],
                all53_started_exit_zero_full_streams=True, all_unchanged_objects_exact=True,
                unchanged_object_count=52 - len(changed_units),
                all_current_source_external_relocations_exact=True, all56_whole_products_read=True,
                native_qualification=False)

def all_output_files(A, custody, root):
    names = A.inventory(root)
    result, total = {}, 0
    for name in names:
        data = custody.read(root / name, limit=64 << 20)
        total += len(data)
        A.need(total <= 1 << 30, "new controller whole retained output budget")
        result[name] = dict(path=str(root / name), **A.identity(data))
    A.need(A.inventory(root) == names, "stable complete original output roster")
    return dict(files=result, file_count=len(result), bytes=total,
                controller_budget_bytes=1 << 30, controller_file_budget_bytes=64 << 20,
                original_worker_limits_unchanged=True)

def build_specs(A, C, source_report):
    A.need(C["counts"]["external_calls"] == 22154
           and source_report["external_call_sites"] == 22179
           and A.same(source_report["runtime_counts"], dict(functions=4211, blocks=43201, instructions=198514))
           and source_report["changed_owner_units"] == list(A.CURRENT_UNITS)
           and source_report["unchanged_object_source_units"] == 48
           and source_report["same_job_fresh_run_and_read"] is True
           and source_report["numeric_qualification"] is False,
           "exact final operator union compile-only scope")
    value = dict(after_source70=source_report["after_source70"], external_call_sites=22179)
    return {label: value for label in STAGES}


def compare_builds(A, custody, C, builds):
    A.need(len(builds) == 2 and [row["label"] for row in builds] == list(STAGES),
           "both fresh independent current union cold groups")
    left, right = [row["complete_build"] for row in builds]
    A.need(left["unchanged_object_count"] == right["unchanged_object_count"] == 48
           and set(left["products"]) == set(right["products"])
           and len(left["products"]) == 56
           and len([name for name in left["products"] if name.endswith(".o")]) == 52,
           "all48 unchanged original objects and both complete56-product rosters")
    for name in left["products"]:
        a, b = left["products"][name], right["products"][name]
        A.need(custody.read(Path(a["path"]), a) == custody.read(Path(b["path"]), b),
               "all56 entire products identical across independent current union cold builds")
    A.need(A.same(left["stack"], right["stack"])
           and left["current_counts"]["external_calls"] == right["current_counts"]["external_calls"] == 22179
           and A.same(left["limits"], C["limits"]) and A.same(right["limits"], C["limits"]),
           "same complete stack analyses, exact physical22179 relocations and all original limits")
    return {row["label"]: row["complete_build"]["products"]["heptatorch"] for row in builds}


def read_complete(A, custody, root, J, I, output, stopped_module, outer):
    """Pure full two-cold read after all106 original tool processes stop."""
    output = Path(output).absolute()
    raw = custody.read(output / "REPORT.json", limit=64 << 20)
    report = A.decode(raw)
    A.need(report["schema"] == "heptatorch.current-operator-union.two-cold.v1"
           and report["status"] == "PASS_ACTUAL_CURRENT_OPERATOR_UNION_TWO_COLD_ONLY"
           and "error" not in report and "retention_error" not in report
           and report["actual_HIA_compilation"] is True
           and report["actual_native_application_executed"] is False
           and report["numeric_qualification"] is False
           and report["actual_Torch"] is False and report["full_PyTorch_qualification"] is False,
           "complete stopped two-cold success and compile-only authority")
    C, candidate, client, source_report, source_pin = source_state(
        A, custody, root, I, Path(report["repair"]), J)
    admission = A.encode(source_report)
    A.need(custody.read(output / "source-admission.json", report["source_admission"], 64 << 20) == admission
           and A.same(report["source_report"], source_pin)
           and A.same(report["source_summary"], source_report["summary"])
           and A.same(report["runtime_counts"], I["runtime_counts"]),
           "entire same-job original union run/read admission unchanged")
    specs = build_specs(A, C, source_report)
    executable = Path(sys.executable).resolve(strict=True)
    A.need(report["actual_interpreter"]["path"] == str(executable),
           "same exact original isolated interpreter")
    custody.read(executable, report["actual_interpreter"], 32 << 20)
    compiler, linker = Path(report["compiler"]), Path(report["linker"])
    custody.read(compiler, C["compiler"], 1 << 20)
    custody.read(linker, C["linker"], 1 << 20)
    builds = []
    A.need(type(report["cold_builds"]) is list and len(report["cold_builds"]) == 2,
           "both original complete build records")
    for saved, label in zip(report["cold_builds"], STAGES):
        directory = output / label
        value = verify_cold(A, custody, C, candidate, directory / "native",
                            specs[label], changed_units=A.CURRENT_UNITS)
        A.need(saved["label"] == label and saved["source"] == str(candidate)
               and A.same(saved["build_spec"], specs[label])
               and A.same(saved["complete_build"], value),
               "each full build rederived from every original current input and product")
        argv = [str(executable), "-I", "-B", "-S", str(candidate / A.BUILDER),
                "--manifest", str(candidate / A.MANIFEST), "--source-root", str(candidate / A.SOURCE_ROOT),
                "--compiler", str(compiler), "--linker", str(linker), "--output", str(directory / "native")]
        terminal = saved["outer_original_supervisor"]
        stored = A.decode(custody.read(directory / "supervisor/runner.json", limit=4 << 20))
        A.need(A.same(stored, terminal["value"]), "whole saved original builder receipt")
        checked = stopped_module.stopped(A, custody, outer, directory / "supervisor",
                                         argv, 330, stored, {0}, True)
        A.need(A.same(checked["receipt"], terminal["receipt"])
               and A.same(checked["complete_streams"], terminal["complete_streams"])
               and custody.read(directory / "supervisor/supervisor-mirror.stdout", limit=64 << 20)
                   == custody.read(directory / "supervisor/runner.stdout", limit=64 << 20),
               "all original builder streams, EOFs and exact stopped incarnations")
        builds.append(dict(label=label, source=str(candidate), build_spec=specs[label],
                           complete_build=value, outer_original_supervisor=terminal))
    images = compare_builds(A, custody, C, builds)
    A.need(A.same(images, report["observed_images"])
           and report["all106_processes_executed"] is True
           and report["all112_product_instances_read"] is True
           and report["all56_products_equal"] is True
           and report["all48_original_objects_exact_each"] is True
           and report["physical_relocations_each"] == 22179
           and report["all14_limits_unchanged"] is True
           and report["all_bound_bytes_and_nine_fields_unchanged"] is True,
           "complete current compilation, physical relocations and byte repeatability")
    tree = report["complete_output_tree_before_terminal_report"]
    A.need(set(A.inventory(output)) == set(tree["files"]) | {"REPORT.json"},
           "complete original cold output roster")
    total = 0
    for name, pin in tree["files"].items():
        A.need(pin["path"] == str(A.relative(output, name)), "literal full output path")
        total += len(custody.read(Path(pin["path"]), pin, 64 << 20))
    A.need(type(tree["file_count"]) is int and tree["file_count"] == len(tree["files"])
           and type(tree["bytes"]) is int and total == tree["bytes"] <= 1 << 30
           and tree["controller_budget_bytes"] == 1 << 30
           and tree["controller_file_budget_bytes"] == 64 << 20,
           "all complete original output bytes within unchanged budgets")
    for path, fact in report["complete_input_custody"].items():
        A.need(path == fact["path"], "original literal full custody path")
        custody.read(Path(path), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
        A.need(A.same(custody.files[path], fact), "all original bytes and nine physical fields unchanged")
    custody.stable()
    return dict(schema="heptatorch.current-operator-union.two-cold-readback.v1",
                status="PASS_COMPLETE_STOPPED_CURRENT_OPERATOR_UNION_TWO_COLD_ONLY",
                report=dict(path=str(output / "REPORT.json"), **A.identity(raw), value=report),
                complete_cold_builds=builds, observed_images=images, complete_output_tree=tree,
                complete_source_admission=report["source_admission"],
                whole_source_admission_recomputed_and_equal=True,
                all106_processes_stopped=True, all112_product_instances_read=True,
                all48_original_objects_exact_each=True, physical_relocations_each=22179,
                runtime=I["final_runtime"], runtime_counts=I["runtime_counts"],
                actual_HIA_compilation=True, actual_native_application_executed=False,
                actual_Torch=False, numeric_qualification=False, full_PyTorch_qualification=False)


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository", "input", "input-sha256", "repair", "compiler", "linker", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    A, custody, root, J, I = bootstrap(args)
    A.need(os.uname().sysname == "Linux" and os.uname().machine == "x86_64",
           "actual original x86-64 native toolchain host")
    output, repair = Path(args.output).absolute(), Path(args.repair).absolute()
    A.no_links(output.parent)
    A.need(not output.exists() and not output.is_symlink(), "fresh current union two-cold output")
    for path in (root, repair):
        A.need(output != path and output not in path.parents and path not in output.parents,
               "separate exact cold build outputs")
    output.mkdir(mode=0o700, parents=True)
    report = dict(schema="heptatorch.current-operator-union.two-cold.v1", status="RUNNING",
        repair=str(repair), cold_builds=[], builder_attempts=[],
        actual_HIA_compilation=False, actual_native_application_executed=False, actual_Torch=False,
        numeric_qualification=False, full_PyTorch_qualification=False,
        original_single_stage_deadlines_unchanged=True, historical_image_qualification_transferred=False)
    exit_code = 1
    try:
        C, candidate, client, source_report, source_pin = source_state(A, custody, root, I, repair, J)
        specs = build_specs(A, C, source_report)
        compiler, linker = Path(args.compiler).absolute(), Path(args.linker).absolute()
        custody.read(compiler, C["compiler"], 1 << 20)
        custody.read(linker, C["linker"], 1 << 20)
        source_admission = A.put_complete_report(output / "source-admission.json", A.encode(source_report))
        report.update(compiler=str(compiler), linker=str(linker), source_report=source_pin,
                      source_summary=source_report["summary"], source_admission=source_admission,
                      runtime_counts=I["runtime_counts"])
        executable = Path(sys.executable).resolve(strict=True)
        report["actual_interpreter"] = dict(path=str(executable),
                                           **A.identity(custody.read(executable, limit=32 << 20)))
        pin = J["programs"]["supervisor"]
        supervisor = A.load_module(custody.read(root / pin["path"], pin, 1 << 20),
                                   root / pin["path"], "union_original_330s_supervisor")
        for label in STAGES:
            directory = output / label
            directory.mkdir(mode=0o700)
            argv = [str(executable), "-I", "-B", "-S", str(candidate / A.BUILDER),
                    "--manifest", str(candidate / A.MANIFEST), "--source-root", str(candidate / A.SOURCE_ROOT),
                    "--compiler", str(compiler), "--linker", str(linker), "--output", str(directory / "native")]
            report["builder_attempts"].append(dict(label=label, argv=argv, seconds=330))
            if report["actual_HIA_compilation"] is False:
                report["actual_HIA_compilation"] = None
            terminal = run_process(A, custody, supervisor, argv, directory / "supervisor",
                                   330, output, {0}, True)
            value = verify_cold(A, custody, C, candidate, directory / "native",
                                specs[label], changed_units=A.CURRENT_UNITS)
            report["actual_HIA_compilation"] = True
            report["cold_builds"].append(dict(label=label, source=str(candidate), build_spec=specs[label],
                                              complete_build=value, outer_original_supervisor=terminal))
        images = compare_builds(A, custody, C, report["cold_builds"])
        final = source_state(A, custody, root, I, repair, J)
        A.need(A.same(final[0], C) and final[1] == candidate and final[2] == client
               and A.same(final[3], source_report) and A.same(final[4], source_pin)
               and custody.read(output / "source-admission.json", source_admission, 64 << 20)
                   == A.encode(final[3]),
               "entire same-job original SOURCE and physical inputs unchanged after both cold builds")
        report.update(observed_images=images, all106_processes_executed=True,
                      all112_product_instances_read=True, all56_products_equal=True,
                      all48_original_objects_exact_each=True, physical_relocations_each=22179,
                      all14_limits_unchanged=True)
        report["complete_output_tree_before_terminal_report"] = all_output_files(A, custody, output)
        custody.stable()
        report["status"] = "PASS_ACTUAL_CURRENT_OPERATOR_UNION_TWO_COLD_ONLY"
        exit_code = 0
    except BaseException as error:
        report.update(status="FAIL_ACTUAL_CURRENT_OPERATOR_UNION_COLD_PRESERVED",
                      error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    finally:
        try:
            custody.stable()
            report["complete_input_custody"] = custody.files
            report["all_bound_bytes_and_nine_fields_unchanged"] = True
        except BaseException as error:
            report["retention_error"] = dict(type=type(error).__name__, message=str(error),
                                             traceback=traceback.format_exc())
            report["status"] = "FAIL_ACTUAL_CURRENT_OPERATOR_UNION_COLD_CUSTODY_PRESERVED"
            exit_code = 1
        pin = A.put_complete_report(output / "REPORT.json", A.encode(report))
        print(json.dumps(dict(status=report["status"], report=pin,
                              actual_HIA_compilation=report["actual_HIA_compilation"],
                              actual_native_application_executed=False, actual_Torch=False,
                              numeric_qualification=False, full_PyTorch_qualification=False),
                         sort_keys=True), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
