import ast,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
before=(HERE.parent/"integration88f4-v1/CAPTURE_INSTALL.py").read_text()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
assert pin(before.encode())==dict(bytes=7086,sha256="6d6380d7c823c7af29d85fbc5dbf719a1c0638eb5af7b2bf50523b982c1d6dcf")
pairs=[
("integration88f4-v1","integration88f4-mov32-v1",1),
("== 27","== 28",3),
("PASS_COMPLETE27_ORIGINAL_FILES","PASS_COMPLETE28_ORIGINAL_FILES",1),
("'original_files': 27","'original_files': 28",1),
("50679842","50352162",1),
("current88f4_release_v1","current88f4_mov32_release_v1",3),
("current88f4-release-install-v1","current88f4-mov32-release-install-v1",1),
("'early_source_cli_console_complete': False","'standalone_source_cli_executed': False",1),
("outer = ROOT / 'frontend-lowprecision-sgd-v5/RUN_NATIVE_API_ONCE.py'","outer = BASE / 'RUN_NATIVE_API_ONCE.py'",1),
("'CAPTURE_INSTALL.py', 'REQUEST_INSTALLED_SMOKE.json'):","'CAPTURE_INSTALL.py', 'REQUEST_INSTALLED_SMOKE.json',\n                 'DERIVE_RELEASE_CONTROLS.py', 'COMPLETE_BUILDER_RELATION.json',\n                 'DERIVE_SMOKE_CONTROLS.py', 'COMPLETE_SMOKE_RELATION.json',\n                 'DERIVE_CAPTURE_CONTROLS.py', 'COMPLETE_CAPTURE_RELATION.json', 'basis/ENTRY.py'):",1)]
after=before
for a,b,n in pairs:
 assert after.count(a)==n and b not in after,(a,after.count(a))
 after=after.replace(a,b)
reverse=after
for a,b,n in reversed(pairs):
 assert reverse.count(b)==n
 reverse=reverse.replace(b,a)
assert reverse==before;ast.parse(after)
for name,body in [("CAPTURE_INSTALL.py",after.encode()),("COMPLETE_CAPTURE_RELATION.json",(json.dumps(dict(schema="heptatorch.compact-install.capture-complete-inverse.v1",before=pin(before.encode()),after=pin(after.encode()),before_utf8=before,after_utf8=after,edits=pairs,whole_forward_reverse_inverse=True,original_capture_algorithms_and_resource_limits_unchanged=True,native_reexecuted=False),indent=2,sort_keys=True)+"\n").encode())]:
 p=HERE/name
 with p.open("xb")as f:assert f.write(body)==len(body)
 assert p.read_bytes()==body
print(json.dumps(dict(status="PASS_BINDINGS_ONLY",after=pin(after.encode()),originals=28),sort_keys=True),flush=True)
