#!/usr/bin/env python3
"""Freeze five complete archive-source inverses before source33 and all native work."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import types

HERE=Path(__file__).resolve().parent
EXTRA="tools/current_runtime/successor_image16_v1/"
PREFIX="tools/current_runtime/successor_admission/"
SELF=EXTRA+"prepare_archived_process_sources.py"
POLICY=EXTRA+"archived-process-policy.json"
LEDGER=EXTRA+"archived-process-source-ledger.json"
BASIS=EXTRA+"archived-process-source-basis/"
SOURCE="b7d5f3f7996b6784d2a0ceaea3daa3e005734ee672e0be033c61ffa39d05a963"
IMAGE="adc02834aa60a5402fa23c2fdea73389b5b1b0b1bab04bc398a0ed97567bcf15"
REWRITE="tools/current_runtime/canonical972_admission/metadata/rewrite.py"
REWRITE_SHA="0b6f850c729e807ae05462b9cbeedef384db9ee0bb09ff40f6c74e1fd9a2f4df"
INVENTORY_SHA="a9fe2901e18c335016ed9095776c5a8e8400b3a21ca95e9df609d79602ce2c78"
CONSTRUCTOR="tests/current_runtime_original35/observer.py"
CONSTRUCTOR_SHA="b45d14f848daf65fce29c662bd5d26bda75d1c9ef1af2eade877c73d88508509"
GROUPS=["half47","f64_48","asstrided16","bool27","original76","integral24","sum32","sum_f32_17"]
TARGETS=["tests/current_runtime_historical/profile.py","tests/sum_f32_review/fusion_support.py",
 "tests/current_runtime_legacy/sum32.py","tests/current_runtime_asstrided/worker.py","tests/current_runtime_legacy/run.py"]
FIXED={
  "tools/current_runtime/successor_image16_v1/full35_archived_process_sources.py": "f204aa75e17b10059438f422f34275ce376330c648098a7bc7ca461ff90415e9",
  "tools/current_runtime/successor_image16_v1/full35_archived_process_identity.py": "5848d45858b16e20c61722e6c83126c77b8318dd0885862406f9821dbb87ada4",
  "tools/current_runtime/successor_image16_v1/full35_archived_process_basis.json": "02cf458d97b8220502abc30781a0a2d8d9783b0b304067c214b28e86e3f6d167",
  "tools/current_runtime/successor_image16_v1/resource_process_identity.py": "e7bcf597971aed6fb788a210c21acbc016ea07815ecd649a9fe0bb39a747a81b",
  "tools/current_runtime/successor_image16_v1/full35_entry_classifier.py": "7fd5bcd4730cc8a920a3e80c906cf211f9592c561ad16ed986229aa0647900e7",
  "tools/current_runtime/successor_image16_v1/full35_entry_classifier_basis.json": "cb1f451e4fbfabb5803abb638420119b4140b5d35d5afb8e0d2e53f1186b4c63"
}
def need(v,m):
    if not v:raise ValueError("archive8 source preparation: "+m)
def sha(b):return hashlib.sha256(b).hexdigest()
def encoded(v):return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def same(a,b):return encoded(a)==encoded(b)
def strict(raw):
    def pairs(rows):
        out={}
        for k,v in rows:need(k not in out,"unique JSON fields");out[k]=v
        return out
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda s:(_ for _ in ()).throw(ValueError(s)))
def physical(path,expected=None,bind=None):
    path=Path(path).absolute();need(path.resolve(strict=True)==path,"canonical whole file")
    before=path.lstat();need(stat.S_ISREG(before.st_mode) and before.st_nlink==1,"unique regular file")
    raw=path.read_bytes();after=path.lstat()
    fields=("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns","st_nlink")
    need(all(getattr(before,n)==getattr(after,n) for n in fields) and len(raw)==before.st_size,"unchanged complete physical read")
    digest=sha(raw);need(expected is None or digest==expected,"whole fixed SHA")
    if bind is not None:need(bind(path,digest)==raw,"same complete caller binding")
    return raw,dict(bytes=len(raw),sha256=digest,mode=stat.S_IMODE(before.st_mode))
def save(path,raw,mode=0o644):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:f.write(raw);f.flush();os.fsync(f.fileno())
    os.chmod(path,mode)
def load(path,pin,name,bind=None):
    raw,_=physical(path,pin,bind);m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m
    exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__)
    return m
def source_paths():
    root=HERE.parents[2]
    return [Path(__file__).resolve(),*[root/p for p in FIXED]]
def inverse(raw,proof):
    need(proof["whole_file_inverse_exact"] is True and sha(raw)==proof["derived_sha256"],"complete current stage")
    for row in reversed(proof["replacements"]):
        a,b=row["before"].encode(),row["after"].encode()
        need(type(row["count"]) is int and row["count"]==1 and raw.count(b)==1,"one exact inverse")
        raw=raw.replace(b,a,1)
    need(sha(raw)==proof["original_sha256"],"all predecessor bytes")
    return raw
def restore(raw,record,expected):
    if record is None:need(sha(raw)==expected,"unmodified original source");return raw
    need(record["original_sha256"]==expected and record["derived_sha256"]==sha(raw),"complete source subject")
    for stage in reversed(record["stages"]):raw=inverse(raw,stage)
    need(sha(raw)==expected,"whole original historical source")
    return raw
def selected(config,inventory):
    need(inventory["schema"]=="heptatorch.canonical-current-original35-inputs.v1"
      and len(inventory["original_files"])==205 and inventory["original_group_count"]==35
      and inventory["original_case_count"]==16365 and inventory["additional_f64_view_cases"]==1124
      and inventory["additional_f64_view_sessions"]==1175,"all original denominators")
    need(same(config["additional_original_inputs"],{CONSTRUCTOR:CONSTRUCTOR_SHA}),"same sole additional original source")
    value={**inventory["original_files"],CONSTRUCTOR:CONSTRUCTOR_SHA}
    need(set(TARGETS)<=set(value),"all five subjects already among original206")
    return value
def whole206(candidate,config,records,inventory,bind):
    population=selected(config,inventory)
    need(type(records["total_original_files_verified"]) is int and records["total_original_files_verified"]==206
      and set(records["files"])<=set(population),"same full206")
    original=Path(config["original_repository"]).absolute()
    need(original.resolve(strict=True)==original and not original.is_relative_to(candidate)
      and not candidate.is_relative_to(original),"separate original source repository")
    result={}
    for name,pin in sorted(population.items()):
        before=physical(original/name,pin,bind)[0];after=physical(candidate/name,None,bind)[0]
        need(restore(after,records["files"].get(name),pin)==before,"complete historical inverse "+name)
        result[name]=dict(original_sha256=pin,actual_sha256=sha(after),bytes=len(after),
                         whole_file_inverse_exact=True)
    return result
def census(root):
    result={}
    for path in sorted(root.rglob("*")):
        need(not path.is_symlink(),"candidate has no symlink")
        if path.is_dir():continue
        raw,row=physical(path);result[path.relative_to(root).as_posix()]=row
    return result
def future(path):
    path=Path(path).absolute()
    need(path.resolve(strict=False)==path and not path.is_symlink(),"canonical future directory")
    return path
def plan(candidate,prior,originals,config_raw,records_raw,profile_raw,inventory_raw,rewrite,helper_pins,capture_root):
    config,records,profile,inventory=map(strict,(config_raw,records_raw,profile_raw,inventory_raw))
    need(set(prior)==set(originals)==set(TARGETS),"all five complete subjects")
    need(sha(records_raw)==config["derivations_sha256"] and sha(profile_raw)==config["actual_profile_sha256"]
      and sha(inventory_raw)==INVENTORY_SHA,"complete predecessor metadata")
    subjects=selected(config,inventory)
    need(profile["source_sha256"]==SOURCE and profile["native_sha256"]==IMAGE
      and profile["functions"]==2831 and profile["units"]==54,"fixed original2831 profile")
    need("archived_process_sources" not in config and "full35_process_source_preparation" not in config,
      "one fresh archive stage before remaining eight-subject stage")
    need(config["all33_source_gates_executed"] is False
      and config["native_execution_performed_by_preparation"] is False
      and config["independently_required_family_observation"]=="PENDING","all actual joint gates remain pending")
    need(set(helper_pins)=={SELF,*FIXED}
      and all(helper_pins[n]==v for n,v in FIXED.items()),"complete fixed helper population")
    adapter=load(candidate/(EXTRA+"full35_archived_process_sources.py"),
      FIXED[EXTRA+"full35_archived_process_sources.py"],"archive8_fixed_whole_source_adapter")
    old_records=strict(records_raw);output={};stages={};pred={}
    for name in TARGETS:
        record=records["files"].get(name,dict(original_sha256=subjects[name],derived_sha256=subjects[name],stages=[]))
        need(restore(prior[name],record,subjects[name])==originals[name],"full existing source inverse")
        pred[name]=record
        output[name],stages[name]=adapter.derive(prior[name],name,rewrite,profile=profile,
           identity_path=candidate/(EXTRA+"full35_archived_process_identity.py"),capture_root=capture_root,
           policy_path=candidate/POLICY,original_raw=originals[name],prior_stages=record["stages"])
        records["files"][name]=dict(record,derived_sha256=sha(output[name]),stages=[*record["stages"],stages[name]])
        need(restore(output[name],records["files"][name],subjects[name])==originals[name],"all historical bytes unchanged")
    # Sum32's exact historical dependency must be the real entire predecessor.
    import ast
    value=[node.value.value for node in ast.parse(prior["tests/current_runtime_legacy/sum32.py"]).body
      if isinstance(node,ast.Assign) and len(node.targets)==1 and isinstance(node.targets[0],ast.Name)
      and node.targets[0].id=="LEGACY_RUNNER_SHA" and isinstance(node.value,ast.Constant)]
    need(value==[sha(prior["tests/current_runtime_legacy/run.py"])],"real original Sum32 helper binding")
    policy=dict(schema="heptatorch.original35.archived-process-identity.v1",candidate=str(candidate),
      native_sha256=IMAGE,source_sha256=SOURCE,groups=GROUPS,capture_root=str(capture_root),
      capture_created_by="original constructor helper; no outer pre-mkdir",
      original_capturing_groups=["half47","f64_48"],new_observer_groups=["asstrided16","original76","bool27","integral24","sum32","sum_f32_17"],
      targets={name:dict(path=str(candidate/name),before_bytes=len(prior[name]),before_sha256=sha(prior[name]),
        after_bytes=len(output[name]),after_sha256=sha(output[name]),
        changes=[dict(before_hex=e["before"].encode().hex(),after_hex=e["after"].encode().hex(),count=e["count"])
                 for e in stages[name]["replacements"]]) for name in TARGETS},
      native_executed=False,Torch_executed=False,original35_qualified=False)
    basis={BASIS+"run-config-before.json":config_raw,BASIS+"derivations-before.json":records_raw,
      **{BASIS+name:raw for name,raw in prior.items()}}
    policy_raw=encoded(policy)
    ledger=dict(schema="heptatorch.original35.five-archived-source-inverses.v1",candidate=str(candidate),
      targets=TARGETS,stages=stages,helper_pins=helper_pins,policy_sha256=sha(policy_raw),
      original_sources=206,original_groups=35,original_cases=16365,archive_groups=8,archive_native_processes=317,
      basis={p:dict(bytes=len(b),sha256=sha(b)) for p,b in basis.items()},
      native_executed=False,Torch_executed=False,original_numerical_predicates_changed=False,
      original_wire_or_finish_bodies_changed=False,original_deadlines_changed=False,
      all_new_native_and_family_gates_required=True)
    ledger_raw=encoded(ledger);records_raw_after=encoded(records)
    additions={**basis,POLICY:policy_raw,LEDGER:ledger_raw}
    before_helpers=dict(config["helper_inputs"])
    for name,digest in helper_pins.items():
        need(name not in before_helpers or before_helpers[name]==digest,"existing helper whole identity")
        config["helper_inputs"][name]=digest
    for name,raw in additions.items():
        need(name not in config["helper_inputs"],"new explicit source evidence")
        config["helper_inputs"][name]=sha(raw)
    for name in TARGETS:
        if name in before_helpers:
            need(before_helpers[name]==sha(prior[name]),"explicit complete predecessor helper reference")
            config["helper_inputs"][name]=sha(output[name])
    config["derivations_sha256"]=sha(records_raw_after)
    config["archived_process_sources"]=dict(policy=POLICY,policy_sha256=sha(policy_raw),
       ledger=LEDGER,ledger_sha256=sha(ledger_raw),groups=GROUPS,source_subjects=5,
       original_sources_unchanged=206,capture_root=str(capture_root),
       actual_original_execution_required=True,numerical_qualification_transferred=False)
    reverted=strict(encoded(config));oldconfig=strict(config_raw)
    reverted["helper_inputs"]=oldconfig["helper_inputs"];reverted["derivations_sha256"]=oldconfig["derivations_sha256"]
    del reverted["archived_process_sources"];need(same(reverted,oldconfig),"all other configuration fields exact")
    back=strict(encoded(records))
    for name in TARGETS:
        if name in old_records["files"]:back["files"][name]=old_records["files"][name]
        else:del back["files"][name]
    need(same(back,old_records),"all other full original derivation fields exact")
    output[PREFIX+"run-config.json"]=encoded(config);output[PREFIX+"derivations.json"]=records_raw_after
    return output,additions,ledger
def verify_sources(candidate,bind=None):
    candidate=future(candidate);need(candidate.resolve(strict=True)==candidate,"actual candidate")
    need(Path(__file__).resolve()==candidate/SELF,"actual registered archive producer")
    config_raw=physical(candidate/(PREFIX+"run-config.json"),None,bind)[0];config=strict(config_raw)
    info=config["archived_process_sources"]
    need(info["policy"]==POLICY and info["ledger"]==LEDGER and info["groups"]==GROUPS
      and info["original_sources_unchanged"]==206 and info["source_subjects"]==5,"whole declared archive source domain")
    ledger_raw=physical(candidate/LEDGER,info["ledger_sha256"],bind)[0];ledger=strict(ledger_raw)
    policy_raw=physical(candidate/POLICY,info["policy_sha256"],bind)[0];policy=strict(policy_raw)
    files={name:physical(candidate/name,row["sha256"],bind)[0] for name,row in ledger["basis"].items()}
    need(set(files)=={BASIS+"run-config-before.json",BASIS+"derivations-before.json",*(BASIS+n for n in TARGETS)}
      and all(len(files[n])==ledger["basis"][n]["bytes"] for n in files),"whole fixed predecessor population")
    for name,pin in ledger["helper_pins"].items():
        need(config["helper_inputs"][name]==pin,"actual source33 helper binding")
        physical(candidate/name,pin,bind)
    profile=physical(candidate/(PREFIX+"actual-profile.json"),config["actual_profile_sha256"],bind)[0]
    inventory=physical(candidate/(PREFIX+"original-inputs.json"),INVENTORY_SHA,bind)[0]
    oldconfig=strict(files[BASIS+"run-config-before.json"]);subjects=selected(oldconfig,strict(inventory))
    originals={n:physical(Path(oldconfig["original_repository"])/n,subjects[n],bind)[0] for n in TARGETS}
    rewrite=load(candidate/REWRITE,REWRITE_SHA,"archive8_independent_original_rewrite",bind)
    output,additions,again=plan(candidate,{n:files[BASIS+n] for n in TARGETS},originals,
       files[BASIS+"run-config-before.json"],files[BASIS+"derivations-before.json"],
       profile,inventory,rewrite,ledger["helper_pins"],Path(policy["capture_root"]))
    need(encoded(again)==ledger_raw,"every complete source-ledger field independently recomputed")
    for name,raw in {**additions,**{k:v for k,v in output.items() if k in TARGETS}}.items():
        need(physical(candidate/name,sha(raw),bind)[0]==raw,"whole actual archive subject regenerated")
    current_records=strict(physical(candidate/(PREFIX+"derivations.json"),config["derivations_sha256"],bind)[0])
    archive_records=strict(output[PREFIX+"derivations.json"])
    for name in TARGETS:need(same(current_records["files"][name],archive_records["files"][name]),"exact five-stage records")
    archive_config=strict(output[PREFIX+"run-config.json"])
    for key,value in archive_config.items():
        if key not in ("helper_inputs","derivations_sha256"):
            need(key in config and same(config[key],value),"unchanged archive-stage configuration field "+key)
    historical=whole206(candidate,config,current_records,strict(inventory),bind)
    return dict(status="PASS_FIVE_ARCHIVED_SOURCE_INVERSES_ONLY",policy=policy,ledger=again,
      complete_original206=historical,original_sources=206,source_subjects=5,archive_groups=8,
      expected_archive_native_processes=317,native_executed=False,Torch_executed=False,original35_qualified=False)
def prepare(candidate,output,*,expected_config_sha256,capture_root):
    need(__debug__ and sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site
      and sys.flags.dont_write_bytecode,"isolated original Python3.12 -I -S -B")
    candidate,output,capture_root=map(future,(candidate,output,capture_root))
    need(candidate.is_dir() and not output.exists() and not capture_root.exists(),"fresh source evidence and future capture")
    for a,b in ((candidate,output),(candidate,capture_root),(output,capture_root)):
        need(not a.is_relative_to(b) and not b.is_relative_to(a),"all roots physically separate")
    config_raw=physical(candidate/(PREFIX+"run-config.json"),expected_config_sha256)[0];config=strict(config_raw)
    records_raw=physical(candidate/(PREFIX+"derivations.json"),config["derivations_sha256"])[0]
    profile_raw=physical(candidate/(PREFIX+"actual-profile.json"),config["actual_profile_sha256"])[0]
    inventory_raw=physical(candidate/(PREFIX+"original-inputs.json"),INVENTORY_SHA)[0]
    whole206(candidate,config,strict(records_raw),strict(inventory_raw),None)
    need(all(not (candidate/p).exists() for p in (POLICY,LEDGER,BASIS)),"no earlier archive preparation")
    before=census(candidate);output.mkdir(parents=True);save(output/"candidate-before.json",encoded(before))
    status=dict(status="FAIL_ARCHIVED_SOURCE_PREPARATION",native_executed=False,Torch_executed=False)
    try:
        producer_root=HERE.parents[2];helpers={}
        for path in source_paths():
            relative=path.relative_to(producer_root).as_posix()
            raw,row=physical(path,FIXED.get(relative));helpers[relative]=sha(raw)
            save(output/"producer"/relative,raw,row["mode"])
            target=candidate/relative
            if target.exists():need(physical(target,sha(raw))[0]==raw,"same existing entire helper")
            else:save(target,raw,row["mode"])
        prior={n:physical(candidate/n,before[n]["sha256"])[0] for n in TARGETS}
        subjects=selected(config,strict(inventory_raw))
        originals={n:physical(Path(config["original_repository"])/n,subjects[n])[0] for n in TARGETS}
        rewrite=load(candidate/REWRITE,REWRITE_SHA,"archive8_original_rewrite")
        changes,additions,ledger=plan(candidate,prior,originals,config_raw,records_raw,profile_raw,inventory_raw,
             rewrite,helpers,capture_root)
        for name,raw in additions.items():save(candidate/name,raw)
        for name,raw in changes.items():
            target=candidate/name;expected=before[name]
            need(physical(target,expected["sha256"])[1]==expected,"same complete original actual file before replacement")
            temp=target.with_name(target.name+".archive8-stage-new")
            save(temp,raw,expected["mode"]);os.replace(temp,target)
        actual=load(candidate/SELF,helpers[SELF],"archive8_actual_candidate_full_reader")
        proof=actual.verify_sources(candidate,None)
        after=census(candidate)
        allowed=set(changes)|set(additions)|set(helpers)
        need(set(before)<=set(after) and all(same(before[n],after[n]) for n in before if n not in allowed),
           "all unrelated complete candidate files unchanged")
        need(set(after)-set(before)<=allowed,"only explicit source additions")
        save(output/"candidate-after.json",encoded(after));save(output/"source-proof.json",encoded(proof))
        status=dict(status="PASS_FIVE_ARCHIVED_SOURCE_INVERSES_ONLY",candidate=str(candidate),
          config_sha256=after[PREFIX+"run-config.json"]["sha256"],capture_root=str(capture_root),
          groups=GROUPS,source_subjects=5,original_sources=206,archive_native_processes=317,
          complete_candidate_files=len(after),whole_original206_inverse=True,
          native_executed=False,Torch_executed=False,numerical_qualification_transferred=False,
          capture_root_created=False,source_proof_sha256=sha(encoded(proof)))
        need(not capture_root.exists(),"no native capture created during source preparation")
    except BaseException:
        status["traceback"]=traceback.format_exc();raise
    finally:save(output/"report.json",encoded(status))
    print(json.dumps(status,sort_keys=True))
    return status
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--candidate",type=Path,required=True);p.add_argument("--output",type=Path,required=True)
    p.add_argument("--expected-config-sha256",required=True);p.add_argument("--capture-root",type=Path,required=True)
    a=p.parse_args();prepare(a.candidate,a.output,expected_config_sha256=a.expected_config_sha256,capture_root=a.capture_root)
if __name__=="__main__":main()
