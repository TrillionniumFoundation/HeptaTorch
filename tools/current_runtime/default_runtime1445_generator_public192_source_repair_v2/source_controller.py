#!/usr/bin/env python3
"""One create-only explicit SOURCE repair, submitted as an exact pinned inline request."""
from pathlib import Path, PurePosixPath
import hashlib, json, os, stat, sys, types

Q = Path("/home/qq/heptatorch-work/20261210-96be4b2d/HeptaTorch/tools/current_runtime/default_runtime1445_generator_public192_source_repair_v2")

def need(value, message):
    if not value:
        raise ValueError("Generator/public192 SOURCE controller: " + message)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
     and not sys.flags.optimize and sys.version_info[:2] == (3, 12), "isolated Python3.12")
need(len(sys.argv) == 4, "exact payload, contract and controller identities")
raw = sys.stdin.buffer.read()
need(len(raw) <= 1048576 and sha(raw) == sys.argv[1], "whole exact stdin payload")
payload = json.loads(raw)
need(payload["schema"] == "heptatorch.default1445.generator-public192-source-payload.v1"
     and payload["directory"] == str(Q) and payload["source_only"] is True,
     "one exact isolated SOURCE payload")
rows = payload["files"]
need(len(rows) == len({r["relative"] for r in rows}), "one complete file set")
names = set()
for row in rows:
    relative = PurePosixPath(row["relative"])
    need(not relative.is_absolute() and relative.parts and all(p not in ("", ".", "..") for p in relative.parts)
         and str(relative) == row["relative"], "safe exact relative source path")
    value = row["text"].encode()
    need(set(row) == {"relative", "bytes", "sha256", "mode", "text"}
         and type(row["bytes"]) is int and len(value) == row["bytes"]
         and sha(value) == row["sha256"] and row["mode"] == 420, "whole bytes and declared mode")
    names.add(row["relative"])
contract_row = next(r for r in rows if r["relative"] == "source-contract.json")
need(contract_row["sha256"] == sys.argv[2], "one exact reviewed source contract")
contract = json.loads(contract_row["text"])
need(contract["directory"] == str(Q) and names == set(contract["local_inputs"]) | {"source-contract.json"},
     "complete source contract census")
for row in rows:
    if row["relative"] != "source-contract.json":
        need(contract["local_inputs"][row["relative"]] ==
             {k: row[k] for k in ("bytes", "sha256", "mode")}, "every complete local source identity")
need(contract["local_inputs"]["source_controller.py"]["sha256"] == sys.argv[3],
     "the complete reviewed inline controller is also retained as source")
need(not Q.exists(), "one fresh preparation namespace; no overwrite or automatic retry")
Q.mkdir()
for row in rows:
    target = Q / row["relative"]
    target.parent.mkdir(parents=True, exist_ok=True)
    need(target.parent.resolve(strict=True) == target.parent, "real source parent")
    data = row["text"].encode()
    with target.open("xb") as stream:
        stream.write(data)
    os.chmod(target, row["mode"])
    info = target.lstat()
    need(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and target.read_bytes() == data
         and stat.S_IMODE(info.st_mode) == row["mode"], "complete independent create-only file")
need({p.relative_to(Q).as_posix() for p in Q.rglob("*") if p.is_file()} == names,
     "whole materialized source census")
path = Q / "prepare.py"
source = path.read_bytes()
need(sha(source) == contract["local_inputs"]["prepare.py"]["sha256"], "pinned full preparer")
module = types.ModuleType("default1445_generator_public192_source_preparer")
module.__file__ = str(path)
sys.modules[module.__name__] = module
exec(compile(source, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
module.run(Q / "source-contract.json", sys.argv[2])
