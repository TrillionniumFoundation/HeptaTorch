import ast,hashlib,json,os
from pathlib import Path
root=Path("/home/qq/HeptaTorch-work/r47-query96-unroll-source-numeric-v1/preparation-controls-v2")
expected=json.loads("{\n  \"COMPLETE_CORRECTION.json\": {\n    \"bytes\": 193877,\n    \"sha256\": \"080480606162c9bd868ee02d5c1ae3b3d9ae1f870534a7ff49c8cb6410e47039\"\n  },\n  \"COMPLETE_PREPARER_INVERSE.json\": {\n    \"bytes\": 29658,\n    \"sha256\": \"7c387874a4447c9209c92a69912fda433e7ab70325b46f921491b3d86d79bbbe\"\n  },\n  \"CONTROL_BUNDLE.json\": {\n    \"bytes\": 36605,\n    \"sha256\": \"df117b1b8a2f5b28e70e2003fb3b86911e4bb5db3b0407e8bc75279b57c60b44\"\n  },\n  \"LAUNCH.json\": {\n    \"bytes\": 853,\n    \"sha256\": \"5a92b086a28ae6c8a24c99d9f4e2a6792fb4a91e8e078c1193ae918c11ab3445\"\n  },\n  \"PREPARE_CONTROLS.py\": {\n    \"bytes\": 13625,\n    \"sha256\": \"440b535825330d9aa1eabe9561b595866a33c9c0340fd79b4d46f4e2d3b27124\"\n  },\n  \"RUN_PREPARE.py\": {\n    \"bytes\": 3230,\n    \"sha256\": \"c15a664c8adb3dba6c3d126ffb830c7b2a03728d050bdcbbb9141e593cd55062\"\n  }\n}\n")
for name,pin in expected.items():
 raw=(root/name).read_bytes()
 assert len(raw)==pin["bytes"] and hashlib.sha256(raw).hexdigest()==pin["sha256"],name
 if name.endswith(".py"):ast.parse(raw,name);compile(raw,name,"exec")
print(json.dumps(dict(status="PASS_COMPLETE_SIX_PREPARATION_ENTRY_FILES",files=expected,SOURCE_executed=False,native_executed=False),sort_keys=True),flush=True)
os.execv("/usr/bin/python3",["/usr/bin/python3","-I","-S","-B",str(root/"RUN_PREPARE.py"),str(root/"LAUNCH.json"),"5a92b086a28ae6c8a24c99d9f4e2a6792fb4a91e8e078c1193ae918c11ab3445"])
