#!/usr/bin/env python3
"""Read original2352 cold bytes and all132 artifacts without compilation or product execution."""
import hashlib,importlib.util,json,subprocess,sys
from pathlib import Path
CONFIG=json.loads("{\"root\":\"/workspace/scratch/96be4b2d4f31/scope_main6d117_2352_v1\",\"output\":\"/tmp/heptatorch_root_2352_cold_v836\",\"verifier\":{\"git\":\"5b259591e0b87509743c8cb2b4f9ee6f587df679\",\"bytes\":4785,\"sha256\":\"a76e8061eeb172f2c17df6390e58c56a3ada5d48de15d2f292f91dcdeb69b385\"},\"reader\":{\"bytes\":4243,\"sha256\":\"853a9b38bd76cfbbd6fb883455caf7c2d10b8b179efacdbbdfbc0f9493ebecd0\",\"git\":\"f1f24ddf569e6028f0a6d8b8bc34c73308082da0\"},\"expected_transport_result\":{\"git\":\"a2109a5fcb1230f07a0e3725716a65072a69334d\",\"bytes\":769,\"sha256\":\"53b81d631fd0f66bebb9180d5a1a7dab013f09b57e33e33e79a7fe0316ef597a\"},\"elf\":{\"bytes\":8941568,\"git_blob_sha1\":\"cc1bede54edc6731982618c9b69ccb07d432bf2f\",\"sha256\":\"cfc572b04e2f93d4f60e6c4a68ad99fadc2a01f7266ebc8cd64abd61b00dfdff\"}}")
def pin(b):
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def checked(b,p):
    q=pin(b);assert (q["bytes"],q["sha256"],q["git"])==(p["bytes"],p["sha256"],p.get("git",p.get("git_blob_sha1")))
    return b
root=Path(CONFIG["root"]);out=Path(CONFIG["output"])
assert not out.exists();out.parent.resolve(strict=True)
verifier=root/"verify-cold-transport.py";reader=root/"cold-source-v1/artifacts42.py"
checked(verifier.read_bytes(),CONFIG["verifier"]);checked(reader.read_bytes(),CONFIG["reader"])
out.mkdir(mode=0o700)
cmd=[sys.executable,"-I","-B","-S",str(verifier),"--transport",str(root/"cold-transport-v1"),"--manifest",str(root/"own-execution-v1/own-cold-complete-manifest.json"),"--sdk-carrier",str(root/"cold-transport-full-sdk-lossless.json"),"--output",str(out/"transport-readback.json")]
r=subprocess.run(cmd,cwd=root,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=False)
process=dict(argv=cmd,exit_code=r.returncode,stdout=r.stdout.decode(),stderr=r.stderr.decode(),stdout_pin=pin(r.stdout),stderr_pin=pin(r.stderr))
(out/"process.json").write_text(json.dumps(process,sort_keys=True,indent=2)+"\n")
assert r.returncode==0,process
transport=checked((out/"transport-readback.json").read_bytes(),CONFIG["expected_transport_result"])
spec=importlib.util.spec_from_file_location("root_complete2352_artifact_reader",reader)
module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
native=root/"own-execution-v1/own-cold-v1/native"
bound=module.bind(native,2352,"combined_main6d117_extensions2352_v1",root/"repository")
assert bound["units"]==42 and len(bound["artifacts"])==132
elf=checked((native/"heptatorch").read_bytes(),CONFIG["elf"])
result=dict(schema="heptatorch.root-common2352-original-cold-review.v836",status="PASS_COMPLETE_ORIGINAL2352_COLD_AND132_ARTIFACTS",source=pin(Path(__file__).read_bytes()),original_verifier=CONFIG["verifier"],original_artifact_reader=CONFIG["reader"],actual_transport_process=process,original_transport_result=pin(transport),transport_result_byte_identical=True,complete_original_transport=json.loads(transport),all132_original_artifacts=bound,actual_ELF=pin(elf),compiler_executed=False,result_executable_executed=False,Torch_executed=False,old_qualification_transferred=False)
b=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode();(out/"report.json").write_bytes(b)
print(json.dumps(dict(status=result["status"],report=pin(b),ELF=pin(elf),artifacts=len(bound["artifacts"]),units=bound["units"],transport_exit_code=r.returncode),sort_keys=True))
