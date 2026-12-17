#!/usr/bin/env python3
"""Restore only the 9560 omitted official headers, retaining all selected bytes.

This creates new physical full-prefix evidence. It neither changes the historical
selected-prefix report nor transfers any numerical or Generator qualification.
"""
from pathlib import Path, PurePosixPath
import argparse, gzip, hashlib, json, os, stat, sys, time, traceback, zipfile, zlib

WHEEL_SHA = "0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"
LEDGER_SHA = "b1c08525e9d6ad5d738b2395c147e5b9d3263dbc7ac50f61e91ed35a7433c2ae"
ANCHOR_SHA = "0e5377c5bd2767e35bfbcb81346dbc522ad9864e0d2d68b6a3705e0befd042f0"
PRIVATE = "_temp/hia-generator131-default2350/private-reference/"
SITE = "lib/python3.12/site-packages/"

def need(ok, why):
    if not ok:
        raise ValueError(why)

def physical(path):
    p = Path(path).absolute()
    a = p.lstat()
    need(stat.S_ISREG(a.st_mode) and p.resolve() == p, "regular exact file: " + str(p))
    h = hashlib.sha256()
    size = 0
    with p.open("rb") as stream:
        while block := stream.read(1 << 20):
            h.update(block)
            size += len(block)
    b = p.lstat()
    fields = lambda s: (s.st_dev, s.st_ino, s.st_mode, s.st_size, s.st_mtime_ns, s.st_ctime_ns, s.st_nlink)
    need(fields(a) == fields(b) and size == b.st_size, "stable complete read: " + str(p))
    return dict(path=str(p), bytes=size, sha256=h.hexdigest(), mode=stat.S_IMODE(b.st_mode),
                physical=dict(device=b.st_dev, inode=b.st_ino, mtime_ns=b.st_mtime_ns,
                              ctime_ns=b.st_ctime_ns, nlink=b.st_nlink))

def files(root):
    found = {}
    for directory, dirs, names in os.walk(root, followlinks=False):
        for name in dirs:
            need(not (Path(directory) / name).is_symlink(), "no directory aliases")
        for name in names:
            p = Path(directory) / name
            found[p.relative_to(root).as_posix()] = p
    return found

def simple(row):
    return {key: row[key] for key in ("bytes", "sha256", "mode")}

def save(path, value):
    raw = (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()
    with Path(path).open("xb") as stream:
        stream.write(raw)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--selected", type=Path, required=True)
    parser.add_argument("--anchor", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated -I -S -B materializer")
    out = args.output.absolute()
    need(out.resolve() == out and not out.exists(), "fresh output")
    out.mkdir(parents=True)
    start = time.monotonic()
    selected = args.selected.resolve(strict=True)
    prefix = selected / "prefix"
    old_manifest = selected / "installed-selected-files.json"
    old_report = selected / "materialization.json"
    ledger = selected / "official-extracted/16999585935/all-original-members.jsonl.gz"
    wheel_path = prefix / "pytorch-reference-wheel.whl"
    originals = {}
    for p in (Path(__file__).resolve(), old_manifest, old_report, ledger, args.anchor.resolve(), wheel_path):
        originals[str(p)] = physical(p)
    need(originals[str(ledger)]["sha256"] == LEDGER_SHA and originals[str(ledger)]["bytes"] == 7725866,
         "complete original CI member ledger")
    need(originals[str(wheel_path)]["sha256"] == WHEEL_SHA and originals[str(wheel_path)]["bytes"] == 209530490,
         "whole official wheel")
    need(originals[str(args.anchor.resolve())]["sha256"] == ANCHOR_SHA, "independent whole official anchor")
    anchor = json.loads(args.anchor.read_bytes())
    need(anchor["member_count"] == 13337 and anchor["file_count"] == 12568
         and anchor["directory_count"] == 769 and anchor["wheel"]["sha256"] == WHEEL_SHA,
         "one wheel and distinct file/directory denominator")
    private = {}
    total = 0
    last = -1
    names = set()
    with gzip.open(ledger, "rt") as stream:
        for line in stream:
            row = json.loads(line)
            name = row["name"]
            need(name not in names and row["header_offset"] > last, "complete unique original member order")
            names.add(name)
            last = row["header_offset"]
            total += 1
            if name.startswith(PRIVATE) and not row["directory"]:
                relative = name[len(PRIVATE):]
                need(PurePosixPath(relative).as_posix() == relative
                     and not PurePosixPath(relative).is_absolute() and ".." not in PurePosixPath(relative).parts,
                     "safe original member")
                private[relative] = row
    need(total == 144253 and len(private) == 17467
         and sum(r["bytes"] for r in private.values()) == 1143467578, "complete original private census")
    old = json.loads(old_manifest.read_bytes())
    historical = json.loads(old_report.read_bytes())
    missing = set(private) - set(old)
    need(len(old) == 7907 and len(missing) == 9560
         and missing == set(historical["omitted_original_files"])
         and all(name.startswith(SITE + "torch/include/") for name in missing),
         "all and only the originally omitted official headers")
    need(set(files(prefix)) == set(old), "unchanged original selected namespace before supplementation")
    before = {}
    for name in sorted(old):
        record = physical(prefix / name)
        expected = private[name]
        want = dict(bytes=expected["bytes"], sha256=expected["sha256"],
                    mode=(expected["external_attr"] >> 16) & 0o7777)
        need(simple(record) == simple(old[name]) == want, "existing selected original bytes and mode: " + name)
        before[name] = record
    save(out / "existing-before.json", before)
    installed = {}
    with zipfile.ZipFile(wheel_path) as wheel:
        infos = wheel.infolist()
        need(len(infos) == len({m.filename for m in infos}) == 13337, "whole wheel namespace")
        for name in sorted(missing):
            member_name = name[len(SITE):]
            member = wheel.getinfo(member_name)
            expected = private[name]
            fixed = anchor["members"][member_name]
            need(not member.is_dir() and fixed["kind"] == "file"
                 and expected["bytes"] == fixed["bytes"] == member.file_size
                 and expected["sha256"] == fixed["sha256"], "independent original header identities")
            target = prefix / name
            need(not target.exists() and not target.is_symlink(), "never overwrite selected files")
            target.parent.mkdir(parents=True, exist_ok=True)
            h = hashlib.sha256()
            size = crc = 0
            with target.open("xb") as output, wheel.open(member) as stream:
                while block := stream.read(1 << 20):
                    output.write(block)
                    h.update(block)
                    size += len(block)
                    crc = zlib.crc32(block, crc)
            mode = (expected["external_attr"] >> 16) & 0o7777
            need(size == expected["bytes"] and h.hexdigest() == expected["sha256"]
                 and crc & 0xffffffff == member.CRC and mode == fixed["mode"] & ~0o022,
                 "complete original header SHA256 CRC EOF and installed mode")
            target.chmod(mode)
            installed[name] = dict(member=member_name, bytes=size, sha256=h.hexdigest(),
                                   crc32="%08x" % member.CRC, mode=mode)
    actual = files(prefix)
    need(set(actual) == set(private), "complete exact 17467-file current namespace")
    complete = {}
    for name in sorted(actual):
        record = physical(actual[name])
        expected = private[name]
        need(simple(record) == dict(bytes=expected["bytes"], sha256=expected["sha256"],
                                    mode=(expected["external_attr"] >> 16) & 0o7777),
             "every original full-prefix entity: " + name)
        if name in before:
            need(record == before[name], "existing complete physical identity unchanged: " + name)
        complete[name] = record
    immutable = {n: r for n, r in anchor["members"].items()
                 if r["kind"] == "file" and n != anchor["captured_core_members"]["original-wheel-RECORD"]}
    need(len(immutable) == 12567, "complete immutable wheel denominator")
    for name, row in immutable.items():
        need(simple(complete[SITE + name]) == dict(bytes=row["bytes"], sha256=row["sha256"],
                                                  mode=row["mode"] & ~0o022),
             "every immutable installed member matches official anchor: " + name)
    need(all(physical(p) == record for p, record in originals.items()), "all complete source inputs unchanged")
    save(out / "added-headers.json", installed)
    save(out / "full-prefix-files.json", complete)
    save(out / "inputs.json", originals)
    report = dict(schema="heptatorch.fixed-reference.full-prefix-supplement.v1",
                  status="PASS_COMPLETE_ORIGINAL_PREFIX_PHYSICAL_READBACK",
                  actual_process=dict(pid=os.getpid(), argv=sys.orig_argv, cwd=str(Path.cwd().resolve())),
                  prefix=str(prefix), python=str(prefix / "bin/python3.12"),
                  original_ledger_members=total, original_prefix_files=17467,
                  original_prefix_bytes=sum(r["bytes"] for r in complete.values()),
                  existing_selected_files=7907, added_headers=9560,
                  added_bytes=sum(r["bytes"] for r in installed.values()),
                  immutable_official_members=12567, whole_wheel_entries=13337,
                  existing_all_bytes_modes_physical_identities_unchanged=True,
                  historical_selected_report_unchanged=True, all_inputs_unchanged=True,
                  Torch_executed=False, native_executed=False, numerical_qualification_transferred=False,
                  full_pytorch_rewrite_complete=False, full_project_status="HOLD",
                  elapsed_seconds=time.monotonic() - start)
    save(out / "report.json", report)
    print(json.dumps(report, sort_keys=True), flush=True)

if __name__ == "__main__":
    main()

