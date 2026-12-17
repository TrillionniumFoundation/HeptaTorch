#!/usr/bin/env python3
"""Restore the full fixed reference from exact GitHub connector artifact files.

Only artifact acquisition changes. Every original ZIP, physical installation,
official wheel, mode, input census and complete before/after check remains in
the complete original restorer. No repository credential is read or copied.
"""
import argparse
import ast
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FIXED = ROOT / "tests/fixed_torch_ci_v2"
MANIFEST = "39455c849a15f0243d0eb57e243aca076d751ef2ca80544c73a4fc3328827c46"
ORIGINAL = dict(bytes=25198, sha256="c840290a1ab55995c703d482fd176f5853504b911f59b77de9bec968497a4ed0")
COMMON_SHA = "a2ae30cea112c9baa8678aaf970ca01d63e11b7255e885ff4c8958c75c10b471"


def load(path, name):
    raw = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    if raw != path.read_bytes():
        raise ValueError("whole original producer unchanged during loading")
    return module


def materialize(cache_path, destination, adapter, common):
    original_path = FIXED / "restore.py"
    original = common.read(original_path, ORIGINAL)
    cache_path = cache_path.resolve(strict=True)
    cache_raw = common.read(cache_path)
    cache = json.loads(cache_raw)
    pins = common.load_pins(FIXED)
    common.need(cache["schema"] == "heptatorch.fixed-reference.connector-cache.v1"
        and cache["status"] == "PASS_FOUR_COMPLETE_OFFICIAL_ARTIFACT_ZIPS_AND_SIX_METADATA_RECORDS"
        and cache["repository"] == pins["repository"] and cache["credentials_copied"] is False
        and cache["native_executed"] is False and cache["Torch_executed"] is False,
        "explicit official connector cache without reference or native qualification")
    expected_api = {"/actions/runs/" + str(pins[label]["run_id"]) for label in ("original", "preservation")}
    expected_api.update("/actions/artifacts/" + str(row["id"]) for row in pins["artifacts"])
    common.need(set(cache["metadata"]) == expected_api
        and set(cache["artifacts"]) == {str(row["id"]) for row in pins["artifacts"]},
        "only and every fixed official run, artifact record and complete archive")
    bound = {str(cache_path): common.bytes_pin(cache_raw)}
    for row in [*cache["metadata"].values(), *cache["artifacts"].values()]:
        path = Path(row["path"]).resolve(strict=True)
        common.need(path.parent == cache_path.parent,
                    "all exact connector inputs are ordinary files in the explicit cache")
        wanted = {key: row[key] for key in ("bytes", "sha256")}
        common.read(path, wanted)
        bound[str(path)] = wanted
    for row in pins["artifacts"]:
        common.need(common.simple(cache["artifacts"][str(row["id"])]) == common.simple(row),
                    "whole exact fixed official ZIP identity")
    functions = adapter.definitions(original)
    api = '''def api(suffix, token):
    need(token is None and suffix in CONNECTOR_CACHE['metadata'],
         'one declared complete official connector metadata record')
    row = CONNECTOR_CACHE['metadata'][suffix]
    raw = common.read(Path(row['path']), common.simple(row))
    return json.loads(raw), raw'''
    download = '''def download(row, path, token):
    need(token is None, 'no repository credential is used by complete cache restoration')
    cached = CONNECTOR_CACHE['artifacts'][str(row['id'])]
    need(common.simple(cached) == common.simple(row), 'same complete fixed official ZIP identity')
    source_path = Path(cached['path']).resolve(strict=True)
    before = common.identity(source_path)
    need(common.simple(before) == common.simple(row), 'whole official connector artifact before copy')
    digest = hashlib.sha256()
    size = 0
    with source_path.open('rb') as source, path.open('xb') as target:
        while block := source.read(common.CHUNK):
            size += len(block)
            need(size <= row['bytes'], 'entire fixed official artifact byte bound')
            digest.update(block)
            target.write(block)
    need(dict(bytes=size, sha256=digest.hexdigest()) == common.simple(row)
         and common.identity(source_path) == before, 'whole unchanged official artifact copied exactly')
    return dict(artifact_id=row['id'], transport='official-GitHub-connector-complete-cache',
                **common.simple(common.identity(path)))'''
    old_setup = ("    need(os.environ.get('GITHUB_REPOSITORY') == PINS['repository'], 'explicit authorized official CI repository')\n"
                 "    token = os.environ['GH_TOKEN']")
    new_setup = ("    need(CONNECTOR_CACHE['repository'] == PINS['repository'], 'explicit authorized official connector repository')\n"
                 "    token = None")
    header = ("HERE = Path(" + repr(str(FIXED)) + ")\n"
        + "CONNECTOR_CACHE_PATH = Path(" + repr(str(cache_path)) + ")\n"
        + "CONNECTOR_CACHE_SHA256 = " + repr(common.bytes_pin(cache_raw)["sha256"]) + "\n"
        + "CONNECTOR_BOUND_INPUTS = " + repr(bound))
    anchor = "PART_BYTES = PINS['part_bytes']"
    cache_init = (anchor + "\nCONNECTOR_CACHE_RAW = common.read(CONNECTOR_CACHE_PATH)\n"
        + "need(hashlib.sha256(CONNECTOR_CACHE_RAW).hexdigest() == CONNECTOR_CACHE_SHA256, 'whole pinned connector cache manifest')\n"
        + "CONNECTOR_CACHE = json.loads(CONNECTOR_CACHE_RAW)")
    old_capture = "    producers = common.source_manifest(HERE, args.source_manifest_sha256)"
    new_capture = (old_capture + "\n    for path, wanted in CONNECTOR_BOUND_INPUTS.items():\n"
        + "        common.read(Path(path), wanted)\n        producers[path] = common.identity(path)\n"
        + "    producers[str(Path(__file__).resolve())] = common.identity(Path(__file__).resolve())")
    generated, proof = adapter.derive(original, [
        ("HERE = Path(__file__).resolve().parent", header, 1),
        (anchor, cache_init, 1), (functions["api"], api, 1), (functions["download"], download, 1),
        (old_setup, new_setup, 1), (old_capture, new_capture, 1),
    ])
    derived_functions = adapter.definitions(generated)
    common.need(set(derived_functions) == set(functions), "all complete original restorer functions retained")
    for name in set(functions) - {"api", "download", "run"}:
        common.need(derived_functions[name] == functions[name],
                    "whole original ZIP/DEFLATE/member/physical restore function: " + name)
    start = "    metadata = output / 'official-metadata'"
    old, new = original.decode(), generated.decode()
    old_run, new_run = functions["run"], derived_functions["run"]
    common.need(old_run[old_run.index(start):] == new_run[new_run.index(start):],
                "every original artifact, ZIP, wheel, 17467-file and 12567-member predicate byte-identical")
    proof.update(complete_original_restoration_loop_byte_identical=True,
        complete_original_member_and_ZIP_decoders_byte_identical=True,
        only_official_API_and_download_transport_changed=True,
        entire_official_metadata_and_archives_required=True,
        original_private_files_required=17467, original_official_members_required=12567,
        credential_access=False, original_pass_transferred=False)
    destination.write_bytes(generated)
    return proof, bound


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--repository", type=Path, required=True)
    parser.add_argument("--cache", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if not (__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode):
        raise ValueError("use Python -I -S -B with every original assertion enabled")
    adapter = load(HERE / "native96_adapter.py", "view2776_fixed_reference_source_adapter")
    if hashlib.sha256((FIXED / "common.py").read_bytes()).hexdigest() != COMMON_SHA:
        raise ValueError("whole original common identity predicates before importing")
    common = load(FIXED / "common.py", "view2776_fixed_reference_common")
    common.need(args.repository.resolve(strict=True) == ROOT, "explicit actual complete reference checkout")
    sources = common.source_manifest(FIXED, MANIFEST)
    for path in (Path(__file__).resolve(), HERE / "native96_adapter.py"):
        sources[str(path)] = common.identity(path)
    args.output = args.output.absolute()
    common.need(shutil.disk_usage(args.output.parent).free >= 25 * (1 << 30),
                "preserve at least 25 GiB for the independent complete Generator gate")
    args.output.mkdir(parents=True, exist_ok=False)
    source = args.output / "source"
    source.mkdir()
    derived = source / "complete-derived-restore.py"
    proof, bound = materialize(args.cache, derived, adapter, common)
    common.save(source / "whole-original-restorer-inverse.json", proof)
    directory = args.output / "process"
    directory.mkdir()
    command = [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B", str(derived),
        "--repository", str(ROOT), "--output", str(args.output / "environment"),
        "--source-manifest-sha256", MANIFEST]
    common.save(directory / "request-intent.json", dict(argv=command, cwd=str(ROOT), timeout_seconds=1800))
    supervisor = load(FIXED / "basis-process.py", "view2776_fixed_reference_original_supervisor")
    receipt = supervisor.execute(command, directory, 1800, cwd=ROOT)
    common.save(args.output / "source-admission.json", dict(
        schema="heptatorch.fixed-reference.complete-connector-restoration.v1",
        complete_source_inverse=proof, original_sources=sources, complete_connector_inputs=bound,
        process=receipt, native_executed=False, Torch_executed=False,
        historical_numerical_qualification_transferred=False))
    common.need(common.complete_receipt(receipt, command),
                "actual complete physical restoration, authoritative exit and both EOF")
    for channel in ("stdout", "stderr"):
        common.need(common.simple(common.identity(directory / ("runner." + channel))) ==
                    dict(bytes=receipt[channel + "_bytes"], sha256=receipt[channel + "_sha256"]),
                    "whole original physical restoration stream")
    common.unchanged(sources)
    environment_path = args.output / "environment/environment.json"
    environment = json.loads(common.read(environment_path))
    common.need(environment["private_files"] == 17467 and environment["official_installed_members"] == 12567,
                "every original physical environment member restored")
    common.need(shutil.disk_usage(args.output).free >= 25 * (1 << 30), "independent Generator disk floor remains")
    print(json.dumps(dict(status="PASS_COMPLETE_ORIGINAL_REFERENCE_ENVIRONMENT_FROM_OFFICIAL_CONNECTOR",
        environment=str(environment_path), environment_identity=common.simple(common.identity(environment_path)),
        files=17467, official_members=12567, native_executed=False, Torch_executed=False), sort_keys=True), flush=True)


if __name__ == "__main__":
    main()
