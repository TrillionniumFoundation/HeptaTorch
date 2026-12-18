import base64,hashlib,json,subprocess,sys
from pathlib import Path
root=Path("/run/heptatorch-root-rmsprop-default-v1");repo=root/"repository";repo.mkdir(exist_ok=False)
for row in json.loads((root/"source-files.json").read_bytes())["files"]:
    raw=base64.b64decode(row["content"]) if row["encoding"]=="base64" else row["content"].encode()
    assert len(raw)==row["bytes"] and hashlib.sha256(raw).hexdigest()==row["sha256"]
    rel=Path(row["path"]);assert not rel.is_absolute() and ".." not in rel.parts
    p=repo/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(raw)
parent=Path("/run/heptatorch-root-optimizer132-v1/restored/image/aggregate.hepta")
plans=[("math","rmsprop_math_f32_v1",11334645,"46f087409f845320d0179016ebec32aadb1392e483b42c1acf998d32c1fda4fe"),("public","owned_rmsprop3532_v1",11464199,"1b6aac54a8684a847a8f016b2459632114e269b09335e8edb0738f6243d07420"),("default","owned_rmsprop_default3542_v1",11479796,"e2585890eb2a43c5ad64e7f37384c2dea48f57c90725b1a0c5adedfebc4fce9d")]
results=[]
for name,package,size,digest in plans:
    out=root/(name+"-source")
    command=[sys.executable,"-I","-S","-B",str(repo/"tools/current_runtime"/package/"compose.py"),"--parent",str(parent),"--output",str(out)]
    r=subprocess.run(command,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=120,check=False)
    (root/(name+".stdout")).write_bytes(r.stdout);(root/(name+".stderr")).write_bytes(r.stderr)
    if r.returncode:raise RuntimeError(name+": "+r.stderr.decode())
    assert not r.stderr
    raw=(out/"aggregate.hepta").read_bytes();assert len(raw)==size and hashlib.sha256(raw).hexdigest()==digest
    assert json.loads((out/"source-admission.json").read_bytes())["whole_parent_byte_inverse"] is True
    results.append(dict(whole_parent_byte_inverse=True,stage=name,source=dict(bytes=size,sha256=digest),command=command,exit_code=r.returncode,stdout=r.stdout.decode(),stderr_bytes=len(r.stderr)))
    parent=out/"aggregate.hepta"
proof=dict(schema="heptatorch.rmsprop-default3542.root-actual-source-chain.v1",status="PASS_ALL_THREE_EXACT_SOURCE_STAGES",physical_parent="/run/heptatorch-root-optimizer132-v1/restored/image/aggregate.hepta",stages=results,native_executed=False,Torch_executed=False,numerical_qualification=False,full_pytorch_rewrite_complete=False)
(root/"report.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n");print(json.dumps(proof,sort_keys=True))
