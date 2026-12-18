"""Bind the published complete audit to a new, independent source-only join."""
from pathlib import Path
import hashlib,json,shutil,stat,ast
OLD=Path("/workspace/scratch/c10d27f434b9/f64-factory3485-resource37-c10d-v2")
ROOT=Path("/workspace/scratch/c10d27f434b9/f64-factory3485-resource37-audit-join-c10d-v1")
AUDIT=Path("/workspace/scratch/c10d27f434b9/final3485-recovered-resource-c10d-v1/repository/tools/current_runtime/f64_factory3485_resource_audit_v1")
MATERIALIZER=Path("/workspace/scratch/c10d27f434b9/f64-factory3485-original35-materializer-c10d-v1")
NS="tools/current_runtime/f64_factory3485_resource37_v1"
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(p,expected=None):
 s=p.lstat();need(stat.S_ISREG(s.st_mode) and s.st_nlink==1 and p.resolve()==p,"whole regular input")
 b=p.read_bytes();t=p.lstat()
 need((s.st_dev,s.st_ino,s.st_mode,s.st_size,s.st_mtime_ns,s.st_ctime_ns)==(t.st_dev,t.st_ino,t.st_mode,t.st_size,t.st_mtime_ns,t.st_ctime_ns),"stable input")
 need(expected is None or pin(b)==expected,"fixed complete source")
 return b
def write(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open("xb") as f:f.write(b)
 need(p.read_bytes()==b,"whole copied bytes")
def js(v):return (json.dumps(v,sort_keys=True,indent=2)+"\n").encode()
def main():
 need(not ROOT.exists(),"new source-only root")
 ROOT.mkdir();shutil.copytree(OLD/"repository",ROOT/"repository")
 shutil.copytree(OLD/"source-inputs",ROOT/"source-inputs")
 old_package=OLD/"repository"/NS;package=ROOT/"repository"/NS
 old_lock=read(old_package/"inputs.json",dict(bytes=29067,sha256="5e5d903f04f46b2758969fa4ef38e82d8c9fd6360e4e452f7c60c81483161cc6"))
 config=json.loads(old_lock)
 audit_config=read(AUDIT/"inputs.json",dict(bytes=2163,sha256="e784519dbdee29ea89adc8352b6ae8523475cfb4adde986fbb296282e38a4dc5"))
 a=json.loads(audit_config);audit_files=dict(a["files"])
 audit_files["inputs.json"]=pin(audit_config)
 audit_files["resource_audit.py"]=dict(bytes=31600,sha256="10145d2532f3cc38ae13adad11548c7a0ffaff8263daeb1853b7cdefc5fb1f78")
 need(len(audit_files)==14,"all fourteen complete audit inputs")
 copied={}
 for name,expected in audit_files.items():
  b=read(AUDIT/name,expected);dest=ROOT/"repository/tools/current_runtime/f64_factory3485_resource_audit_v1"/name
  write(dest,b);need(read(AUDIT/name,expected)==b,"original audit input unchanged");copied[name]=expected
 template_name="tools/current_runtime/half_view_owner_audit/geometry_v2/audit.hepta"
 template=read(AUDIT/"basis/audit.hepta",a["files"]["basis/audit.hepta"])
 write(ROOT/"repository"/template_name,template)
 need(template_name not in config["current_dependencies"],"new explicit original template binding")
 config["current_dependencies"][template_name]=pin(template)
 config["audit_dependency"]=dict(path="tools/current_runtime/f64_factory3485_resource_audit_v1/resource_audit.py",**audit_files["resource_audit.py"])
 config["audit_source_proof_complete"]=True
 config["audit_revision"]="0cba3cc04d06636cc7b7b67121959d557da27352"
 new_lock=js(config);(package/"inputs.json").write_bytes(new_lock)
 before=read(old_package/"common.py",dict(bytes=7400,sha256="be3b30f35f154878e6475f5b2e60abc1f25c260628d562c7812edc7cdf5084bf"))
 old_sha=pin(old_lock)["sha256"].encode();new_sha=pin(new_lock)["sha256"].encode()
 need(before.count(old_sha)==1,"one complete dependency-lock pin")
 after=before.replace(old_sha,new_sha,1)
 need(after.count(new_sha)==1 and after.replace(new_sha,old_sha,1)==before,"complete common source inverse")
 (package/"common.py").write_bytes(after)
 for name in ["lookup_domain.py","record_domain.py","resource37.py"]:
  need(read(package/name)==read(old_package/name),"complete source component unchanged")
 fixed={
  "prepare_execution.py":(MATERIALIZER/"basis/tools/current_runtime/successor_admission/prepare_execution.py",dict(bytes=29220,sha256="6fcb3108c6176d491d6461e403ca7e23b65091de8be921fd725ac05a51159dd1")),
  "runtime.py":(MATERIALIZER/"basis/tools/current_runtime/canonical933_admission/runtime.py",dict(bytes=12012,sha256="faada9b76a78d3425960b7efdaea73f5d1757774047b43dfd2b0bc25beee2233")),
  "transition.py":(Path("/workspace/scratch/c10d27f434b9/resource37-original-transition-0eed-exact.py"),dict(bytes=6898,sha256="db7db708330a2c886a7b6c56e6088d65e1ae6d003b9927ec88110ec035c45391")),
  "actual-source-partition.json":(Path("/dev/shm/heptatorch-final3485-final-prefix-c10d-v1/report.json"),dict(bytes=16576,sha256="f947953689770beb8fd72510581710436105265c8de7ed735c31888eb1c8582e"))}
 for name,(p,expected) in fixed.items():write(ROOT/"source-join-inputs"/name,read(p,expected))
 d=json.loads((ROOT/"source-join-inputs/actual-source-partition.json").read_bytes())
 need(d["functions"]==3485 and d["units"]==30 and d["all_unit_sources_reconstructed_byte_exact"] is True and d["actual_cold_build_admitted"] is False and d["source"]==pin(read(ROOT/"source-inputs/actual3485.hepta")),"actual source partition, no invented cold profile")
 check=dict(schema="heptatorch.resource37.actual-audit-binding.v1",audit_revision=config["audit_revision"],complete_audit_inputs=copied,old_configuration=pin(old_lock),new_configuration=pin(new_lock),common_before=pin(before),common_after=pin(after),complete_common_single_pin_inverse=True,all_other_source_component_bytes_identical=True,original_template=pin(template),source_join_inputs={n:e for n,(p,e) in fixed.items()},actual_cold_profile_supplied=False,whole_resource_join_executed=False,native_executed=False,Torch_executed=False)
 write(ROOT/"audit-binding-inverse.json",js(check));print(json.dumps(check,sort_keys=True))
if __name__=="__main__":main()

