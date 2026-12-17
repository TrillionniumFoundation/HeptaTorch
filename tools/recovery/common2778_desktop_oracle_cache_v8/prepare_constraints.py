"""Prepare a fresh P8 with only explicit URL constraints and the original 0022 creation profile."""
import ast,hashlib,importlib.util,json,os,shutil,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
OLD=Path("/tmp/HeptaTorch-common2778-desktop-creation-mask-source-v7")
P7=Path("/tmp/HeptaTorch-common2778-desktop-oracle-v7")
NEW=Path("/tmp/HeptaTorch-common2778-desktop-oracle-v8")
def need(x,m):
    if not x:raise ValueError(m)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def save(p,v):
    with p.open("x") as f:json.dump(v,f,sort_keys=True,indent=2);f.write("\n")
def load(path,name):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def source_check():
    lock=json.loads((HERE/"source-lock.json").read_bytes())
    for name,pin in lock["new_sources"].items():
        raw=(HERE/name).read_bytes();need(len(raw)==pin["bytes"] and sha(raw)==pin["sha256"],"whole new source "+name)
        if name.endswith(".py"):compile(raw,str(HERE/name),"exec",dont_inherit=True)
    for name,pin in lock["original_v7_sources"].items():
        raw=(OLD/name).read_bytes();need(len(raw)==pin["bytes"] and sha(raw)==pin["sha256"],"whole frozen previous creation-profile source")
    need((HERE/"original-launch-permissions.py").read_bytes()==(OLD/"launch_permissions.py").read_bytes()
      and (HERE/"original-prepare-permissions.py").read_bytes()==(OLD/"prepare_permissions.py").read_bytes(),"exact full original launcher and prepare")
    proof=json.loads((HERE/"launcher-edits.json").read_bytes());old=(HERE/"original-launch-permissions.py").read_bytes()
    text=old.decode()
    for a,b in proof["changes"]:
        need(text.count(a)==1 and b not in text,"whole explicit launcher forward site");text=text.replace(a,b)
    need(text.encode()==(HERE/"launch_constraints.py").read_bytes(),"whole actual new launcher source")
    for a,b in reversed(proof["changes"]):
        need(text.count(b)==1,"whole launcher inverse site");text=text.replace(b,a)
    need(text.encode()==old,"all original creation-profile launcher bytes recovered")
    raw=(OLD/"prepare_permissions.py").read_bytes();text=raw.decode()
    a="/tmp/HeptaTorch-common2778-desktop-oracle-v7";b=str(NEW)
    need(text.count(a)==1 and b not in text,"only original preparation target prefix")
    text=text.replace(a,b);need(text.replace(b,a).encode()==raw,"whole previous preparation recovered")
    return text,dict(original_bytes=len(raw),original_sha256=sha(raw),effective_bytes=len(text.encode()),
      effective_sha256=sha(text.encode()),changes=[[a,b]],whole_original_preparation_inverse=True,
      original_v6_prepare_and_installer_function_bodies_unchanged=True),lock
def main():
    need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode and not NEW.exists(),"fresh new prefix with strict Python")
    text,prep,lock=source_check()
    fixture=json.loads((HERE/"resolver-fixture/report.json").read_bytes())
    need(fixture["status"]=="PASS_REAL_PIP24_DRY_RUN_ALL_TEN_WITH_EXACT_NINE_URL_CONSTRAINTS"
      and fixture["HTTP_requests"]==0 and fixture["installed_packages"]==0 and not fixture["Torch_executed"],"actual complete real resolver fixture")
    for name,pin in fixture["new_source_inputs"].items():
        raw=(HERE/name).read_bytes();need(len(raw)==pin["bytes"] and sha(raw)==pin["sha256"],"fixture input unchanged")
    failure=json.loads((P7/"failure.json").read_bytes());runner=json.loads((P7/"processes/official-torch-install/runner.json").read_bytes())
    need(sha((P7/"failure.json").read_bytes())=="c37c0c602bd3617bc8446926dc2ebc49fc9340657efb9b4e9fefb97fe99946ff"
      and runner["exit_code"]==1 and runner["stdout_EOF"] and runner["stderr_EOF"]
      and not runner.get("timed_out") and not runner["forced_cleanup"]
      and "ReadTimeoutError" in (P7/"processes/official-torch-install/runner.stderr").read_text(),"entire original P7 actual metadata-network failure")
    old_failure={str(p):dict(bytes=p.stat().st_size,sha256=sha(p.read_bytes())) for p in
      (P7/"failure.json",P7/"permissions-execution/failure.json",P7/"processes/official-torch-install/runner.json",
       P7/"processes/official-torch-install/runner.stdout",P7/"processes/official-torch-install/runner.stderr")}
    module=types.ModuleType("whole_previous_prepare_new_P8")
    module.__file__=str(OLD/"prepare_permissions.py")
    exec(compile(text,str(OLD/"prepare_permissions.py")+":new-P8","exec",dont_inherit=True),module.__dict__)
    module.main()
    preserved=NEW/"permissions-original-v7";(NEW/"permissions").rename(preserved)
    out=NEW/"permissions";out.mkdir()
    for name in lock["new_sources"]:
        shutil.copy2(HERE/name,out/name)
    shutil.copy2(HERE/"source-lock.json",out/"source-lock.json")
    constraint=load(HERE/"constraint_profile.py","actual_P8_standard_constraints")
    value,rows=constraint.constraints((NEW/"actual-P5-dependency-census.json").read_bytes())
    (out/"resolved-dependencies.txt").write_bytes(value)
    effective,inverse=constraint.derive_installer((NEW/"install_dependencies.py").read_bytes())
    (out/"complete-effective-installer.py").write_text(effective);save(out/"complete-installer-inverse.json",inverse)
    profile=json.loads((preserved/"profile.json").read_bytes())
    need(profile["new_prefix"]==str(NEW) and profile["required_creation_mask"]==0o022,"whole previous explicit permission profile")
    profile.update(schema="heptatorch.common2778.explicit-install-permissions-and-P5-constraints.v1",
      constraints_file=str(out/"resolved-dependencies.txt"),standard_pip_constraint_rows=rows,
      original_P7_metadata_network_failure=old_failure,whole_installer_derivation=inverse,
      all_original_pip_sources_and_resolver_unchanged=True,old_P7_failure_retained=True)
    save(out/"profile.json",profile);save(out/"complete-preparation-inverse.json",prep)
    save(out/"real-resolver-fixture.json",fixture)
    need(all(p.stat().st_size==pin["bytes"] and sha(p.read_bytes())==pin["sha256"]
      for path,pin in old_failure.items() for p in [Path(path)]),"all original P7 failure bytes unchanged")
    save(NEW/"constraint-preflight.json",dict(status="PASS_FRESH_P8_STANDARD_CONSTRAINTS_WHOLE_INVERSES_AND_REAL_RESOLVER",
      prefix=str(NEW),actual_installation_started=False,Oracle_qualification=False,
      whole_preparation_inverse=prep,whole_installer_inverse=inverse,actual_full_resolver_fixture=fixture,
      original_failed_P7=old_failure,all_old_sources_preserved=True))
    print(json.dumps(dict(status="PASS_FRESH_P8_STANDARD_CONSTRAINTS_PREPARATION",prefix=str(NEW),Oracle_qualification=False)),flush=True)
if __name__=="__main__":main()
