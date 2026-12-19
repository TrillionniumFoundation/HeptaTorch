#!/usr/bin/env python3
"""Prove the entire previous preparer before executing its two-binding successor."""
import ast,hashlib,json,os,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def need(ok,message):
    if not ok:raise ValueError(message)
sha=lambda b:hashlib.sha256(b).hexdigest()
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original interpreter assertions")
lock=json.loads((HERE/"source-lock.json").read_bytes())
for row in lock["files"]:
    path=HERE/row["path"];raw=path.read_bytes()
    need(len(raw)==row["bytes"] and sha(raw)==row["sha256"] and stat.S_IMODE(path.stat().st_mode)==row["mode"],"complete immutable preparation package")
    if path.suffix==".py":ast.parse(raw,filename=str(path))
recipe=json.loads((HERE/"prepare-inverse-v2.json").read_bytes())
old=(HERE/"basis-v1/prepare.py").read_bytes();new=(HERE/"prepare.py").read_bytes()
need(sha(old)==recipe["original_sha256"] and sha(new)==recipe["derived_sha256"],"complete old and new preparer identity")
back=new
for edit in reversed(recipe["edits"]):
    a,b=edit["before"].encode(),edit["after"].encode()
    need(back.count(b)==edit["count"],"exact source binding count")
    back=back.replace(b,a,edit["count"])
need(back==old,"entire original physical copy and all gates restored")
print(json.dumps(dict(status="PASS_WHOLE_PREPARER_TWO_BINDING_INVERSE_ONLY",source_content_change=False,native_executed=False,Torch_executed=False)),flush=True)
os.execve(sys.executable,[sys.executable,"-I","-S","-B",str(HERE/"prepare.py"),*sys.argv[1:]],dict(os.environ))
