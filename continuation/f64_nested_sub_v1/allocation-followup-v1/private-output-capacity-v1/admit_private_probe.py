"""Read-only admission for a separately built private serialization launcher."""
from pathlib import Path

LIMITS = dict(high_address_bytes=536870912, max_processes=48, process_seconds=120,
              total_seconds=600, max_owner_bytes=16777216, response_capacity=64,
              input_bytes=1048576, workspace_bytes=1048576, stack_bytes=8388608,
              serialization_output_bytes=16777304)


def admit(C, root, specification, directory, original_build, original_report_raw, inputs):
    need = C.need
    need(specification["schema"] == "heptatorch.f64.nested-sub.private-output-input.v1"
         and specification["limits"] == LIMITS, "fixed private serialization input and unchanged bounds")
    build_pin = specification["programs"]["build"]
    build_path = C.relative(root, build_pin["path"])
    build_raw = inputs.bind(build_path, build_pin)
    B = inputs.module(build_path, build_pin, "allocation_private_capacity_build")

    def source(pin):
        raw = inputs.bind(C.relative(root, pin["path"]), pin)
        need(B.identity(raw) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
             "complete private-capacity source identity")
        return raw

    need(B.identity(build_raw) == {key: build_pin[key] for key in ("blob_sha", "bytes", "sha256")},
         "whole bound private-capacity builder")
    authoring_pin = specification["programs"]["authoring"]
    source(authoring_pin)
    A = inputs.module(C.relative(root, authoring_pin["path"]), authoring_pin,
                      "allocation_private_capacity_authoring")
    reference = source(specification["sources"]["reference"])
    private = source(specification["sources"]["private"])
    need(B.identity(reference) == A.PINS["reference_runtime"]
         and B.identity(private) == A.PINS["private_runtime"], "whole fixed caller-constructor sources")
    original_prefix = A.prefix_constants(A.functions(reference)["f6"])[0]
    private_prefix = A.prefix_constants(A.functions(private)["f6"])[0]
    directory = Path(directory).resolve(strict=True)
    original_build = Path(original_build).resolve(strict=True)

    def bind(path, pin=None):
        raw = inputs.bind(path, pin)
        if pin is not None and "blob_sha" in pin:
            need(B.identity(raw) == pin, "whole private-build artifact triple")
        return raw

    report_raw = bind(directory / "report.json")
    report = C.decode(report_raw)
    need(report["schema"] == "heptatorch.f64.nested-sub.private-output.actual-build.v1"
         and report["status"] == "PASS_NEW_SOURCE_PRIVATE_CAPACITY_AND_PROJECT_RELINK"
         and report["limits"] == LIMITS
         and report["generic_production_linker_changed"] is False
         and report["production_owner_changed"] is False
         and report["numerical_or_whole_owner_predicates_changed"] is False
         and report["actual_Torch"] is False and report["actual_allocation3_qualified"] is False
         and report["recovered_executable_executed"] is False
         and report["actual_capacity_controls"] is True
         and report["maximum_complete_output_bytes"] == LIMITS["serialization_output_bytes"]
         and report["complete_python_compile"]["native_process_count_at_compile"] == 0
         and report["complete_python_compile"]["all_complete_sources_compiled"] is True
         and len(report["complete_python_compile"]["sources"]) >= 7
         and report["error"] is None
         and report["complete_inputs"] == report["complete_inputs_after"],
         "complete successful separate build and capacity controls")
    need(report["complete_inputs"][str(build_path.resolve(strict=True))] == B.identity(build_raw)
         and report["private_source"] == A.PINS["private_runtime"]
         and report["compiler"] == B.COMPILER and report["generic_runtime"] == B.GENERIC,
         "actual private builder, source, and unchanged tool pins")
    admission_raw = bind(directory / "source-admission.json", report["source_admission"])
    admission = C.decode(admission_raw)
    need(admission["program"] == B.HELPER
         and admission["status"] == "PASS_SOURCE_ONLY_PRIVATE_SERIALIZATION_CAPACITY"
         and admission["reference_source"] == A.PINS["reference_runtime"]
         and admission["private_source"] == A.PINS["private_runtime"]
         and admission["original_constructor_reproduced"] is True
         and admission["explicit_constructor_source_verified"] is True
         and admission["complete_source_inverse"] is True
         and admission["source_inputs_unchanged"] is True
         and admission["changed_function"] == "f6"
         and admission["byte_identical_other_functions"] == 43,
         "complete actual source constructor admission")
    need(bind(directory / "original-startup-prefix.bin", admission["original_prefix"]) == original_prefix
         and bind(directory / "private-startup-prefix.bin", admission["private_prefix"]) == private_prefix
         and bind(directory / "runtime.hepta", admission["exported_private_source"]) == A.export(private),
         "whole exact constructor prefixes and export-only private source")

    rows = report["processes"]
    labels = ["01-compile-private-runtime", "02-link-private-runtime",
              "03-compile-original-output-boundary", "04-link-private-original-output-boundary",
              "05-run-private-original-output-boundary", "12-link-generic-original-output-boundary",
              "13-run-generic-original-output-boundary", "06-compile-original-output-boundary-plus-one",
              "07-link-private-original-output-boundary-plus-one", "08-run-private-original-output-boundary-plus-one",
              "14-link-generic-original-output-boundary-plus-one", "15-run-generic-original-output-boundary-plus-one",
              "09-compile-maximum-declared-owner", "10-link-private-maximum-declared-owner",
              "11-run-private-maximum-declared-owner", "16-unchanged-native-input-limit",
              "17-link-new-project-private-probe"]
    need([row["label"] for row in rows] == labels and report["process_count"] == len(labels)
         and len(rows) <= LIMITS["max_processes"]
         and 0 <= report["elapsed_seconds"] <= LIMITS["total_seconds"],
         "complete finite private preparation process population")
    streams = {}
    for row in rows:
        label = row["label"]
        expected_exit = -4 if label == labels[11] else 3 if label == labels[15] else 0
        need(row["started"] is True and type(row["exit_code"]) is int
             and row["exit_code"] == row["expected_exit"] == expected_exit
             and row["stdout_EOF"] is True and row["stderr_EOF"] is True
             and row["limit_applied_before_exec"] is True
             and row["limit_bytes"] == LIMITS["high_address_bytes"]
             and 0 < row["deadline_seconds"] <= LIMITS["process_seconds"]
             and row["timed_out"] is False and row["forced_cleanup"] is False
             and not row.get("error") and row["environment"] == {"PATH": ""},
             "complete expected native process terminal: " + label)
        process = directory / "processes" / label
        need(C.decode(bind(process / "terminal.json")) == row, "whole retained terminal row")
        incoming = bind(process / "input.bin", row["input"])
        outgoing = bind(process / "stdout.bin", row["stdout"])
        errors = bind(process / "stderr.bin", row["stderr"])
        need(len(incoming) <= 33554432 and len(outgoing) <= 33554432 and errors == b"",
             "complete bounded native streams")
        streams[label] = (incoming, outgoing)

    native = bind(directory / "private-runtime-linker", report["private_runtime"])
    runtime_object = bind(directory / "private-runtime.o")
    need(streams[labels[0]] == (A.export(private), runtime_object)
         and rows[0]["tool"] == B.identity(bind(Path(rows[0]["argv"][0]), B.COMPILER))
         and streams[labels[1]] == (B.request(b"HIASTKL1", "f0", [runtime_object]), native)
         and rows[1]["tool"] == report["bootstrap_bridge"],
         "whole actual private runtime compilation and link")
    cases = [("original-output-boundary", 1048488, 2, 5),
             ("original-output-boundary-plus-one", 1048489, 7, 10),
             ("maximum-declared-owner", 16777216, 12, None)]
    need(len(report["controls"]) == 3, "complete declared boundary control population")
    for ordinal, (name, owner_bytes, first, generic_first) in enumerate(cases):
        control = report["controls"][ordinal]
        path = directory / "controls" / name
        source_raw = bind(path / "control.hepta", control["source"])
        need(source_raw == B.control_source(owner_bytes) and control["name"] == name
             and control["owner_bytes"] == owner_bytes
             and control["synthetic_serialization_control"] is True
             and control["numerical_project_qualification"] is False,
             "whole new capacity control source and declared scope")
        object_raw = streams[labels[first]][1]
        image = bind(path / "private", control["private_image"])
        need(streams[labels[first]][0] == source_raw
             and B.identity(object_raw) == control["object"]
             and {key: rows[first]["tool"][key] for key in ("bytes", "sha256")} == B.COMPILER
             and streams[labels[first + 1]] == (B.request(b"HIASTKR1", "probe", [object_raw]), image)
             and rows[first + 1]["tool"] == report["private_runtime"]
             and rows[first + 2]["tool"] == B.identity(image)
             and streams[labels[first + 2]] == (b"", B.expected_output(owner_bytes)),
             "whole newly compiled boundary program, ELF, and complete native output")
        B.prefix_binding(image, private_prefix)
        if generic_first is not None:
            old = bind(path / "generic", control["generic_image"])
            expected_output = B.expected_output(owner_bytes) if ordinal == 0 else b""
            need(streams[labels[generic_first]] == (B.request(b"HIASTKR1", "probe", [object_raw]), old)
                 and {key: rows[generic_first]["tool"][key] for key in ("bytes", "sha256")} == B.GENERIC
                 and rows[generic_first + 1]["tool"] == B.identity(old)
                 and streams[labels[generic_first + 1]] == (b"", expected_output),
                 "complete newly built original constructor boundary comparison")
            B.prefix_binding(old, original_prefix)
    need(streams[labels[15]] == (b"x" * 1048577, b"")
         and rows[15]["tool"] == report["controls"][0]["private_image"],
         "unchanged original 1 MiB native input refusal")

    built = C.decode(original_report_raw)
    relink = report["project_relink"]
    need({key: report["generic_runtime_lineage"][key] for key in ("bytes", "sha256")} ==
         built["runtime_tool_report"], "unchanged generic runtime report shared by original and private builds")
    need(relink["original_build_report"] == B.identity(original_report_raw)
         and relink["candidate_source"] == built["candidate_source"]
         and relink["original_project_image"] == built["image"]
         and relink["actual_relocations"] == built["private_probe"]["actual_relocations"] == 31789
         and relink["original_stack"] == built["private_probe"]["stack"]
         and relink["project_entry_executed"] is False
         and relink["actual_allocation3_qualified"] is False,
         "separate relink binds the unchanged original project build and stack")
    objects = [bind(original_build / "cold" / "a" / (row["name"] + ".o"), row["object"])
               for row in built["cold"][0]["complete_objects"][:-1]]
    objects.append(bind(original_build / "owners_probe.o", built["private_probe"]["object"]))
    need(len(objects) == 64 and [B.identity(obj) for obj in objects] == relink["complete_objects"],
         "complete unchanged 63 project objects plus original joint Owner probe")
    old_probe = bind(original_build / "entry-probe", built["private_probe"]["image"])
    path = directory / "entry-probe"
    probe = bind(path, relink["private_probe"])
    need(streams[labels[16]] == (B.request(b"HIASTKR1", "probe", objects), probe)
         and rows[16]["tool"] == report["private_runtime"]
         and B.identity(old_probe) == relink["original_private_probe"]
         and len(probe) == len(old_probe) and probe[674:] == old_probe[674:]
         and probe[478:482] == old_probe[478:482],
         "whole new private link with unchanged code body and exact original entry target")
    B.prefix_binding(old_probe, original_prefix)
    B.prefix_binding(probe, private_prefix)
    fact = dict(schema="heptatorch.f64.nested-sub.private-output.admitted.v1",
                status="PASS_EXPLICIT_PRIVATE_PROBE_SOURCE_AND_CAPACITY_ADMISSION",
                build_report=B.identity(report_raw), source_admission=B.identity(admission_raw),
                original_build_report=B.identity(original_report_raw),
                original_probe=B.identity(old_probe), private_probe=B.identity(probe),
                private_runtime=report["private_runtime"], limits=LIMITS,
                unchanged_complete_ELF_body=B.identity(probe[674:]),
                unchanged_entry_target=True, original_project_build_admitted_separately=True,
                complete_capacity_control_processes=len(rows),
                numerical_or_whole_owner_predicates_changed=False,
                actual_allocation3_qualified=False, actual_Torch=False)
    return path, probe, fact
