import json,os,re,subprocess,tempfile,yaml
from pathlib import Path
root=Path("/workspace/scratch/96be4b2d4f31/root_recovery_v973/strict262")
old=yaml.load((root/"before.yml").read_text(),Loader=yaml.BaseLoader)
new=yaml.load((root/"after.yml").read_text(),Loader=yaml.BaseLoader)
allowed={"github","needs","strategy","matrix","vars","secrets","inputs"}
def job_env_violations(doc):
    result=[]
    for job_id,job in doc["jobs"].items():
        for key,value in job.get("env",{}).items():
            for expression in re.findall(r"\$\{\{(.*?)\}\}",value):
                for context in re.findall(r"\b([A-Za-z_][A-Za-z_0-9]*)\s*\.",expression):
                    if context not in allowed:result.append({"job":job_id,"key":key,"context":context})
    return result
violations_before=job_env_violations(old);violations_after=job_env_violations(new)
assert len(violations_before)==3 and not violations_after
before=old["jobs"]["retained-comparison"];after=new["jobs"]["retained-comparison"]
assert before["steps"]==after["steps"][1:] and len(after["steps"])==9
assert {k:v for k,v in before.items() if k not in ("env","steps")}=={k:v for k,v in after.items() if k!="steps"}
assert {k:v for k,v in old.items() if k!="jobs"}=={k:v for k,v in new.items() if k!="jobs"}
shell=[]
for i,st in enumerate(after["steps"]):
    if "run" in st:
        r=subprocess.run(["/bin/bash","-n"],input=st["run"].encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        assert r.returncode==0
        shell.append({"step":i,"exit":r.returncode,"stdout":r.stdout.decode(),"stderr":r.stderr.decode()})
assert len(shell)==5
with tempfile.TemporaryDirectory(prefix="heptatorch-workflow-paths-") as temporary:
    env_file=Path(temporary)/"github-env";env_file.write_text("")
    runner_temp=Path(temporary)/"runner temp";runner_temp.mkdir()
    env=dict(os.environ,RUNNER_TEMP=str(runner_temp),GITHUB_ENV=str(env_file))
    result=subprocess.run(["/bin/bash","--noprofile","--norc","-euo","pipefail"],input=after["steps"][0]["run"].encode(),env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    assert result.returncode==0
    actual=dict(line.split("=",1) for line in env_file.read_text().splitlines())
    expected={key:value.replace("${{ runner.temp }}",str(runner_temp)) for key,value in before["env"].items()}
    assert actual==expected and len(actual)==3
report={"status":"PASS_WORKFLOW_RUNNER_ENV_CORRECTION_ONLY","original_workflow_run":49627887205,"original_jobs":0,"old_invalid_job_env":violations_before,"new_job_env_violations":violations_after,"original8_steps_byte_semantics_unchanged":True,"steps":9,"shell_checks":shell,"path_setup_actual_exit":result.returncode,"path_setup_values_exact":True,"product_or_comparison_executed":False}
(root/"root-review.json").write_text(json.dumps(report,indent=2)+"\n")
print(json.dumps(report,sort_keys=True))
