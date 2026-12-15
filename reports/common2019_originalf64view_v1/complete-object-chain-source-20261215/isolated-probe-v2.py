from pathlib import Path
import json,os,subprocess
task=Path("/home/qian-qi/heptatorch-1b03-f64-evidence-v1");shared=Path("/home/qian-qi/heptatorch-1b03-run/repo")
root=task/"transport-object-admission-v2";root.mkdir(exist_ok=False);repo=root/"isolated.git"
base=dict(os.environ)
for k in("GIT_DIR","GIT_WORK_TREE","GIT_COMMON_DIR","GIT_INDEX_FILE","GIT_OBJECT_DIRECTORY","GIT_ALTERNATE_OBJECT_DIRECTORIES"):base.pop(k,None)
base.update(GIT_CONFIG_NOSYSTEM="1",GIT_CONFIG_GLOBAL="/dev/null",GIT_NO_LAZY_FETCH="1",GIT_TERMINAL_PROMPT="0")
init=subprocess.run(["git","init","--bare","--template=",str(repo)],env=base,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=10)
(root/"init.stdout").write_bytes(init.stdout);(root/"init.stderr").write_bytes(init.stderr);assert init.returncode==0
rows=[]
for mode,dirs in [("incomplete_proof_v3",[task/"raw-publication-v3/objects",shared/".git/objects"]),("complete_recovery_chain",[task/"raw-publication-v3/objects",task/"raw-publication-v2/objects",shared/".git/objects"])]:
 env=dict(base);env["GIT_ALTERNATE_OBJECT_DIRECTORIES"]=os.pathsep.join(map(str,dirs))
 for target in ["521000ec0837e91072466ba798fdcf50b0979471^{commit}","9bf22c69e289f2670be4d96d52c0be55140fc32b"]:
  p=subprocess.run(["git","--git-dir",str(repo),"cat-file","-e",target],env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=10)
  rows.append({"mode":mode,"target":target,"exit_code":p.returncode,"stdout":p.stdout.decode(),"stderr":p.stderr.decode()})
assert all(x["exit_code"]!=0 for x in rows[:2])and all(x["exit_code"]==0 for x in rows[2:])
report={"status":"CONFIRMED_MISSING_PREVIOUS_OBJECT_DIRECTORY_AND_COMPLETE_CHAIN_FIX","scope":"isolated bare repository with no remotes; object existence only; no native execution","rows":rows}
(root/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
print(json.dumps(report,sort_keys=True))
