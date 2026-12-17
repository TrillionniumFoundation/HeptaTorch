"""Keep original private custody intact and independently verify all restored private bytes and inodes."""
import hashlib
import importlib.util
import json
from pathlib import Path
import stat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path, name, expected):
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != expected:
        raise ValueError("whole original custody input: " + str(path))
    spec = importlib.util.spec_from_file_location(name,path)
    module = importlib.util.module_from_spec(spec)
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),module.__dict__)
    if path.read_bytes() != raw:
        raise ValueError("whole custody source changed during import")
    return module


transport = load(HERE / "transport.py", "typed3104_full_restoration_custody_transport",
    "d8215f91b09a53a33615b0eeef4c4d761bd06ce58448dff900dfa05176ea3431")
environment = load(ROOT / "tests/rankn_float_copysign_v1/reference_environment.py",
    "typed3104_unchanged_complete_private_environment",
    "04e5f8c06065128f8900708a37ad68c7b027632e937e6ed9b3a1b83541c9d5c1")
need = transport.need
COPY_KEYS = {"source","source_device","source_inode","bytes","sha256","source_mode","mode"}


def restoration(path, purpose):
    path = Path(path).resolve(strict=True)
    raw = path.read_bytes()
    value = json.loads(raw)
    need(value["schema"] == "heptatorch.typed3104.session-groups.restoration.v1"
         and value["status"] == "PASS_COMPLETE_TYPED3104_SESSION_GROUP_EVIDENCE_RESTORED"
         and value["purpose"] == purpose
         and value["every_archive_member_verified"] is True
         and value["whole_zip_and_tar_identity_verified"] is True
         and value["all_file_bytes_modes_and_link_targets_preserved"] is True
         and value["all_original_absolute_roots_preserved"] is True
         and value["historical_physical_inodes_not_relabelled_as_restored"] is True
         and value["current_physical_population_recorded_separately"] is True
         and value["original_missing_inputs"] == []
         and value["native_executed"] is value["actual_Torch_executed"] is False,
         "complete same-run transport and unchanged historical physical custody")
    need(path.read_bytes() == raw, "whole restoration receipt stable")
    return value, transport.identity(raw)


def current_manifest(prefix, historical_path):
    prefix = Path(prefix).resolve(strict=True)
    original = json.loads(Path(historical_path).read_bytes())
    need(type(original) is dict and original, "whole nonempty historical copied manifest")
    current, public = {}, {}
    for relative,row in original.items():
        need(type(relative) is str and str(transport.normalized(relative)) == relative
             and type(row) is dict and set(row) == COPY_KEYS
             and type(row["source_device"]) is int and type(row["source_inode"]) is int
             and type(row["bytes"]) is int and row["bytes"] >= 0
             and type(row["mode"]) is int and row["mode"] == row["source_mode"],
             "every original complete copied-manifest field and mode retained")
        source = Path(row["source"])
        need(source.is_absolute() and source.resolve(strict=True) == source
             and not source.is_relative_to(prefix),
             "actual current public source is canonical and outside the private installation")
        fact = transport.digest_file(source, physical=True)
        public[str(source)] = fact
        current[relative] = dict(row, source_device=fact["device"], source_inode=fact["inode"])
        need(all(current[relative][key] == row[key] for key in COPY_KEYS
                 if key not in {"source_device","source_inode"}),
             "only separately recorded current public inode coordinates differ")
    return original,current,public


def prepare_manifest(prefix, historical_path, output):
    original,current,public = current_manifest(prefix,historical_path)
    output = Path(output)
    need(not output.exists(), "fresh separately named current private manifest")
    output.parent.mkdir(parents=True,exist_ok=True)
    transport.dump(output,current)
    need(json.loads(output.read_bytes()) == current, "entire separately written current manifest")
    return transport.digest_file(output)


def bind(prefix, evidence, restoration_path, purpose, current_manifest_path):
    prefix, evidence = Path(prefix).resolve(strict=True), Path(evidence).resolve(strict=True)
    historical = evidence / "private-copy-manifest.json"
    original,current,public = current_manifest(prefix,historical)
    current_manifest_path = Path(current_manifest_path).resolve(strict=True)
    need(current_manifest_path != historical and not current_manifest_path.is_relative_to(prefix)
         and json.loads(current_manifest_path.read_bytes()) == current,
         "current public coordinates are explicit in a separate manifest; historical manifest remains intact")
    restored, restoration_identity = restoration(restoration_path,purpose)
    original_identity = transport.digest_file(historical)
    before = json.loads((evidence / "private-environment-before.json").read_bytes())
    after = json.loads((evidence / "private-environment-after.json").read_bytes())
    need(before == after and before["copied_manifest_sha256"] == original_identity["sha256"],
         "entire original private installation and historical copied manifest before and after actual reference")
    current_identity = transport.digest_file(current_manifest_path)
    actual = environment.verify(prefix, prefix / "pytorch-reference-wheel.whl", current_manifest_path)
    need(set(actual) == set(before)
         and all(actual[key] == before[key] for key in actual if key != "copied_manifest_sha256")
         and actual["copied_manifest_sha256"] == current_identity["sha256"]
         and transport.digest_file(current_manifest_path) == current_identity,
         "every unchanged original live private-environment predicate reexecutes; only separate manifest hash differs")
    roots = restored["source_roots"]
    need(set(roots) == {"workspace","runner-temp"} and prefix.is_relative_to(Path(roots["runner-temp"])),
         "same complete original absolute private root")
    archive = restored["complete_original_member_inventory"]
    restored_files = restored["current_restored_files"]
    private = {}
    public_inodes = {(fact["device"],fact["inode"]) for fact in public.values()}
    for path in sorted(prefix.rglob("*")):
        need(not path.is_symlink(), "no indirect current private member")
        if not path.is_file():
            need(path.is_dir(), "only ordinary private file or directory")
            continue
        relative = path.relative_to(prefix).as_posix()
        name = "runner-temp/" + path.relative_to(Path(roots["runner-temp"])).as_posix()
        fact = transport.digest_file(path,physical=True)
        stat_value = path.lstat()
        row = archive.get(name)
        need(row is not None and row["kind"] == "file" and "hardlink_to" not in row
             and row["size"] == fact["bytes"] and row["sha256"] == fact["sha256"]
             and int(row["mode"],8) == fact["mode"] and row["mtime_ns"] == fact["mtime_ns"]
             and restored_files.get(str(path)) == fact
             and stat.S_ISREG(stat_value.st_mode) and stat_value.st_nlink == 1
             and (fact["device"],fact["inode"]) not in public_inodes,
             "every current private inode and complete bytes/mode are independent and match the whole restoration")
        if relative in original:
            need(all(fact[key] == original[relative][key] for key in ("bytes","sha256","mode")),
                 "all historical copied private bytes and modes remain unchanged")
        private[relative] = fact
    need(len(private) == actual["installation_files"]
         and set(original) <= set(private)
         and len({(row["device"],row["inode"]) for row in private.values()}) == len(private),
         "complete private file census and all independent current inodes")
    archive_prefix = "runner-temp/" + prefix.relative_to(Path(roots["runner-temp"])).as_posix() + "/"
    archived_private = {name[len(archive_prefix):] for name,row in archive.items()
                        if name.startswith(archive_prefix) and row["kind"] == "file"}
    need(archived_private == set(private), "no omitted or extra restored private file")
    need(transport.digest_file(historical) == original_identity
         and json.loads(historical.read_bytes()) == original
         and current_manifest(prefix,historical) == (original,current,public)
         and json.loads(current_manifest_path.read_bytes()) == current
         and transport.digest_file(current_manifest_path) == current_identity,
         "entire historical manifest and actual current public coordinates remain unchanged")
    return dict(schema="heptatorch.typed3104.session-groups.restored-private-custody.v1",
        complete_restoration_receipt=restoration_identity,
        complete_historical_manifest=original,
        historical_manifest_identity=original_identity,
        complete_historical_private_environment=before,
        complete_current_manifest=current,
        current_manifest_identity=current_identity,
        complete_current_environment=actual, complete_current_public_sources=public,
        complete_current_private_files=private,
        exact_private_file_count=len(private),
        actual_unchanged_environment_verify_reexecuted=True,
        historical_reports_modified=False, historical_inodes_relabelled_as_current=False,
        numerical_reference_and_Owner_records_projected=False,
        all_private_bytes_and_modes_preserved=True,
        all_current_private_inodes_distinct_and_publicly_independent=True,
        native_executed=False, Torch_executed=False)
