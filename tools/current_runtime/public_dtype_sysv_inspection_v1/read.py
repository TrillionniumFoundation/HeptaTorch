#!/usr/bin/env python3
"""Authenticate the complete successful SysV archive and inspect its actual objects.

Only current pinned pure readers run. Retained compiler, native executable,
foreign caller, private interpreter and reference producer bytes never execute.
"""
import argparse
from decimal import Decimal
import hashlib
import importlib.util
import json
import os
from pathlib import Path, PurePosixPath
import stat
import sys
import tarfile
import zipfile

ROOT = Path(__file__).resolve().parents[3]
ARTIFACT = dict(id=16975753287, bytes=484462708,
    sha256="d5531066a7f823e9fe9ac7f0c9ac489db955c9421bbec4adc100abd82bc7d4b8",
    run_id=49749483637, job_id=153257057367,
    head_sha="5e80c118b57bc95ebcb02526a737070eedea0106")
TAR_SHA = "bfe9f8a61bfb15beff860d3d5f186ceb68822724de0f68a2ee7cc80266a005e1"
PREFIX = "runner-temp/hia-public-dtype-sysv/"
PINS = {
    "tests/public_dtype_sysv_v1/reference.py": "32dfe59f514d14982ba6b73a1d66edbfc2b8db86e5015b8f6d05aa26164712c5",
    "tests/public_dtype_sysv_v1/elf.py": "0d15d5ec87d6274b008582cc6925fffb0bc88e4e4f797761319aec67796e787b",
    "tests/public_dtype_sysv_v1/cases.py": "98ce32bc73e77c9e62b7ba3f8f0c2bb9e242ef4059834b8b25ffb209114fbc1f",
    "tools/current_runtime/public_dtype_rules_v1/exports.hepta": "d701a35c9f4c057ff81c6cd8a9c13f0609ef3f5766d436962a8d903290b3f919",
}


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def load(path, name):
    raw = (ROOT / path).read_bytes()
    need(sha(raw) == PINS[path], "whole current pure reader: " + path)
    spec = importlib.util.spec_from_file_location(name, ROOT / path)
    value = importlib.util.module_from_spec(spec)
    exec(compile(raw, str(ROOT / path), "exec", dont_inherit=True, optimize=0), value.__dict__)
    need((ROOT / path).read_bytes() == raw, "whole source unchanged during pure import")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized isolated host pure reader")
    output = args.output.absolute()
    need(output == output.resolve() and not output.exists(), "fresh canonical diagnostic output")
    output.mkdir(parents=True)
    transport = load("tests/public_dtype_sysv_v1/reference.py", "fixed_sysv_archive_transport")
    elf = load("tests/public_dtype_sysv_v1/elf.py", "fixed_scalar_object_reader")
    cases = load("tests/public_dtype_sysv_v1/cases.py", "fixed_raw_foreign_call_reader")
    # The entire pinned transport remains unchanged. Only its explicit metadata
    # data parameter is set to this second, successful artifact. No old qualify,
    # restoration, compilation, native invocation or Torch execution is called.
    transport.ARTIFACT = dict(ARTIFACT)
    metadata = transport.download(output)
    zip_path = output / "artifact.zip"
    zip_fact = transport.file_identity(zip_path)
    need(zip_fact["bytes"] == ARTIFACT["bytes"] and zip_fact["sha256"] == ARTIFACT["sha256"],
         "entire successful native ZIP")
    selected = {PREFIX + "qualification.json"}
    for cold in ("cold-first", "cold-second"):
        selected.update({PREFIX + cold + "/report.json", PREFIX + cold + "/public-dtype.o",
                         PREFIX + cold + "/actual-sysv-c/stdout.raw",
                         PREFIX + cold + "/actual-sysv-cpp/stdout.raw"})
    selected.update("workspace/" + path for path in PINS)
    retained, records = {}, {}
    payload_bytes = regular = directories = symlinks = hardlinks = 0
    with zipfile.ZipFile(zip_path) as bundle:
        infos = bundle.infolist()
        need(len(infos) == 3 and {item.filename for item in infos} ==
             {"native-evidence.tar", "manifest.json", "SHA256SUMS"}
             and all(not item.is_dir() and not (item.flag_bits & 1) for item in infos),
             "complete unique unencrypted ZIP triplet")
        with bundle.open("manifest.json") as stream:
            manifest_raw = transport.bounded(stream, 64 << 20)
        with bundle.open("SHA256SUMS") as stream:
            sums = transport.bounded(stream, 4096)
        manifest = json.loads(manifest_raw)
        need(manifest["schema"] == "heptatorch-evidence-archive-v1"
             and manifest["qualification"] == "transport-only" and manifest["missing_inputs"] == []
             and manifest["archive"]["path"] == "native-evidence.tar"
             and manifest["archive"]["sha256"] == TAR_SHA
             and set(manifest["source_roots"]) == {"runner-temp", "workspace", "upstream"}
             and manifest["source_roots"]["upstream"] == manifest["source_roots"]["workspace"] + "/upstream",
             "exact original complete successful archive and source roots")
        for root in manifest["source_roots"].values():
            path = PurePosixPath(root)
            need(path.is_absolute() and str(path) == root and ".." not in path.parts,
                 "canonical recorded original root")
        need(sums == (TAR_SHA + "  native-evidence.tar\n" + sha(manifest_raw)
                      + "  manifest.json\n").encode("ascii")
             and bundle.getinfo("native-evidence.tar").file_size == manifest["archive"]["size"],
             "full original checksum list and ZIP/TAR extent")
        rows = manifest["members"]
        need(type(rows) is list and len(rows) == 1372
             and len({row["path"] for row in rows}) == 1372, "all1372 original manifest members")
        with bundle.open("native-evidence.tar") as stream:
            full = transport.HashReader(stream)
            with tarfile.open(fileobj=full, mode="r|", encoding="utf-8", errors="surrogateescape") as tar:
                for index, member in enumerate(tar):
                    need(index < len(rows), "no extra original member")
                    row = rows[index]
                    name = transport.relative(member.name)
                    need(name.parts[0] in manifest["source_roots"] and len(name.parts) >= 2
                         and member.name == row["path"] and format(member.mode, "04o") == row["mode"]
                         and member.uid == row["uid"] and member.gid == row["gid"]
                         and member.uname == member.gname == ""
                         and int(Decimal(member.pax_headers["mtime"]) * Decimal(1000000000)) == row["mtime_ns"]
                         and set(member.pax_headers) <= {"mtime", "path", "linkpath"},
                         "complete original member order, path, mode, owner and nanosecond time")
                    common = {"path", "mode", "uid", "gid", "mtime_ns", "kind"}
                    if member.isdir():
                        need(row["kind"] == "directory" and member.size == 0 and set(row) == common,
                             "complete original directory")
                        directories += 1
                    elif member.issym():
                        need(row["kind"] == "symlink" and member.size == 0
                             and row["target"] == member.linkname
                             and row["target_sha256"] == sha(os.fsencode(member.linkname))
                             and set(row) == common | {"target", "target_sha256"}
                             and member.name not in selected,
                             "whole original symlink data; never followed or executed")
                        symlinks += 1
                    elif member.islnk():
                        target = str(transport.relative(member.linkname))
                        need(row["kind"] == "file" and member.size == 0
                             and row["hardlink_to"] == target and target in records
                             and records[target]["kind"] == "file"
                             and {key: row[key] for key in ("size", "sha256")} ==
                                 {key: records[target][key] for key in ("size", "sha256")}
                             and set(row) == common | {"size", "sha256", "hardlink_to"}
                             and member.name not in selected,
                             "whole original hardlink to preceding fully hashed payload")
                        hardlinks += 1
                    else:
                        need(member.isreg() and row["kind"] == "file"
                             and member.size == row["size"]
                             and set(row) == common | {"size", "sha256"},
                             "complete regular original payload")
                        payload = tar.extractfile(member)
                        need(payload is not None, "complete regular payload stream")
                        keep = member.name in selected
                        need(not keep or member.size <= 128 << 20, "bounded entire selected metadata/object")
                        state, size, chunks = hashlib.sha256(), 0, []
                        with payload:
                            for block in iter(lambda: payload.read(1 << 20), b""):
                                state.update(block)
                                size += len(block)
                                if keep:
                                    chunks.append(block)
                        need(size == row["size"] and state.hexdigest() == row["sha256"],
                             "all original regular bytes fully hashed from TAR")
                        regular += 1
                        payload_bytes += size
                        if keep:
                            retained[member.name] = b"".join(chunks)
                    records[member.name] = row
                need(len(records) == 1372, "whole original member population consumed exactly once")
            for _ in iter(lambda: full.read(1 << 20), b""):
                pass
            need(full.size == manifest["archive"]["size"] and full.digest.hexdigest() == TAR_SHA,
                 "whole TAR including final padding and ZIP CRC")
    need(payload_bytes == 567375702 and set(retained) == selected,
         "all original payload bytes and exact selected member population")
    need(transport.file_identity(zip_path) == zip_fact, "complete ZIP unchanged after readback")
    for path, digest in PINS.items():
        need(sha(retained["workspace/" + path]) == digest
             and retained["workspace/" + path] == (ROOT / path).read_bytes(),
             "entire current fixed reader equals actual archived source: " + path)
    roots = manifest["source_roots"]
    def member_for(path):
        matches = []
        for label, root in roots.items():
            prefix = root.rstrip("/") + "/"
            if path.startswith(prefix):
                name = label + "/" + path[len(prefix):]
                transport.relative(name)
                if name in records:
                    matches.append(name)
        need(len(matches) == 1 and matches[0] in records, "one complete original absolute path mapping")
        return matches[0]
    qualification = json.loads(retained[PREFIX + "qualification.json"])
    need(qualification["status"] == "PASS_COMPLETE_PUBLIC_DTYPE_SYSV_TWO_COLD_C_CPP_AND_ACTUAL30186_REFERENCE"
         and qualification["actual_raw_calls"] == 26912 and qualification["cold_builds"] == 2
         and qualification["actual_reference_primary_pairs"] == 4418
         and qualification["actual_reference_all_pair_forms"] == 29768
         and qualification["valid_expectations_from_actual_records_only"] is True
         and qualification["pure_HIA_scalar_rule_ABI_qualified"] is True
         and qualification["public_Python_API_qualified"] is False
         and qualification["production_shared_linker_qualified"] is False,
         "complete recorded native qualification scope, without promoting the diagnostic")
    objects, cold_reports, all_rows = [], [], []
    for cold in ("cold-first", "cold-second"):
        report_path = PREFIX + cold + "/report.json"
        report = json.loads(retained[report_path])
        raw = retained[PREFIX + cold + "/public-dtype.o"]
        need(report["status"] == "PASS_COMPLETE_PUBLIC_DTYPE_SCALAR_SYSV_COLD_BUILD_AND_CALLS"
             and report["total_actual_calls"] == 13456 and report["C_calls"] == report["CPP_calls"] == 6728
             and report["compile_refusals"] == 4 and report["link_refusals"] == 1
             and report["all_inputs_unchanged"] is True,
             "entire recorded completed cold and refusal populations")
        obj = report["scalar_object"]
        need(member_for(obj["path"]) == PREFIX + cold + "/public-dtype.o"
             and obj["bytes"] == len(raw) and obj["sha256"] == sha(raw),
             "actual object report binds complete archived bytes")
        inspection = elf.scalar_object(raw)
        need(canonical(inspection) == canonical(obj["inventory"]),
             "complete original ELF reader independently reproduces every retained field")
        archived_inputs, external_host_identities = {}, {}
        for path, fact in report["inputs"].items():
            need(set(fact) == {"bytes", "sha256", "mode"}
                 and type(fact["bytes"]) is int and fact["bytes"] >= 0
                 and type(fact["mode"]) is int and 0 <= fact["mode"] <= 0o7777
                 and type(fact["sha256"]) is str and len(fact["sha256"]) == 64,
                 "entire original cold input identity record")
            if not any(path.startswith(root.rstrip("/") + "/") for root in roots.values()):
                need(PurePosixPath(path).is_absolute() and str(PurePosixPath(path)) == path
                     and ".." not in PurePosixPath(path).parts, "recorded external host input path")
                external_host_identities[path] = fact
                continue
            mapped = member_for(path)
            row = records[mapped]
            need(row["kind"] == "file" and row["size"] == fact["bytes"]
                 and row["sha256"] == fact["sha256"] and int(row["mode"], 8) == fact["mode"],
                 "complete archived cold input identity and mode")
            archived_inputs[path] = fact
        need(len(report["callers"]) == 2, "both entire recorded foreign callers")
        for language, caller in zip(("C11", "C++17"), report["callers"]):
            name = member_for(caller["actual_stdout"]["path"])
            actual = retained[name]
            rows = cases.decode(actual)
            need(caller["language"] == language and caller["actual_calls"] == 6728
                 and caller["valid_calls"] == 4418 and caller["invalid_raw_calls"] == 2310
                 and len(actual) == caller["actual_stdout"]["bytes"]
                 and sha(actual) == caller["actual_stdout"]["sha256"]
                 and canonical(rows) == canonical(caller["rows"]),
                 "all complete actual C/C++ raw words reproduce their original recorded rows")
            all_rows.append(rows)
        item = dict(cold=cold, path=obj["path"], bytes=len(raw), sha256=sha(raw),
                    original_mode=records[PREFIX + cold + "/public-dtype.o"]["mode"],
                    full_elf=inspection, archived_inputs=archived_inputs,
                    original_external_host_identity_records=external_host_identities,
                    external_host_bytes_reexecuted_or_rehashed=False)
        (output / (cold + ".object.data")).write_bytes(raw)
        objects.append(item)
        cold_reports.append(obj)
    need(canonical(cold_reports) == canonical(qualification["native_objects"])
         and qualification["cold_reports"] == [
             roots["runner-temp"] + "/hia-public-dtype-sysv/" + cold + "/report.json"
             for cold in ("cold-first", "cold-second")],
         "whole final-to-both-cold object and original application joins")
    need(retained[PREFIX + "cold-first/public-dtype.o"] == retained[PREFIX + "cold-second/public-dtype.o"]
         and all(canonical(row) == canonical(all_rows[0]) for row in all_rows[1:]),
         "every actual native object byte and all6728 raw results equal across both languages/colds")
    need("torch" not in sys.modules and all(sha((ROOT / path).read_bytes()) == value
         for path, value in PINS.items()), "pure source and no Torch/native execution")
    result = dict(schema="heptatorch.public-dtype.actual-sysv-object-readback.v1",
        status="PASS_COMPLETE_ACTUAL_SYSV_OBJECTS_AND_RAW_CALL_READBACK",
        artifact=metadata, whole_zip=zip_fact, whole_tar=manifest["archive"],
        whole_manifest_sha256=sha(manifest_raw), full_members=1372,
        full_payload_bytes=payload_bytes, regular=regular, directories=directories,
        symlinks=symlinks, hardlinks=hardlinks, actual_objects=objects,
        original_actual_raw_calls=26912, original_actual_primary_pairs=4418,
        original_all_public_pair_forms=29768, complete_object_bytes_equal=True,
        retained_code_executed=False, native_or_Torch_reexecuted=False,
        shared_linker_executed=False, shared_library_qualified=False,
        actual_object_hex=retained[PREFIX + "cold-first/public-dtype.o"].hex())
    (output / "report.json").write_text(canonical(result) + "\n")
    print(canonical(result), flush=True)


if __name__ == "__main__":
    main()
