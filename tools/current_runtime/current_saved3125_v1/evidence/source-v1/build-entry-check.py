import hashlib,json,subprocess,sys
from pathlib import Path
W=Path("/tmp/HeptaTorch-current-saved-convergence-v1");R=W/"repository"
entries=json.loads((W/"complete-working-inputs-v2.json").read_bytes())
for e in entries:
 p=R/e["path"];p.parent.mkdir(parents=True,exist_ok=True);b=e["content"].encode();p.write_bytes(b);assert p.read_bytes()==b
D=R/"tools/current_runtime/current_saved3125_v1"
proof=json.loads((D/"paired-build-inverse.json").read_bytes());original=(D/"basis-paired2806.py").read_text();derived=original
for e in proof["edits"]:
 assert derived.count(e["before"])==e["count"] and e["after"] not in derived
 derived=derived.replace(e["before"],e["after"])
assert derived==(D/"paired-build-derived.py").read_text()
back=derived
for e in reversed(proof["edits"]):
 assert back.count(e["after"])==e["count"];back=back.replace(e["after"],e["before"])
assert back==original
compile(derived,str(D/"paired-build-derived.py"),"exec",dont_inherit=True,optimize=0)
p=subprocess.run([sys.executable,"-I","-S","-B",str(D/"build.py"),"--project",str(R),"--parent","/required-parent-placeholder","--help"],capture_output=True,timeout=10)
assert p.returncode==0 and not p.stderr
(W/"build-entry-help.stdout").write_bytes(p.stdout);(W/"build-entry-help.stderr").write_bytes(p.stderr)
print(json.dumps(dict(status="PASS_COMPLETE_PAIRED_BUILDER_INVERSE_AND_REAL_HELP",files=len(entries),whole_edits=len(proof["edits"]),stdout_bytes=len(p.stdout),stderr_bytes=len(p.stderr))))
