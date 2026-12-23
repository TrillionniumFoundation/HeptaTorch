#!/usr/bin/env python3
"""Retained Git source custody, distinct from the original live HTTP capture.

The inventory is explicitly pinned. All36 complete original source bodies must
pass admission before compatibility reports or any source output are created.
No network operation is implemented here. Numerical qualification stays held.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import time
import traceback

INVENTORY = json.loads("{\"path\":\"continuation/upstream_source_transport_v1/retained-source-custody-v1/loader-v1/complete36-v1/inventory-complete.json\",\"blob_sha\":\"2020316531daf17cda7e912c3bfa323a6438205d\",\"bytes\":45222,\"sha256\":\"97b32af1410bce98c77eaec00bae4517cbef647ead9f368eca867bc529e7b208\"}")
ORIGINAL = json.loads("[{\"path\":\"continuation/upstream_source_transport_v1/transport-v1/transport-inputs.json\",\"blob_sha\":\"ab135e1ee766285453dc759eb14b75aea0ed7ff5\",\"bytes\":4201,\"sha256\":\"2184eafe8fd6b337c8653b3a17dfd33949382fad1f89f7c07f06108ba9a5a001\"},{\"path\":\"continuation/upstream_source_transport_v1/transport-v1/transport.py\",\"blob_sha\":\"3b049faf75cb77cfd16b874dca965cad34e0e4f0\",\"bytes\":29640,\"sha256\":\"534a92c0532c535e91e0c3f24fca909e1744d881877561b1cc0c689e37fb5eab\"},{\"path\":\"tests/current_runtime_process.py\",\"blob_sha\":\"d4341ebeaea9423433f92b1ea19807445a843724\",\"bytes\":9586,\"sha256\":\"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523\"},{\"path\":\"tests/dtype_properties_v1/upstream-source-agreement.json\",\"blob_sha\":\"c7601eccdc9d91f93db0ae1f6de6584dc3dc28f3\",\"bytes\":8080,\"sha256\":\"d9184e088486c48fddf607326f683e3d1c8641c30838e1bbe14335cfa75f5c2d\"},{\"path\":\"tests/dtype_properties_v1/upstream.py\",\"blob_sha\":\"263275460043a273db0be341b8c2a82bc9541de6\",\"bytes\":8655,\"sha256\":\"182279f76ab9f25d25e0c62e49cfe0dfdce6fc4d6704a36a7ebf4e617e4e554a\"},{\"path\":\"tests/public_dtype_object_v1/upstream-source-agreement.json\",\"blob_sha\":\"7b338eb3233a6db1c6140e669040883241f47a78\",\"bytes\":1253,\"sha256\":\"bbfd0ae1d424844edcda2abf60d49a2d54d63582ea43c0c2d1e757f23f604974\"},{\"path\":\"tests/public_dtype_object_v1/upstream.py\",\"blob_sha\":\"257e59cbd210c57272bf533e6cace1204b770944\",\"bytes\":6994,\"sha256\":\"1881b2bd58a2ef9f6f04dc5ec325a45b0aad9b16cf874c5d1f5092a451b24798\"},{\"path\":\"tests/public_dtype_reference_v1/upstream-source-agreement.json\",\"blob_sha\":\"6321bba7d645d6dd5c935b9bc85d237b829dcffe\",\"bytes\":8192,\"sha256\":\"38f7a2378261ddc12b406478022895b7e039e2474b4f2026ed8e2c35c4eded23\"},{\"path\":\"tests/public_dtype_reference_v1/upstream.py\",\"blob_sha\":\"ca522f029202bc5fbef6b61ad385c066a28fe60a\",\"bytes\":6651,\"sha256\":\"1dcb136071d274b961c6cde66707fbd9fea72e40b1c65d425749dd1deba65ece\"}]")
SOURCE_COMMIT = "31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457"
WHEEL_COMMIT = "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
KINDS = ("reference", "properties", "object")
COUNTS = dict(reference=15, properties=23, object=6)
POLICY = json.loads("{\"max_attempts\":5,\"opening_deadline_seconds\":180,\"capture_deadline_seconds\":900,\"original_request_timeout_seconds\":60,\"backoff_seconds\":[1,2,4,8],\"retry_http_statuses\":[429,500,501,502,503,504,505,506,507,508,509,510,511,512,513,514,515,516,517,518,519,520,521,522,523,524,525,526,527,528,529,530,531,532,533,534,535,536,537,538,539,540,541,542,543,544,545,546,547,548,549,550,551,552,553,554,555,556,557,558,559,560,561,562,563,564,565,566,567,568,569,570,571,572,573,574,575,576,577,578,579,580,581,582,583,584,585,586,587,588,589,590,591,592,593,594,595,596,597,598,599]}")
VERIFY = json.loads("[{\"parent\":{\"path\":\"tests/dtype_properties_v1/upstream.py\",\"blob_sha\":\"263275460043a273db0be341b8c2a82bc9541de6\",\"bytes\":8655,\"sha256\":\"182279f76ab9f25d25e0c62e49cfe0dfdce6fc4d6704a36a7ebf4e617e4e554a\"},\"function\":\"verify\",\"identity\":{\"blob_sha\":\"baa6075f160d4b302dbb92a9b7f2c3eee7b2288a\",\"bytes\":2485,\"sha256\":\"d93d8a58ca748eb5105eb7a5528ca88f09b4c0de783dc4f899f68aa270a971bd\"},\"complete_body\":\"def verify(directory, inputs=None):\\n    directory = Path(directory).resolve(strict=True)\\n    get = read if inputs is None else inputs.read\\n    definition, raw_profile = profile()\\n    need(get(AGREEMENT) == raw_profile and sha(get(ORIGINAL)) == ORIGINAL_SHA,\\n         \\\"same complete property and original upstream source inputs\\\")\\n    old = original().verify(directory / \\\"original\\\", inputs)\\n    proof = json.loads(get(directory / \\\"report.json\\\"))\\n    need(proof[\\\"schema\\\"] == \\\"heptatorch.dtype-properties.source-capture.v1\\\"\\n         and proof[\\\"status\\\"] == \\\"PASS_COMPLETE_PROPERTY_AND_ORIGINAL_SOURCE_PAIRS\\\"\\n         and proof[\\\"agreement\\\"] == dict(bytes=len(raw_profile), sha256=sha(raw_profile))\\n         and proof[\\\"source_commit\\\"] == definition[\\\"source_commit\\\"]\\n         and proof[\\\"wheel_git_commit\\\"] == definition[\\\"wheel_git_commit\\\"]\\n         and proof[\\\"complete_original_source_capture\\\"] == old,\\n         \\\"entire original15-source gate plus complete property source-capture receipt\\\")\\n    rows = []\\n    for row in definition[\\\"files\\\"]:\\n        previous, parts = None, []\\n        for label, key in ((\\\"source\\\", \\\"source_commit\\\"), (\\\"wheel-git\\\", \\\"wheel_git_commit\\\")):\\n            relative = \\\"properties/\\\" + label + \\\"/\\\" + row[\\\"path\\\"]\\n            raw = get(directory / relative)\\n            fact = dict(bytes=len(raw), sha256=sha(raw))\\n            need(fact == {name: row[name] for name in (\\\"bytes\\\", \\\"sha256\\\")}\\n                 and (previous is None or previous == raw),\\n                 \\\"all complete exact property source bytes and whole equality across Git identities\\\")\\n            previous = raw\\n            parts.append(dict(path=relative, **fact,\\n                url=\\\"https://raw.githubusercontent.com/pytorch/pytorch/\\\" + definition[key] + \\\"/\\\" + row[\\\"path\\\"]))\\n        rows.append(dict(path=row[\\\"path\\\"], whole_bytes_equal=True, files=parts))\\n    unique = len({row[\\\"path\\\"] for row in rows} | {row[\\\"path\\\"] for row in old[\\\"files\\\"]})\\n    need(proof[\\\"files\\\"] == rows and proof[\\\"property_complete_files\\\"] == 46\\n         and proof[\\\"property_complete_equal_pairs\\\"] == 23 and proof[\\\"complete_files\\\"] == 76\\n         and proof[\\\"complete_equal_pairs\\\"] == 38 and proof[\\\"unique_upstream_paths\\\"] == unique == 34\\n         and proof[\\\"native_executed\\\"] is False and proof[\\\"Torch_executed\\\"] is False\\n         and proof[\\\"runtime_qualified\\\"] is False and proof[\\\"public_qualification\\\"] == \\\"HOLD\\\",\\n         \\\"entire original and property source population without a binary implementation claim\\\")\\n    return proof\\n\\n\",\"network_operations_in_body\":false},{\"parent\":{\"path\":\"tests/public_dtype_object_v1/upstream.py\",\"blob_sha\":\"257e59cbd210c57272bf533e6cace1204b770944\",\"bytes\":6994,\"sha256\":\"1881b2bd58a2ef9f6f04dc5ec325a45b0aad9b16cf874c5d1f5092a451b24798\"},\"function\":\"verify\",\"identity\":{\"blob_sha\":\"ed2cc633dc33a2fd445d53895ac5bc5bb0ca09fd\",\"bytes\":1955,\"sha256\":\"831a257c73688c16f8b470f4bcb8ba9f9bc227a06d3d1dbfd43c4705afd5bab7\"},\"complete_body\":\"def verify(directory, inputs=None):\\n    directory = Path(directory).resolve(strict=True)\\n    old = parent()\\n    get = old.read if inputs is None else inputs.read\\n    definition, agreement = profile()\\n    need(get(AGREEMENT) == agreement and sha(get(PARENT)) == PARENT_SHA,\\n         \\\"all current and parent complete source custodians remain bound\\\")\\n    original = old.verify(directory, inputs)\\n    proof = json.loads(get(directory / \\\"object-source-report.json\\\"))\\n    rows = []\\n    for entry in definition[\\\"files\\\"]:\\n        parts, previous = [], None\\n        for label, key in ((\\\"source\\\", \\\"source_commit\\\"), (\\\"wheel-git\\\", \\\"wheel_git_commit\\\")):\\n            relative = \\\"object-sources/\\\" + label + \\\"/\\\" + entry[\\\"path\\\"]\\n            raw = get(directory / relative)\\n            need(identity(raw) == {name: entry[name] for name in (\\\"bytes\\\", \\\"sha256\\\")}\\n                 and (previous is None or previous == raw),\\n                 \\\"each whole current dtype-object source pair is identical at both official commits\\\")\\n            parts.append(dict(path=relative, url=\\\"https://raw.githubusercontent.com/pytorch/pytorch/\\\" +\\n                definition[key] + \\\"/\\\" + entry[\\\"path\\\"], **identity(raw)))\\n            previous = raw\\n        rows.append(dict(path=entry[\\\"path\\\"], whole_bytes_equal=True, files=parts))\\n    need(proof == dict(schema=\\\"heptatorch.public-dtype-object.source-capture.v1\\\",\\n        status=\\\"PASS_COMPLETE_ORIGINAL38_AND_OBJECT6_SOURCE_PAIRS\\\",\\n        source_commit=definition[\\\"source_commit\\\"], wheel_git_commit=definition[\\\"wheel_git_commit\\\"],\\n        agreement=identity(agreement), complete_original_property_source_capture=original,\\n        files=rows, added_complete_source_pairs=6, added_complete_files=12,\\n        complete_source_pairs=44, complete_files=88,\\n        native_executed=False, Torch_executed=False, runtime_qualified=False,\\n        public_qualification=\\\"HOLD\\\"), \\\"whole original38-pair and additive six-pair source proof\\\")\\n    return proof\\n\\n\",\"network_operations_in_body\":false},{\"parent\":{\"path\":\"tests/public_dtype_reference_v1/upstream.py\",\"blob_sha\":\"ca522f029202bc5fbef6b61ad385c066a28fe60a\",\"bytes\":6651,\"sha256\":\"1dcb136071d274b961c6cde66707fbd9fea72e40b1c65d425749dd1deba65ece\"},\"function\":\"verify\",\"identity\":{\"blob_sha\":\"7e0c007e8599c00f08b3264f917bfcf7a31f161f\",\"bytes\":1928,\"sha256\":\"8b9ae71f10b786ee049323abad13d404140d0b5030ba503258f88a9ffea17859\"},\"complete_body\":\"def verify(directory, inputs=None):\\n    directory = Path(directory).resolve(strict=True)\\n    get = read if inputs is None else inputs.read\\n    definition, raw_profile = profile()\\n    need(get(AGREEMENT) == raw_profile, \\\"same complete agreement input\\\")\\n    proof = json.loads(get(directory / \\\"report.json\\\"))\\n    need(proof[\\\"schema\\\"] == \\\"heptatorch.public-dtype.source-capture.v1\\\"\\n         and proof[\\\"status\\\"] == \\\"PASS_COMPLETE_TWO_COMMIT_DTYPE_SOURCES\\\"\\n         and proof[\\\"agreement\\\"] == {\\\"bytes\\\": len(raw_profile), \\\"sha256\\\": sha(raw_profile)}\\n         and proof[\\\"source_commit\\\"] == definition[\\\"source_commit\\\"]\\n         and proof[\\\"wheel_git_commit\\\"] == definition[\\\"wheel_git_commit\\\"],\\n         \\\"actual two-version complete source capture\\\")\\n    rows = []\\n    for row in definition[\\\"files\\\"]:\\n        before = None\\n        parts = []\\n        for label, key in ((\\\"source\\\", \\\"source_commit\\\"), (\\\"wheel-git\\\", \\\"wheel_git_commit\\\")):\\n            relative = label + \\\"/\\\" + row[\\\"path\\\"]\\n            raw = get(directory / relative)\\n            fact = {\\\"bytes\\\": len(raw), \\\"sha256\\\": sha(raw)}\\n            need(fact == {name: row[name] for name in (\\\"bytes\\\", \\\"sha256\\\")},\\n                 \\\"all complete original upstream source bytes: \\\" + relative)\\n            need(before is None or before == raw, \\\"whole source equality across the two distinct Git identities\\\")\\n            before = raw\\n            parts.append(dict(path=relative, **fact,\\n                url=\\\"https://raw.githubusercontent.com/pytorch/pytorch/\\\" +\\n                    definition[key] + \\\"/\\\" + row[\\\"path\\\"]))\\n        rows.append(dict(path=row[\\\"path\\\"], whole_bytes_equal=True, files=parts))\\n    need(proof[\\\"files\\\"] == rows and proof[\\\"complete_files\\\"] == 30\\n         and proof[\\\"complete_equal_pairs\\\"] == 15\\n         and proof[\\\"native_executed\\\"] is False and proof[\\\"Torch_executed\\\"] is False,\\n         \\\"exact complete capture result, not a binary implementation claim\\\")\\n    return proof\\n\\n\",\"network_operations_in_body\":false}]")
MAX_INPUT_BYTES = 1048576
MAX_OUTPUT_BYTES = 4194304
ORIGINAL_SOURCE_BYTES = 2627098
CAPTURE_DEADLINE_SECONDS = 900
ORIGINAL_HTTP_OPENINGS_PERFORMED = 0
FIELDS = ("st_dev", "st_ino", "st_size", "st_mode", "st_mtime_ns", "st_ctime_ns", "st_nlink")


def need(ok, message):
    if not ok:
        raise ValueError(message)


def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def encode(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False) + "\n").encode("utf-8")


def error_value(error):
    return dict(type=type(error).__name__, message=str(error),
                traceback="".join(traceback.format_exception(type(error), error, error.__traceback__)))


def relative(root, value):
    need(type(value) is str and value and "\\" not in value, "ordinary relative source path")
    path = PurePosixPath(value)
    need(not path.is_absolute() and str(path) == value
         and all(part not in ("", ".", "..") for part in path.parts), "closed relative source path")
    result = root.joinpath(*path.parts)
    need(result.resolve(strict=False) == result and root in result.parents,
         "source path without links or repository escape")
    return result


def whole(path, expected=None, limit=MAX_INPUT_BYTES):
    path = Path(path)
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1
         and type(limit) is int and 0 <= before.st_size <= limit, "bounded ordinary single-link whole file")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(all(getattr(opened, k) == getattr(before, k) for k in FIELDS), "same opened physical file")
        raw = stream.read(limit + 1)
        eof = stream.read(1)
        finished = os.fstat(stream.fileno())
    after = path.lstat()
    need(eof == b"" and len(raw) == before.st_size <= limit
         and all(getattr(before, k) == getattr(finished, k) == getattr(after, k) for k in FIELDS),
         "complete EOF and unchanged physical file through read")
    value = identity(raw)
    if expected is not None:
        need(value == {k: expected[k] for k in ("blob_sha", "bytes", "sha256")},
             "all three complete source identities")
    return raw, dict(identity=value, physical={k: getattr(after, k) for k in FIELDS}, complete_EOF=True)


def pin_read(root, pin):
    need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"},
         "exact four-field fixed source pin")
    need(type(pin["bytes"]) is int and 0 <= pin["bytes"] <= MAX_INPUT_BYTES,
         "exact bounded source byte count")
    for key, size in (("blob_sha", 40), ("sha256", 64)):
        need(type(pin[key]) is str and len(pin[key]) == size
             and all(c in "0123456789abcdef" for c in pin[key]), "complete source hash syntax")
    return whole(relative(root, pin["path"]), pin)


def load_module(root, pin, raw, name):
    filename = relative(root, pin["path"])
    specification = importlib.util.spec_from_file_location(name, filename)
    module = importlib.util.module_from_spec(specification)
    exec(compile(raw, str(filename), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(pin_read(root, pin)[0] == raw, "whole unchanged original module after import")
    return module


def verify_regions(raw, row):
    tree = ast.parse(raw)
    found = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == row["function"]]
    need(len(found) == 1, "one actual original verifier definition")
    node = found[0]
    lines = raw.splitlines(keepends=True)
    body = b"".join(lines[node.lineno - 1:node.end_lineno]) + b"\n"
    need(body == row["complete_body"].encode("utf-8")
         and identity(body) == row["identity"], "complete unchanged original verify function")
    return dict(parent=row["parent"], function=row["function"], identity=identity(body))


def validate_inventory(value, profiles, transport):
    need(value["schema"] == "heptatorch.fixed-upstream.retained-source-inventory.v1"
         and value["repository"] == "TrillionniumFoundation/HeptaTorch",
         "retained source inventory schema and repository")
    need(value["source_commit"] == SOURCE_COMMIT and value["wheel_git_commit"] == WHEEL_COMMIT,
         "both original fixed source identities")
    need(value["original_transport_input"] == ORIGINAL[0]
         and value["original_source_pins"] == ORIGINAL[1:]
         and value["original_verify_functions"] == VERIFY, "unchanged original source roles and full verifiers")
    need(transport["policy"] == POLICY and POLICY["capture_deadline_seconds"] == CAPTURE_DEADLINE_SECONDS,
         "unchanged original HTTP policy, without invoking HTTP")
    expected, order, pair_count = {}, [], 0
    for kind in KINDS:
        profile = profiles[kind]
        need(profile["source_commit"] == SOURCE_COMMIT and profile["wheel_git_commit"] == WHEEL_COMMIT
             and len(profile["files"]) == COUNTS[kind]
             and len({r["path"] for r in profile["files"]}) == COUNTS[kind],
             "complete original per-kind source agreement")
        pair_count += len(profile["files"])
        for row in profile["files"]:
            item = dict(bytes=row["bytes"], sha256=row["sha256"])
            need(type(item["bytes"]) is int and 0 < item["bytes"] <= MAX_INPUT_BYTES,
                 "positive bounded original source length")
            if row["path"] in expected:
                need(expected[row["path"]] == item, "same full source in overlapping original agreements")
            else:
                expected[row["path"]] = item
                order.append(row["path"])
    rows = value["fixed_sources"]
    need(type(rows) is list and len(rows) == len(order) == 36
         and [r["upstream_path"] for r in rows] == order
         and all(set(r) == {"upstream_path", "expected", "source"} for r in rows),
         "complete ordered unique36 inventory without omission or additional paths")
    for row in rows:
        need(row["expected"] == expected[row["upstream_path"]], "whole original expected source identity")
        source = row["source"]
        if source is not None:
            need(source["kind"] in ("retained_packet", "retained_file")
                 and set(source) == ({"kind", "pin", "row", "body_identity"} if source["kind"] == "retained_packet"
                                     else {"kind", "pin", "body_identity"}),
                 "closed retained source provider")
            need(source["body_identity"]["bytes"] == row["expected"]["bytes"]
                 and source["body_identity"]["sha256"] == row["expected"]["sha256"],
                 "provider agrees with complete original content identity")
    present = [r for r in rows if r["source"] is not None]
    absent = [r["upstream_path"] for r in rows if r["source"] is None]
    need(pair_count == value["complete_original_pair_count"] == 44
         and value["complete_original_physical_source_file_count"] == 88
         and value["required_unique_files"] == 36
         and value["required_unique_bytes"] == sum(r["bytes"] for r in expected.values()) == 1234365
         and type(value["available_unique_files"]) is int and value["available_unique_files"] == len(present)
         and type(value["available_unique_bytes"]) is int
         and value["available_unique_bytes"] == sum(r["expected"]["bytes"] for r in present),
         "all original44 pairs and88 physical paths, independently counted")
    need(type(value["materialization_admitted"]) is bool
         and value["materialization_admitted"] == (not absent)
         and value["status"] == ("COMPLETE_RETAINED_SOURCE_INVENTORY" if not absent
                                else "BLOCKED_THREE_COMPLETE_BODIES_MISSING"),
         "honest complete-versus-blocked inventory admission")
    claims = value["claims"]
    need(claims == dict(retained_source_bytes=True, fresh_HTTP_performed_by_loader=False,
         original_HTTP_capture_session_reclassified=False, closed_107_109_unchanged=True,
         URL_fields_are_original_contract_addresses_not_new_request_receipts=True,
         original_verify_functions_unchanged=True, original_transport_and_policy_unchanged=True,
         numerical_qualification=False, actual_native=False, actual_Torch=False),
         "retained Git custody cannot claim live HTTP or numerical qualification")
    return expected, absent


def resolve_provider(root, row, read):
    provider = row["source"]
    need(provider is not None, "missing complete immutable source body: " + row["upstream_path"])
    raw = read(provider["pin"])
    if provider["kind"] == "retained_packet":
        packet = json.loads(raw)
        index = provider["row"]
        need(type(index) is int and 0 <= index < len(packet["files"]), "exact retained packet row")
        item = packet["files"][index]
        need(packet["source_commit"] == SOURCE_COMMIT and packet["wheel_git_commit"] == WHEEL_COMMIT
             and item["path"] == row["upstream_path"]
             and item["whole_bytes_equal"] is True
             and item["git_blob"] == item["wheel_git_blob"] == provider["body_identity"]["blob_sha"]
             and type(item["content"]) is str, "whole retained packet path, commits and both Git source blobs")
        raw = item["content"].encode("utf-8")
    need(identity(raw) == provider["body_identity"]
         and {k: identity(raw)[k] for k in ("bytes", "sha256")} == row["expected"],
         "complete retained source body, never an expected-data substitute")
    return raw


def load_context(repository):
    root = Path(repository).resolve(strict=True)
    complete, facts, pins = {}, {}, {}
    def read(pin):
        if pin["path"] in pins:
            need(pins[pin["path"]] == pin, "one immutable pin per physical input path")
            return complete[pin["path"]]
        raw, fact = pin_read(root, pin)
        pins[pin["path"]], complete[pin["path"]], facts[pin["path"]] = pin, raw, fact
        return raw
    value = json.loads(read(INVENTORY))
    for pin in ORIGINAL:
        read(pin)
    transport = json.loads(complete[ORIGINAL[0]["path"]])
    profiles = {kind: json.loads(complete[transport["agreements"][kind]["path"]]) for kind in KINDS}
    expected, missing = validate_inventory(value, profiles, transport)
    regions = [verify_regions(complete[r["parent"]["path"]], r) for r in VERIFY]
    provenance = json.loads(read(value["retrieval_provenance"]))
    for pin in value["provenance_files"]:
        read(pin)
    need(provenance["required_unique_files"] == 36
         and provenance["complete_unique_files"] == value["available_unique_files"]
         and provenance["complete_unique_bytes"] == value["available_unique_bytes"],
         "entire retained availability and retrieval provenance agrees")
    authority = {r["upstream_path"]: r for r in provenance["complete_retained_bodies"]}
    need(len(authority) == value["available_unique_files"], "unique complete provenance rows")
    bodies = {}
    for row in value["fixed_sources"]:
        if row["source"] is None:
            need(row["upstream_path"] not in authority, "absent body remains absent in provenance")
            continue
        need(row["upstream_path"] in authority
             and authority[row["upstream_path"]]["identity"] == row["source"]["body_identity"],
             "retained physical content matches its complete provenance row")
        bodies[row["upstream_path"]] = resolve_provider(root, row, read)
    need(set(bodies) == set(authority) and len(bodies) + len(missing) == 36
         and sum(map(len, bodies.values())) == value["available_unique_bytes"],
         "every available whole body physically read and every missing body explicit")
    modules = {kind: load_module(root, transport["entries"][kind],
                                complete[transport["entries"][kind]["path"]], "retained_original_" + kind)
               for kind in KINDS}
    for kind in KINDS:
        actual, agreement = modules[kind].profile()
        need(actual == profiles[kind] and agreement == complete[transport["agreements"][kind]["path"]],
             "actual original profile loader and immutable complete agreements")
    return dict(root=root, inventory=value, profiles=profiles, transport=transport,
                complete=complete, facts=facts, pins=pins, modules=modules, bodies=bodies,
                missing=missing, expected=expected, verify_regions=regions)


def recheck(context):
    for path, pin in context["pins"].items():
        raw, fact = pin_read(context["root"], pin)
        need(raw == context["complete"][path] and fact == context["facts"][path],
             "whole input custody unchanged: " + path)
    return len(context["pins"])


def admit(context):
    need(context["missing"] == [] and len(context["bodies"]) == 36,
         "all36 complete immutable source bodies required before output or legacy proofs")
    need(context["inventory"]["materialization_admitted"] is True
         and context["inventory"]["status"] == "COMPLETE_RETAINED_SOURCE_INVENTORY",
         "explicit complete retained inventory admission")
    need(sum(map(len, context["bodies"].values())) == 1234365,
         "complete36 original retained source population")
    for path, raw in context["bodies"].items():
        need({k: identity(raw)[k] for k in ("bytes", "sha256")} == context["expected"][path],
             "whole source bytes revalidated at materialization boundary")
    recheck(context)


def source_rows(profile, prefix, bodies, targets):
    rows = []
    for entry in profile["files"]:
        raw = bodies[entry["path"]]
        fact = {k: identity(raw)[k] for k in ("bytes", "sha256")}
        need(fact == {k: entry[k] for k in ("bytes", "sha256")}, "original materialized source agreement")
        parts = []
        for label, key in (("source", "source_commit"), ("wheel-git", "wheel_git_commit")):
            local = label + "/" + entry["path"]
            proof_path = prefix + local
            need(proof_path not in targets, "no duplicate source output path")
            targets[proof_path] = raw
            parts.append(dict(path=proof_path, **fact, url="https://raw.githubusercontent.com/pytorch/pytorch/" +
                              profile[key] + "/" + entry["path"]))
        rows.append(dict(path=entry["path"], whole_bytes_equal=True, files=parts))
    return rows


def compatibility_plan(context):
    admit(context)
    profiles, transport, complete = context["profiles"], context["transport"], context["complete"]
    original_targets = {}
    reference_rows = source_rows(profiles["reference"], "", context["bodies"], original_targets)
    targets = {"original/" + key: value for key, value in original_targets.items()}
    def agreement(kind):
        raw = complete[transport["agreements"][kind]["path"]]
        return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())
    reference = dict(schema="heptatorch.public-dtype.source-capture.v1",
        status="PASS_COMPLETE_TWO_COMMIT_DTYPE_SOURCES", source_commit=SOURCE_COMMIT,
        wheel_git_commit=WHEEL_COMMIT, agreement=agreement("reference"), files=reference_rows,
        complete_files=30, complete_equal_pairs=15, native_executed=False, Torch_executed=False)
    properties_rows = source_rows(profiles["properties"], "properties/", context["bodies"], targets)
    properties = dict(schema="heptatorch.dtype-properties.source-capture.v1",
        status="PASS_COMPLETE_PROPERTY_AND_ORIGINAL_SOURCE_PAIRS", source_commit=SOURCE_COMMIT,
        wheel_git_commit=WHEEL_COMMIT, agreement=agreement("properties"),
        complete_original_source_capture=reference, files=properties_rows,
        property_complete_files=46, property_complete_equal_pairs=23,
        complete_files=76, complete_equal_pairs=38, unique_upstream_paths=34,
        native_executed=False, Torch_executed=False, runtime_qualified=False, public_qualification="HOLD")
    object_rows = source_rows(profiles["object"], "object-sources/", context["bodies"], targets)
    objects = dict(schema="heptatorch.public-dtype-object.source-capture.v1",
        status="PASS_COMPLETE_ORIGINAL38_AND_OBJECT6_SOURCE_PAIRS", source_commit=SOURCE_COMMIT,
        wheel_git_commit=WHEEL_COMMIT, agreement=agreement("object"),
        complete_original_property_source_capture=properties, files=object_rows,
        added_complete_source_pairs=6, added_complete_files=12, complete_source_pairs=44,
        complete_files=88, native_executed=False, Torch_executed=False, runtime_qualified=False,
        public_qualification="HOLD")
    need(len(targets) == 88 and sum(map(len, targets.values())) == ORIGINAL_SOURCE_BYTES,
         "exact complete original88 physical files and original total bytes")
    proofs = {"original/report.json": reference, "report.json": properties, "object-source-report.json": objects}
    return targets, proofs


def save(path, raw):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    need(whole(path, limit=MAX_OUTPUT_BYTES)[0] == raw, "whole written evidence readback")
    return identity(raw)


def materialize(context, output):
    started = time.monotonic()
    targets, proofs = compatibility_plan(context)
    output = Path(output).absolute()
    need(output.resolve(strict=False) == output and not output.exists()
         and context["root"] not in output.parents and output != context["root"],
         "fresh canonical retained output outside immutable source checkout")
    provenance = dict(schema="heptatorch.fixed-upstream.retained-materialization-provenance.v1",
        status="PENDING_ORIGINAL_WHOLE_VERIFICATION", source_inventory=INVENTORY,
        retrieval_provenance=context["inventory"]["retrieval_provenance"],
        custody_mode="complete retained immutable Git bytes; no live HTTP capture",
        original_legacy_report_names_preserved=True, original_verify_functions=context["verify_regions"],
        original_URL_fields_are_agreement_addresses_not_new_HTTP_receipts=True,
        fresh_HTTP_requests=0, closed_107_109_retried=False, failed_capture_statuses_reclassified=False,
        original_HTTP_policy=POLICY, original_live_capture_programs_modified=False,
        logical_pairs=44, physical_source_files=88, unique_source_bodies=36,
        complete_source_bytes=ORIGINAL_SOURCE_BYTES, source_files=[],
        actual_native=False, actual_Torch=False, numerical_qualification=False)
    initial = encode(provenance)
    planned_bytes = sum(map(len, targets.values())) + sum(len(encode(v)) for v in proofs.values()) + len(initial)
    need(planned_bytes <= MAX_OUTPUT_BYTES, "bounded complete retained materialization")
    output.mkdir(parents=True)
    save(output / "retained-provenance-intent.json", initial)
    written = 0
    for name, raw in targets.items():
        need(time.monotonic() - started < CAPTURE_DEADLINE_SECONDS, "original900s retained source work bound")
        provenance["source_files"].append(dict(path=name, identity=save(output / name, raw)))
        written += len(raw)
    for name, value in proofs.items():
        raw = encode(value)
        save(output / name, raw)
        written += len(raw)
    actual = {}
    actual["reference"] = context["modules"]["reference"].verify(output / "original")
    actual["properties"] = context["modules"]["properties"].verify(output)
    actual["object"] = context["modules"]["object"].verify(output)
    need(actual == dict(reference=proofs["original/report.json"], properties=proofs["report.json"],
                        object=proofs["object-source-report.json"]),
         "all three unchanged original complete-source verification functions")
    for name, raw in targets.items():
        need(whole(output / name)[0] == raw, "all88 complete source outputs physically reread after verification")
    recheck(context)
    provenance["status"] = "PASS_RETAINED_GIT_SOURCE88_AND_UNCHANGED_THREE_VERIFIERS_ONLY"
    provenance["actual_original_verification_results"] = actual
    provenance["elapsed_seconds"] = time.monotonic() - started
    final = encode(provenance)
    need(provenance["elapsed_seconds"] < CAPTURE_DEADLINE_SECONDS
         and len(initial) + written + len(final) <= MAX_OUTPUT_BYTES,
         "complete retained evidence remains in900s and4MiB local output bounds")
    save(output / "retained-provenance.json", final)
    return provenance


def worker(args):
    need(sys.version_info[:2] == (3, 12) and __debug__ and sys.flags.isolated
         and sys.flags.no_site and sys.dont_write_bytecode, "isolated unoptimized CPython3.12")
    evidence = args.evidence.absolute()
    output = args.output.absolute()
    need(not evidence.exists() and evidence.resolve(strict=False) == evidence
         and evidence != output and evidence not in output.parents and output not in evidence.parents,
         "fresh independent failure-retention directory")
    evidence.mkdir(parents=True)
    report = dict(schema="heptatorch.fixed-upstream.retained-loader.v1", status="FAIL",
        inventory=INVENTORY, actual_HTTP=False, actual_native=False, actual_Torch=False,
        numerical_qualification=False, materialized_original_files=0, complete_error=None)
    primary = None
    try:
        context = load_context(args.repository)
        report["complete_inputs"] = context["facts"]
        report["available_source_bodies"] = len(context["bodies"])
        report["missing_complete_bodies"] = context["missing"]
        report["result"] = materialize(context, output)
        report["materialized_original_files"] = 88
        report["status"] = "PASS_RETAINED_SOURCE_CUSTODY_ONLY"
    except BaseException as error:
        primary = error
        report["complete_error"] = error_value(error)
    save(evidence / "loader-report.json", encode(report))
    if primary is not None:
        raise primary
    return 0


def supervise(args):
    context = load_context(args.repository)
    output, evidence = args.output.absolute(), args.evidence.absolute()
    need(not output.exists() and output.resolve(strict=False) == output
         and not evidence.exists() and evidence.resolve(strict=False) == evidence
         and output != evidence and output not in evidence.parents and evidence not in output.parents,
         "fresh separate retained output and original supervisor evidence")
    evidence.mkdir(parents=True)
    process = evidence / "process"
    process.mkdir()
    child_evidence = evidence / "worker"
    argv = [sys.executable, "-I", "-S", "-B", str(Path(__file__).resolve()),
            "--worker", "--repository", str(context["root"]), "--output", str(output),
            "--evidence", str(child_evidence)]
    intent = dict(argv=argv, cwd=str(context["root"]), timeout_seconds=900,
                  environment=dict(PATH=os.defpath, LANG="C.UTF-8", LC_ALL="C.UTF-8"))
    save(process / "intent.json", encode(intent))
    supervisor_pin = context["transport"]["original_supervisor"]
    supervisor = load_module(context["root"], supervisor_pin,
        context["complete"][supervisor_pin["path"]], "retained_original_900s_supervisor")
    report = dict(schema="heptatorch.fixed-upstream.retained-source-supervised.v1", status="FAIL",
        source_inventory=INVENTORY, original_supervisor=supervisor_pin,
        original_supervisor_timeout_seconds=900, original_process_termination_and_drain_unchanged=True,
        actual_HTTP=False, actual_native=False, actual_Torch=False, numerical_qualification=False,
        original_closed_HTTP_sessions_reclassified=False, complete_primary=None, retention_errors=[],
        retained_files={})
    primary = None
    returned = None
    try:
        returned = supervisor.execute(argv, process, 900, cwd=context["root"], mirror_stderr=False)
    except BaseException as error:
        primary = error
        report["complete_primary"] = error_value(error)
    finally:
        saved = {}
        for name in ("process/intent.json", "process/runner.json", "process/runner.stdout",
                     "process/runner.stderr", "worker/loader-report.json"):
            try:
                data, fact = whole(evidence / name, limit=MAX_OUTPUT_BYTES)
                saved[name] = data
                report["retained_files"][name] = fact
            except BaseException as error:
                report["retention_errors"].append(dict(path=name, error=error_value(error)))
        try:
            recheck(context)
        except BaseException as error:
            report["retention_errors"].append(dict(path="complete-inputs", error=error_value(error)))
        if primary is None:
            try:
                need(not report["retention_errors"], "complete retained worker process files and custody")
                receipt = json.loads(saved["process/runner.json"])
                child = json.loads(saved["worker/loader-report.json"])
                report["complete_runner"] = receipt
                report["complete_worker"] = child
                need(json.loads(saved["process/intent.json"]) == intent and receipt == returned,
                     "whole original saved and returned process intent and receipt")
                need(receipt["argv"] == argv and receipt["timeout_seconds"] == 900
                     and receipt["started"] and receipt["stdout_EOF"] and receipt["stderr_EOF"]
                     and not receipt["forced_cleanup"] and not receipt.get("timed_out", False)
                     and not receipt.get("execution_error") and receipt["cleanup_errors"] == []
                     and receipt["running_descendants_after_cleanup"] == [],
                     "original exact process supervision, complete EOF and clean termination")
                for channel in ("stdout", "stderr"):
                    data = saved["process/runner." + channel]
                    need(len(data) == receipt[channel + "_bytes"]
                         and hashlib.sha256(data).hexdigest() == receipt[channel + "_sha256"],
                         "complete original process stream hashes")
                need(receipt["exit_code"] == 0 and saved["process/runner.stderr"] == b""
                     and child["status"] == "PASS_RETAINED_SOURCE_CUSTODY_ONLY"
                     and child["complete_error"] is None and child["materialized_original_files"] == 88,
                     "retained materialization completed; an absent body remains a failed invocation")
                report["status"] = "PASS_ORIGINAL900S_SUPERVISION_AND_RETAINED_SOURCE_ONLY"
            except BaseException as error:
                primary = error
                report["complete_primary"] = error_value(error)
        save(evidence / "supervised-report.json", encode(report))
    if primary is not None:
        raise primary
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--evidence", required=True, type=Path)
    parser.add_argument("--worker", action="store_true")
    args = parser.parse_args()
    need(sys.version_info[:2] == (3, 12) and __debug__ and sys.flags.isolated
         and sys.flags.no_site and sys.dont_write_bytecode, "isolated unoptimized CPython3.12")
    if args.worker:
        return worker(args)
    supervise(args)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
