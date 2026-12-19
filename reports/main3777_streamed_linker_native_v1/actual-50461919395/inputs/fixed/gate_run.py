"""Single-workspace isolated toolchain, two new cold builds, and finite native gate."""
import argparse
import ast
import json
from pathlib import Path
import stat
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import common as C
import cases as F

BUILD_NAMES = ("compile-bootstrap", "link-bootstrap", "compile-entropy", "link-entropy")


def source(baseline, upstream, root):
    root.mkdir(parents=True, exist_ok=False)
    output = root / "source"
    output.mkdir()
    cfg = C.config()
    fixed = C.verify(baseline, upstream)
    for path, pin in cfg["current_inputs"].items():
        if path.endswith(".py"):
            raw, _ = C.fixed(C.ROOT / path, pin)
            ast.parse(raw, filename=path)
            compile(raw, path, "exec", dont_inherit=True, optimize=0)
    helper = C.load(baseline / "tools/current_runtime/linker_image16_v1/source.py",
                    cfg["baseline_inputs"]["tools/current_runtime/linker_image16_v1/source.py"],
                    "stream_gate_original_image16_source")
    original, _ = C.fixed(baseline / "tools/current_runtime/entropy_linker/source/linker.hepta",
                          cfg["baseline_inputs"]["tools/current_runtime/entropy_linker/source/linker.hepta"])
    parent, parent_proof = helper.transform(original)
    compose_path = C.SOURCE / "compose.py"
    composer = C.load(compose_path, cfg["current_inputs"][str(compose_path.relative_to(C.ROOT))],
                      "stream_gate_full_source_composer")
    literal, _ = C.fixed(C.SOURCE / "candidate.hepta", cfg["candidate_source"])
    candidate, proof = composer.compose_bytes(parent, literal)
    fixture_path = HERE / "fixtures.json"
    fixture_raw, _ = C.fixed(fixture_path, cfg["current_inputs"][str(fixture_path.relative_to(C.ROOT))])
    expected = C.parse(fixture_raw)
    generated = F.sources()
    actual = {name: dict(source=C.identity(raw), source_metrics=F.source_metrics(raw))
              for name, raw in generated.items()}
    C.need(actual == expected["source_identities_and_metrics"]
           and F.specifications() == expected["complete_specifications"],
           "all eighteen independent whole source identities, metrics and eight exact native specifications")
    C.need(C.verify(baseline, upstream) == fixed, "entire source admission input stability")
    return C.save(output / "result.json",
                  dict(schema="heptatorch.streamed-linker.native-source-admission.v1",
                       status="PASS_COMPLETE_FIXED_SOURCE_ADMISSION",
                       complete_fixed_inputs=fixed,
                       complete_original_image16_source_proof=parent_proof,
                       complete_candidate_composition=proof,
                       whole_candidate=C.identity(candidate), complete_fixture_binding=expected,
                       shared_fixed_toolchain_bootstraps=1, independent_new_cold_builds=2,
                       producer_environment={name: C.os.environ.get(name) for name in
                           ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT", "GITHUB_JOB")},
                       native_executed=False, Torch_executed=False, qualification="SOURCE_ONLY"))


def build_receipt(root, label, cfg):
    folder = root / label
    raw, _ = C.read(folder / "build.json")
    report = C.parse(raw)
    old = label == "old"
    C.need(report["status"] == ("PASS_NATIVE_IMAGE16_LINKER_BUILD_ONLY" if old
                               else "PASS_UNPINNED_OBJECT_STREAMED_IMAGE16_BUILD")
           and report["all_inputs_unchanged"] is True and report["candidate_executed"] is False
           and [row["name"] for row in report["processes"]] == list(BUILD_NAMES)
           and (report["input_bytes"], report["application_image_limit"], report["workspace_bytes"],
                report["stack_bytes"]) == (32 << 20, 16 << 20, 32 << 20, 8 << 20),
           "complete original four-child build, scope and unchanged budgets")
    source_pin = cfg["parent_source"] if old else cfg["candidate_source"]
    C.fixed(folder / "derived-build.py", cfg["original_image16_derived_bootstrap"] if old
            else cfg["streamed_derived_bootstrap"])
    C.fixed(folder / "linker.hepta", source_pin)
    products, children = {}, []
    for name in BUILD_NAMES:
        row = next(row for row in report["processes"] if row["name"] == name)
        directory = folder / name
        stdin, _ = C.read(directory / "input.bin")
        stdout, _ = C.read(directory / "stdout.bin")
        stderr, _ = C.read(directory / "stderr.bin")
        tool = Path(row["argv"][0])
        expected_tool_path = (root / "toolchain/hepta-stack-budget/native/stack-module-compiler"
                              if name.startswith("compile") else
                              root / "toolchain/hepta-stack-budget/native/stack-linker-linker"
                              if name == "link-bootstrap" else folder / "link-bootstrap/tool")
        C.need(tool == expected_tool_path, "original exact child executable path in this workspace")
        tool_raw, tool_physical = C.read(tool)
        C.need(row["argv"] == [str(tool)] and row["started"] and row["exit_code"] == 0
               and row["stdout_EOF"] and row["stderr_EOF"] and not row["timed_out"]
               and not stderr and stdout.startswith(b"\x7fELF")
               and row["tool_sha256"] == C.identity(tool_raw)["sha256"]
               and (row["stdin_bytes"], row["stdin_sha256"]) ==
                   (len(stdin), C.identity(stdin)["sha256"])
               and (row["stdout_bytes"], row["stdout_sha256"]) ==
                   (len(stdout), C.identity(stdout)["sha256"])
               and (row["stderr_bytes"], row["stderr_sha256"]) ==
                   (0, C.identity(b"")["sha256"]),
               "every full original child process/stream/EOF/tool identity")
        if name.startswith("compile"):
            C.need(C.identity(tool_raw) == cfg["compiler"] and len(stdout) <= 1 << 20,
                   "original fixed compiler and object bound")
            wanted_path = folder / ("bootstrap.hepta" if name == "compile-bootstrap" else "linker.hepta")
            C.need(stdin == C.read(wanted_path)[0], "complete compiler input equals current generated HIA")
        else:
            object_name = "compile-bootstrap" if name == "link-bootstrap" else "compile-entropy"
            obj = C.read(folder / object_name / "object.o")[0]
            wanted = b"HIASTKL1" + struct.pack("<3Q", 1, 2, 0) + b"f0" + struct.pack("<Q", len(obj)) + obj
            C.need(stdin == wanted, "one whole actual compiler object in original tool-link request")
            if name == "link-bootstrap":
                C.need(C.identity(tool_raw)["sha256"] == cfg["original_tool_linker_sha256"],
                       "exact complete original tool linker SHA256")
            else:
                C.need(tool_raw == C.read(folder / "link-bootstrap/tool")[0],
                       "exact newly compiled bootstrap used for candidate linking")
        product = directory / ("object.o" if name.startswith("compile") else "tool")
        C.need(C.read(product)[0] == stdout, "entire native product equals preserved stdout")
        if not name.startswith("compile"):
            C.need(stat.S_IMODE(product.stat().st_mode) == 0o700, "original generated tool mode")
        products[name] = C.identity(stdout)
        children.append(dict(complete_original_receipt=row, stdin=C.identity(stdin),
                             stdout=C.identity(stdout), stderr=C.identity(stderr),
                             current_tool_physical=tool_physical))
    native = folder / ("generator-session-linker-image16" if old else "generator-session-linker-object-stream")
    native_raw, native_physical = C.read(native)
    C.need(native_raw == C.read(folder / "link-entropy/tool")[0]
           and report["native_sha256"] == C.identity(native_raw)["sha256"]
           and report["native_bytes"] == len(native_raw)
           and stat.S_IMODE(native.stat().st_mode) == 0o700, "whole final executable and build receipt")
    if old:
        C.need(C.identity(native_raw) == cfg["old_linker"], "unchanged historical global-capacity executable")
    else:
        C.need(report["native_identity_locked"] is False and report["native_lock"] is None
               and report["all_other_42_image16_functions_unchanged"] is True
               and report["all_other_entropy_instructions_unchanged"] is False,
               "honest newly discovered source-bound candidate identity")
        admission = C.parse(C.read(folder / "source-admission.json")[0])
        C.need(admission["complete_streamed_source_composition"]["candidate"] == cfg["candidate_source"]
               and admission["complete_streamed_source_composition"]["changed_functions"] == ["f0", "f4"]
               and admission["all_42_other_image16_bodies_unchanged"] is True,
               "current complete composition and original f5 bound to actual compile input")
    for path, fact in report["inputs"].items():
        contents, now = C.read(path)
        C.need(C.identity(contents) == dict(bytes=fact["bytes"], sha256=fact["sha256"])
               and stat.S_IMODE(now["st_mode"]) == fact["mode"],
               "all original executed input bytes and modes rechecked")
        snapshot = report["complete_input_snapshots"].get(path)
        C.need(snapshot is not None and C.read(folder / snapshot["path"])[0] == contents,
               "all actual build inputs preserved as complete immutable content snapshots")
    return dict(complete_build_report=C.identity(raw), complete_four_children=children,
                complete_products=products, native=C.identity(native_raw), native_physical=native_physical)


def compare(baseline, upstream, root):
    cfg = C.config()
    before = C.verify(baseline, upstream)
    reports = {label: build_receipt(root, label, cfg) for label in ("old", "cold-a", "cold-b")}
    common = ["bootstrap-authoring.txt", "bootstrap.hepta", "bootstrap-prefix.bin",
              "bootstrap-startup-authoring.txt", "linker.hepta", "derived-build.py",
              "stream-build-derivation.json", "source-admission.json",
              "generator-session-linker-object-stream"]
    for name in BUILD_NAMES:
        common.extend(name + "/" + leaf for leaf in ("input.bin", "stdout.bin", "stderr.bin"))
        common.append(name + "/" + ("object.o" if name.startswith("compile") else "tool"))
    snapshots = []
    for label in ("cold-a", "cold-b"):
        directory = root / label / "input-snapshots"
        snapshots.append(sorted(path.name for path in directory.iterdir()))
    C.need(snapshots[0] == snapshots[1], "both complete cold input snapshot populations")
    common.extend("input-snapshots/" + name for name in snapshots[0])
    equal = []
    for path in common:
        a, pa = C.read(root / "cold-a" / path)
        b, pb = C.read(root / "cold-b" / path)
        C.need(a == b and pa["st_ino"] != pb["st_ino"], "complete independent physical cold output equality")
        equal.append(dict(path=path, identity=C.identity(a), complete_bytes_equal=True,
                          separate_inodes=[pa["st_ino"], pb["st_ino"]]))
    C.need(reports["cold-a"]["native"] == reports["cold-b"]["native"]
           and reports["cold-a"]["native"] != cfg["old_linker"],
           "new independent image pair; original binary is not reused")
    C.need(C.verify(baseline, upstream) == before, "complete fixed source custody through cold comparison")
    report = dict(schema="heptatorch.streamed-linker.native-cold-comparison.v1",
                  status="PASS_EXACT_INDEPENDENT_STREAMED_LINKER_COLD_BUILDS",
                  candidate_native=reports["cold-a"]["native"], complete_builds=reports,
                  complete_equal_files=equal, shared_fixed_compiler_bootstraps=1,
                  independently_cold_compiled_candidate_builds=2,
                  candidate_native_children=8, original_control_native_children=4,
                  original_source_and_native_budgets_unchanged=True,
                  candidate_application_executed=False, Torch_executed=False,
                  qualification="BUILD_ONLY_PENDING_FINITE_NATIVE_GATE")
    C.save(root / "cold-comparison.json", report)
    print(json.dumps(dict(status=report["status"], candidate_native=report["candidate_native"],
                          compared_files=len(equal)), sort_keys=True))


def custody(baseline, upstream, root):
    root.mkdir(parents=True, exist_ok=True)
    output = root / "custody"
    output.mkdir(exist_ok=False)
    blobs = output / "complete-inputs"
    blobs.mkdir()
    wanted = {}
    source_report = root / "source/result.json"
    if source_report.exists():
        admitted = C.parse(C.read(source_report)[0])
        for row in admitted["complete_fixed_inputs"].values():
            wanted[row["path"]] = dict(**row["identity"], mode=stat.S_IMODE(row["physical"]["st_mode"]))
    reports = []
    for label in ("toolchain", "old", "cold-a", "cold-b"):
        path = root / label / "build.json"
        if path.exists():
            raw, _ = C.read(path)
            report = C.parse(raw)
            reports.append(dict(path=str(path), identity=C.identity(raw), status=report.get("status")))
            for name, fact in report.get("inputs", {}).items():
                pin = dict(bytes=fact["bytes"], sha256=fact["sha256"], mode=fact["mode"])
                C.need(name not in wanted or wanted[name] == pin, "one original input identity across all phases")
                wanted[name] = pin
    rows = []
    for name, pin in sorted(wanted.items()):
        raw, physical = C.read(name)
        C.need(C.identity(raw) == {k: pin[k] for k in ("bytes", "sha256")}
               and stat.S_IMODE(physical["st_mode"]) == pin["mode"],
               "complete original bound input custody; never substitute a reconstructed physical record")
        destination = blobs / (pin["sha256"] + ".bin")
        if destination.exists():
            C.need(C.read(destination)[0] == raw, "duplicate complete content snapshot")
        else:
            with destination.open("xb") as stream:
                stream.write(raw)
            destination.chmod(0o400)
        rows.append(dict(original_path=name, original_pin=pin, original_current_physical=physical,
                         snapshot=destination.relative_to(root).as_posix(), complete_bytes_equal=True))
    C.save(output / "result.json",
           dict(schema="heptatorch.streamed-linker.complete-actual-input-custody.v1",
                status="PASS_COMPLETE_AVAILABLE_INPUT_CUSTODY", complete_observed_build_reports=reports,
                complete_inputs=rows, snapshots_are_new_physical_files=True,
                native_gate_outcomes_unchanged=True, qualification="TRANSPORT_ONLY"))


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--phase", choices=("source", "toolchain", "old", "cold-a", "cold-b",
                                      "compare", "behavior", "custody"), required=True)
    for name in ("baseline", "upstream", "root"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    C.environment()
    baseline, upstream = a.baseline.resolve(strict=True), a.upstream.resolve(strict=True)
    root = a.root.absolute()
    try:
        if a.phase == "source":
            source(baseline, upstream, root)
        elif a.phase == "custody":
            custody(baseline, upstream, root)
        else:
            source_record = C.parse(C.read(root / "source/result.json")[0])
            C.need(source_record["status"] == "PASS_COMPLETE_FIXED_SOURCE_ADMISSION"
                   and C.verify(baseline, upstream) == source_record["complete_fixed_inputs"],
                   "same immutable producer workspace and complete original input physical records")
            stack = root / "toolchain/hepta-stack-budget"
            if a.phase == "toolchain":
                C.supervise(baseline, "toolchain", C.python(
                    baseline / "tools/current_runtime/rankn_toolchain/bootstrap.py",
                    "--upstream", upstream, "--output", root / "toolchain", "--phase-timeout", "600"), root)
            elif a.phase == "old":
                C.supervise(baseline, "old", C.python(
                    baseline / "tools/current_runtime/linker_image16_v1/build.py",
                    "--upstream", upstream, "--stack-build", stack, "--output", root / "old"), root)
            elif a.phase in ("cold-a", "cold-b"):
                C.supervise(baseline, a.phase, C.python(
                    HERE / "build.py", "--baseline", baseline, "--upstream", upstream,
                    "--stack-build", stack, "--output", root / a.phase), root)
            elif a.phase == "compare":
                compare(baseline, upstream, root)
            elif a.phase == "behavior":
                C.supervise(baseline, "behavior", C.python(
                    HERE / "behavior.py", "--baseline", baseline, "--upstream", upstream, "--root", root), root)
    except BaseException:
        if root.is_dir():
            C.save(root / (a.phase + "-failure.json"),
                   dict(phase=a.phase, status="FAIL_OR_INCOMPLETE", error=traceback.format_exc(),
                        earlier_evidence_unchanged=True))
        raise


if __name__ == "__main__":
    main()
