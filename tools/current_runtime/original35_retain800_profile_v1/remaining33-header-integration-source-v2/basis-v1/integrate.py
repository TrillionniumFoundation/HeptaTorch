"""Install three explicit source bindings while preserving every original206 byte by inverse."""
import argparse,hashlib,json,shutil,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
REL="tools/current_runtime/successor_admission"
NS=REL+"/remaining33_domains_v1"
BASIS=Path("/tmp/HeptaTorch-original35-retain800-ai395-command-integration-v1/actual-v1/integrated/candidate")
CANDIDATE=Path("/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v1/candidate")
REFERENCE=Path("/tmp/HeptaTorch-original35-ai395-independent-original-reference-v1")
RUNTIME="9d7c87c3ede81ce1adffc1b5ea6e7cfa022d1f81c2f384892db94de8d00ae76a"
REF_REPORT="a64f673659de4c956bbb11228d86d3eee93ce5912ca4d43e706de2cdae690dda"
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return dict(bytes=len(b),sha256=sha(b))
def need(ok,msg):
    if not ok:raise ValueError(msg)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(b)
    p.chmod(0o644)
def facts(p):
    s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink()and s.st_nlink==1,"independent complete regular file")
    h=hashlib.sha256();count=0
    with p.open("rb")as f:
        while b:=f.read(1<<20):h.update(b);count+=len(b)
    t=p.lstat();need((s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns,s.st_mode)==(t.st_dev,t.st_ino,t.st_size,t.st_mtime_ns,t.st_ctime_ns,t.st_mode)and count==s.st_size,"stable complete file")
    return dict(bytes=count,sha256=h.hexdigest(),mode=stat.S_IMODE(s.st_mode))
def catalog(root):
    ps=sorted(root.rglob("*"));need(not any(p.is_symlink()for p in ps),"no source symlinks")
    return{p.relative_to(root).as_posix():facts(p)for p in ps if p.is_file()}
def module(path,b,name):
    m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(b,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    need(__debug__ and sys.version_info[:3]==(3,12,16)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original exact isolated CPython3.12.16")
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);P=HERE/"remaining-domains"
    lockraw=(P/"source-lock.json").read_bytes();lock=json.loads(lockraw)
    need({p.relative_to(P).as_posix()for p in P.rglob("*")if p.is_file()}==set(lock["files"])|{"source-lock.json"},"whole remaining-domain source population")
    owned={}
    for rel,want in lock["files"].items():
        need(facts(P/rel)==want,"complete frozen source bytes and mode");owned[rel]=(P/rel).read_bytes()
    owned["source-lock.json"]=lockraw
    original=catalog(BASIS);before=catalog(CANDIDATE)
    oldreport=(BASIS.parent/"report.json").read_bytes();need(pin(oldreport)==dict(bytes=2703852,sha256="f490c2a9a22b92310eed498345c615f89710f1de0a8793062cea2590c813fa06"),"complete prior actual206 source integration")
    need(json.loads(oldreport)["derived_files"]==original and len(original)==6145,"entire prior candidate exact and complete")
    need(all(before.get(rel)==row for rel,row in original.items()),"all old candidate files unchanged before explicit source bindings")
    refraw=(REFERENCE/"report.json").read_bytes();need(sha(refraw)==REF_REPORT,"complete actually finished original independent reference preparer")
    ref=json.loads(refraw);need(ref["status"]=="PASS_PREPARED_INDEPENDENT_ORIGINAL_REFERENCE_SNAPSHOTS"
       and ref["installed_members_per_copy"]==12567 and ref["installed_bytes_per_copy"]==751277549
       and ref["all_snapshot_inodes_distinct"]is True and ref["all_snapshot_link_counts_one"]is True
       and ref["all_inputs_unchanged"]is True and ref["candidate"]==str(CANDIDATE)
       and ref["Torch_executed"]is False and ref["native_executed"]is False,"all unchanged original preparation requirements")
    snapraw=(REFERENCE/"snapshot-independence.json").read_bytes();need(sha(snapraw)==ref["snapshot_independence_sha256"],"all original12567 physical snapshot pairs")
    snapshots=json.loads(snapraw);need(len(snapshots["files"])==12567,"complete original immutable snapshot population")
    for rel,row in snapshots["files"].items():
        p=CANDIDATE/"build/pytorch-reference-installed"/rel;want=row["candidate"]
        need(before[str(p.relative_to(CANDIDATE))]=={k:want[k]for k in("bytes","sha256","mode")},"whole original candidate immutable member")
        now=p.lstat();need(all(getattr(now,k)==v for k,v in want["physical"].items()),"all original snapshot identities unchanged")
    allowed={str(Path("build/pytorch-reference-installed")/n)for n in snapshots["files"]}|{"build/pytorch-reference-wheel.whl","build/pytorch-install.json","build/pytorch-reference-support-install.json"}
    need(set(before)==set(original)|allowed,"only all explicitly original reference materializations added")
    for rel,size,digest in [("build/pytorch-reference-wheel.whl",209530490,"0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3"),("build/pytorch-install.json",158235,"f2e5733b34e426f89cfa6854c9605843aabb1ab9d24baba74d0dd229b8c5621c"),("build/pytorch-reference-support-install.json",56696,"74fdb946ce3b36fd34846f140ef13615bdecf6bc561d1f2d605e2798a8e6d948")]:
        need(before[rel]["bytes"]==size and before[rel]["sha256"]==digest,"whole original wheel and pip reports")
    cfgraw=(CANDIDATE/REL/"run-config.json").read_bytes();derivraw=(CANDIDATE/REL/"derivations.json").read_bytes()
    need(cfgraw==owned["basis-current-config.json"]and derivraw==owned["basis-current-derivations.json"]and(CANDIDATE/REL/"runtime.py").read_bytes()==owned["basis-runtime.py"]and sha(owned["basis-runtime.py"])==RUNTIME,"entire prior configuration, all52 inverses and unchanged runtime")
    cfg=json.loads(cfgraw);deriv=json.loads(derivraw);oldcfg=json.loads(cfgraw);oldderiv=json.loads(derivraw)
    inventory=json.loads((CANDIDATE/REL/"original-inputs.json").read_bytes());registered={**inventory["original_files"],**cfg["additional_original_inputs"]}
    need(len(registered)==206 and len(deriv["files"])==52,"all206 originals and52 full inverse records")
    recipes=json.loads(owned["derivation-recipes.json"])["files"]
    mapping={"source_policy.py":REL+"/source_policy.py","observer.py":"tests/current_runtime_original35/observer.py","generator.py":"tests/current_runtime_generator_binding.py"}
    requested={NS+"/"+n:b for n,b in owned.items()}
    for name,rel in mapping.items():
        old=(CANDIDATE/rel).read_bytes();new=owned[name];recipe=recipes[name]
        need(old==owned["basis-"+name]and sha(old)==recipe["original_sha256"]and sha(new)==recipe["derived_sha256"],"complete original helper or observer bytes")
        inverse=new
        for e in reversed(recipe["replacements"]):
            b,e0=e["after"].encode(),e["before"].encode();need(e["count"]==1 and inverse.count(b)==1,"one complete inverse anchor");inverse=inverse.replace(b,e0,1)
        need(inverse==old,"every prior byte recovered by full source inverse")
        requested[rel]=new;put(out/"prior-replaced"/rel,old)
        if rel in registered:
            row=deriv["files"][rel];need(row["derived_sha256"]==sha(old),"entire prior observer stage identity")
            row["stages"].append(recipe);row["derived_sha256"]=sha(new)
    for rel,b in requested.items():
        dest=CANDIDATE/rel
        if dest.exists():
            need(rel in mapping.values(),"only the three explicitly derived old files replaced");dest.write_bytes(b);dest.chmod(0o644)
        else:put(dest,b)
        if rel not in registered:cfg["helper_inputs"][rel]=sha(b)
    newderiv=enc(deriv);(CANDIDATE/REL/"derivations.json").write_bytes(newderiv);cfg["derivations_sha256"]=sha(newderiv)
    newcfg=enc(cfg);(CANDIDATE/REL/"run-config.json").write_bytes(newcfg)
    restored=json.loads(newderiv)
    for name in("observer.py","generator.py"):
        rel=mapping[name];need(restored["files"][rel]["stages"].pop()==recipes[name],"entire appended observer stage");restored["files"][rel]["derived_sha256"]=recipes[name]["original_sha256"]
    need(restored==oldderiv,"all prior inverse ledger entries preserved exactly")
    restored_cfg=json.loads(newcfg);restored_cfg["derivations_sha256"]=oldcfg["derivations_sha256"]
    for rel in requested:
        if rel not in registered:
            if rel in oldcfg["helper_inputs"]:restored_cfg["helper_inputs"][rel]=oldcfg["helper_inputs"][rel]
            else:del restored_cfg["helper_inputs"][rel]
    need(restored_cfg==oldcfg,"complete original configuration relation preserved")
    put(out/"basis-current-config.json",cfgraw);put(out/"basis-current-derivations.json",derivraw)
    commonpath=HERE/"basis-common3700-profile.py";common=module(commonpath,commonpath.read_bytes(),"remaining33_unchanged_physical_input_reader");inputs=common.Inputs()
    rp=CANDIDATE/REL/"runtime.py";rt=module(rp,inputs.bind(rp,RUNTIME),"remaining33_unchanged_complete_original_runtime");rt.configuration(inputs.bind);proofs={}
    for rel,expected in registered.items():
        current=inputs.bind(CANDIDATE/rel)
        if rel in deriv["files"]:
            recovered,proof=rt.restore_observer(rel,current,inputs.bind);need(sha(recovered)==expected and proof["whole_file_inverse_exact"]is True,"whole original observer restored")
        else:
            old=inputs.bind(rt.original_path(rel,inputs.bind),expected);need(current==old,"all unchanged original206 bytes");proof=dict(original_sha256=expected,derived_sha256=expected,whole_file_inverse_exact=True,stages=0)
        proofs[rel]=proof
    inputs.recheck();actual=catalog(CANDIDATE)
    changed=set(mapping.values())|{REL+"/derivations.json",REL+"/run-config.json"}
    need(set(actual)==set(before)|set(requested),"complete new source and reference namespace")
    for rel,want in before.items():
        if rel not in changed:need(actual[rel]==want,"every other source, expected value and original reference member unchanged")
    need(catalog(BASIS)==original and(REFERENCE/"report.json").read_bytes()==refraw and(REFERENCE/"snapshot-independence.json").read_bytes()==snapraw,"prior failed candidate and reference evidence remain unchanged")
    for rel,row in snapshots["files"].items():
        s=(CANDIDATE/"build/pytorch-reference-installed"/rel).lstat();need(all(getattr(s,k)==v for k,v in row["candidate"]["physical"].items()),"all original12567 snapshot physical identities preserved")
    report=dict(schema="heptatorch.original35.remaining33-complete-source-integration.v1",status="PASS_ALL206_COMPLETE_INVERSES_AND_ORIGINAL_REFERENCE_INPUTS_ONLY",candidate=str(CANDIDATE),basis_candidate=str(BASIS),basis_files=original,before_files=before,derived_files=actual,whole_original_source_inverses=proofs,all206_original_files_verified=True,actual_original_runtime_inverses_executed=52,unchanged_original_files=154,explicit_changed_observers=[mapping[n]for n in("observer.py","generator.py")],explicit_changed_helper=mapping["source_policy.py"],all_other_original_case_expected_assertion_bytes_unchanged=True,prior_integration=pin(oldreport),reference_preparation=pin(refraw),reference_snapshot_index=pin(snapraw),frozen_domain_lock=pin(lockraw),prior_configuration=pin(cfgraw),configuration=pin(newcfg),prior_derivations=pin(derivraw),derivations=pin(newderiv),configuration_semantic_inverse_exact=True,entire_prior_ledger_preserved=True,source_sha256="8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2",native_sha256="b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057",Torch_executed=False,native_executed=False,numerical_qualification=False,original35_qualified=False,same_image_F64_qualified=False)
    raw=enc(report);put(out/"report.json",raw);print(json.dumps(dict(status=report["status"],report=pin(raw),source_files=len(actual),original_sources=206,original_inverse_stages=52,reference_members=12567)),flush=True)
if __name__=="__main__":main()

