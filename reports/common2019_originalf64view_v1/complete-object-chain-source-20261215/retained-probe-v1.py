from pathlib import Path
import json,os,subprocess
repo=Path("/home/qian-qi/heptatorch-1b03-run/repo");task=Path("/home/qian-qi/heptatorch-1b03-f64-evidence-v1")
root=task/"transport-object-admission-v1";root.mkdir(exist_ok=False);(root/"objects").mkdir()
base=dict(os.environ)
for k in("GIT_DIR","GIT_WORK_TREE","GIT_COMMON_DIR","GIT_INDEX_FILE","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES"):base.pop(k,None)
base["GIT_OBJECT_DIRECTORY"]=str(root/"objects")
targets=["521000ec0837e91072466ba798fdcf50b0979471^{commit}","9bf22c69e289f2670be4d96d52c0be55140fc32b"]
rows=[]
for mode,dirs in [("current_proof_v3",[task/"raw-publication-v3/objects",repo/".git/objects"]),("complete_recovery_chain",[task/"raw-publication-v3/objects",task/"raw-publication-v2/objects",repo/".git/objects"])]:
 env=dict(base);env["GIT_ALTERNATE_OBJECT_DIRECTORIES"]=os.pathsep.join(map(str,dirs))
 for target in targets:
  p=subprocess.run(["git","-C",str(repo),"cat-file","-e",target],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=30)
  rows.append({"mode":mode,"target":target,"exit_code":p.returncode,"stdout":p.stdout.decode(),"stderr":p.stderr.decode()})
report={"scope":"read-only complete actual Git object ancestry admission; no native execution or mutation","rows":rows}
(root/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True))
