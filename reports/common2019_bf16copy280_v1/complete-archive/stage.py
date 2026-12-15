import ast,hashlib,json,os,sys
from pathlib import Path
P=json.loads(sys.stdin.read());R=Path("/home/qian-qi/heptatorch-1b03-bf16copy280-archive-source-v1")
assert sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize
for k in("source","controls"):assert len(P[k].encode())==P["pin"][k]["bytes"]and hashlib.sha256(P[k].encode()).hexdigest()==P["pin"][k]["sha256"]
ast.parse(P["source"]);C=json.loads(P["controls"]);U=C["upstream-signbit-archive.py"]
defs=U[U.index("def sha(raw):"):U.index('report=dict(status="RUNNING"')];suffix=U[U.index(' dump(root/"manifest.json",manifest);mr='):]
assert defs in P["source"]and P["source"].endswith(suffix)and C["current-archive-producer.py"]==P["source"]
assert len(C)==P["pin"]["files"]
os.umask(0o077);R.mkdir(exist_ok=False);(R/"producer.py").write_text(P["source"]);(R/"controls.json").write_text(P["controls"]);(R/"stage.py").write_text(sys.argv[1])
for k,n in(("source","producer.py"),("controls","controls.json")):assert(R/n).read_bytes()==P[k].encode()
proof=dict(status="PASS_ARCHIVE_PRODUCER_AST_AND_WHOLE_ORIGINAL_WRITER_READER_SUFFIX",pins=P["pin"],original_writer_reader_post_census_suffix_unchanged=True,archive_executed=False,native_executed=False,Torch_executed=False,output="/home/qian-qi/heptatorch-1b03-bf16copy280-archive-v1")
(R/"source-admission.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n");print(json.dumps(proof,sort_keys=True))
