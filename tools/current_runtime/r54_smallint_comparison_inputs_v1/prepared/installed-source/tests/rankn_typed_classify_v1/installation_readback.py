"""Pure full readback of the actual collector's immutable-installation records."""
import base64
import csv
import gzip
import hashlib
import importlib.util
import io
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
INSTALLATION_SHA256 = "cb82f282286595f14235cc27ac2e1dbb08b888f2dd8800ddf401b6c90691a865"


def need(condition, message):
    if not condition:
        raise ValueError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read(directory, report=None):
    directory = Path(directory).absolute()
    report = json.loads((directory / "report.json").read_bytes()) if report is None else report
    source = HERE / "installation.py"
    need(sha(source.read_bytes()) == INSTALLATION_SHA256, "complete frozen physical installation collector")
    spec = importlib.util.spec_from_file_location("typed_classify_installation_reader_dependencies", source)
    installation = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(installation)
    proof = report["complete_immutable_installation"]
    need(proof["status"] == "PASS_FULL_IMMUTABLE_INSTALLATION_BEFORE_AFTER"
         and proof["complete_immutable_files"] == 12567
         and proof["original_wheel_sha256"] == installation.WHEEL
         and proof["official_manifest_sha256"] == installation.ANCHOR
         and proof["original_record_is_pip_rewritten"] is True
         and proof["actual_installed_RECORD_all_immutable_rows_verified"] is True
         and proof["mapped_Torch_entities_verified_by_complete_original_reader"] is True
         and proof["all_physical_entities_before_after_equal"] is True
         and proof["full_eleven_predicate_snapshot_pool_custody"] is False
         and report["full_wheel_and_installation_custody"] is False,
         "exact additional installation profile and retained original custody limitation")
    bound = {}

    def capture(identity, name):
        need(Path(identity["path"]).name == name, "original captured installation member label")
        path = directory / name
        raw = path.read_bytes()
        need(len(raw) == identity["bytes"] and sha(raw) == identity["sha256"],
             "complete captured installation member: " + name)
        bound[name] = dict(bytes=len(raw), sha256=sha(raw))
        return raw

    manifest_raw = gzip.decompress(capture(proof["before"]["official_manifest"], "official-wheel-members.json.gz"))
    need(sha(manifest_raw) == installation.ANCHOR, "complete independent official member manifest")
    manifest = json.loads(manifest_raw)
    need(manifest["member_count"] == len(manifest["members"]) == 13337
         and manifest["file_count"] == 12568 and manifest["directory_count"] == 769,
         "whole original wheel member census")
    original_record = manifest["captured_core_members"]["original-wheel-RECORD"]
    expected = {name: row for name, row in manifest["members"].items()
                if row["kind"] == "file" and name != original_record}
    need(len(expected) == 12567, "entire immutable installation domain")
    inventories = []
    for phase in ("before", "after"):
        files = proof[phase]
        allowed = {"inventory", "installed_record", "maps"} | ({"official_manifest", "pip_report"} if phase == "before" else set())
        need(set(files) == allowed, "complete original installation capture files")
        raw = gzip.decompress(capture(files["inventory"], "installation-" + phase + ".json.gz"))
        record = json.loads(raw)
        need(raw.endswith(b"\n") and record["schema"] == "heptatorch.typed-classify.immutable-installation.v1"
             and set(record["members"]) == set(expected)
             and record["immutable_files"] == 12567
             and record["immutable_bytes"] == sum(row["bytes"] for row in expected.values()) == proof["complete_immutable_bytes"],
             "complete full installation inventory")
        need(record["anchor"]["sha256"] == installation.ANCHOR and record["anchor"]["bytes"] == len(manifest_raw)
             and record["wheel"]["sha256"] == installation.WHEEL and record["wheel"]["bytes"] == installation.WHEEL_BYTES,
             "whole original wheel and independent manifest identities")
        for name, wanted in expected.items():
            actual = record["members"][name]
            need(actual["path"] == str(Path(record["distribution_root"]) / name)
                 and actual["bytes"] == wanted["bytes"] and actual["sha256"] == wanted["sha256"]
                 and actual["mode"] == wanted["mode"] & ~0o022
                 and all(isinstance(actual[key], int) and actual[key] >= 0 for key in ("device", "inode", "mtime_ns", "ctime_ns")),
                 "original physical member exactly equals official wheel: " + name)
        installed_raw = gzip.decompress(capture(files["installed_record"], "installed-RECORD-" + phase + ".csv.gz"))
        need(len(installed_raw) == record["installed_record"]["bytes"]
             and sha(installed_raw) == record["installed_record"]["sha256"], "complete actual installed RECORD")
        rows = list(csv.reader(io.StringIO(installed_raw.decode())))
        need(all(len(row) == 3 for row in rows) and len({row[0] for row in rows}) == len(rows),
             "unique complete installed RECORD rows")
        index = {row[0]: row[1:] for row in rows}
        for name, wanted in expected.items():
            encoded = base64.urlsafe_b64encode(bytes.fromhex(wanted["sha256"])).rstrip(b"=").decode()
            need(index.get(name) == ["sha256=" + encoded, str(wanted["bytes"])],
                 "every immutable member independently bound by installed RECORD: " + name)
        maps = capture(files["maps"], "installation-" + phase + ".maps")
        installation.custody(ROOT)._verify_mapped_torch_entities(maps, record, manifest)
        inventories.append(record)
    need(inventories[0] == inventories[1], "every byte entity, mode, device/inode and timestamp survived the actual calls")
    before = inventories[0]
    pip_raw = capture(proof["before"]["pip_report"], "original-pip-install.json")
    need(len(pip_raw) == before["pip_report"]["bytes"] and sha(pip_raw) == before["pip_report"]["sha256"],
         "complete original installation process report")
    entries = [row for row in json.loads(pip_raw)["install"] if row.get("metadata", {}).get("name") == "torch"]
    need(len(entries) == 1 and entries[0]["requested"] is True
         and entries[0]["metadata"]["version"] == "2.15.0+cpu"
         and entries[0]["download_info"]["url"] == manifest["wheel"]["url"]
         and entries[0]["download_info"]["archive_info"]["hashes"]["sha256"] == installation.WHEEL,
         "actual original requested Torch version, URL and archive SHA")
    return dict(status="PASS_COMPLETE_IMMUTABLE_INSTALLATION_READBACK",
                immutable_files=len(expected), immutable_bytes=proof["complete_immutable_bytes"],
                full_gzip_EOF=True, all_captured_members=bound, before_after_equal=True,
                original_mapping_reader_unchanged=True, Torch_executed=False, native_executed=False,
                actual_arguments=["--wheel", before["wheel"]["path"], "--pip-install", before["pip_report"]["path"]])
