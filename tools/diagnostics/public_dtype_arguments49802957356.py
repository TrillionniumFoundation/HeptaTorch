#!/usr/bin/env python3
"""Read every byte of the fixed failed dtype artifact and compare all saved rows.

No retained code, shared library, compiler, callback producer, or Torch process is
executed. Only fixed current repository pure-reader functions consume saved data.
Diagnostic completion never changes the failed original numerical verdict.
"""
import argparse
import ast
import gzip
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import re
import stat
import struct
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[2]
ARTIFACT = dict(id=17001639483, bytes=499786132,
    sha256="c1b9af1390e59e0202d41dac7af343efbf5ac55c52fc3d2d6395f4bad642d511",
    run_id=49802957356, job_id=153439592269,
    head_sha="99677d82d8449dd1358047b45ed75cc9a005706f",
    name="hia-public-dtype-arguments-49802957356-1")
ORIGINAL_REFERENCE = dict(id=16973302069, bytes=468822207,
    sha256="09bcc3ba73a47434784130d48d1732ff9992569fab88b6ea505237a8be74ee17",
    run_id=49742353136, job_id=153233777252,
    head_sha="d982558cb32dcbcfa798c309dfb609915857b70a")
APP = "runner-temp/hia-public-dtype-arguments/application/"
REF = "runner-temp/hia-public-dtype-sysv/original-reference/"
OBSERVED = "runner-temp/hia-public-dtype-reference/evidence/dtype-observation/observed/"
SOURCE_PINS = json.loads(r'''{"tests/typed_triangle_int32_binary_family_v1/transport.py":{"bytes":24508,"sha256":"77fb3b15477234f8d15a0cbbfda03fb6ff37c06ef72c5501aaa0b42cf0762421"},"tests/public_dtype_sysv_v1/reference.py":{"bytes":25160,"sha256":"32dfe59f514d14982ba6b73a1d66edbfc2b8db86e5015b8f6d05aa26164712c5"},"tests/public_dtype_sysv_v1/readback.py":{"bytes":20103,"sha256":"fa3a54344c90cc0c90cb3d4662b4cf86ecdf8876bfd96855b47e9fd36aea4b55"},"tests/public_dtype_sysv_v1/cases.py":{"bytes":3968,"sha256":"98ce32bc73e77c9e62b7ba3f8f0c2bb9e242ef4059834b8b25ffb209114fbc1f"},"tests/public_dtype_arguments_v1/compare.py":{"bytes":18362,"sha256":"efe4bffae793222ed3d9ea563b2075a9472c0e9c556bd016d8659628a87653aa"},"tests/public_dtype_arguments_v1/cases.py":{"bytes":16292,"sha256":"790abf6ced487e1231c43e82d851933da5d86a3f3c44b8d3673bd3ffdccdc0d7"},"tests/public_dtype_arguments_v1/capture.py":{"bytes":13960,"sha256":"df7df6e5b358c2f16e3ea621624e6b3a1abbb9401c43aa4a76a3568b7ceffef3"},"tests/public_dtype_arguments_v1/host_adapter.py":{"bytes":7926,"sha256":"64acf702ef73dd4d81ecde7bba9c43529f47f3b6547cdc88954933aa7d83729f"},"tests/public_dtype_reference_v1/cases.py":{"bytes":20424,"sha256":"b0ef84cc68f1a32cdf3cdb70f81759591d931d8d6195718f22aa3c70dc83bf40"},"tests/public_dtype_reference_v1/observe.py":{"bytes":25915,"sha256":"40b20cfee741cedff1e1dff71972892e7e0d217ebac302ea61ab4ce07dd5656b"},"tools/current_runtime/public_dtype_argument_runtime_v1/build.py":{"bytes":24624,"sha256":"c9a3ad10e239b60a7b4e4585b6ff245520aaf1be0aaecf66fc5f198f0eef5545"},"tools/current_runtime/public_dtype_rules_v1/domain.json":{"bytes":11537,"sha256":"3de92979559283c0b6ff2add04ea89f61263137477c667ccd89ebeb38bcd76e1"},"tools/public_dtype_bridge_v1/bridge.py":{"bytes":17075,"sha256":"2f6e966445edc2d9e94c61116b151d345c411b9c5754da2fb41106d707bb5920"},"tools/public_dtype_bridge_v1/call_adapter.c":{"bytes":4818,"sha256":"11fc326e8bdfa5531109a16963a8a5aec185877e77fcab0d348c7198d506c8fe"},".github/workflows/hia-public-dtype-arguments.yml":{"bytes":29843,"sha256":"76efbd28bb88fc0c6c3aa42bb3438a7a246b8bac888f3126fa0bb262c985cc8f"}}''')
DERIVATIONS = json.loads(r'''[{"path":"tests/public_dtype_sysv_v1/reference.py","original":{"bytes":25160,"sha256":"32dfe59f514d14982ba6b73a1d66edbfc2b8db86e5015b8f6d05aa26164712c5"},"edits":[{"before":"ARTIFACT = dict(id=16973302069, bytes=468822207,\n    sha256=\"09bcc3ba73a47434784130d48d1732ff9992569fab88b6ea505237a8be74ee17\",\n    run_id=49742353136, job_id=153233777252,\n    head_sha=\"d982558cb32dcbcfa798c309dfb609915857b70a\")\n","after":"ARTIFACT = dict(id=17001639483, bytes=499786132,\n    sha256=\"c1b9af1390e59e0202d41dac7af343efbf5ac55c52fc3d2d6395f4bad642d511\",\n    run_id=49802957356, job_id=153439592269,\n    head_sha=\"99677d82d8449dd1358047b45ed75cc9a005706f\")\n","count":1}],"current":{"bytes":25160,"sha256":"08323a54bc8ab9df86444457422c6aeb314368657f3794eb12f342b6d398aecf"},"scope":"Only the fixed download artifact identity changes. Complete download function and every source byte outside this constant remain identical; only download() is invoked."},{"path":"tests/typed_triangle_int32_binary_family_v1/transport.py","original":{"bytes":24508,"sha256":"77fb3b15477234f8d15a0cbbfda03fb6ff37c06ef72c5501aaa0b42cf0762421"},"edits":[{"before":"    need(set(roots) == {\"workspace\", \"runner-temp\"}, \"both complete original absolute roots\")\n    expected = {\"workspace\": os.environ[\"GITHUB_WORKSPACE\"], \"runner-temp\": os.environ[\"RUNNER_TEMP\"]}\n    for label, value in roots.items():\n        path = Path(value)\n        need(path.is_absolute() and str(path.resolve(strict=True)) == value\n             and path.is_dir() and str(Path(expected[label]).resolve(strict=True)) == value,\n             \"preserve the exact original absolute root: \" + label)\n","after":"    expected = {\"workspace\": os.environ[\"GITHUB_WORKSPACE\"],\n                \"runner-temp\": os.environ[\"RUNNER_TEMP\"],\n                \"upstream\": str(Path(os.environ[\"GITHUB_WORKSPACE\"]) / \"upstream\")}\n    need(roots == expected and all(Path(value).is_absolute() and str(Path(value)) == value\n                                  for value in roots.values()),\n         \"exact archived three-root provenance; no archive source directory is executed or restored\")\n","count":1}],"current":{"bytes":24468,"sha256":"93f58b20a130c935667037dc90aa0823c5bb7e275ce62c3c446751689227e926"},"scope":"Only the complete exact three-root metadata assertion is adapted to this prior failed artifact. Complete all-member byte/mode/link/TAR parsers are identical; no restoration function is invoked."}]''')
SOURCE_BYTES = {}
SOURCE_DERIVATIONS = {}


def need(ok, reason):
    if not ok:
        raise ValueError("saved dtype mismatch diagnostic: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def dump(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        stream.write(canonical(value) + "\n")


def fixed_sources():
    result = {}
    for relative, expected in SOURCE_PINS.items():
        path = ROOT / relative
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode), "ordinary fixed current source: " + relative)
        raw = path.read_bytes()
        need(identity(raw) == expected and path.read_bytes() == raw,
             "entire fixed current reader source identity: " + relative)
        if relative.endswith(".py"):
            ast.parse(raw, filename=str(path))
        if relative in SOURCE_BYTES:
            need(SOURCE_BYTES[relative] == raw, "all current pure reader source bytes unchanged")
        SOURCE_BYTES[relative] = raw
        result[relative] = dict(**expected, mode=format(stat.S_IMODE(before.st_mode), "04o"))
    return result


def module(relative, name, derived=False):
    raw = SOURCE_BYTES[relative]
    source = raw
    if derived:
        rows = [row for row in DERIVATIONS if row["path"] == relative]
        need(len(rows) == 1 and identity(raw) == rows[0]["original"],
             "complete fixed original helper before its one explicit receiving edit")
        row, positions = rows[0], []
        for edit in row["edits"]:
            old, new = edit["before"].encode(), edit["after"].encode()
            need(edit["count"] == 1 and source.count(old) == 1,
                 "one exact complete original helper scope replacement")
            at = source.index(old)
            positions.append(at)
            source = source[:at] + new + source[at + len(old):]
        need(identity(source) == row["current"], "whole receiving helper identity")
        reverse = source
        for edit, at in reversed(list(zip(row["edits"], positions))):
            old, new = edit["before"].encode(), edit["after"].encode()
            need(reverse[at:at + len(new)] == new, "whole positioned original helper inverse")
            reverse = reverse[:at] + old + reverse[at + len(new):]
        need(reverse == raw, "every byte of the original helper restored")
        SOURCE_DERIVATIONS[relative] = dict(row, complete_inverse=True, positions=positions)
    path = ROOT / relative
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(source, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(path.read_bytes() == raw, "loading a fixed current module never alters its source")
    return value


def verify_metadata(value, expected):
    need(value["id"] == expected["id"] and value["size_in_bytes"] == expected["bytes"]
         and value["digest"] == "sha256:" + expected["sha256"] and value["expired"] is False
         and value["workflow_run"]["id"] == expected["run_id"]
         and value["workflow_run"]["head_sha"] == expected["head_sha"],
         "exact complete official metadata for the fixed prior artifact")
    if "name" in expected:
        need(value["name"] == expected["name"], "exact failed producer artifact name")


def complete_archive(zip_path, metadata_path, expected, output, helper, selector, tar_sha=None):
    """All ZIP bytes; all TAR headers/modes/data/links/padding; then selected DATA."""
    need(not output.exists(), "fresh complete archive diagnostic directory")
    output.mkdir(parents=True)
    original_zip = helper.digest_file(zip_path)
    need(original_zip == {key: expected[key] for key in ("bytes", "sha256")},
         "entire original downloaded or nested ZIP identity")
    metadata_raw = metadata_path.read_bytes()
    metadata = json.loads(metadata_raw)
    verify_metadata(metadata, expected)
    payloads, inventory = {}, {}
    with zipfile.ZipFile(zip_path, "r") as bundle:
        infos = bundle.infolist()
        need(len(infos) == 3 and {row.filename for row in infos} ==
             {"native-evidence.tar", "manifest.json", "SHA256SUMS"},
             "complete original ZIP triplet without duplicate or omitted members")
        for info in infos:
            helper.normalized(info.filename)
            mode = (info.external_attr >> 16) & 0xffff
            need(not info.is_dir() and not stat.S_ISLNK(mode) and not info.flag_bits & 1,
                 "ordinary unencrypted complete ZIP member")
            bound = 64 << 30 if info.filename == "native-evidence.tar" else 256 << 20
            need(0 < info.file_size <= bound, "complete bounded original ZIP entry")
            inventory[info.filename] = dict(bytes=info.file_size,
                compressed_bytes=info.compress_size, CRC=info.CRC, mode=mode)
            if info.filename != "native-evidence.tar":
                with bundle.open(info) as stream:
                    raw = stream.read(bound + 1)
                    need(len(raw) == info.file_size and stream.read(1) == b"",
                         "all metadata bytes and ZIP CRC consumed through EOF")
                payloads[info.filename] = raw
                inventory[info.filename]["sha256"] = identity(raw)["sha256"]
        manifest_raw = payloads["manifest.json"]
        manifest = json.loads(manifest_raw)
        need(manifest["archive"]["path"] == "native-evidence.tar"
             and manifest["archive"]["size"] == inventory["native-evidence.tar"]["bytes"],
             "whole original TAR extent agrees with ZIP directory")
        if tar_sha is not None:
            need(manifest["archive"]["sha256"] == tar_sha, "exact officially retained failed TAR digest")
        need(payloads["SHA256SUMS"] == (manifest["archive"]["sha256"] + "  native-evidence.tar\n"
             + identity(manifest_raw)["sha256"] + "  manifest.json\n").encode("ascii"),
             "whole original manifest and TAR checksum list")
        roots, members = helper.roots_and_members(manifest, "join-pure-readback")
        whole = helper.parse_tar(bundle, manifest, members)
        requested = selector(members)
        selected = helper.select(bundle, manifest, members, output, requested)
        need(whole == dict(bytes=manifest["archive"]["size"], sha256=manifest["archive"]["sha256"]),
             "both complete archive passes retain the exact original TAR")
    need(helper.digest_file(zip_path) == original_zip and metadata_path.read_bytes() == metadata_raw,
         "entire ZIP and official metadata remain unchanged after both full passes")
    for name, row in selected.items():
        need(helper.digest_file(Path(row["path"])) == {key: row[key] for key in ("bytes", "sha256")}
             and row["original_mode"] == int(members[name]["mode"], 8),
             "every selected complete data file reread with its original archive mode recorded")
    for name, raw in payloads.items():
        (output / name).write_bytes(raw)
    (output / "official-artifact.json").write_bytes(metadata_raw)
    report = dict(schema="heptatorch.public-dtype.failed-artifact.data-inspection.v1",
        status="PASS_COMPLETE_ORIGINAL_ARTIFACT_BYTES_ONLY", artifact=expected,
        complete_zip=original_zip, complete_tar=whole, complete_manifest=identity(manifest_raw),
        official_metadata=identity(metadata_raw), complete_zip_members=inventory,
        complete_member_count=len(members), complete_original_member_inventory=members,
        original_source_roots=roots, original_requested_inputs=manifest["requested_inputs"],
        original_missing_inputs=manifest["missing_inputs"], selected=selected,
        every_original_member_bytes_modes_and_links_verified=True,
        all_header_padding_and_trailing_TAR_bytes_verified=True,
        original_physical_inodes_not_relabelled=True, source_or_native_restoration=False,
        archived_code_executed=False, native_executed=False, actual_Torch_executed=False)
    dump(output / "archive-report.json", report)
    return report


def outer_selection(members):
    requested = {
        APP + "report.json", APP + "actual-reference-rows.json",
        APP + "actual-primary-rows.json", APP + "requests.json", APP + "requests.raw",
        APP + "parent-before.json", REF + "artifact.zip", REF + "artifact-metadata.json",
        REF + "capture.json", REF + "arguments-fixture-before-original-pure.json",
    }
    requested.update("workspace/" + relative for relative in SOURCE_PINS
                     if relative != "tests/typed_triangle_int32_binary_family_v1/transport.py")
    found = []
    for cold in ("first", "second"):
        prefix = APP + cold + "/"
        if prefix + "bridge/report.json" not in members:
            continue
        found.append(cold)
        requested.add(prefix + "libheptatorch_dtype_arguments.so")
        for name, row in members.items():
            if row["kind"] == "file" and (
                    name.startswith(prefix + "bridge/") or name.startswith(prefix + "bridge-process/")
                    or name.startswith(prefix + "call-adapter/")):
                requested.add(name)
    need(found, "at least one actual completed bridge population retained by the failed producer")
    need(requested <= set(members), "all exact original reference/source/bridge files are present")
    return sorted(requested)


def nested_selection(members):
    required = {OBSERVED + name for name in (
        "observations.json", "observations.jsonl", "dtype-census-before.json",
        "dtype-census-after.json", "report.json")}
    required |= {"workspace/" + name for name in (
        "tests/public_dtype_reference_v1/cases.py", "tests/public_dtype_reference_v1/observe.py",
        "tools/current_runtime/public_dtype_rules_v1/domain.json")}
    need(required <= set(members), "all complete original independent actual observation files")
    return sorted(required)


def saved(archive, name):
    need(name in archive["selected"], "exact selected archived data path: " + name)
    row = archive["selected"][name]
    raw = Path(row["path"]).read_bytes()
    need(identity(raw) == {key: row[key] for key in ("bytes", "sha256")},
         "complete selected data identity: " + name)
    return raw


def saved_json(archive, name):
    return json.loads(saved(archive, name))


def archived_source_identity(archive, relative):
    name = "workspace/" + relative
    raw = saved(archive, name)
    need(raw == SOURCE_BYTES[relative], "complete fixed current source equals archived failure source: " + relative)
    return dict(archive_member=name, **identity(raw),
                original_mode=archive["selected"][name]["original_mode"],
                current_code_is_repository_source=True, archived_code_executed=False)


def functions(raw, names):
    text = raw.decode()
    lines = text.splitlines(keepends=True)
    definitions = {node.name: node for node in ast.parse(raw).body
                   if isinstance(node, (ast.FunctionDef, ast.ClassDef))}
    result = {}
    for name in names:
        need(name in definitions, "complete original pure definition: " + name)
        node = definitions[name]
        body = "".join(lines[node.lineno - 1:node.end_lineno]).encode()
        result[name] = identity(body)
    return result


def reference_data(outer, nested, original, scalar_reader):
    rows = saved_json(nested, OBSERVED + "observations.json")
    census = saved_json(nested, OBSERVED + "dtype-census-before.json")
    need(census == saved_json(nested, OBSERVED + "dtype-census-after.json"),
         "entire independent actual dtype census unchanged")
    durable = saved(nested, OBSERVED + "observations.jsonl")
    need(durable.endswith(b"\n") and [json.loads(line) for line in durable.splitlines()] == rows,
         "all original durable actual rows equal the complete final JSON population")
    population = original.validate_rows(rows, census)
    need(population["cases"] == 30186 and
         canonical(rows) == canonical(saved_json(outer, APP + "actual-reference-rows.json")),
         "every top-level reference is exactly its independent authenticated original actual row")
    observed = saved_json(nested, OBSERVED + "report.json")
    need(observed["observations"] == identity(saved(nested, OBSERVED + "observations.json"))
         and observed["population"] == population and observed["actual_torch_executed"] is True
         and observed["native_executed"] is False,
         "complete independent original observation identity and actual execution attribution")
    domain = json.loads(SOURCE_BYTES["tools/current_runtime/public_dtype_rules_v1/domain.json"])
    primary_rows, primary = [], {}
    for row in rows:
        recipe = row["recipe"]
        if recipe["kind"] != "pair" or recipe["form"] != "positional":
            continue
        if (recipe["left"] != "dtype:" + domain["types"][recipe["left_id"]]["primary"]
                or recipe["right"] != "dtype:" + domain["types"][recipe["right_id"]]["primary"]):
            continue
        key = (("can_cast", "promote_types").index(recipe["function"]),
               recipe["left_id"], recipe["right_id"])
        need(key not in primary, "unique original actual primary pair")
        primary[key] = scalar_reader.public_word(recipe, row["outcome"], domain)
        primary_rows.append(dict(actual_index=recipe["index"], request=list(key),
                                 packed=primary[key], complete_actual_row=row))
    need(len(primary_rows) == 4418
         and set(primary) == {(api, a, b) for api in range(2) for a in range(47) for b in range(47)}
         and canonical(primary_rows) == canonical(saved_json(outer, APP + "actual-primary-rows.json")),
         "all original4418 primary outcomes regenerated only by the unchanged actual-return parser")
    return rows, primary_rows, primary, dict(population=population,
        complete_actual_rows=identity(saved(nested, OBSERVED + "observations.json")),
        top_level_reference_copy=identity(saved(outer, APP + "actual-reference-rows.json")),
        complete_primary_copy=identity(saved(outer, APP + "actual-primary-rows.json")),
        original_observation_report=observed, actual_Torch_reexecuted=False)


def rejection(checks, label, function):
    try:
        value = function()
    except (ValueError, AssertionError) as error:
        checks.append(dict(predicate=label, exception_type=type(error).__name__, message=str(error)))
        return None
    return value


def trace_words(raw, first, after):
    need(type(first) is type(after) is int and 0 <= first <= after
         and after * 88 <= len(raw), "complete saved eleven-word interval")
    return [list(struct.unpack_from("<11Q", raw, cursor * 88)) for cursor in range(first, after)]


def bridge_rows(outer, cold, references, primary_rows, primary, original, cases, compare, capture, output):
    prefix = APP + cold + "/"
    report = saved_json(outer, prefix + "bridge/report.json")
    raw_rows = saved(outer, prefix + "bridge/rows.jsonl.gz")
    raw_trace = saved(outer, prefix + "bridge/native-calls.raw")
    library = saved(outer, prefix + "libheptatorch_dtype_arguments.so")
    original_directory = outer["original_source_roots"]["runner-temp"] + "/hia-public-dtype-arguments/application/" + cold
    source, inverse = capture.derive()
    need(report["schema"] == "heptatorch.public-dtype.arguments.bridge-observation.v1"
         and report["status"] == "OBSERVED_COMPLETE30186_PUBLIC_DTYPE_BRIDGE_CALLS_WITH_NATIVE_TRACE"
         and report["completed"] == 30186 and report["ordinary_before_after_calls"] == 60372
         and report["actual_Torch_executed"] is False and report["actual_native_executed"] is True
         and report["expected_values_loaded_by_candidate"] is False
         and report["all_complete_source_inputs_unchanged"] is True
         and report["public_API_qualified"] is False and report["production_registry_changed"] is False
         and compare.same(report["source_inverse"], inverse)
         and report["bridge_source"] == capture.BRIDGE_PIN
         and report["call_adapter_source"] == capture.CALL_ADAPTER_SOURCE_PIN
         and report["rows"] == identity(raw_rows) and report["trace"] == identity(raw_trace)
         and report["native_full_library"] == identity(library)
         and report["library"] == original_directory + "/libheptatorch_dtype_arguments.so"
         and report["complete_actual_rows"] == original_directory + "/bridge/rows.jsonl.gz"
         and report["native_trace"] == original_directory + "/bridge/native-calls.raw",
         "entire completed original capture identities, source inverse, data locations and honest scope")
    adapter = report["call_adapter_binary"]
    adapter_path = Path(adapter["path"])
    need(adapter_path.parent.as_posix() == original_directory + "/call-adapter",
         "original host adapter is within the exact completed cold directory")
    adapter_member = prefix + "call-adapter/" + adapter_path.name
    need(adapter == dict(path=str(adapter_path), **identity(saved(outer, adapter_member)))
         and report["call_adapter_load"] == dict(**adapter, API_version=1,
            calling_convention="METH_VARARGS|METH_KEYWORDS", documented_CPython_Limited_API=True,
            host_assisted_C_API_infrastructure=True, raw_call_objects_forwarded_positionally=True,
            native_dtype_decisions_in_adapter=False, pure_HIA_CPython_frontend_qualified=False),
         "whole original adapter bytes and unchanged exact ordinary host load receipt")
    labels = [name + ":" + label for name in ("can_cast", "promote_types")
              for label in ("raw-nonstring-objects", "empty-call-objects", "exception-identity")]
    need(report["call_adapter_controls"] == dict(controls=labels, native_dtype_calls=0,
            host_assisted_C_API_infrastructure=True, pure_HIA_CPython_frontend_qualified=False),
         "all six original transport controls remain separate from the native dtype denominator")
    expected_inputs = {
        str(ROOT / "tests/public_dtype_arguments_v1/capture.py"):
            "workspace/tests/public_dtype_arguments_v1/capture.py",
        str(ROOT / "tests/public_dtype_reference_v1/cases.py"):
            "workspace/tests/public_dtype_reference_v1/cases.py",
        str(ROOT / "tools/public_dtype_bridge_v1/bridge.py"):
            "workspace/tools/public_dtype_bridge_v1/bridge.py",
        str(ROOT / "tools/public_dtype_bridge_v1/call_adapter.c"):
            "workspace/tools/public_dtype_bridge_v1/call_adapter.c",
        str(adapter_path): adapter_member,
        report["library"]: prefix + "libheptatorch_dtype_arguments.so",
    }
    need(set(report["inputs"]) == set(expected_inputs) | {report["Python_executable"]},
         "exact seven original source/image/interpreter inputs; no candidate oracle input")
    for path, name in expected_inputs.items():
        need(report["inputs"][path] == identity(saved(outer, name)),
             "whole recorded original source or binary input agrees with all archived bytes")
    need(type(report["pid"]) is int and report["pid"] > 0
         and type(report["started_ns"]) is type(report["finished_ns"]) is int
         and report["finished_ns"] >= report["started_ns"]
         and report["argv"] == [str(ROOT / "tests/public_dtype_arguments_v1/capture.py"),
            "--library", report["library"], "--sha256", report["native_full_library"]["sha256"],
            "--call-adapter", str(adapter_path), "--call-adapter-sha256", adapter["sha256"],
            "--output", original_directory + "/bridge"],
         "complete original isolated bridge argv and ordered process lifetime")
    need(report["dtype_singletons"] == dict(objects=47,
            names=sorted(name for name, number in original.names()), aliases=10,
            complete_dtype_property_method_API_qualified=False),
         "original complete singleton and alias observation surface")
    expected_population = compare.population(references, primary_rows, cases)
    need(len(raw_trace) % 88 == 0, "all retained native calls have exact eleven-word framing")
    actual_call_count = len(raw_trace) // 88
    counter = [0] * 5
    for cursor in range(actual_call_count):
        values = struct.unpack_from("<11Q", raw_trace, cursor * 88)
        need(values[1] == cursor and values[2] < 5, "complete actual native trace index/export framing")
        counter[values[2]] += 1
    need(report["native_close"] == dict(actual_native_calls=actual_call_count,
        by_export=dict(zip(cases.SYMBOLS, counter)), library=report["library"],
        library_sha256=report["native_full_library"]["sha256"], trace=report["native_trace"],
        actual_dlopen_calls=1, actual_dlclose_calls=1, actual_dlsym_export_calls=5),
        "all actual trace words and complete original close census agree")
    mismatch_path = output / (cold + "-all-mismatches.jsonl")
    rows_path = output / (cold + "-all-row-comparisons.jsonl")
    mismatches, failures_by_predicate, allowed_modes, allowed_internal = [], {}, [], []
    cursor, index, planned_by_symbol, groups = 0, 0, [0] * 5, {}
    with mismatch_path.open("xb") as mismatch_stream, rows_path.open("xb") as row_stream:
        with gzip.GzipFile(fileobj=io.BytesIO(raw_rows), mode="rb") as stream:
            for line in stream:
                need(line.endswith(b"\n") and line.strip() and index < 30186,
                     "every complete ordered nonempty bridge row")
                actual, reference = json.loads(line), references[index]
                checks = []
                rejection(checks, "complete-row-field-set-and-execution-attribution",
                    lambda: compare.need(set(actual) == set(reference) | {"native_trace_extent"}
                        and actual["actual_torch_executed"] is False and actual["native_executed"] is True
                        and reference["actual_torch_executed"] is True and reference["native_executed"] is False,
                        "whole actual native and original Torch record fields remain distinctly attributed"))
                for field in ("recipe", "arguments", "dispatch_events", "plain_before", "plain_after"):
                    rejection(checks, field, lambda field=field: compare.need(
                        compare.same(actual[field], reference[field]),
                        "whole public observation field differs: " + str(index) + "/" + field))
                rejection(checks, "plain-before-after-restoration", lambda: compare.need(
                    compare.same(actual["plain_before"], actual["plain_after"]),
                    "entire actual ordinary public result restored after callbacks and errors"))
                rejection(checks, "original.validate_outcome", lambda: original.validate_outcome(actual["outcome"]))
                accepted = rejection(checks, "compare.outcome", lambda: compare.outcome(reference, actual, primary))
                if accepted is not None:
                    if accepted["mode_address"] is not None:
                        allowed_modes.append(dict(index=index, **accepted["mode_address"]))
                    if accepted["internal_diagnostic"] is not None:
                        allowed_internal.append(accepted["internal_diagnostic"])
                plan = compare.trace_plan(reference, cases, primary)
                start = cursor
                extent = actual["native_trace_extent"]
                rejection(checks, "native_trace_extent", lambda: compare.need(
                    set(extent) == {"first", "after"} and
                    type(extent["first"]) is type(extent["after"]) is int and
                    extent == dict(first=cursor, after=cursor + len(plan)),
                    "every actual public row owns exactly its full expected native operation interval"))
                wanted_words, actual_words, bad_calls = [], [], []
                for symbol, args, value in plan:
                    wanted = (index, cursor, symbol, *args, *([0] * (7 - len(args))), value)
                    real = struct.unpack_from("<11Q", raw_trace, cursor * 88) if (cursor + 1) * 88 <= len(raw_trace) else None
                    wanted_words.append(list(wanted))
                    actual_words.append(None if real is None else list(real))
                    if real != wanted:
                        bad_calls.append(dict(call_index=cursor, expected=list(wanted),
                                              actual=None if real is None else list(real)))
                    planned_by_symbol[symbol] += 1
                    cursor += 1
                rejection(checks, "complete-native-call-interval", lambda: compare.need(
                    not bad_calls, "actual native argument/status/value differs at " + str(index)))
                groups[reference["recipe"]["kind"]] = groups.get(reference["recipe"]["kind"], 0) + 1
                row_fact = dict(index=index, recipe=reference["recipe"],
                    original_comparison_passed=not checks, rejected_predicates=checks,
                    exact_reference_row=identity((canonical(reference) + "\n").encode()),
                    complete_actual_line=identity(line), expected_extent=dict(first=start, after=cursor),
                    actual_extent=extent, all_planned_and_actual_native_words_equal=not bad_calls)
                row_stream.write((canonical(row_fact) + "\n").encode())
                if checks:
                    mismatches.append(index)
                    for failed in checks:
                        label = failed["predicate"]
                        failures_by_predicate[label] = failures_by_predicate.get(label, 0) + 1
                    complete = dict(index=index, cold=cold, rejected_predicates=checks,
                        complete_reference=reference, complete_actual=actual,
                        complete_expected_trace_words=wanted_words,
                        complete_actual_trace_words_at_expected_interval=actual_words,
                        all_differing_native_calls=bad_calls,
                        raw_trace_expected_interval_hex=raw_trace[start * 88:min(cursor * 88, len(raw_trace))].hex())
                    if (type(extent.get("first")) is type(extent.get("after")) is int
                            and 0 <= extent["first"] <= extent["after"] <= actual_call_count):
                        complete["complete_actual_declared_interval_words"] = trace_words(
                            raw_trace, extent["first"], extent["after"])
                        complete["raw_trace_actual_declared_interval_hex"] = raw_trace[
                            extent["first"] * 88:extent["after"] * 88].hex()
                    mismatch_stream.write((canonical(complete) + "\n").encode())
                index += 1
    need(index == 30186 and cursor == 361866 and planned_by_symbol == [0, 0, 271570, 6, 90290]
         and groups == original.counts(original.recipes()),
         "complete30186 row scan and unchanged full361866 reference-derived trace plan")
    global_checks = []
    rejection(global_checks, "complete-original-bridge-final-census", lambda: compare.need(
        index == 30186 and cursor == 361866 and len(raw_trace) == cursor * 88
        and planned_by_symbol == [0, 0, 271570, 6, 90290]
        and cursor == expected_population["actual_native_calls"]
        and dict(zip(cases.SYMBOLS, planned_by_symbol)) == expected_population["by_export"]
        and groups == original.counts(original.recipes())
        and len(allowed_modes) == 8 and len(allowed_internal) > 0,
        "complete actual public/native populations, all plain endpoints and every process-specific exception"))
    rejection(global_checks, "complete-actual-trace-population", lambda: compare.need(
        actual_call_count == cursor and counter == planned_by_symbol
        and expected_population["actual_native_calls"] == actual_call_count,
        "complete actual trace census differs from the original full planned population"))
    process_prefix = prefix + "bridge-process/"
    process = {name: identity(saved(outer, process_prefix + name))
               for name in ("owner.json", "stdout.raw", "stderr.raw")}
    owner = saved_json(outer, process_prefix + "owner.json")
    need(report["pid"] == owner["qualification_pid"],
         "the complete original capture is attached to its actual archived owned process")
    result = dict(cold=cold, actual_public_rows=index, expected_native_calls=cursor,
        actual_native_trace_calls=actual_call_count, actual_native_trace_bytes=len(raw_trace),
        actual_by_export=dict(zip(cases.SYMBOLS, counter)), full_plan=expected_population,
        groups=groups, mismatch_count=len(mismatches), all_mismatch_indices=mismatches,
        failures_by_predicate=failures_by_predicate, global_trace_rejections=global_checks,
        all_original_comparisons_passed=not mismatches and not global_checks,
        unchanged_existing_mode_address_exceptions=allowed_modes,
        unchanged_existing_internal_path_exceptions=allowed_internal,
        complete_comparison_file=dict(path=str(rows_path), **identity(rows_path.read_bytes())),
        complete_mismatch_file=dict(path=str(mismatch_path), **identity(mismatch_path.read_bytes())),
        original_capture_report=report, original_bridge_owner=owner,
        original_bridge_process_file_identities=process,
        full_candidate_gzip=identity(raw_rows), full_raw_trace=identity(raw_trace),
        complete_original_library=identity(library), archived_native_executed_by_diagnostic=False,
        actual_Torch_executed_by_diagnostic=False)
    dump(output / (cold + "-comparison-report.json"), result)
    print(canonical(dict(event="ALL_ARCHIVED_PUBLIC_ROWS_COMPARED", cold=cold,
        actual_public_rows=index, actual_native_trace_calls=actual_call_count,
        mismatch_count=len(mismatches), all_mismatch_indices=mismatches,
        failures_by_predicate=failures_by_predicate, global_trace_rejections=global_checks)), flush=True)
    if len(mismatches) <= 256:
        with mismatch_path.open("r", encoding="utf-8") as stream:
            for line in stream:
                print(canonical(dict(event="COMPLETE_GENUINE_MISMATCH", data=json.loads(line))), flush=True)
    else:
        print(canonical(dict(event="COMPLETE_MISMATCH_DATA_RETAINED", count=len(mismatches),
                             file=result["complete_mismatch_file"])), flush=True)
    return result


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated asserted Python -I -S -B")
    need(os.environ["GITHUB_REPOSITORY"] == "TrillionniumFoundation/HeptaTorch",
         "fixed project read-only diagnostic")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "fresh diagnostic output")
    output.mkdir(parents=True)
    source_facts = fixed_sources()
    transport = module("tests/typed_triangle_int32_binary_family_v1/transport.py", "dtype_original_archive_reader")
    outer_transport = module("tests/typed_triangle_int32_binary_family_v1/transport.py",
                             "dtype_failed_three_root_archive_reader", derived=True)
    downloader = module("tests/public_dtype_sysv_v1/reference.py", "dtype_fixed_failure_download", derived=True)
    download = output / "download"
    download.mkdir()
    downloader.download(download)
    outer = complete_archive(download / "artifact.zip", download / "artifact-metadata.json",
        ARTIFACT, output / "failed-artifact", outer_transport, outer_selection,
        "c95988e1e63a1b120baf0e4a1bc185e77e39d6042e967403ad8e51137ee25b9b")
    archived_sources = {relative: archived_source_identity(outer, relative)
        for relative in SOURCE_PINS
        if relative != "tests/typed_triangle_int32_binary_family_v1/transport.py"}
    nested = complete_archive(
        Path(outer["selected"][REF + "artifact.zip"]["path"]),
        Path(outer["selected"][REF + "artifact-metadata.json"]["path"]),
        ORIGINAL_REFERENCE, output / "original-reference", transport, nested_selection)
    for relative in ("tests/public_dtype_reference_v1/cases.py",
                     "tests/public_dtype_reference_v1/observe.py",
                     "tools/current_runtime/public_dtype_rules_v1/domain.json"):
        archived_source_identity(nested, relative)
    original = module("tests/public_dtype_reference_v1/cases.py", "dtype_fixed_original_recipes")
    scalar_reader = module("tests/public_dtype_sysv_v1/readback.py", "dtype_fixed_original_word_reader")
    cases = module("tests/public_dtype_arguments_v1/cases.py", "dtype_fixed_argument_contract")
    compare = module("tests/public_dtype_arguments_v1/compare.py", "dtype_fixed_unchanged_comparison")
    capture = module("tests/public_dtype_arguments_v1/capture.py", "dtype_fixed_capture_inverse_only")
    references, primary_rows, primary, reference_proof = reference_data(outer, nested, original, scalar_reader)
    wire, requests, population = cases.fixtures(references, primary_rows)
    need(saved(outer, APP + "requests.raw") == wire
         and compare.same(saved_json(outer, APP + "requests.json"), requests),
         "whole foreign request matrix and all522 controls remain the original reference-derived records")
    original_report = saved_json(outer, APP + "report.json")
    need(original_report["status"] == "FAIL_COMPLETE_PUBLIC_DTYPE_ARGUMENT_RUNTIME"
         and "complete actual public value or literal exception differs from frozen Torch" in original_report["traceback"],
         "original numerical failure is retained and not reclassified by diagnostic completion")
    original_capture = saved_json(outer, REF + "capture.json")
    need(compare.same(original_report["actual_reference_before"], original_capture)
         and compare.same(original_capture["full_original_qualifier"],
            saved_json(outer, REF + "arguments-fixture-before-original-pure.json")),
         "the original failed builder binds its complete retained independent reference verdict")
    comparisons = []
    for cold in ("first", "second"):
        if APP + cold + "/bridge/report.json" in outer["selected"]:
            comparisons.append(bridge_rows(outer, cold, references, primary_rows, primary,
                                          original, cases, compare, capture, output))
    need(comparisons and any(not row["all_original_comparisons_passed"] for row in comparisons),
         "actual full saved population reproduces at least one unmodified original comparison rejection")
    need(not any(name == "torch" or name.startswith("torch.") for name in sys.modules),
         "no original or current Torch code was imported by this pure saved-data reader")
    need(fixed_sources() == source_facts, "all fixed current pure-reader sources unchanged")
    report = dict(schema="heptatorch.public-dtype.arguments.saved-mismatch-diagnostic.v1",
        status="PASS_COMPLETE_FAILED_ARTIFACT_AND_ALL_ROW_DIAGNOSTICS",
        original_numerical_verdict="FAIL_COMPLETE_PUBLIC_DTYPE_ARGUMENT_RUNTIME",
        original_failure_reclassified=False, original=ARTIFACT,
        complete_outer_archive_report=identity((output / "failed-artifact/archive-report.json").read_bytes()),
        complete_reference_archive_report=identity((output / "original-reference/archive-report.json").read_bytes()),
        source_provenance=source_facts, complete_archived_original_sources=archived_sources,
        complete_helper_source_derivations=SOURCE_DERIVATIONS,
        unchanged_comparison_functions=functions(SOURCE_BYTES["tests/public_dtype_arguments_v1/compare.py"],
            ("need", "same", "result_word", "invocation", "trace_plan", "population", "check_exception", "outcome")),
        original_reference_validation=reference_proof, complete_original_request_population=population,
        original_failed_report=original_report, comparisons=comparisons,
        all_actual_rows_enumerated_without_filtering=True,
        only_existing_comparator_exceptions_preserved=True, every_native_trace_word_examined=True,
        no_new_normalization_or_equality_exception=True,
        all_original_ZIP_TAR_manifest_bytes_modes_links_checked=True,
        missing_cold_populations_not_invented=[cold for cold in ("first", "second")
            if APP + cold + "/bridge/report.json" not in outer["selected"]],
        retained_code_executed=False, native_executed=False, actual_Torch_executed=False,
        public_API_qualified=False, full_PyTorch_rewrite_complete=False)
    dump(output / "diagnostic.json", report)
    print(canonical(dict(status=report["status"], original_verdict=report["original_numerical_verdict"],
        completed_cold_populations=[row["cold"] for row in comparisons],
        actual_reference_rows=len(references),
        total_mismatches=sum(row["mismatch_count"] for row in comparisons),
        all_mismatch_indices={row["cold"]: row["all_mismatch_indices"] for row in comparisons},
        retained_code_executed=False, native_executed=False, actual_Torch_executed=False)), flush=True)


if __name__ == "__main__":
    main()
