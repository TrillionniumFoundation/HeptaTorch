#!/usr/bin/env python3
"""Seal one independent native source profile, without numerical qualification."""
from pathlib import Path
import argparse,hashlib,importlib.util,json
HERE=Path(__file__).resolve().parent
def sha(raw):return hashlib.sha256(raw).hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument("--parent-source",type=Path,required=True);a=p.parse_args()
 path=HERE/"project.py";spec=importlib.util.spec_from_file_location("softplus_source_sealing",path)
 m=importlib.util.module_from_spec(spec);exec(compile(path.read_bytes(),str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
 parent=m.read(a.parent_source.resolve(strict=True),m.PARENT)
 kernels=b"".join(m.read(HERE/name) for name in m.KERNELS);candidate=m.construct(parent,kernels)
 local=("project.py","build_pair.py","source_controls.py","seal.py","oracle-contract.json","upstream/cpu-Activation.cpp","upstream/Activation.cpp")
 contract={"schema":"heptatorch.softplus-f32.source-contract.v1","parent_source_sha256":m.PARENT,"parent_functions":1009,"candidate_source_sha256":sha(candidate),"candidate_functions":m.FUNCTIONS,"operation":{"command":3,"wire":m.WIRE,"graph":m.GRAPH},"kernel_files":{name:sha((HERE/name).read_bytes()) for name in m.KERNELS},"local_inputs":{name:sha((HERE/name).read_bytes()) for name in local},"native_execution_performed":False,"numerical_qualification_transferred":False,"full_pytorch_rewrite_complete":False}
 with (HERE/"source-contract.json").open("x") as f:json.dump(contract,f,sort_keys=True,indent=2);f.write("\n")
 m.need(m.apply_extension(parent)==candidate and m.recover_parent(candidate)==parent,"whole-source seal inverse")
 print(json.dumps({"status":"SEALED_SOURCE_ONLY","source_sha256":sha(candidate),"functions":m.FUNCTIONS,"source_contract_sha256":sha((HERE/"source-contract.json").read_bytes())},sort_keys=True),flush=True)
if __name__=="__main__":main()
