#!/usr/bin/env python3
"""Recheck the complete saved2468 source and both cold images with a corrected final source binding.

The original failed workflow and all archived bytes stay immutable. Only fixed
repository Python readers execute. Retained ELF, compiler, Torch and generated
archived Python producers are never invoked. Historical physical identities are
kept separate from the current restored-file census.
"""
import argparse
import ast
import contextlib
import datetime
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import stat
import sys
import time
import traceback
import zipfile

READER_ROOT = Path(__file__).resolve().parents[2]
ARTIFACT = dict(id=17005267104, bytes=2103533375,
    sha256="74bce0ad5da85495581ef11a278cc091578f45558c39b070b8621da994a012e9",
    run_id=49772115260, job_id=153333249952,
    head_sha="3bf9508c3e7a1a4feb3bb5bdf4da4ae3ff41bfa0",
    name="hia-nested-options-int32-public-ad-direct-layout-compare-bitwise-49772115260-1")
EXPECTED_TAR = dict(bytes=4599132160,
    sha256="cc8bf13cf40a8fbc28a495db6b0bc55b7678bdf726aa1c598ee25afd302f0eb4")
EXPECTED_NATIVE = dict(bytes=9265152,
    sha256="a6b9ec8b0de131b1411650cd8bc563993e489ba31e1c866f09cfa56cede06ac8")
EXPECTED_SOURCE_SHA = "952daf8d87f1dda5dd3ed0e587ab5e94ddc42cd1df3f58122817bea571052236"
ORIGINAL_COMPLETE_BINDER = dict(bytes=115314,
    sha256="e32189853c30281ab9a1898f1cb1bd76247af6a50f87cbe97a25a13051b58795")
APP_NAME = "hia-nested-options-int32-public-ad-direct-layout-compare-bitwise"
WORKFLOW = ".github/workflows/hia-nested-options-int32-public-ad-direct-layout-compare-bitwise.yml"
BINDING = "tests/nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/binding.py"
FINAL_STEP = "Require the complete cold-source result and explicit unexecuted numerical scope"
CFG_STEP = "Verify all current CFGs and complete intermediate parent and sibling inverses against both actual cold images"
ORIGINAL_FINAL = dict(bytes=213989,
    sha256="4fd741624a9d7f3fa0c4fd1695c95de1ec8dd84fc9d139d341ac5917918542d5")
CORRECTED_FINAL = dict(bytes=214086,
    sha256="cae708501a521adf75eef5ed6616ba5548f06c9b39065ade70109fc4493154ab")
ORIGINAL_CFG = dict(bytes=11105,
    sha256="0db290e091cbf85fcb556b9e027fb36e01bbe4c2aa177703a411b339f74e09c8")
HELPER_PINS = json.loads(r'''{"tests/typed_triangle_int32_binary_family_v1/transport.py":{"bytes":24508,"sha256":"77fb3b15477234f8d15a0cbbfda03fb6ff37c06ef72c5501aaa0b42cf0762421"},"tests/public_dtype_sysv_v1/reference.py":{"bytes":25160,"sha256":"32dfe59f514d14982ba6b73a1d66edbfc2b8db86e5015b8f6d05aa26164712c5"}}''')
FROZEN_PINS = json.loads(r'''{".github/workflows/hia-nested-options-int32-public-ad-direct-layout-compare-bitwise.yml":{"bytes":314742,"sha256":"bf02d7241d7083ff50181bbdb9d8d94466b992c2313a64a3774ced7d4f5aea56"},"tests/nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/binding.py":{"bytes":43266,"sha256":"a5122935f827417f9b46a1032de6c0642a7989bf70e91556eb8e6d34693e9933"},"tests/nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/preflight.py":{"bytes":50197,"sha256":"135630e12185c58e526340657191d20d8ff088d065117c7a8abdc39014555714"},"tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/compose.py":{"bytes":26810,"sha256":"8a36da4de14f350f16d7a97e122f28faa59097918d9e7fef19627422d12d6d5e"},"tools/current_runtime/nested_options_int32_public_ad_direct_layout_compare_bitwise_v1/workflow-edits.json":{"bytes":40665,"sha256":"7cf6393fc8839bc6532d5089d95c7a452acd8dfe1e1666f062973ad8fca553ea"},"tests/native_extensions_v3/cold_pair.py":{"bytes":9857,"sha256":"4c61a53e3a53efc3733301f20a7d5a6cdbbfb10eb53d7c62c9e3e21f2d737b58"}}''')
DOWNLOAD_DERIVATION = json.loads(r'''{"path":"tests/public_dtype_sysv_v1/reference.py","original":{"bytes":25160,"sha256":"32dfe59f514d14982ba6b73a1d66edbfc2b8db86e5015b8f6d05aa26164712c5"},"current":{"bytes":25161,"sha256":"199924304e84796315f7d1948e64e8b801aef6e9f56846965f1a82b7996e1c1a"},"edits":[{"before":"ARTIFACT = dict(id=16973302069, bytes=468822207,\n    sha256=\"09bcc3ba73a47434784130d48d1732ff9992569fab88b6ea505237a8be74ee17\",\n    run_id=49742353136, job_id=153233777252,\n    head_sha=\"d982558cb32dcbcfa798c309dfb609915857b70a\")\n","after":"ARTIFACT = dict(id=17005267104, bytes=2103533375,\n    sha256=\"74bce0ad5da85495581ef11a278cc091578f45558c39b070b8621da994a012e9\",\n    run_id=49772115260, job_id=153333249952,\n    head_sha=\"3bf9508c3e7a1a4feb3bb5bdf4da4ae3ff41bfa0\")\n","count":1}],"scope":"Only fixed artifact identity; complete download and other helpers retained."}''')
FINAL_SOURCE_EDIT = json.loads(r'''{"before":"assert candidate[\"source_sha256\"] == binding[\"source_sha256\"] == direct_compare_union[\"source\"][\"sha256\"]\n","after":"assert candidate[\"source_sha256\"] == binding[\"source_sha256\"] == candidate[\"sources\"][\"composed\"][\"sha256\"]\nassert direct_compare_union[\"source\"][\"sha256\"] == candidate[\"sources\"][\"union2465\"][\"sha256\"]\n","count":1}''')


def need(ok, reason):
    if not ok:
        raise AssertionError("complete saved2468 pure final recheck: " + reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def dump(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x") as stream:
        stream.write(canonical(value) + "\n")


def note(phase, **fields):
    row = dict(phase=phase, UTC=datetime.datetime.now(datetime.timezone.utc).isoformat(), **fields)
    print(json.dumps(row, sort_keys=True, allow_nan=False), flush=True)
    return row


def fixed_module(path, raw, name):
    need(path.read_bytes() == raw and stat.S_ISREG(path.lstat().st_mode),
         "complete fixed repository source before loading: " + str(path))
    ast.parse(raw, filename=str(path))
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need(path.read_bytes() == raw, "repository module bytes unchanged after loading")
    return value


def helpers():
    sources = {}
    for relative, expected in HELPER_PINS.items():
        path = READER_ROOT / relative
        raw = path.read_bytes()
        need(identity(raw) == expected and stat.S_ISREG(path.lstat().st_mode),
             "complete separately reviewed reader helper: " + relative)
        sources[relative] = raw
    transport_path = "tests/typed_triangle_int32_binary_family_v1/transport.py"
    transport = fixed_module(READER_ROOT / transport_path, sources[transport_path],
                             "saved2468_complete_unchanged_transport")
    path = DOWNLOAD_DERIVATION["path"]
    original = sources[path]
    need(identity(original) == DOWNLOAD_DERIVATION["original"], "whole original download helper")
    current, positions = original, []
    for row in DOWNLOAD_DERIVATION["edits"]:
        before, after = row["before"].encode(), row["after"].encode()
        need(row["count"] == 1 and current.count(before) == 1 and before != after,
             "single fixed artifact-identity edit in the complete download module")
        position = current.index(before)
        positions.append(position)
        current = current[:position] + after + current[position + len(before):]
    need(identity(current) == DOWNLOAD_DERIVATION["current"], "whole derived download helper identity")
    inverse = current
    for row, position in reversed(list(zip(DOWNLOAD_DERIVATION["edits"], positions))):
        before, after = row["before"].encode(), row["after"].encode()
        need(inverse[position:position + len(after)] == after, "exact helper inverse position")
        inverse = inverse[:position] + before + inverse[position + len(after):]
    need(inverse == original, "every original download helper byte recovered")
    original_tree, current_tree = ast.parse(original), ast.parse(current)
    definitions = lambda tree, raw: {
        node.name: b"".join(raw.splitlines(keepends=True)[node.lineno - 1:node.end_lineno])
        for node in tree.body if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))}
    need(definitions(original_tree, original) == definitions(current_tree, current),
         "all complete original download functions and classes remain byte identical")
    download_path = READER_ROOT / path
    spec = importlib.util.spec_from_file_location("saved2468_fixed_artifact_download", download_path)
    downloader = importlib.util.module_from_spec(spec)
    exec(compile(current, str(download_path) + ":fixed2468-artifact", "exec",
                 dont_inherit=True, optimize=0), downloader.__dict__)
    need(downloader.ARTIFACT == {key: ARTIFACT[key] for key in
         ("id", "bytes", "sha256", "run_id", "job_id", "head_sha")},
         "only the exact original failed2468 artifact is downloadable")
    return transport, downloader, sources


def frozen_sources(repository):
    result = {}
    for relative, expected in FROZEN_PINS.items():
        path = repository / relative
        raw = path.read_bytes()
        need(stat.S_ISREG(path.lstat().st_mode) and identity(raw) == expected,
             "complete fixed failed-head repository source: " + relative)
        if relative.endswith(".py"):
            ast.parse(raw, filename=str(path))
        result[relative] = raw
    return result


def trusted_catalog(path):
    raw = path.read_bytes()
    need(raw and raw.endswith(b"\0"), "complete git stage-zero source catalog")
    result = {}
    for entry in raw[:-1].split(b"\0"):
        prefix, relative = entry.split(b"\t", 1)
        mode, sha, stage = prefix.decode("ascii").split(" ")
        name = relative.decode("utf-8")
        parsed = Path(name)
        need(stage == "0" and mode in ("100644", "100755", "120000")
             and len(sha) == 40 and all(c in "0123456789abcdef" for c in sha)
             and name not in result and name == parsed.as_posix()
             and not parsed.is_absolute() and all(p not in ("", ".", "..") for p in parsed.parts),
             "each exact pinned-commit ordinary source entry")
        result[name] = dict(mode=mode, git_blob_sha1=sha)
    return raw, result


def checkout_archive_sources(repository, members, catalog, transport):
    """Require every archived workspace file to already be the pinned checkout."""
    result = {}
    for name, row in members.items():
        relative = transport.normalized(name)
        if relative.parts[0] != "workspace" or row["kind"] == "directory":
            continue
        local = "/".join(relative.parts[1:])
        need(local in catalog, "archived repository input belongs to the fixed trusted commit: " + local)
        trusted = catalog[local]
        path = repository / local
        before = path.lstat()
        if row["kind"] == "symlink":
            need(trusted["mode"] == "120000" and path.is_symlink()
                 and os.readlink(path) == row["target"],
                 "existing repository link is the exact trusted original link")
            raw = os.fsencode(os.readlink(path))
            fact = identity(raw)
            git_sha = hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest()
        else:
            need(row["kind"] == "file" and trusted["mode"] in ("100644", "100755")
                 and stat.S_ISREG(before.st_mode) and not path.is_symlink(),
                 "all executable repository source is present before evidence restoration")
            fact = transport.digest_file(path)
            need(fact == dict(bytes=row["size"], sha256=row["sha256"])
                 and stat.S_IMODE(before.st_mode) == int(row["mode"], 8),
                 "whole archived source and mode exactly equal the independent checkout: " + local)
            state = hashlib.sha1(b"blob " + str(fact["bytes"]).encode() + b"\0")
            with path.open("rb") as stream:
                for chunk in iter(lambda: stream.read(1 << 20), b""):
                    state.update(chunk)
            git_sha = state.hexdigest()
        need(git_sha == trusted["git_blob_sha1"]
             and transport.stable_fields(before) == transport.stable_fields(path.lstat()),
             "entire actual source bytes match the fixed git blob without mutation: " + local)
        result[local] = dict(**fact, original_archive_path=name, **trusted,
                            current_mode=stat.S_IMODE(before.st_mode))
    need(result and all(name in result for name in FROZEN_PINS),
         "all fixed final readers and complete ancestor source inputs admitted before restoration")
    return result


def complete_restore(directory, metadata, transport, repository, catalog):
    zip_path = directory / "artifact.zip"
    metadata_path = directory / "artifact-metadata.json"
    metadata_raw = metadata_path.read_bytes()
    need(json.loads(metadata_raw) == metadata and metadata["id"] == ARTIFACT["id"]
         and metadata["name"] == ARTIFACT["name"] and metadata["size_in_bytes"] == ARTIFACT["bytes"]
         and metadata["digest"] == "sha256:" + ARTIFACT["sha256"] and metadata["expired"] is False
         and metadata["workflow_run"]["id"] == ARTIFACT["run_id"]
         and metadata["workflow_run"]["head_sha"] == ARTIFACT["head_sha"],
         "complete exact official historical artifact metadata")
    before_zip = zip_path.lstat()
    need(transport.digest_file(zip_path) == {key: ARTIFACT[key] for key in ("bytes", "sha256")},
         "all downloaded ZIP bytes before reading any saved data")
    inventory, payloads = {}, {}
    with zipfile.ZipFile(zip_path, "r") as archive:
        entries = archive.infolist()
        need(len(entries) == 4 and {row.filename for row in entries} == transport.ZIP_MEMBERS,
             "entire original four-member evidence ZIP, without duplicates")
        for row in entries:
            transport.normalized(row.filename)
            mode = (row.external_attr >> 16) & 0xffff
            need(not row.is_dir() and not stat.S_ISLNK(mode) and not row.flag_bits & 1,
                 "ordinary unencrypted original ZIP member")
            maximum = transport.MAX_TAR if row.filename == "native-evidence.tar" else transport.MAX_MANIFEST
            need(0 < row.file_size <= maximum, "entire bounded original ZIP extent")
            inventory[row.filename] = dict(bytes=row.file_size, compressed_bytes=row.compress_size,
                                           CRC=row.CRC, mode=mode)
            if row.filename != "native-evidence.tar":
                with archive.open(row) as stream:
                    raw = stream.read(maximum + 1)
                    need(len(raw) == row.file_size and stream.read(1) == b"",
                         "every metadata ZIP byte, CRC and EOF consumed")
                payloads[row.filename] = raw
                inventory[row.filename]["sha256"] = identity(raw)["sha256"]
        manifest_raw = payloads["manifest.json"]
        manifest = json.loads(manifest_raw)
        need(manifest["archive"]["path"] == "native-evidence.tar"
             and dict(bytes=manifest["archive"]["size"], sha256=manifest["archive"]["sha256"]) == EXPECTED_TAR
             and inventory["native-evidence.tar"]["bytes"] == EXPECTED_TAR["bytes"],
             "exact complete original failed-run TAR identity")
        need(payloads["SHA256SUMS"] == (EXPECTED_TAR["sha256"] + "  native-evidence.tar\n"
             + identity(manifest_raw)["sha256"] + "  manifest.json\n").encode("ascii"),
             "complete original manifest and TAR checksum file")
        roots, members = transport.roots_and_members(manifest, "pure-final-readback")
        need(Path(roots["workspace"]) == repository and len(members) == 29666,
             "exact failed-head workspace and whole unfiltered member count")
        for name in members:
            parts = transport.normalized(name).parts
            target = Path(roots[parts[0]]).joinpath(*parts[1:])
            need(not directory.is_relative_to(target) and not target.is_relative_to(directory),
                 "diagnostic output does not overlap any restored original input")
        complete_tar = transport.parse_tar(archive, manifest, members)
        need(complete_tar == EXPECTED_TAR, "every TAR header, file, link, padding and trailing byte verified")
        trusted_workspace = checkout_archive_sources(repository, members, catalog, transport)
        restored_files, existing = transport.restore(archive, manifest, roots, members)
        inventory["native-evidence.tar"]["sha256"] = complete_tar["sha256"]
    need(transport.stable_fields(before_zip) == transport.stable_fields(zip_path.lstat())
         and transport.digest_file(zip_path) == {key: ARTIFACT[key] for key in ("bytes", "sha256")}
         and metadata_path.read_bytes() == metadata_raw,
         "complete original ZIP and official metadata remain unchanged across both complete passes")
    historical_native = json.loads(payloads["native-member-readback.json"])
    need(historical_native["status"] == "PASS_COMPLETE_SEQUENTIAL_ARCHIVE_READBACK"
         and historical_native["archive"] == EXPECTED_TAR
         and historical_native["complete_members"] == len(members)
         and historical_native["missing_selected_native_paths"] == [],
         "complete original independently archived native-member receipt")
    native_rows = {}
    for suffix in ("application/native/heptatorch", "application/cold2/native/heptatorch"):
        name = "runner-temp/" + APP_NAME + "/" + suffix
        historical = historical_native["selected_native_binaries"][name]
        path = transport.contained_path(name, roots)
        current = transport.digest_file(path, physical=True)
        need(historical["archived"] == historical["original"] == EXPECTED_NATIVE
             and historical["every_byte_equal"] and historical["original_EOF"]
             and historical["original_physical_state_unchanged"]
             and {key: current[key] for key in EXPECTED_NATIVE} == EXPECTED_NATIVE
             and current["mode"] == int(members[name]["mode"], 8) == historical["mode"],
             "each entire restored ELF matches the original exact byte-and-mode evidence")
        native_rows[name] = dict(original_historical_receipt=historical, current_restored_physical=current)
    for name, raw in payloads.items():
        (directory / name).write_bytes(raw)
    report = dict(schema="heptatorch.complete2468.saved-artifact-restoration.v1",
        status="PASS_COMPLETE2468_SAVED_ARTIFACT_BYTES_AND_FIXED_SOURCE_RESTORATION",
        original_artifact=ARTIFACT, complete_zip={key: ARTIFACT[key] for key in ("bytes", "sha256")},
        complete_tar=complete_tar, complete_manifest=identity(manifest_raw),
        complete_original_metadata=identity(metadata_raw), complete_zip_inventory=inventory,
        complete_original_member_inventory=members, complete_member_count=len(members),
        original_source_roots=roots, original_requested_inputs=manifest["requested_inputs"],
        original_missing_inputs=manifest["missing_inputs"], complete_trusted_workspace=trusted_workspace,
        current_restored_file_census=restored_files, existing_identical_files_preserved=existing,
        complete_native_byte_and_mode_custody=native_rows,
        all_members_bytes_modes_headers_links_and_padding_verified=True,
        complete_unchanged_transport_restore_executed=True,
        every_repository_file_preexisted_as_exact_pinned_git_source=True,
        archived_code_executed=False, native_executed=False, compiler_executed=False,
        actual_Torch_executed=False, original_failed_workflow_reclassified=False,
        historical_inodes_not_relabelled_as_current=True, runtime_qualified=False)
    dump(directory / "restoration.json", report)
    return report, roots, members, restored_files


def extract_python(workflow, name):
    start = "      - name: " + name + "\n"
    need(workflow.count(start) == 1, "one entire original named workflow stage")
    text = workflow.split(start, 1)[1].split("\n      - name:", 1)[0]
    marker = " <<'PY'\n"
    need(text.count(marker) == 1, "one complete fixed original Python here-document")
    lines = text.split(marker, 1)[1].splitlines(keepends=True)
    end = [index for index, line in enumerate(lines) if line == "          PY\n"]
    need(len(end) == 1, "exact whole original here-document terminator")
    body = []
    for line in lines[:end[0]]:
        need(line.startswith("          ") or line == "\n", "entire original YAML indentation")
        body.append(line[10:] if line.startswith("          ") else line)
    raw = "".join(body).encode()
    ast.parse(raw, filename=WORKFLOW + ":" + name)
    return raw


def final_sources(workflow_raw):
    text = workflow_raw.decode("utf-8")
    original = extract_python(text, FINAL_STEP)
    cfg = extract_python(text, CFG_STEP)
    need(identity(original) == ORIGINAL_FINAL and identity(cfg) == ORIGINAL_CFG,
         "both complete original final reader stages exactly match the official failed source")
    before, after = FINAL_SOURCE_EDIT["before"].encode(), FINAL_SOURCE_EDIT["after"].encode()
    need(FINAL_SOURCE_EDIT["count"] == 1 and original.count(before) == 1 and before != after,
         "only the exact wrong final/intermediate identity relation changes")
    current = original.replace(before, after, 1)
    need(identity(current) == CORRECTED_FINAL and current.count(after) == 1
         and current.replace(after, before, 1) == original,
         "whole corrected final reader and complete exact original inverse")
    original_assertions = sum(isinstance(node, ast.Assert) for node in ast.walk(ast.parse(original)))
    current_assertions = sum(isinstance(node, ast.Assert) for node in ast.walk(ast.parse(current)))
    cfg_assertions = sum(isinstance(node, ast.Assert) for node in ast.walk(ast.parse(cfg)))
    need(original_assertions == 1957 and current_assertions == 1958 and cfg_assertions > 0,
         "every original assertion retained; the intermediate source gets its own explicit binding")
    return original, current, cfg, dict(
        whole_original_final=identity(original), whole_corrected_final=identity(current),
        whole_original_CFG=identity(cfg), edits=[FINAL_SOURCE_EDIT], complete_original_inverse=True,
        original_assertion_count=original_assertions, current_assertion_count=current_assertions,
        unchanged_CFG_assertion_count=cfg_assertions,
        every_other_original_source_byte_and_predicate_retained=True)


def run_complete_python(raw, filename, argv):
    old_argv = sys.argv
    try:
        sys.argv = list(argv)
        namespace = dict(__name__="saved2468_fixed_repository_reader", __file__=filename)
        exec(compile(raw, filename, "exec", dont_inherit=True, optimize=0), namespace)
    finally:
        sys.argv = old_argv


def bind_complete_original(repository, root, output, frozen):
    binding_path = repository / BINDING
    binding = fixed_module(binding_path, frozen[BINDING], "saved2468_complete_original_binding")
    need(identity(binding._derived) == ORIGINAL_COMPLETE_BINDER and binding.ROOT == repository,
         "complete original115314-byte derived binder, including every preserved old predicate")
    original_path = root / "evidence/cold-pair.json"
    original_raw = original_path.read_bytes()
    original = json.loads(original_raw)
    new_path = output / "complete-original-cold-pair-reread.json"
    old_argv = sys.argv
    try:
        sys.argv = [str(binding_path), "--application", str(root / "application"), "--output", str(new_path)]
        binding.main()
    finally:
        sys.argv = old_argv
    fresh_raw = new_path.read_bytes()
    fresh = json.loads(fresh_raw)
    need(canonical(fresh) == canonical(original),
         "the entire current original binder result equals the entire historical report without omitting fields")
    need(fresh["status"] == "PASS_COMPLETE2468_BITWISE_CFG_COLD_PAIR"
         and fresh["functions"] == 2468 and fresh["source_sha256"] == EXPECTED_SOURCE_SHA
         and fresh["native_sha256"] == EXPECTED_NATIVE["sha256"]
         and not fresh["native_executed"] and not fresh["runtime_qualified"],
         "strict complete two-cold/source/image report, with no numerical execution")
    return dict(original_report=identity(original_raw), complete_fresh_report=identity(fresh_raw),
                whole_canonical_report_equal=True, complete_original_binding=ORIGINAL_COMPLETE_BINDER,
                complete_artifact_count=fresh["cold_pair"]["compared_files"],
                complete_input_count=len(fresh["complete_inputs"]),
                original_readers_and_all_two_cold_predicates_executed=True), fresh


def source_scope_data(root, transport):
    application = root / "application"
    candidate = json.loads((application / "candidate.json").read_bytes())
    binding = json.loads((root / "evidence/cold-pair.json").read_bytes())
    values = {}
    proofs = {}
    for label in ("acquire2440", "union2465", "bitwise2443", "bitwise2468", "composed"):
        raw = (application / label / "aggregate.hepta").read_bytes()
        proof = json.loads((application / label / "source-admission.json").read_bytes())
        fact = identity(raw)
        need(fact == proof["source"] and fact["sha256"] == candidate["sources"][label]["sha256"],
             "complete exact independently stored source/proof/candidate scope: " + label)
        values[label], proofs[label] = fact, proof
    need(candidate["source_sha256"] == binding["source_sha256"] == EXPECTED_SOURCE_SHA
         == values["composed"]["sha256"]
         and values["union2465"] == proofs["composed"]["parent"]
         and values["acquire2440"] == proofs["composed"]["common_parent"]
         and values["bitwise2443"] == proofs["composed"]["bitwise_parent"]
         and values["bitwise2468"] == proofs["composed"]["intermediate"],
         "the whole final2468 and all actual intermediate identities are separately bound")
    context = dict(candidate=candidate, binding=binding, direct_compare_union=proofs["union2465"])
    old_assert = ast.parse(FINAL_SOURCE_EDIT["before"]).body
    need(len(old_assert) == 1 and isinstance(old_assert[0], ast.Assert),
         "one complete unchanged original failed predicate")
    original_value = eval(compile(ast.Expression(old_assert[0].test),
                         WORKFLOW + ":original-line2194", "eval", dont_inherit=True, optimize=0), context)
    need(original_value is False and values["composed"] != values["union2465"],
         "saved authenticated data reproduces the exact original final/intermediate mismatch")
    for node in ast.parse(FINAL_SOURCE_EDIT["after"]).body:
        need(isinstance(node, ast.Assert), "only explicit final and intermediate identity predicates")
        need(eval(compile(ast.Expression(node.test), WORKFLOW + ":corrected-source-scope",
                          "eval", dont_inherit=True, optimize=0), context) is True,
             "both corrected source-scope relations hold on the actual unchanged artifact")
    return dict(complete_source_identities=values, original_predicate_result=original_value,
        corrected_predicate_results=[True, True],
        exact_original_failure_reproduced_on_saved_data=True,
        no_source_or_admission_bytes_changed=True)


def recheck_restored(restoration, roots, members, transport):
    current = {}
    before = restoration["current_restored_file_census"]
    for name, row in members.items():
        path = transport.contained_path(name, roots)
        if row["kind"] == "file":
            value = transport.digest_file(path, physical=True)
            need(value == before[str(path)] and value["bytes"] == row["size"]
                 and value["sha256"] == row["sha256"] and value["mode"] == int(row["mode"], 8),
                 "every complete restored input unchanged after all pure readers")
            if "hardlink_to" in row:
                need(os.path.samefile(path, transport.contained_path(row["hardlink_to"], roots)),
                     "every original hardlink still has its exact sharing relation")
            current[str(path)] = value
        elif row["kind"] == "symlink":
            need(path.is_symlink() and os.readlink(path) == row["target"],
                 "all original link texts unchanged after all pure readers")
        else:
            state = path.lstat()
            need(path.is_dir() and not path.is_symlink()
                 and stat.S_IMODE(state.st_mode) == int(row["mode"], 8)
                 and state.st_uid == row["uid"] and state.st_gid == row["gid"]
                 and state.st_mtime_ns == row["mtime_ns"],
                 "all original ordinary directory modes, ownership and mtimes retained")
    need(current == before, "entire restored current physical/file census remains identical")
    return dict(complete_file_count=len(current), every_complete_file_bytes_mode_and_current_inode_unchanged=True,
                every_original_link_preserved=True, historical_physical_identity_not_relabelled=True)


def main():
    need(__debug__ and sys.version_info[:2] == (3, 12) and sys.flags.isolated
         and sys.flags.no_site and sys.dont_write_bytecode,
         "ordinary unoptimized CPython3.12 -I -S -B pure readback")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--catalog", type=Path, required=True)
    parser.add_argument("--checkout-head", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    repository = args.repository.resolve(strict=True)
    need(repository == Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True)
         and Path.cwd().resolve(strict=True) == repository,
         "the exact fixed original repository root is the execution directory")
    need(args.checkout_head.read_bytes() == (ARTIFACT["head_sha"] + "\n").encode("ascii"),
         "workflow independently checked out the exact immutable failed-run commit")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists() and not output.is_symlink()
         and not output.is_relative_to(repository) and not repository.is_relative_to(output),
         "fresh independent diagnostic output, outside every restored repository input")
    output.mkdir(parents=True)
    started = time.monotonic()
    phases = []
    try:
        transport, downloader, helper_sources = helpers()
        frozen = frozen_sources(repository)
        catalog_raw, catalog = trusted_catalog(args.catalog)
        (output / "trusted-checkout-catalog.raw").write_bytes(catalog_raw)
        (output / "trusted-checkout-head.txt").write_bytes(args.checkout_head.read_bytes())
        original, corrected, cfg, source_inverse = final_sources(frozen[WORKFLOW])
        (output / "original-final-reader.py").write_bytes(original)
        (output / "corrected-final-reader.py").write_bytes(corrected)
        (output / "unchanged-CFG-final-reader.py").write_bytes(cfg)
        dump(output / "complete-reader-source-inverse.json", source_inverse)
        phases.append(note("fixed-repository-sources-and-complete-reader-inverse",
                           status="PASS_FIXED_SOURCE_ONLY", original_assertions=1957,
                           corrected_assertions=1958,
                           unchanged_CFG_assertions=source_inverse["unchanged_CFG_assertion_count"]))
        metadata = downloader.download(output)
        phases.append(note("whole-original-ZIP-downloaded", status="PASS_EXACT_ARCHIVED_BYTES",
                           artifact_id=ARTIFACT["id"], complete_zip_bytes=ARTIFACT["bytes"]))
        restoration, roots, members, _ = complete_restore(output, metadata, transport, repository, catalog)
        root = Path(roots["runner-temp"]) / APP_NAME
        need(root.resolve(strict=True) == root, "complete restored original application path")
        phases.append(note("all-original-members-restored", status=restoration["status"],
                           complete_members=len(members),
                           complete_current_files=len(restoration["current_restored_file_census"])))
        scope = source_scope_data(root, transport)
        dump(output / "exact-original-and-corrected-scope.json", scope)
        phases.append(note("exact-original-line2194-reproduced",
                           status="PASS_ORIGINAL_FAILURE_DATA_REPRODUCTION",
                           source_identities=scope["complete_source_identities"],
                           old_predicate=False, corrected_final_predicate=True,
                           corrected_intermediate_predicate=True))

        def perform(label, callback):
            before = time.monotonic()
            note(label, status="STARTED_PURE_FIXED_REPOSITORY_READER")
            stdout_path, stderr_path = output / (label + ".stdout"), output / (label + ".stderr")
            try:
                with stdout_path.open("x") as stdout, stderr_path.open("x") as stderr:
                    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                        result = callback()
            except BaseException:
                note(label, status="FAIL_PURE_READER", elapsed_seconds=time.monotonic() - before)
                raise
            row = dict(label=label, elapsed_seconds=time.monotonic() - before,
                       stdout=transport.digest_file(stdout_path),
                       stderr=transport.digest_file(stderr_path),
                       native_executed=False, compiler_executed=False, actual_Torch_executed=False)
            phases.append(note(label, status="PASS_COMPLETE_PURE_READER", **row))
            return result, row

        (binder_proof, fresh_bound), binder_stage = perform("complete-original-binder",
            lambda: bind_complete_original(repository, root, output, frozen))
        _, final_stage = perform("complete-corrected-original-final",
            lambda: run_complete_python(corrected, str(repository / WORKFLOW) + ":complete-corrected-final",
                                        ["-", str(root)]))
        _, cfg_stage = perform("complete-unchanged-CFG-final",
            lambda: run_complete_python(cfg, str(repository / WORKFLOW) + ":complete-unchanged-CFG-final",
                                        ["-", str(root)]))
        need(frozen_sources(repository) == frozen, "all fixed original reader files remain unchanged")
        for relative, raw in helper_sources.items():
            need((READER_ROOT / relative).read_bytes() == raw,
                 "all separately reviewed helper bytes remain unchanged")
        current = recheck_restored(restoration, roots, members, transport)
        need(transport.digest_file(output / "artifact.zip") == {key: ARTIFACT[key] for key in ("bytes", "sha256")},
             "whole original ZIP still identical after every complete pure reader")
        report = dict(
            schema="heptatorch.complete2468.saved-final-source-binding-recheck.v1",
            status="PASS_COMPLETE_SAVED2468_CORRECTED_FINAL_AND_BOTH_COLD_SOURCE_READERS",
            qualification_scope="exact_saved2468_source_and_two_cold_artifacts_only",
            original_run_id=ARTIFACT["run_id"], original_job_id=ARTIFACT["job_id"],
            original_head_sha=ARTIFACT["head_sha"], original_workflow_conclusion="failure",
            original_final_predicate_stage="failure", original_CFG_final_stage="skipped",
            original_artifact=ARTIFACT, source_sha256=EXPECTED_SOURCE_SHA,
            native=EXPECTED_NATIVE, functions=2468, actual_units=fresh_bound["cold_pair"]["units"],
            complete_artifact_restore=identity((output / "restoration.json").read_bytes()),
            complete_original_manifest=identity((output / "manifest.json").read_bytes()),
            complete_trusted_source_catalog=identity(catalog_raw),
            complete_fixed_repository_readers={name: identity(raw) for name, raw in frozen.items()},
            complete_fixed_transport_helpers={name: identity(raw) for name, raw in helper_sources.items()},
            complete_download_helper_inverse=DOWNLOAD_DERIVATION,
            complete_final_reader_inverse=source_inverse,
            original_failure_reproduction_and_corrected_scope=scope,
            complete_original_binding_recheck=binder_proof,
            complete_current_cold_pair=fresh_bound["cold_pair"],
            complete_original_binder_stage=binder_stage,
            complete_corrected_original_final_stage=final_stage,
            complete_unchanged_final_CFG_stage=cfg_stage,
            complete_input_custody_after_all_pure_readers=current,
            phases=phases, elapsed_seconds=time.monotonic() - started,
            every_original_final_predicate_retained_except_explicit_scope_split=True,
            every_other_original_final_source_byte_retained=True,
            full_corrected_final_reader_and_original_CFG_reader_executed=True,
            complete_original_binder_result_equal_without_omitting_fields=True,
            complete_all_whole_function_source_inverses_and_two_cold_checks_reexecuted=True,
            all_native_compiler_and_resource_deadlines_unchanged=True,
            source_or_native_bytes_modified=False,
            archived_code_executed=False, native_executed=False, compiler_executed=False,
            actual_Torch_executed=False, native_numerical_populations_executed=False,
            historical_physical_inodes_not_relabelled=True,
            original_failed_workflow_reclassified=False, new_native_build_performed=False,
            runtime_qualified=False, full_pytorch_rewrite_complete=False)
        dump(output / "report.json", report)
        print(json.dumps({key: report[key] for key in (
            "schema", "status", "qualification_scope", "original_run_id", "original_job_id",
            "original_workflow_conclusion", "functions", "actual_units", "source_sha256",
            "native", "complete_original_binding_recheck", "original_failure_reproduction_and_corrected_scope",
            "native_executed", "compiler_executed", "actual_Torch_executed", "runtime_qualified")},
            sort_keys=True, allow_nan=False), flush=True)
    except BaseException as error:
        failure = dict(schema="heptatorch.complete2468.saved-final-source-binding-recheck.v1",
            status="FAIL_COMPLETE_SAVED2468_FINAL_RECHECK", original_artifact=ARTIFACT,
            error_type=type(error).__name__, error=str(error), complete_traceback=traceback.format_exc(),
            phases=phases, elapsed_seconds=time.monotonic() - started,
            archived_code_executed=False, native_executed=False, compiler_executed=False,
            actual_Torch_executed=False, original_failed_workflow_reclassified=False,
            runtime_qualified=False)
        if not (output / "failure.json").exists():
            dump(output / "failure.json", failure)
        raise


if __name__ == "__main__":
    main()
