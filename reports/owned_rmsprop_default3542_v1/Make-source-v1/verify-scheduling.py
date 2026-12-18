import json,shlex,subprocess
from pathlib import Path
root=Path("/run/heptatorch-root-default3542-Make-v1")
variables=["UNIFIED3395_FMA_SOURCE_OUTPUT","UNIFIED3395_DOUBLE_SOURCE_OUTPUT","UNIFIED3410_TRIPLE_SOURCE_OUTPUT","UNIFIED3424_AMSGRAD_SOURCE_OUTPUT","UNIFIED3427_ADAM_SOURCE_OUTPUT","UNIFIED3471_TRAINING_SOURCE_OUTPUT","RMSPROP_MATH_SOURCE_OUTPUT","OWNED_RMSPROP3532_SOURCE_OUTPUT","OWNED_RMSPROP_DEFAULT3542_SOURCE_OUTPUT"]
values={key:str(root/("output root with spaces/"+str(i))) for i,key in enumerate(variables)}
def observe(make,targets,extra):
    cmd=["make","-f",str(root/make),"-n","-j8",*targets,*extra]
    r=subprocess.run(cmd,cwd=root,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True)
    assert not r.stderr
    rows=[shlex.split(line) for line in r.stdout.replace("\\\n"," ").splitlines() if line.strip()]
    assert all(row[:4]==["python3","-I","-S","-B"] for row in rows)
    return dict(argv=cmd,exit_code=r.returncode,stdout=r.stdout,stderr=r.stderr,commands=rows)
results=[]
for mode,extra in [("defaults",[]),("spaces",[key+"="+value for key,value in values.items()])]:
    old=observe("basis-Makefile",["owned-rmsprop3532-source"],extra)
    new=observe("Makefile",["owned-rmsprop-default3542-source"],extra)
    both=observe("Makefile",["owned-rmsprop3532-source","owned-rmsprop-default3542-source"],extra)
    assert len(old["commands"])==8 and len(new["commands"])==9
    assert new["commands"][:-1]==old["commands"] and both["commands"]==new["commands"]
    assert len({x[4] for x in new["commands"]})==9
    last=new["commands"][-1];assert last[4]=="tools/current_runtime/owned_rmsprop_default3542_v1/compose.py"
    if mode=="spaces":
        assert last[last.index("--parent")+1]==values["OWNED_RMSPROP3532_SOURCE_OUTPUT"]+"/aggregate.hepta"
        assert last[last.index("--output")+1]==values["OWNED_RMSPROP_DEFAULT3542_SOURCE_OUTPUT"]
    results.append(dict(mode=mode,basis=old,updated=new,combined=both))
proof=dict(schema="heptatorch.rmsprop-default3542.Make-scheduling.v1",status="PASS_NINE_SOURCE_PRODUCERS_ONCE_AND_QUOTED_PATHS",actual_source_chain_separately_executed=True,observations=results)
(root/"report.json").write_text(json.dumps(proof,sort_keys=True,indent=2)+"\n")
print(json.dumps({"status":proof["status"],"source_commands_each":9,"configurations":2,"combined_targets_share_all_parents":True}))
