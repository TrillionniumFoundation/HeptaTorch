import copy,hashlib,json,pathlib,subprocess,yaml
oldpath=pathlib.Path('/workspace/scratch/96be4b2d4f31/native_ops/owned_sgd2044_v1/repository/.github/workflows/successor2044-owned-sgd-reference.yml')
newpath=pathlib.Path('/tmp/heptatorch_root_v311/owned-sgd-source/.github/workflows/successor2044-owned-sgd-reference.yml')
old=oldpath.read_bytes();new=newpath.read_bytes()
assert len(old)==11889 and hashlib.sha256(old).hexdigest()=='46304ccc249e1eb3cd01aace272625204da76ed0ac40f174840d263bb13c17b1'
assert len(new)==15709 and hashlib.sha256(new).hexdigest()=='861cac02a97bdfb6f746963abdb3ba2add4b46723761c8dc7c88acd5dca269f6'
assert new.startswith(old)
before=yaml.safe_load(old);after=yaml.safe_load(new)
assert list(before['jobs'])==list(after['jobs']) and len(before['jobs'])==1
job=next(iter(before['jobs']));oldsteps=before['jobs'][job]['steps'];newsteps=after['jobs'][job]['steps']
assert len(oldsteps)==11 and len(newsteps)==14 and oldsteps==newsteps[:11]
projection=copy.deepcopy(after);projection['jobs'][job]['steps']=oldsteps
assert projection==before
shell=[]
for i,s in enumerate(newsteps):
 if 'run' in s:
  p=subprocess.run(['bash','-n'],input=s['run'].encode(),stdout=subprocess.PIPE,stderr=subprocess.PIPE)
  assert p.returncode==0,(i,p.stderr)
  shell.append({'step':i+1,'name':s['name'],'exit_code':p.returncode,'stdout':p.stdout.decode(),'stderr':p.stderr.decode()})
assert len(shell)==10
result={'status':'PASS_WHOLE_WORKFLOW_APPEND_AND_YAML_AND_ALL10_SHELL_SYNTAX','original_steps':11,'new_steps':14,'whole_inverse':True,'all_other_YAML_equal':True,'source_before_sha256':hashlib.sha256(old).hexdigest(),'source_after_sha256':hashlib.sha256(new).hexdigest(),'shell':shell,'Torch_or_native_or_archive_executed':False}
out=pathlib.Path('/tmp/heptatorch_root_v311/owned-sgd-compact-static.json');out.write_text(json.dumps(result,sort_keys=True,indent=2)+'\n')
print(json.dumps({'status':result['status'],'shells':len(shell),'old_steps':11,'new_steps':14,'output':str(out)}))
