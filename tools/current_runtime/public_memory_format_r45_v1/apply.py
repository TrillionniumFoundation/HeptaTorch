#!/usr/bin/env python3
"""Apply or reverse the exact public memory-format closure on a complete 14-module client."""
import argparse
import ast
import hashlib
import json
import os
from pathlib import Path
import stat
import sys

HERE = Path(__file__).absolute().parent

def need(value, message):
    if not value:
        raise ValueError(message)

def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}

def no_links(path):
    for part in (path, *path.parents):
        need(not part.is_symlink(), "symlink input or output path")

def physical(path):
    st = path.stat()
    return {key: str(getattr(st, key)) for key in
            ("st_dev", "st_ino", "st_mode", "st_nlink", "st_uid", "st_gid",
             "st_size", "st_mtime_ns", "st_ctime_ns")}

def main():
    need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "use -I -S -B without -O")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--basis", type=Path, required=True,
                        help="Complete fourteen-module heptatorch directory")
    parser.add_argument("--output", type=Path, required=True,
                        help="Absent parent directory; creates heptatorch and proof")
    parser.add_argument("--reverse", action="store_true")
    a = parser.parse_args()
    need(a.basis.is_absolute() and a.output.is_absolute(), "absolute paths")
    basis, output = a.basis, a.output
    for path in (HERE, basis, output):
        no_links(path)
    need(basis.is_dir() and output.parent.is_dir() and not output.exists(),
         "existing basis, existing output parent and absent output")
    package = json.loads((HERE / "INPUTS.json").read_bytes())
    accepted = {}
    def read(path, expected):
        no_links(path)
        before = physical(path)
        need(int(before["st_nlink"]) == 1 and stat.S_ISREG(int(before["st_mode"])),
             "ordinary unlinked file")
        raw = path.read_bytes()
        need(before == physical(path) and pin(raw) == expected, str(path))
        accepted[str(path)] = {**pin(raw), "physical": before}
        return raw
    blobs = {name: read(HERE / name, expected) for name, expected in package["files"].items()}
    before_index = json.loads(blobs["before-index.json"])
    after_index = json.loads(blobs["after-index.json"])
    need(len(before_index) == len(after_index) == 14 and set(before_index) == set(after_index),
         "same complete fourteen-module membership")
    source_index, target_index = ((after_index, before_index) if a.reverse
                                  else (before_index, after_index))
    need({path.name for path in basis.iterdir()} == set(source_index),
         "exact input module membership")
    original = {name: read(basis / name, expected) for name, expected in source_index.items()}
    target = {}
    for name, raw in original.items():
        if name in package["changed_modules"]:
            old = blobs["before/" + name]
            new = blobs["after/" + name]
            need(raw == (new if a.reverse else old), "whole source module binding")
            target[name] = old if a.reverse else new
        else:
            target[name] = raw
        need(pin(target[name]) == target_index[name], "whole target module binding")
        ast.parse(target[name], filename=name)
    transform = json.loads(blobs["TRANSFORM.json"])
    for name in package["changed_modules"]:
        raw = blobs["before/" + name]
        for edit in transform["edits"][name]:
            old, new = edit["before"].encode(), edit["after"].encode()
            if edit["operation"] == "append":
                need(edit["byte_offset"] == len(raw) and old == b"", "exact append position")
                raw += new
            else:
                need(raw.count(old) == 1, "unique literal transform")
                raw = raw.replace(old, new, 1)
        need(raw == blobs["after/" + name], "complete forward module inverse")
        for edit in reversed(transform["edits"][name]):
            old, new = edit["before"].encode(), edit["after"].encode()
            if edit["operation"] == "append":
                need(raw.endswith(new) and len(raw) - len(new) == edit["byte_offset"],
                     "exact inverse append position")
                raw = raw[:-len(new)]
            else:
                need(raw.count(new) == 1, "unique literal inverse")
                raw = raw.replace(new, old, 1)
        need(raw == blobs["before/" + name], "complete reverse module inverse")
    output.mkdir(mode=0o700)
    client = output / "heptatorch"
    client.mkdir(mode=0o700)
    for name, raw in target.items():
        path = client / name
        with path.open("xb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        path.chmod(stat.S_IMODE((basis / name).stat().st_mode))
        need(path.read_bytes() == raw, "written whole module readback")
    def save(path, raw):
        with path.open("xb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
    index_raw = blobs["before-index.json" if a.reverse else "after-index.json"]
    save(output / "client-index.json", index_raw)
    for name, state in accepted.items():
        path = Path(name)
        need(physical(path) == state["physical"]
             and pin(path.read_bytes()) == {key: state[key] for key in ("bytes", "sha256")},
             "input bytes or nine physical fields changed")
    result = {"status": "PASS_EXACT_CLIENT_REVERSE" if a.reverse else "PASS_EXACT_CLIENT_FORWARD",
              "direction": "reverse" if a.reverse else "forward",
              "modules": target_index, "module_count": 14,
              "client_index": pin(index_raw), "changed_modules": package["changed_modules"],
              "all_other_module_bytes_unchanged": True, "all_inputs_unchanged": True,
              "whole_module_forward_and_reverse_verified": True, "inputs": accepted}
    save(output / "report.json", (json.dumps(result, sort_keys=True, indent=2) + "\n").encode())
    print(json.dumps({"status": result["status"], "output": str(output),
                      "client_index": result["client_index"], "modules": 14}, sort_keys=True),
          flush=True)

if __name__ == "__main__":
    main()
