from pathlib import Path
import ast,hashlib,json
R=Path('/run/heptatorch-root-joint3837-five-v1');old=(R/'basis-stage-H.py').read_text();new=old;edits=[]
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def change(before,after):
 global new
 assert new.count(before)==1,(before,new.count(before));new=new.replace(before,after);edits.append(dict(before=before,after=after,count=1))
change('/tmp/HeptaTorch-joint3836-retain800-five-matrices-H-v1','/tmp/HeptaTorch-joint3837-retain800-five-matrices-H-v1')
change('assert len(payload["files"])==9','assert len(payload["files"])==22')
change('  p=package/name\n','  p=package/name;p.parent.mkdir(parents=True,exist_ok=True)\n')
change('  v=json.loads((package/inverse).read_bytes());text=(package/script).read_text()','  v=json.loads((package/"basis"/inverse).read_bytes());text=(package/"basis"/script).read_text()')
change('  assert text.encode()==(package/basis).read_bytes()and pin(text.encode())==v["before"]','  assert text.encode()==(package/"basis"/basis).read_bytes()and pin(text.encode())==v["before"]')
marker=' inputs=Path("/tmp/HeptaTorch-joint3836-retain800-five-matrices-inputs-v1")'
change(marker,''' lockraw=(package/"source-lock.json").read_bytes();assert pin(lockraw)==payload["source_lock"]
 locked=json.loads(lockraw);assert len(locked["files"])+1==22
 assert {p.relative_to(package).as_posix()for p in package.rglob("*")if p.is_file()}=={x["path"]for x in locked["files"]}|{"source-lock.json"}
 for row in locked["files"]:
  p=package/row["path"];assert pin(p.read_bytes())=={k:row[k]for k in("bytes","sha256")}and stat.S_IMODE(p.stat().st_mode)==row["mode"]==0o644
 migration=json.loads((package/"migration-inverse.json").read_bytes())
 for name,want in migration["complete_parent_files"].items():assert pin((package/"basis"/name).read_bytes())==want
 for row in migration["files"]:
  original=(package/"basis"/row["path"]).read_bytes();current=(package/row["path"]).read_bytes();assert pin(original)==row["before"]and pin(current)==row["after"]
  if row.get("json_replacement"):
   before=json.loads(original);after=json.loads(current)
   for name in("references","supervisor","legacy_source_lock","f32_source_lock","matrices","original_observers_and_plans_unchanged"):
    assert before[name]==after[name]
  else:
   text=current.decode()
   for edit in reversed(row["edits"]):assert text.count(edit["after"])==edit["count"];text=text.replace(edit["after"],edit["before"])
   assert text.encode()==original
 target=json.loads((package/"target-binding.json").read_bytes());assert target["paths"]==payload["paths"]
 assert target["execution_ready"]is True
 prior=target["standalone_admission"];prior_path=Path(prior["path"]);prior_stat=prior_path.lstat()
 assert stat.S_ISREG(prior_stat.st_mode)and prior_stat.st_nlink==1 and not prior_path.is_symlink()
 prior_raw=prior_path.read_bytes();assert pin(prior_raw)=={k:prior[k]for k in("bytes","sha256")}
 prior_after=prior_path.lstat();assert all(getattr(prior_stat,k)==getattr(prior_after,k)for k in("st_dev","st_ino","st_size","st_mode","st_nlink","st_mtime_ns","st_ctime_ns"))
 accepted=json.loads(prior_raw);assert accepted["status"]=="PASS_COMPLETE_SOURCE_PROJECTIONS_AND_ORIGINAL_PAIRED_NATIVE_ADMISSION"
 assert accepted["source"]==target["source"]and accepted["native"]==target["native"]and accepted["units"]==31 and accepted["products_per_side"]==66 and accepted["processes"]==64 and accepted["external_call_sites"]==31560 and accepted["audit"]==dict(process_attempts=0,Torch_import_attempts=0)
 assert prior["exit_code"]==0 and prior["stderr_bytes"]==0
 inputs=Path("/tmp/HeptaTorch-joint3836-retain800-five-matrices-inputs-v1")''')
for key,oldvalue in [('source_root','/tmp/HeptaTorch-joint-scalar67-ad3836-source-H-v1/source'),('source_package','/tmp/HeptaTorch-joint-scalar67-ad3836-source-H-v1/package'),('build_root','/tmp/HeptaTorch-joint3836-retain800-native-H-v1/native/build'),('admission','/tmp/HeptaTorch-joint3836-retain800-readonly-admission-H-v2/package/admission.py')]:change(key+'=Path("'+oldvalue+'")',key+'=Path(payload["paths"]["'+key+'"])')
change(' assert pin(admission.read_bytes())==config["admission"]',' assert pin(admission.read_bytes())==config["admission"]and config["source"]==target["source"]and config["native"]==target["native"]and config["projected"]==target["projected"]')
back=new
for e in reversed(edits):assert back.count(e['after'])==1;back=back.replace(e['after'],e['before'])
assert back==old;ast.parse(new)
for name,data in [('stage-H.py',new),('stage-H-inverse.json',json.dumps(dict(schema='heptatorch.complete-five-matrix-stage-inverse.v1',before=pin(old.encode()),after=pin(new.encode()),edits=edits,whole_forward_reverse_checked=True,original_phase_timeout_seconds=1200,original_supervisor_timeout_seconds=15000,original_H_timeout_seconds=16000),sort_keys=True,indent=2)+'\n')]:
 with(R/name).open('w')as f:f.write(data)
print(json.dumps(dict(controller=pin(new.encode()),edits=len(edits),target_execution_started=False)))
