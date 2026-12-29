#!/usr/bin/env python3
"""Archive terminated Module-gradient captures without executing the native image."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import tarfile


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def encode(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()


def write(path, value):
    raw = value if isinstance(value, bytes) else encode(value)
    with path.open("xb") as stream:
        stream.write(raw)
    need(path.read_bytes() == raw, "complete output readback")
    return pin(raw)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--records", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    base, output = args.records.resolve(), args.output.resolve()
    need(not output.exists() and base not in output.parents, "fresh separate archive output")
    names = ("baseline-v1", "baseline-v2", "client-qualification-v1")
    expected = ((168, 20581), (176, 20617), (210, 21014))
    sources, reports, roles = {}, {}, {}
    for name, (passed, frames) in zip(names, expected):
        root = base / name
        files = sorted(p for p in root.rglob("*") if p.is_file())
        need(files and not any(p.is_symlink() for p in root.rglob("*")), "complete regular capture tree")
        for path in files:
            sources[name + "/" + path.relative_to(root).as_posix()] = path
        report = json.loads((root / "REPORT.json").read_bytes())
        need(report["status"] == "FAIL" and report["total"] == 374
             and report["passed"] == passed and report["native_processes_started"] == 374
             and report["clean_native_processes"] == 374 and report["complete_frame_pairs"] == frames
             and report["all_inputs_unchanged"] and not report["changed_inputs"], "exact original completed denominator")
        reports[name] = report
        roles[name] = {}
        for role in ("client14", "canonical-client14"):
            value = json.loads((root / role / "REPORT.json").read_bytes())
            need(len(value["cases"]) == 187 and value["native_processes_started"] == 187
                 and value["clean_native_processes"] == 187 and value["all_inputs_unchanged"], "all planned per-client captures")
            need(all(r["transport"]["exit_code"] == 0 and r["transport"]["clean_eof"]
                     and r["transport"]["stderr"]["bytes"] == 0 for r in value["cases"]), "all real native exits and EOF")
            roles[name][role] = value
    comparisons = {}
    for role in ("client14", "canonical-client14"):
        before = roles["baseline-v2"][role]["cases"]
        after = roles["client-qualification-v1"][role]["cases"]
        need([r["case"] for r in before] == [r["case"] for r in after], "identical frozen case plans")
        gains = [b["case"]["name"] for a, b in zip(before, after) if a["status"] != "PASS" and b["status"] == "PASS"]
        regressions = [b["case"]["name"] for a, b in zip(before, after) if a["status"] == "PASS" and b["status"] != "PASS"]
        remaining = [b["case"]["name"] for b in after if b["status"] != "PASS"]
        need(len(gains) == 17 and not regressions and len(remaining) == 82, "observed exact finite client delta")
        comparisons[role] = {"newly_passed": gains, "regressions": regressions, "remaining_failed": remaining}
    source = base / "client-source-v1"
    for name in ("REPORT.json", "SOURCE_INDEX.json"):
        sources["client-source-v1/" + name] = source / name
    for name in ("client14/heptatorch/nn.py", "canonical-client14/heptatorch/nn.py",
                 "source82/client/heptatorch/nn.py"):
        sources["client-source-v1/candidate/" + name] = source / "candidate" / name
    inventory = {name: pin(path.read_bytes()) for name, path in sorted(sources.items())}
    output.mkdir(parents=True)
    archive_path = output / "COMPLETE_CAPTURES.tar.xz"
    with tarfile.open(archive_path, "x:xz", format=tarfile.PAX_FORMAT, preset=6) as archive:
        for name, path in sorted(sources.items()):
            raw = path.read_bytes()
            need(pin(raw) == inventory[name], "capture stable before archive")
            info = tarfile.TarInfo(name)
            info.size, info.mode, info.mtime = len(raw), 0o644, 0
            info.uid = info.gid = 0
            info.uname = info.gname = ""
            archive.addfile(info, io.BytesIO(raw))
    decoded = {}
    with tarfile.open(archive_path, "r:xz") as archive:
        for member in archive:
            need(member.isfile() and member.name not in decoded, "regular unique archive membership")
            decoded[member.name] = pin(archive.extractfile(member).read())
    need(decoded == inventory, "every archived byte independently read back")
    need(all(pin(path.read_bytes()) == inventory[name] for name, path in sources.items()), "all original capture files unchanged")
    index_raw = encode({"schema": "heptatorch.module-gradient.client-captures.r54.v1", "files": inventory})
    packed = gzip.compress(index_raw, mtime=0)
    index_pin = write(output / "CAPTURE_INDEX.json.gz", packed)
    need(gzip.decompress((output / "CAPTURE_INDEX.json.gz").read_bytes()) == index_raw, "complete compressed index readback")
    summary = {"schema": "heptatorch.module-gradient.client-readback.r54.v1", "status": "PASS_COMPLETE_CLIENT_DELTA_READBACK",
               "native_execution_performed": False, "native_capture_provenance": list(names),
               "archive": pin(archive_path.read_bytes()), "index": {"compressed": index_pin, "decoded": pin(index_raw)},
               "file_count": len(inventory), "uncompressed_bytes": sum(p["bytes"] for p in inventory.values()),
               "native_processes_including_original_v1": 1122, "complete_frame_pairs_including_original_v1": 62212,
               "v2_comparison_native_processes": 748, "v2_comparison_complete_frame_pairs": 41631,
               "reports": {n: {"pin": inventory[n + "/REPORT.json"], "status": reports[n]["status"],
                                  "passed": reports[n]["passed"], "total": reports[n]["total"]} for n in names},
               "comparisons": comparisons, "v1_overstrict_hidden_public_handle_checks_preserved": True,
               "v2_correction_changes_numeric_expectations": False, "all_original_records_unchanged": True,
               "all_archive_members_redecoded": True, "native_opcode8_repairs_qualified": False,
               "full_module_contract_qualified": False, "full_pytorch_rewrite_complete": False}
    write(output / "READBACK.json", summary)
    print(json.dumps({k: summary[k] for k in ("status", "archive", "file_count", "uncompressed_bytes")}, sort_keys=True))


if __name__ == "__main__":
    main()
