import hashlib,json,pathlib,shlex,subprocess
root=pathlib.Path("/run/heptatorch-root-owned-rmsprop3532-v1")
records=[]
def run(makefile,args):
    cmd=["make","--no-print-directory","-n","-j8","-f",str(root/makefile),*args]
    p=subprocess.run(cmd,cwd=root,capture_output=True,timeout=30)
    assert p.returncode==0 and not p.stderr,(p.returncode,p.stdout,p.stderr)
    text=p.stdout.decode().replace("\\\n","")
    commands=[shlex.split(line) for line in text.splitlines() if line.startswith("python3 ")]
    records.append(dict(argv=cmd,exit_code=p.returncode,stdout=text,stderr=p.stderr.decode(),commands=commands))
    return commands
old=run("basis-Makefile",["rmsprop-math-source"])
default=run("Makefile",["owned-rmsprop3532-source","rmsprop-math-source"])
assert default[:-1]==old and len(default)==len(old)+1
new="tools/current_runtime/owned_rmsprop3532_v1/compose.py"
parent="tools/current_runtime/rmsprop_math_f32_v1/compose.py"
assert sum(new in c for c in default)==sum(parent in c for c in default)==1
assert default[-1][-4:]==["--parent","build/rmsprop-math-source/aggregate.hepta","--output","build/owned-rmsprop3532-source"]
source_path=str(root/"parent with spaces");output_path=str(root/"RMSprop with spaces")
spaced=run("Makefile",["RMSPROP_MATH_SOURCE_OUTPUT="+source_path,"OWNED_RMSPROP3532_SOURCE_OUTPUT="+output_path,"owned-rmsprop3532-source","rmsprop-math-source"])
assert sum(new in c for c in spaced)==sum(parent in c for c in spaced)==1
assert spaced[-1][-4:]==["--parent",source_path+"/aggregate.hepta","--output",output_path]
assert next(c for c in spaced if parent in c)[-2:]==["--output",source_path]
result=dict(schema="heptatorch.owned-rmsprop3532.source-make-integration.v1",status="PASS_SOURCE_DEPENDENCY_ONCE_AND_SPACE_PATHS",original_source_commands=len(old),new_source_commands=len(default),parent_and_RMSprop_once=True,old_default_commands_preserved=True,default_and_space_paths=True,records=records,native_executed=False,Torch_executed=False,numerical_qualification_granted=False)
(root/"make-integration-proof.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps({k:v for k,v in result.items() if k!="records"},sort_keys=True))
