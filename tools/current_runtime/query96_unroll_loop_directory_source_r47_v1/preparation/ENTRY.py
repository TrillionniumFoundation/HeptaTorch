import ast,hashlib,json,os
from pathlib import Path
root=Path("/home/qq/HeptaTorch-work/r47-query96-unroll-loop-directory-source-numeric-v1/preparation-controls-v1")
parts=json.loads("[\n  {\n    \"bytes\": 700000,\n    \"path\": \"/home/qq/HeptaTorch-work/r47-query96-unroll-loop-directory-source-numeric-v1/preparation-controls-v1/CONTROL_BUNDLE.part00.json.bytes\",\n    \"sha256\": \"a5c058063e4aff7841e6afc5b2783f8fada596b226a94451bff98d352b394807\"\n  },\n  {\n    \"bytes\": 504255,\n    \"path\": \"/home/qq/HeptaTorch-work/r47-query96-unroll-loop-directory-source-numeric-v1/preparation-controls-v1/CONTROL_BUNDLE.part01.json.bytes\",\n    \"sha256\": \"688bf5a805267cb2b4bfd2d069aeee8e983a3cba4828c6cc3a43afcdde31a368\"\n  }\n]\n")
expected=json.loads("{\n  \"COMPLETE_CURRENT_PACKAGE_INVERSE.json\": {\n    \"bytes\": 262378,\n    \"sha256\": \"63e30b77d8b9bd7a778b968bf39c03d3dddc3927d8d8b510f735770146d1a20b\"\n  },\n  \"COMPLETE_PREPARER_INVERSE.json\": {\n    \"bytes\": 48626,\n    \"sha256\": \"2b9b3bc1644cb6db8ded5c77c4976a52ec1baa1e1578e490f5d9189aaa6a3d57\"\n  },\n  \"COMPLETE_PREPARE_RUNNER_INVERSE.json\": {\n    \"bytes\": 8748,\n    \"sha256\": \"42c1a3e30b49059f19e7d737cb0ff1c2063f3e8aec55cf2cb872caa277493f80\"\n  },\n  \"CONTROL_BUNDLE.json\": {\n    \"bytes\": 1204255,\n    \"sha256\": \"09387588bb5351499653da0e5e2aca38098f3105b0ff8510a97121b36dc785fb\"\n  },\n  \"LAUNCH.json\": {\n    \"bytes\": 930,\n    \"sha256\": \"84b829284c4e9022bcdf39fa4d138c5a75ee2866f2cadd6361b6a77a462ea625\"\n  },\n  \"PARENT_COMPLETE_CONTROL_PACKAGE_INVERSE.v1.json\": {\n    \"bytes\": 218784,\n    \"sha256\": \"48b252c5eca0942ecf75c555f8e31ed30144eaea4fd5c5bd71e176c471d77728\"\n  },\n  \"PARENT_COMPLETE_CORRECTION.v2.json\": {\n    \"bytes\": 193877,\n    \"sha256\": \"080480606162c9bd868ee02d5c1ae3b3d9ae1f870534a7ff49c8cb6410e47039\"\n  },\n  \"PREPARE_CONTROLS.py\": {\n    \"bytes\": 19996,\n    \"sha256\": \"fbbbff036f11b2a5139168b5823769c81fc8d0009fd3430d2a445d7fb470d84e\"\n  },\n  \"PREPARE_CONTROLS.unroll.original.py\": {\n    \"bytes\": 13625,\n    \"sha256\": \"440b535825330d9aa1eabe9561b595866a33c9c0340fd79b4d46f4e2d3b27124\"\n  },\n  \"RUN_PREPARE.py\": {\n    \"bytes\": 3263,\n    \"sha256\": \"f62700e29422d5faa552e2633e3db6ef35baf687cdf38cfae6acf38446c292ce\"\n  },\n  \"RUN_PREPARE.unroll.original.py\": {\n    \"bytes\": 3230,\n    \"sha256\": \"c15a664c8adb3dba6c3d126ffb830c7b2a03728d050bdcbbb9141e593cd55062\"\n  }\n}\n")
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
chunks=[]
for row in parts:
 b=Path(row["path"]).read_bytes();assert pin(b)=={k:row[k]for k in("bytes","sha256")};chunks.append(b)
raw=b"".join(chunks);assert pin(raw)==expected["CONTROL_BUNDLE.json"]
p=root/"CONTROL_BUNDLE.json"
assert not p.exists()
with p.open("xb")as f:f.write(raw);f.flush();os.fsync(f.fileno())
assert p.read_bytes()==raw
for name,e in expected.items():
 b=(root/name).read_bytes();assert pin(b)==e,name
 if name.endswith(".py"):ast.parse(b,name);compile(b,name,"exec")
print(json.dumps(dict(status="PASS_COMPLETE_COMBINED_PREPARATION_ENTRY_FILES",files=expected,bundle_parts=parts,SOURCE_executed=False,native_executed=False),sort_keys=True),flush=True)
os.execv("/usr/bin/python3",["/usr/bin/python3","-I","-S","-B",str(root/"RUN_PREPARE.py"),str(root/"LAUNCH.json"),"84b829284c4e9022bcdf39fa4d138c5a75ee2866f2cadd6361b6a77a462ea625"])
