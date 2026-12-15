import ast,hashlib,json,subprocess
from pathlib import Path
import yaml
root=Path("/tmp/hepta-resource7-recovery")
sizes={"ci_source_check.py":3583,"ci_verify.py":12057,"common2019-originalresource7.yml":19177,"ci_README.md":1602,"originalsum32-workflow.yml":18156}
files={}
for name,size in sizes.items():
 p=root/name;b=p.read_bytes()
 assert len(b)==size+1 and b.endswith(b"\n\n"),(name,len(b),size)
 b=b[:-1];p.write_bytes(b)
 if name.endswith(".py"):ast.parse(b)
 files[name]={"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
new=yaml.load((root/"common2019-originalresource7.yml").read_text(),Loader=yaml.BaseLoader)
old=yaml.load((root/"originalsum32-workflow.yml").read_text(),Loader=yaml.BaseLoader)
assert new["on"]["push"]["branches"]==["codex/hia-common2019-originalresource7-20261215"]
assert new["concurrency"]["cancel-in-progress"]=="false" and new["permissions"]=={"contents":"read"}
ns=new["jobs"]["actual-originalresource7"]["steps"];os=old["jobs"]["actual-originalsum32"]["steps"]
prep=ns[1]
assert prep["name"]=="Restore fixed historical fixture modes and prove all complete original source inverses"
before=ns[:1]+ns[2:13]
assert len(before)==12
for left,right in zip(before,os[:12]):
 norm=json.dumps(left).replace("resource7","sum32").replace("Resource7","Sum32")
 assert json.loads(norm)==right,(left["name"],right["name"])
checked=[]
for index,step in enumerate(ns):
 if "run" not in step:continue
 p=subprocess.run(["bash","-n"],input=step["run"].encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 assert p.returncode==0,(index,step["name"],p.stderr.decode())
 checked.append({"step":index+1,"name":step["name"],"exit_code":p.returncode,"stdout_bytes":len(p.stdout),"stderr_bytes":len(p.stderr)})
assert "tests/common2019_originalresource7_v1/run.py" in ns[13]["run"]
assert "--repository" in ns[13]["run"]
assert len(checked)>10
result={"status":"PASS_RESOURCE7_CI_YAML_ALL_BASH_AND_PYTHON_AST_ONLY","files":files,"steps":len(ns),"bash_blocks":checked,"exact_complete2019_build_prefix_stages":12,"native_executed":False,"CI_executed":False}
(root/"ci-static-validation.json").write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps(result,sort_keys=True))
