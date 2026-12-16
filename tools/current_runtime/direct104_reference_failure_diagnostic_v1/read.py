#!/usr/bin/env python3
"""Diagnose the exact failed104 reference archive using frozen pure readers; run no Torch or native image."""
import argparse
import collections
import decimal
import gzip
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import tarfile
import traceback
import urllib.parse
import urllib.request
import zipfile

ROOT = Path(__file__).resolve().parents[3]
REPO = "TrillionniumFoundation/HeptaTorch"
RUN = 49726527910
JOB = 153182273594
HEAD = "696f6f7ae634d90fbb08262c034775add4939a53"
ARTIFACT = 16967633259
ZIP_BYTES = 984439852
ZIP_SHA = "ed5400458085e044c7a95d53c2733e2b7dcb39eac259deeadef5ce3c52af9607"
TAR_SHA = "46b2483dfa603730596a6158c8fec4e3f5e0add66518c91903634b22d4cf0f7a"
MEMBERS = 19016
API = "https://api.github.com/repos/" + REPO
EVIDENCE = "runner-temp/hia-typed-triangle-direct-layout-reference/evidence/"
PREFIX = EVIDENCE + "typed-reference/"
SELECTED = {
    PREFIX + "execution/runner.json": "runner.json",
    PREFIX + "execution/runner.stdout": "runner.stdout",
    PREFIX + "execution/runner.stderr": "runner.stderr",
    PREFIX + "report.json": "collection-report.json",
    PREFIX + "observed/report.json": "observed-report.json",
    PREFIX + "observed/cases.jsonl.gz": "cases.jsonl.gz",
    PREFIX + "observed/population.json": "population.json",
    PREFIX + "observed/installed-before.json": "installed-before.json",
    PREFIX + "observed/installed-after.json": "installed-after.json",
    PREFIX + "observed/maps-before.txt": "maps-before.txt",
    PREFIX + "observed/maps-after.txt": "maps-after.txt",
}
SOURCES = {
    "workspace/tests/current_runtime_process.py": "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523",
    "workspace/tests/rankn_expand_v1/reference.py": "37946d1ecd281a439c4e7cba8a5ad14beb0af687fb708b9416851ca28417dccd",
    "workspace/tests/typed_backward_ieee_v1/scenarios.py": "2698e77d45afba1d9075064bab5001d5d9d1831560c5d7d84c43059e6f9c10df",
    "workspace/tests/typed_triangle60011_version_probe_v1/observe.py": "fec1cb33909d14a93e43ba28d3f672b2a386d629bb9063c5bc5e3bf8d022de63",
    "workspace/compatibility/pytorch-official-wheel-members.json": "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0",
    "workspace/compatibility/pytorch-oracle-lock.json": "ca2e54ce65083bbe0ab3d47b6878971271765ab35a9dd70725fa345fceed3944",
    "workspace/tools/strict_private_reference_v1/prepare.py": "e70dc60dd3d210965db2f912f9a9fe653a844bc41ac28ab629acf94b354a292d",
    "workspace/tools/strict_private_reference_v1/dependencies.py": "e30f36a815b25bf96c54fee4b5cde19fc9151aa129c2b2c47388433471ba1e6c",
    "workspace/tests/rankn_float_copysign_v1/reference_environment.py": "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1",
    "workspace/tests/typed_triangle60011_v2/cases.py": "85fc2beb1cd5210aeab412f9079d472498de5bf7e4b69f7692758153e8e9af3c",
    "workspace/tests/typed_triangle60011_v2/model.py": "569a9a43a1699252cb9e8bd09a4999db37dff3b3dcb4e148b8bfbb5ef29ff371",
    "workspace/tests/typed_triangle60011_v2/reference.py": "1e37a39725aba067175bbe7bc20936b3faf37eaee037acb145b1f05cdced53f9",
    "workspace/tests/typed_triangle60011_v2/reference_rows.py": "d778d99971c054cb4f45125881ded418cb0e48c6eba18dc2ca165e7fdeadd1e0",
    "workspace/tests/typed_triangle60011_v2/reference_admission.py": "b5fa0c40d973926c880dc520c8f8f5c67d875a81031e96393f4957114eaef8de",
    "workspace/tests/typed_triangle60011_v2/collect.py": "2a9f1e0d122bebaf354598894457ab1afceb745aa9b9e0017dfd43d22118eac2",
    "workspace/tests/typed_triangle60011_v2/reference_custody.py": "328c85fff080cd9d1114742c73b3f354416b2f55182e10e37fb7be44fed5261e",
    "workspace/tests/typed_triangle60011_v2/reference_check.py": "f1e9b2be7d156c644eca014d709e803d45a249222d1922a8321de80d7cdd753f",
    "workspace/tests/typed_triangle60011_v2/reference-edits.json": "21b098bb2ce607019f0563fee899f46ed1deddc50537432ed078641410669483",
    "workspace/tests/typed_triangle60011_v2/original/cases3040.py": "142f8d273b904fc1180fde8cdbd2bed855e85ae42d76ceda12d56f3a6770674a",
    "workspace/tests/typed_triangle60011_v2/README.md": "fd48860b8adfef74d8371e54dbcde303f31fb177a11ce1e5c42223f776a8e42c",
    "workspace/.github/workflows/hia-typed-triangle-reference.yml": "c711f426dfa0f9626fab17d93e82a0b20a6eb6f63946cec9d50f44627e9aadc1",
    "workspace/reports/typed_triangle60011_v2/reference-source-review.json": "c9e68627cd2e98e1ef2607536146be3ff40ff02fc1941a8b3c68f653f61ce611",
    "workspace/tests/typed_triangle60011_layout_probe_v1/observe.py": "5e6f6d14bfcfbec4ba90ae92110bd12a2901e4299804894ea34667f2d4726afc",
    "workspace/tests/typed_triangle60011_layout_probe_v1/source-edits.json": "8e9a51d05c9fccdaf765df77b03fac91c7e4c257107287b12d321f545bc0d8ab",
    "workspace/tests/typed_triangle60011_layout_probe_v1/workflow-source-inverse.json": "12e5afbefc3c210f953171deca412c5d5ce9829ab1df29b9e03cc72ec7643a4c",
    "workspace/tests/typed_triangle60011_layout_probe_v1/README.md": "e7e26fed071ee984dd2549c8ff320657dd03964d0d74bad57da437f2c1d84fbc",
    "workspace/.github/workflows/hia-typed-triangle-direct-layout-probe.yml": "484bdde0c60e24ca6fe629b9604e52cf6cd10487fc64f1685da230e811764481",
    "workspace/tests/typed_triangle60011_native_v1/negative.py": "4cd96b30192861bc7f2e9a5c93abdc9a32db83cc2462d3d2091a69c78ea056ad",
    "workspace/tests/typed_triangle_direct_layout_v1/cases.py": "6e973d1cac73c06bd9197a783e58a8892107bf4efb72fe80f0d94f2e732324e4",
    "workspace/tests/typed_triangle_direct_layout_v1/model.py": "8314d7e71dba0b73cf5c93b740b5743602e5c945181daac71486b05e32287a28",
    "workspace/tests/typed_triangle_direct_layout_v1/reference.py": "7d44e0ac50993f37ff01de0b3f4616f53de83c1a71bd1417d38e2f5177d91a24",
    "workspace/tests/typed_triangle_direct_layout_v1/reference_rows.py": "2a5ca9896a605e3d081503477ab962e54d9d5e196a1fc7c4d31dfeb5dea26950",
    "workspace/tests/typed_triangle_direct_layout_v1/reference_admission.py": "7351ba128983125e7b34d8bb2e7c7546880d93be128eee3efc06aef54b6eb703",
    "workspace/tests/typed_triangle_direct_layout_v1/collect.py": "5436c708772ed5ec53f92cdb9fd7efe732d0dd035d4831b67b922d26916fb053",
    "workspace/tests/typed_triangle_direct_layout_v1/reference_custody.py": "f458e2c476427039785d93d60a3c18ea14fff1afe0e7f6d5918876776ecc4b88",
    "workspace/tests/typed_triangle_direct_layout_v1/reference_check.py": "4a85f688689d5c27c7b866304bb480c67bba1fc44443fe7b715e1ce85c329b58",
    "workspace/tests/typed_triangle_direct_layout_v1/reference-edits.json": "2a2eb4fd91203af04f74f2ce3409dfb07f50810bb762fa3cec8875f1ecfb57ec",
    "workspace/tests/typed_triangle_direct_layout_v1/README.md": "441b3c76ecc33dc256b33b6a250acfd95b8eee19c4182c3c9c6821cb3bf5028b",
    "workspace/tests/typed_triangle_direct_layout_v1/reference-workflow-edits.json": "624f9d92781baed5c0beb494babab1655ab9daa1c833265e28facc5f4a392f34",
    "workspace/.github/workflows/hia-typed-triangle-direct-layout-reference.yml": "475297e7cb404e30658ad328e64cdec6eff339f41708dfaf5682552a70a81d75",
    "workspace/tests/rankn_triangle_autograd_v1/cases.py": "07946baf32345e4b7cc0099eda118a406dae92863d98390cee44da5330d16e80",
    "workspace/tests/rankn_triangle_v1/cases.py": "90ff2154d1ba195afad894e42bcf2d5885c5b4cfca15712cedbd5b0e00acf9b1"
}


def need(value, reason):
    if not value:
        raise ValueError(reason)


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def identity(path):
    size, state = 0, hashlib.sha256()
    with path.open("rb") as stream:
        for raw in iter(lambda: stream.read(1 << 20), b""):
            state.update(raw)
            size += len(raw)
    return dict(bytes=size, sha256=state.hexdigest())


def dump(path, value):
    with path.open("x", encoding="utf-8") as stream:
        stream.write(canonical(value) + "\n")


class Redirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        need(urllib.parse.urlsplit(newurl).scheme == "https", "HTTPS artifact redirect")
        result = super().redirect_request(req, fp, code, msg, headers, newurl)
        if result is not None and urllib.parse.urlsplit(newurl).netloc != "api.github.com":
            result.remove_header("Authorization")
        return result


def download(path, target, maximum):
    request = urllib.request.Request(API + path, headers={
        "Authorization": "Bearer " + os.environ["GH_TOKEN"],
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "HeptaTorch-fixed-direct104-failure-reader",
    })
    count, state = 0, hashlib.sha256()
    with urllib.request.build_opener(Redirect()).open(request, timeout=120) as response:
        with target.open("xb") as stream:
            for raw in iter(lambda: response.read(1 << 20), b""):
                count += len(raw)
                need(count <= maximum, "bounded complete GitHub response")
                stream.write(raw)
                state.update(raw)
    return dict(bytes=count, sha256=state.hexdigest())


class DigestReader:
    def __init__(self, stream):
        self.stream, self.size, self.state = stream, 0, hashlib.sha256()

    def read(self, amount=-1):
        raw = self.stream.read(amount)
        self.size += len(raw)
        self.state.update(raw)
        return raw


def normalized(name):
    path = PurePosixPath(name)
    need(name and not path.is_absolute() and str(path) == name
         and all(part not in (".", "..") for part in path.parts)
         and "\0" not in name, "exact normalized original archive member")
    return name


def unpack(zip_path, output):
    selected = output / "selected"
    selected.mkdir()
    with zipfile.ZipFile(zip_path) as zipped:
        names = zipped.namelist()
        dump(output / "zip-index.json", [dict(path=info.filename, size=info.file_size,
             compressed=info.compress_size, crc=info.CRC) for info in zipped.infolist()])
        need(len(names) == len(set(names)) == 3
             and set(names) == {"manifest.json", "native-evidence.tar", "SHA256SUMS"},
             "entire original three-file evidence archive")
        manifest_raw = zipped.read("manifest.json")
        checksum_raw = zipped.read("SHA256SUMS")
        (output / "manifest.json").write_bytes(manifest_raw)
        (output / "SHA256SUMS").write_bytes(checksum_raw)
        manifest = json.loads(manifest_raw)
        need(manifest["schema"] == "heptatorch-evidence-archive-v1"
             and manifest["qualification"] == "transport-only"
             and manifest["missing_inputs"] == []
             and manifest["archive"]["path"] == "native-evidence.tar"
             and manifest["archive"]["sha256"] == TAR_SHA
             and len(manifest["members"]) == MEMBERS,
             "exact original transport-only manifest and whole tar anchor")
        expected_checksums = (TAR_SHA + "  native-evidence.tar\n"
                              + digest(manifest_raw) + "  manifest.json\n").encode("ascii")
        need(checksum_raw == expected_checksums, "complete original archive checksum bytes")
        records = manifest["members"]
        need(len({record["path"] for record in records}) == len(records),
             "every original manifest path is unique")
        dump(output / "member-index.json", [dict(path=row["path"], kind=row["kind"],
             mode=row["mode"], size=row.get("size")) for row in records])
        visited, facts, source_facts, retained = [], {}, {}, {}
        with zipped.open("native-evidence.tar") as source:
            reader = DigestReader(source)
            with tarfile.open(fileobj=reader, mode="r|") as archive:
                for index, member in enumerate(archive):
                    need(index < len(records), "no surplus original tar member")
                    record = records[index]
                    name = normalized(member.name)
                    need(name == record["path"] and name not in facts
                         and format(member.mode, "04o") == record["mode"]
                         and member.uid == record["uid"] and member.gid == record["gid"],
                         "complete manifest order, path, mode and ownership")
                    nanos = int(decimal.Decimal(member.pax_headers.get("mtime", str(member.mtime))) * 1000000000)
                    need(nanos == record["mtime_ns"], "complete original PAX timestamp")
                    fact = dict(kind=record["kind"], mode=record["mode"])
                    if member.isdir():
                        need(record["kind"] == "directory", "original directory kind")
                    elif member.issym():
                        need(record["kind"] == "symlink" and member.linkname == record["target"]
                             and digest(os.fsencode(member.linkname)) == record["target_sha256"],
                             "original symbolic link is recorded without following it")
                    elif member.islnk():
                        need(record["kind"] == "file" and member.linkname == record["hardlink_to"]
                             and member.linkname in facts, "original hardlink refers to an earlier whole file")
                        prior = facts[member.linkname]
                        need(prior["bytes"] == record["size"] and prior["sha256"] == record["sha256"],
                             "complete original hardlink payload identity")
                        fact.update(bytes=prior["bytes"], sha256=prior["sha256"])
                        need(name not in SELECTED and name not in SOURCES, "selected original files are direct regular payloads")
                    else:
                        need(member.isfile() and record["kind"] == "file" and "hardlink_to" not in record
                             and member.size == record["size"], "original regular file type and complete length")
                        payload = archive.extractfile(member)
                        need(payload is not None, "entire original member payload is readable")
                        count, state = 0, hashlib.sha256()
                        target = (selected / SELECTED[name]).open("xb") if name in SELECTED else None
                        try:
                            for raw in iter(lambda: payload.read(1 << 20), b""):
                                count += len(raw)
                                state.update(raw)
                                if target is not None:
                                    target.write(raw)
                        finally:
                            if target is not None:
                                target.close()
                            payload.close()
                        need(count == record["size"] and state.hexdigest() == record["sha256"],
                             "all complete archived file payload bytes and hashes match")
                        fact.update(bytes=count, sha256=state.hexdigest())
                        if name in SELECTED:
                            need(identity(selected / SELECTED[name]) == dict(bytes=count, sha256=state.hexdigest()),
                                 "retained selected bytes equal the original entire archive member")
                            retained[name] = dict(output="selected/" + SELECTED[name], **fact)
                        if name in SOURCES:
                            need(fact["sha256"] == SOURCES[name], "whole actual frozen producer source")
                            source_facts[name] = fact
                    facts[name] = fact
                    visited.append(name)
            for _ in iter(lambda: reader.read(1 << 20), b""):
                pass
        need(visited == [record["path"] for record in records]
             and reader.size == manifest["archive"]["size"]
             and reader.state.hexdigest() == TAR_SHA
             and set(source_facts) == set(SOURCES),
             "all19016 members, complete original tar bytes and all fixed producer files consumed")
    return dict(manifest=identity(output / "manifest.json"), tar=dict(bytes=reader.size, sha256=TAR_SHA),
                members=len(visited), selected=retained, source_files=source_facts,
                optional_selected_absent=sorted(set(SELECTED) - set(retained)),
                all_original_file_hashes_modes_links_and_timestamps_verified=True)


def fixed_sources():
    result = {}
    for archived, expected in SOURCES.items():
        need(archived.startswith("workspace/"), "exact archived repository source prefix")
        relative = archived[len("workspace/"):]
        path = ROOT / relative
        before = path.lstat()
        need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1,
             "ordinary checked-out diagnostic dependency")
        fact = identity(path)
        need(fact["sha256"] == expected, "entire current source equals exact archived source: " + relative)
        result[relative] = fact
    return result


def pure_module(relative, label):
    path = ROOT / relative
    raw = path.read_bytes()
    need(digest(raw) == SOURCES["workspace/" + relative], "complete fixed pure reader bytes")
    spec = importlib.util.spec_from_file_location(label, path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    need(path.read_bytes() == raw and "torch" not in sys.modules,
         "pure checked-out reader only, unchanged source and no Torch import")
    return module


def field_difference(name, actual, expected):
    if name not in ("physical_hex", "logical_hex"):
        return dict(actual=actual, expected=expected)
    left, right = bytes.fromhex(actual), bytes.fromhex(expected)
    positions = [at for at in range(0, min(len(left), len(right)), 2)
                 if left[at:at+2] != right[at:at+2]]
    return dict(actual=dict(bytes=len(left), sha256=digest(left)),
        expected=dict(bytes=len(right), sha256=digest(right)),
        changed_raw16_words=len(positions), length_differs=len(left) != len(right),
        first64=[dict(index=at//2,
                      actual_word=int.from_bytes(left[at:at+2], "little"),
                      expected_word=int.from_bytes(right[at:at+2], "little"))
                 for at in positions[:64]])


def observe_model(path, population, output):
    """Run complete unmodified pure validation and diagnose its actual differences; never qualify a failing row."""
    source_before = fixed_sources()
    model = pure_module("tests/typed_triangle_direct_layout_v1/model.py",
                        "exact_direct104_failed_model")
    reader = pure_module("tests/typed_triangle_direct_layout_v1/reference_rows.py",
                         "exact_direct104_failed_reader")
    need(model.fixtures.cases() == population and len(population) == 104,
         "entire generated population equals all exact retained104 recipes")
    source_after_import = fixed_sources()
    need(source_after_import == source_before, "entire source census stable after pure import")
    original_file = identity(path)
    counts, outcomes, first = collections.Counter(), [], None
    complete_stream = hashlib.sha256()
    decoded_bytes = 0
    with gzip.open(path, "rb") as stream:
        for index, raw in enumerate(stream):
            need(index < 104 and raw.endswith(b"\n") and raw.strip(),
                 "complete original bounded canonical JSON line")
            row = json.loads(raw)
            need(raw == (canonical(row) + "\n").encode("utf-8"),
                 "every original complete JSON line is retained byte for byte")
            recipe = population[index]
            need(row["id"] == recipe["id"] and row["recipe"] == recipe
                 and row["recipe_sha256"] == model.fixtures.digest(recipe)
                 and row["actual_torch_executed"] is True and row["native_executed"] is False,
                 "each actual retained row has the exact full recipe and original order")
            complete_stream.update(raw)
            decoded_bytes += len(raw)
            outcome = row["outcome"]
            need(outcome["status"] == "success" and len(outcome["backward"]) == 8
                 and all(item["status"] == "success" for item in outcome["backward"]),
                 "all104 actual public graph executions and832 backwards really succeeded")
            counts["actual_success"] += 1
            counts["actual_backward_success"] += len(outcome["backward"])
            proof, rejection = None, None
            try:
                proof = model.validate_row(recipe, row, reader.validate_snapshot)
            except (ValueError, AssertionError) as error:
                rejection = dict(exception_type=type(error).__name__, message=str(error),
                                 traceback=traceback.format_exc())
            expected = model.gradients(recipe)
            need(len(expected) == 8 and len(outcome["phases"]) == 16,
                 "all original expected gradients and actual lifetime phases")
            details, current = [], None
            for phase in outcome["phases"]:
                label = phase["label"]
                if label.startswith("backward-"):
                    current = int(label[len("backward-"):])
                    need(0 <= current < 8, "exact original backward phase index")
                elif label == "cleared-root":
                    current = None
                for role in ("gradient", "old_public_gradient", "new_public_gradient"):
                    actual = phase[role]
                    if actual is None:
                        continue
                    target = min(current if current is not None else 3, 3) if role == "old_public_gradient" else current
                    need(target is not None, "a visible actual current gradient must have a real preceding backward")
                    reader.validate_snapshot(actual)
                    wanted = expected[target]
                    different = {name: field_difference(name, actual[name], wanted[name])
                                 for name in model.CORE_FIELDS if actual[name] != wanted[name]}
                    if different:
                        details.append(dict(phase=label, role=role, backward_index=target,
                                            fields=different))
            item = dict(index=index, id=recipe["id"], category=recipe["category"],
                        layout=recipe["layout"], dtype=recipe["dtype"], rank=recipe["rank"],
                        action=recipe["triangles"][0]["action"],
                        complete_row=dict(bytes=len(raw), sha256=digest(raw)),
                        exact_original_validator_passed=rejection is None,
                        actual_gradient_versions=[step["gradient"]["version"] for step in outcome["backward"]],
                        model_gradient_versions=[gradient["version"] for gradient in expected],
                        actual_first_strides=outcome["backward"][0]["gradient"]["strides"],
                        model_first_strides=expected[0]["strides"],
                        full_gradient_mismatch_count=len(details))
            if rejection is None:
                need(not details, "unmodified complete validator and independent complete field comparison agree")
                counts["original_model_pass"] += 1
                item["original_full_model_proof"] = proof
            else:
                counts["original_model_rejection"] += 1
                item["original_validator_rejection"] = rejection
                item["all_gradient_mismatches"] = details
                dump(output / ("case-%06d-model-difference.json" % index), item)
                if first is None:
                    (output / "first-original-failed-row.json").write_bytes(raw)
                    dump(output / "first-original-model-gradients.json", expected)
                    first = item
            outcomes.append(item)
            print(canonical(dict(status="DIAGNOSED_COMPLETE_ORIGINAL_DIRECT104_ROW",
                index=index, id=recipe["id"], original_model_passed=rejection is None,
                gradient_mismatches=len(details))), flush=True)
    need(len(outcomes) == counts["actual_success"] == 104
         and counts["actual_backward_success"] == 832,
         "all original104 records and832 actual backwards were read")
    need(first is not None and counts["original_model_rejection"] > 0,
         "actual original model failure reproduced; no failed run changed into PASS")
    need(identity(path) == original_file and fixed_sources() == source_before
         and "torch" not in sys.modules,
         "all observation and whole reader bytes unchanged, no Torch executed")
    dump(output / "complete104-model-readback.json", outcomes)
    return dict(actual_complete_rows=104, actual_backward_successes=832,
        decoded_bytes=decoded_bytes, decoded_sha256=complete_stream.hexdigest(),
        original_model_counts=dict(counts), first_actual_model_rejection=first,
        complete_readback=identity(output / "complete104-model-readback.json"),
        first_original_row=identity(output / "first-original-failed-row.json"),
        first_full_expected_gradients=identity(output / "first-original-model-gradients.json"),
        source_census=source_before, complete_original_gzip_consumed=True,
        original_validator_functions_unmodified=True, original_failure_reclassified=False,
        reference_or_native_qualified=False)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated unoptimized Python -I -S -B")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "new canonical diagnostic output")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.direct104-reference-model-failure-readback.v1", status="RUNNING",
        run=RUN, job=JOB, head=HEAD, artifact=ARTIFACT,
        original_run_conclusion="failure", native_executed=False, Torch_executed=False,
        retained_producer_imported=False, original_failure_reclassified=False,
        checked_out_pinned_pure_model_executed=True,
        native_or_reference_qualification_transferred=False,
        skipped_original_outer_private_after_not_invented=True)
    try:
        for endpoint, name in ((f"/actions/runs/{RUN}", "official-run.json"),
                               (f"/actions/jobs/{JOB}", "official-job.json"),
                               (f"/actions/artifacts/{ARTIFACT}", "official-artifact.json")):
            download(endpoint, output / name, 8 << 20)
        run = json.loads((output / "official-run.json").read_bytes())
        job = json.loads((output / "official-job.json").read_bytes())
        artifact = json.loads((output / "official-artifact.json").read_bytes())
        need(run["id"] == RUN and run["head_sha"] == HEAD
             and run["status"] == "completed" and run["conclusion"] == "failure"
             and job["id"] == JOB and job["run_id"] == RUN and job["head_sha"] == HEAD
             and job["status"] == "completed" and job["conclusion"] == "failure",
             "exact original official failed run and job")
        need(artifact["id"] == ARTIFACT and artifact["size_in_bytes"] == ZIP_BYTES
             and artifact["digest"] == "sha256:" + ZIP_SHA and artifact["expired"] is False
             and artifact["workflow_run"]["id"] == RUN and artifact["workflow_run"]["head_sha"] == HEAD,
             "exact original official artifact and immutable ZIP identity")
        zip_path = output / "retained-original.zip"
        report["zip"] = download(f"/actions/artifacts/{ARTIFACT}/zip", zip_path, ZIP_BYTES)
        need(report["zip"] == dict(bytes=ZIP_BYTES, sha256=ZIP_SHA), "complete original984439852-byte ZIP")
        report["archive"] = unpack(zip_path, output)
        need(not report["archive"]["optional_selected_absent"],
             "all original complete process, collection and observation files retained")
        selected = output / "selected"
        receipt = json.loads((selected / "runner.json").read_bytes())
        for name in ("stdout", "stderr"):
            need(identity(selected / ("runner." + name)) == dict(bytes=receipt[name + "_bytes"],
                 sha256=receipt[name + "_sha256"]), "full original supervisor stream bytes")
        need(receipt["timeout_seconds"] == 7200 and receipt["started"] is True
             and receipt["exit_code"] == 0 and receipt["stdout_EOF"] is True
             and receipt["stderr_EOF"] is True and receipt["forced_cleanup"] is False
             and not receipt.get("timed_out") and not receipt.get("execution_error")
             and not receipt["cleanup_errors"] and not receipt["running_descendants_after_cleanup"]
             and not receipt["terminated_process_groups"]
             and (selected / "runner.stderr").read_bytes() == b"",
             "actual original reference process completed normally with both EOFs")
        collection = json.loads((selected / "collection-report.json").read_bytes())
        observed = json.loads((selected / "observed-report.json").read_bytes())
        population = json.loads((selected / "population.json").read_bytes())
        need(collection["status"] == "FAIL"
             and "every actual backward, clear/rebind, IEEE bit, first layout and Version" in collection["traceback"],
             "original collector FAIL and exact complete model rejection preserved")
        need(len(population) == 104 and [row["index"] for row in population] == list(range(104))
             and observed["population_sha256"] == digest(canonical(population).encode()),
             "entire actual archived population order and complete digest")
        need(observed["status"] == "PASS_ACTUAL_PINNED_TORCH_TYPED_DIRECT_LAYOUT104_LIFECYCLE_REFERENCE"
             and observed["cases"] == observed["planned_cases"] == 104
             and observed["counts"] == dict(success=104, error=0, backward_success=832, backward_error=0)
             and observed["actual_torch_executed"] is True and observed["torch_executed"] is True
             and observed["native_executed"] is False,
             "complete original actual execution report without model qualification transfer")
        source_facts = fixed_sources()
        need(observed["sources_before"] == observed["sources_after"]
             and observed["sources_before"] == {name:source_facts[name] for name in observed["sources_before"]},
             "all actual original producer sources match the complete immutable archive and checkout")
        need(observed["observations"] == identity(selected / "cases.jsonl.gz")
             and observed["artifacts"] == {name:identity(selected / name) for name in
                 ("population.json", "installed-before.json", "installed-after.json", "maps-before.txt", "maps-after.txt")},
             "all complete original observation and installation payload identities")
        installed_before = json.loads((selected / "installed-before.json").read_bytes())
        installed_after = json.loads((selected / "installed-after.json").read_bytes())
        anchor = json.loads((ROOT / "compatibility/pytorch-official-wheel-members.json").read_bytes())
        rewritten = anchor["captured_core_members"]["original-wheel-RECORD"]
        expected_members = {name:{key:row[key] for key in ("bytes", "sha256")}
                            for name,row in anchor["members"].items()
                            if row["kind"] == "file" and name != rewritten}
        need(installed_before == installed_after
             and installed_before["count"] == observed["immutable_installed_members"] == len(expected_members) == 12567
             and installed_before["members"] == expected_members,
             "all original12567 immutable installed member observations match the full official anchor")
        library = str(Path(installed_before["root"]) / "torch/lib/libtorch_cpu.so")
        need(all(library in (selected / name).read_text() for name in ("maps-before.txt", "maps-after.txt")),
             "actual retained reference mapped the verified original libtorch_cpu before and after")
        process = observed["process"]
        need(process["pid"] == receipt["pid"] and process["argv"] == receipt["argv"]
             and process["torch_version"] == "2.15.0+cpu"
             and process["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e"
             and process["cpu_capability"] == "AVX2"
             and process["threads"] == process["interop_threads"] == 1
             and observed["wheel_before"] == observed["wheel_after"] == dict(
                 bytes=209530490, sha256="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"),
             "complete actual producer process, exact wheel and numerical profile")
        report.update(actual_runner=receipt, actual_collection_report=collection,
            actual_observed_report=observed,
            actual_stdout=(selected / "runner.stdout").read_bytes().decode("utf-8", errors="strict"),
            actual_stderr=(selected / "runner.stderr").read_bytes().decode("utf-8", errors="strict"),
            actual_model_readback=observe_model(selected / "cases.jsonl.gz", population, output))
        need(fixed_sources() == source_facts, "all fixed pure readers unchanged after full diagnostic")
        report.update(status="PASS_READ_ONLY_EXACT_FAILED_DIRECT104_MODEL_ARTIFACT",
                      all_complete_original_archive_bytes_consumed=True)
    except BaseException as exc:
        report.update(status="FAIL_READ_ONLY_DIRECT104_MODEL_ARTIFACT_DIAGNOSTIC",
                      exception_type=type(exc).__name__, message=str(exc), traceback=traceback.format_exc())
        raise
    finally:
        dump(output / "report.json", report)
        summary = {name:report[name] for name in ("status", "run", "job", "artifact",
                   "original_run_conclusion", "native_executed", "Torch_executed",
                   "original_failure_reclassified")}
        if "actual_model_readback" in report:
            result = report["actual_model_readback"]
            summary.update(actual_rows=result["actual_complete_rows"],
                           counts=result["original_model_counts"],
                           first_actual_model_rejection=result["first_actual_model_rejection"])
        print(canonical(summary), flush=True)


if __name__ == "__main__":
    main()
