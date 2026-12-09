"""Execution-chain, cold-build and complete captured-stream verification."""
import hashlib
import json
from pathlib import Path
import struct
import types
from common import need, sha, load, relative
from owner_replay import QUALIFIER_PIN

REQUIRED = {
    "half-scalar", "half-sign", "half-transpose", "reciprocal-seed-layouts",
    "half-view-arithmetic", "square", "leaky-relu-f32", "retain", "half-exp",
    "half-square", "reciprocal-autograd", "direct-half-view", "seed_layouts",
    "empty-f32-view", "half-sqrt", "half-view-abs", "half-view-sqrt", "qualify",
    "half-rank2", "half-sigmoid", "square-seed-layouts", "half-view-unary",
    "half-rounding", "mixed", "half-log", "half-tanh", "clamp-activations-f32",
    "parameterized-hardtanh-f32", "reciprocal-strided", "half-reciprocal", "unary",
    "parameterized-leaky-relu-f32"}
CENSUS = {
    "half-scalar":4422, "unary":970, "half-rank2":394, "half-transpose":36,
    "square":194, "square-seed-layouts":28, "reciprocal-autograd":390,
    "reciprocal-strided":194, "reciprocal-seed-layouts":16, "half-rounding":1524,
    "half-sign":302, "half-square":4604, "half-reciprocal":4604, "half-sqrt":4604,
    "empty-f32-view":2130, "direct-half-view":1843, "half-view-arithmetic":844,
    "half-view-unary":2184, "half-view-sqrt":422, "half-view-abs":336,
    "half-sigmoid":916, "half-tanh":1120, "half-exp":871, "half-log":844,
    "leaky-relu-f32":2220, "clamp-activations-f32":852,
    "parameterized-hardtanh-f32":3160, "parameterized-leaky-relu-f32":9672}
CHAINS = (("inherited19",19),("inherited27",27),("inherited29",29),
          ("inherited30",30),("inherited31",31),("run",32))
SUPPLEMENTAL = {
    "parameterized-leaky-broadcast-phase":(216,"PASS"),
    "strided-view-grad-accumulation":(582,"PASS"),
    "half-view-owner-geometry":(140,"PASS_HALF_VIEW_OWNER_FIX_ONLY")}


def input_pins(value, reader):
    """Bind actual absolute input identities; never substitute manifest claims."""
    seen = set()
    for key in ("source_inputs", "input_pins", "inputs"):
        records = value.get(key)
        if records is None or (key == "inputs" and isinstance(records, list)):
            continue
        need(isinstance(records, dict), "explicit input mapping: " + key)
        for spelling, record in records.items():
            need(isinstance(spelling, str) and Path(spelling).is_absolute(),
                 "actual absolute input path")
            if isinstance(record, str):
                reader.digest(spelling, record)
            else:
                need(isinstance(record, dict) and {"bytes", "sha256"} <= record.keys(),
                     "complete recorded file identity")
                reader.digest(spelling, record["sha256"], record["bytes"], record.get("mode"))
            seen.add(spelling)
    return seen


def child_path(root, row, reader):
    if "report" in row:
        path = Path(row["report"])
        need(path.is_absolute() and path.is_relative_to(root), "child report in this execution")
        reader.digest(path, row["report_sha256"])
        return path
    name = row.get("suite", row.get("name"))
    relative(name)
    candidates = [base / filename for base in (root / name, root / "observers" / name)
                  for filename in ("report.json", "result.json", "qualification.json")]
    found = []
    for path in candidates:
        if path.is_file() and reader.digest(path)["sha256"] == row["report_sha256"]:
            found.append(path)
    need(len(found) == 1, "one exact named child report: " + name)
    return found[0]



def child_source_sha256(child):
    # The unchanged retained-gradient observer stores its admission proof under
    # source, unlike the other original child schemas. Admit that exact schema,
    # retaining the same final-source equality and complete inverse proof.
    if child.get("schema") == "heptatorch.rounding-autograd-retained.v1":
        proof = child["source"]
        need(proof["schema"] == "heptatorch.parameterized-leaky-relu-integration-source.v1"
             and proof["functions"] == 933
             and proof["whole_source_inverse_verified"] is True
             and proof["complete_source_inverse_chain_verified"] is True,
             "original retained-gradient nested final-source admission")
        return proof["source_sha256"]
    return child["source_sha256"]


def chains(root, reader, run_sha, source_sha, native_sha):
    values, bound_inputs, children, summaries = {}, set(), {}, []
    previous = None
    for name, count in CHAINS:
        path = root / (name + ".json")
        value = reader.json(path, run_sha if name == "run" else None)
        need(value["status"] == "SCOPED_PASS" and value["functions"] == 933
             and value["source_sha256"] == source_sha and value["native_sha256"] == native_sha
             and value["all_suites_same_image"] is True
             and value["inputs_unchanged"] is True
             and value["canonical_credit"] is False and value["full_pytorch_rewrite_complete"] is False,
             "completed shared-image scoped coordinator: " + name)
        need(len(value["suites"]) == len({row["suite"] for row in value["suites"]}) == count,
             "complete distinct suite census: " + name)
        if previous is not None:
            prior_name, prior = previous
            need(value[prior_name + "_report_sha256"] == sha(reader.bind(root / (prior_name + ".json")))
                 and value["suites"][:len(prior["suites"])] == prior["suites"],
                 "whole original inherited report and suite prefix preserved")
        for row in value["suites"]:
            need(row["status"] in ("PASS", "SCOPED_PASS") and row["source_sha256"] == source_sha
                 and row["native_sha256"] == native_sha, "same exact final image for every suite")
            if row["suite"] in CENSUS:
                need(row["cases"] == CENSUS[row["suite"]], "unchanged declared suite denominator")
            if row["suite"] not in children:
                report_path = child_path(root, row, reader)
                child = reader.json(report_path, row["report_sha256"])
                need(child["status"] in ("PASS", "SCOPED_PASS")
                     and child_source_sha256(child) == source_sha and child["native_sha256"] == native_sha,
                     "actual child report binds same successful source/image")
                if row.get("cases") is not None:
                    actual = child.get("case_count", child.get("autograd_cases", child.get("cases")))
                    if isinstance(actual, (list,dict)):
                        actual = len(actual)
                    need(actual == row["cases"], "child case census equals complete coordinator entry")
                    if row["suite"] in ("half-square", "half-reciprocal", "half-sqrt"):
                        need(len(child["cases"]) == child["owner_case_count"] == 374
                             and len(child["scalar_tail_cases"]) == child["scalar_tail_case_count"] == 4230
                             and child["case_count"] == child["owner_case_count"] + child["scalar_tail_case_count"],
                             "complete owner plus scalar-tail case decomposition")
                bound_inputs |= input_pins(child, reader)
                children[row["suite"]] = dict(path=report_path, report=child)
        bound_inputs |= input_pins(value, reader)
        values[name] = value
        summaries.append(dict(name=name, suites=count, sha256=sha(reader.bind(path))))
        previous = name, value
    run = values["run"]
    need({r["suite"] for r in run["suites"]} == REQUIRED, "all and only the32 frozen matrices")
    need(run["full_candidate_qualified"] is run["all_additional_qualifications_same_image"]
         is run["two_cold_builds_identical"] is True and run["units"] == 17 and run["phase"] == "complete",
         "complete exact shared final933 qualification")
    extra = run["additional_qualifications"]
    need(len(extra) == 3 and {r["name"] for r in extra} == set(SUPPLEMENTAL),
         "all three mandatory supplemental gates")
    for row in extra:
        count, status = SUPPLEMENTAL[row["name"]]
        need(row["cases"] == count and row["status"] == status
             and row["source_sha256"] == source_sha and row["native_sha256"] == native_sha
             and row["standard_component_cases_replaced"] is False,
             "supplemental gate scope and same exact image")
        path = child_path(root, row, reader)
        child = reader.json(path, row["report_sha256"])
        need(child["source_sha256"] == source_sha and child["native_sha256"] == native_sha,
             "actual supplemental report source/image")
        bound_inputs |= input_pins(child, reader)
        children[row["name"]] = dict(path=path, report=child)
    if "oracle_preflight_sha256" in values["inherited27"]:
        reader.digest(root / "oracle-preflight.json", values["inherited27"]["oracle_preflight_sha256"])
    return values, children, summaries, bound_inputs


def process_logs(root, values, reader):
    declared = {}
    original19 = values["inherited19"]["suites"]
    need(len(original19) == 19
         and all("process" in row and row["process"]["name"] == "observe-" + row["suite"]
                 for row in original19),
         "all19 original observer receipts are embedded in their suite entries")
    for report in values.values():
        embedded = [row["process"] for row in report["suites"] if "process" in row]
        embedded += [row["process"] for row in report.get("additional_qualifications", [])
                     if "process" in row]
        for row in report.get("processes", []) + report.get("stages", []) + embedded:
            name = row["name"]
            need(name not in declared or declared[name] == row, "consistent repeated process receipt")
            declared[name] = row
    need(len(declared) == 64, "complete64 original coordinator processes")
    actual = {p.name[:-len(".process.json")]:p for p in (root / "logs").glob("*.process.json")}
    need(actual.keys() == declared.keys(), "all and only complete recorded coordinator processes")
    result = []
    for name in sorted(actual):
        relative(name)
        value = reader.json(actual[name])
        need(value == declared[name], "original process row equals complete physical receipt")
        need(value["exit_code"] == 0 and value["timed_out"] is False
             and value["stdout_EOF"] is value["stderr_EOF"] is True,
             "every coordinator process exited zero with both complete streams")
        out = reader.digest(root / "logs" / (name + ".stdout"), value["stdout_sha256"])
        err = reader.digest(root / "logs" / (name + ".stderr"), value["stderr_sha256"])
        result.append(dict(name=name, exit_code=0, stdout_EOF=True, stderr_EOF=True,
                           stdout=out, stderr=err, process_sha256=sha(reader.bind(actual[name]))))
    for name in ("observe-parameterized-leaky-relu-f32", "observe-parameterized-leaky-broadcast-phase",
                 "observe-strided-view-grad-accumulation", "observe-half-view-owner-geometry"):
        need(declared[name]["oracle_lock_used"] is True, "same shared outer reference lock for each new gate")
    need(declared["observe-parameterized-leaky-relu-f32"]["timeout_seconds"] == 3600,
         "unchanged complete9672 stage budget")
    return result


def cold_builds(repository, root, output, reader, source_sha, native_sha):
    """Invoke unchanged pinned admission logic with its exact documented overlay."""
    qualifier = load(repository / "tools/current_runtime/half_view_owner_audit/geometry_v2/qualify.py",
                     "readback_original_cold_build_admission", reader, QUALIFIER_PIN)
    built, summaries = [], []
    for name in ("first", "second"):
        directory = root / name / "native"
        build_sha = reader.digest(directory / "build.json")["sha256"]
        args = types.SimpleNamespace(build_directory=directory, expected_build_sha256=build_sha,
            source_root=None, expected_source_sha256=source_sha, expected_native_sha256=native_sha)
        derived = output / (name + "-cold-build-admission")
        derived.mkdir()
        _, value = qualifier.readers(reader, derived, args)
        need(value["status"] == "PASS_NATIVE_BUILD_ONLY" and value["functions"] == 933
             and len(value["units"]) == 17 and len(value["processes"]) == 18
             and value["objects_reused"] is False and value["all_inputs_unchanged"] is True,
             "two complete genuinely cold17-object builds")
        input_pins(value, reader)
        built.append(value)
        summaries.append(dict(build_sha256=build_sha, source_sha256=value["source_sha256"],
            native_sha256=value["native_sha256"], compiler_sha256=value["compiler_sha256"],
            linker_sha256=value["linker_sha256"], units=value["units"],
            complete_original_admission_repeated=True, native_executed_by_readback=False,
            compiler_executed_by_readback=False))
    need(built[0]["units"] == built[1]["units"]
         and built[0]["source_sha256"] == built[1]["source_sha256"] == source_sha
         and built[0]["native_sha256"] == built[1]["native_sha256"] == native_sha,
         "all17 source/object identities and ELF identical across both cold builds")
    return built, summaries


def captured_stream(directory, reader, allowed_images):
    """Complete physical envelopes even where original malformed inputs are intentional."""
    value = reader.json(directory / "transport.json")
    need(type(value["pid"]) is int and value["pid"] > 0 and value["exit_code"] == 0
         and value["responses_before_stdin_eof"] is True
         and value["frames"] == len(value["rows"]), "complete original native process capture")
    need(value["executable_sha256"] in allowed_images, "captured image has an actual bound executable")
    streams, snapshots, hashes, sizes = [], [], [hashlib.sha256(),hashlib.sha256()], [0,0]
    for name in ("requests.frames.bin", "responses.frames.bin"):
        path, info = reader.checked(directory / name)
        streams.append(path.open("rb"))
        snapshots.append((path,info))
    try:
        for number, row in enumerate(value["rows"], 1):
            lengths = []
            for i, magic in enumerate((b"HTOWNR01",b"HTOWNS01")):
                header = streams[i].read(16)
                need(len(header) == 16 and header[:8] == magic, "complete exact native envelope")
                amount = struct.unpack_from("<Q",header,8)[0]
                need(32 <= amount <= 1 << 20, "complete bounded native envelope body")
                raw = streams[i].read(amount)
                need(len(raw) == amount, "no truncated native frame")
                hashes[i].update(header); hashes[i].update(raw)
                sizes[i] += 16 + amount
                lengths.append(amount)
            need(row == dict(frame=number,pid=value["pid"],response_bytes=lengths[1],stdin_open=True),
                 "every captured frame retains exact process ordering and response extent")
        for stream in streams:
            need(stream.read(1) == b"", "both native capture streams reach exact EOF")
    finally:
        for stream in streams:
            stream.close()
    for i, (path, before) in enumerate(snapshots):
        reader.remember(path,before,hashes[i].hexdigest(),sizes[i])
    finish_path = directory.parent / "finish.json" if directory.name == "raw" else directory / "finish.json"
    finish = None
    if finish_path.exists():
        finish = reader.json(finish_path)
        need(finish["exit_code"] == 0 and finish["stdout_EOF"] is finish["stderr_EOF"] is True
             and finish["forced_cleanup"] is False and finish["frames"] == value["frames"]
             and finish["executable_sha256"] == value["executable_sha256"],
             "retained original native dual-EOF finish record")
    return dict(path=str(directory), pid=value["pid"], frames=value["frames"],
        native_sha256=value["executable_sha256"], requests_bytes=sizes[0],responses_bytes=sizes[1],
        requests_sha256=hashes[0].hexdigest(),responses_sha256=hashes[1].hexdigest(),
        complete_captured_stream_EOF=True, original_exit_code=0,
        original_explicit_dual_EOF_receipt_present=finish is not None)


def all_captured_streams(root, reader, bound_inputs, native_sha):
    images = {native_sha:[]}
    build_paths = set(root.rglob("build.json"))
    for spelling in bound_inputs:
        if Path(spelling).name == "build.json":
            build_paths.add(Path(spelling))
    # Include explicitly named predecessor executable arguments in coordinator logs.
    executables = set()
    for path in (root / "logs").glob("*.process.json"):
        argv = reader.json(path)["argv"]
        for at, spelling in enumerate(argv):
            if at and argv[at - 1] in ("--parent", "--native") and Path(spelling).is_file():
                executables.add(Path(spelling))
            if at and argv[at - 1] in ("--parent-build", "--predecessor-build"):
                build_paths.add(Path(spelling) / "build.json")
    for path in sorted(build_paths):
        value = reader.json(path)
        if value.get("schema") != "heptatorch.complete-runtime-build.v1":
            continue
        executable = path.parent / value["native_basename"]
        reader.digest(executable,value["native_sha256"],value["native_bytes"])
        images.setdefault(value["native_sha256"],[]).append(str(executable))
        executables.add(executable)
    for path in sorted(executables):
        digest = reader.digest(path)["sha256"]
        if str(path) not in images.setdefault(digest,[]):
            images[digest].append(str(path))
    rows = [captured_stream(path.parent,reader,images) for path in sorted(root.rglob("transport.json"))]
    expected = {Path(row["path"]) / name for row in rows
                for name in ("requests.frames.bin","responses.frames.bin")}
    actual = set(root.rglob("requests.frames.bin")) | set(root.rglob("responses.frames.bin"))
    need(expected == actual, "no unregistered or missing completed native frame stream")
    return rows, images
