"""Create a new full candidate and add only the complete state-header source proof."""
import argparse,hashlib,json,shutil,stat,sys,types
from pathlib import Path
HERE=Path(__file__).resolve().parent
REL="tools/current_runtime/successor_admission"
NS=REL+"/state_header_domain_v1"
BASIS=Path("/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v1/candidate")
CANDIDATE=Path("/tmp/HeptaTorch-original35-retain800-ai395-complete33-reference-physical-v2/candidate")
PRIOR=Path("/tmp/HeptaTorch-original35-retain800-ai395-remaining33-source-v1/actual-v1")
REFERENCE=Path("/tmp/HeptaTorch-original35-ai395-independent-original-reference-v1")
RUNTIME="9d7c87c3ede81ce1adffc1b5ea6e7cfa022d1f81c2f384892db94de8d00ae76a"
def sha(b):return hashlib.sha256(b).hexdigest()
def pin(b):return dict(bytes=len(b),sha256=sha(b))
def need(ok,msg):
    if not ok:raise ValueError(msg)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(b)
    p.chmod(0o644)
def identity(p):
    s=p.lstat();return{k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns","st_nlink")}
def facts(p):
    before=identity(p);need(stat.S_ISREG(before["st_mode"])and not p.is_symlink()and before["st_nlink"]==1,"independent complete regular file")
    h=hashlib.sha256();count=0
    with p.open("rb")as f:
        while b:=f.read(1<<20):h.update(b);count+=len(b)
    need(identity(p)==before and count==before["st_size"],"stable complete physical file")
    return dict(bytes=count,sha256=h.hexdigest(),mode=stat.S_IMODE(before["st_mode"]))
def catalog(root):
    ps=sorted(root.rglob("*"));need(not any(p.is_symlink()for p in ps),"no mutable source symlinks")
    return{p.relative_to(root).as_posix():facts(p)for p in ps if p.is_file()}
def module(path,b,name):
    m=types.ModuleType(name);m.__file__=str(path);sys.modules[name]=m;exec(compile(b,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument("--output",type=Path,required=True);a=ap.parse_args()
    need(__debug__ and sys.version_info[:3]==(3,12,16)and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"original exact isolated CPython3.12.16")
    out=a.output.absolute();out.mkdir(parents=True,exist_ok=False);P=HERE/"header-domain"
    lockraw=(P/"source-lock.json").read_bytes();lock=json.loads(lockraw)
    need({p.relative_to(P).as_posix()for p in P.rglob("*")if p.is_file()}==set(lock["files"])|{"source-lock.json"},"whole new source-domain population")
    owned={}
    for rel,want in lock["files"].items():
        need(facts(P/rel)==want,"all complete source bytes and modes");owned[rel]=(P/rel).read_bytes()
    owned["source-lock.json"]=lockraw
    terminal_raw=(PRIOR/"report.json").read_bytes();need(pin(terminal_raw)==dict(bytes=3733,sha256="a97bb0a60b13aa50a93582f0842a70028bdafdd938fcfa1f7e43bb1cde93d0a1"),"entire completed preceding actual failure")
    terminal=json.loads(terminal_raw);need(terminal["status"]=="FAIL_ACTUAL_ORIGINAL33_SOURCE_GATES"and terminal["original_stage_count"]==33 and terminal["all_candidate_files_unchanged"]is True and terminal["failures"]==["actual-original35-constructor-observer-configure"],"complete33 prior failure remains preserved")
    original33raw=(PRIOR/"original33/report.json").read_bytes();need(pin(original33raw)==terminal["original33_report"],"entire preceding original33 report")
    original33=json.loads(original33raw);need(len(original33["stages"])==33 and sum(row["status"]=="PASS_SOURCE_ADMISSION_ONLY"for row in original33["stages"])==32,"all original32 successes and one actual source failure")
    priorraw=(PRIOR/"integrated/report.json").read_bytes();need(pin(priorraw)==dict(bytes=9624135,sha256="86091d4212ccd81c473b45cac495f0d6852abce72e4651d61ae6ae2b5f236d66"),"entire prior18800 source/reference catalog and206 proof")
    prior=json.loads(priorraw);original=catalog(BASIS);need(prior["derived_files"]==original and len(original)==18800,"whole unchanged direct predecessor")
    need(not CANDIDATE.parent.exists(),"new isolated physical candidate namespace");CANDIDATE.parent.mkdir()
    shutil.copytree(BASIS,CANDIDATE,copy_function=shutil.copy2);before=catalog(CANDIDATE);need(before==original,"every source and immutable reference byte copied")
    for rel in original:
        x,y=identity(BASIS/rel),identity(CANDIDATE/rel);need((x["st_dev"],x["st_ino"])!=(y["st_dev"],y["st_ino"]),"no mutable predecessor inode aliases")
    refraw=(REFERENCE/"report.json").read_bytes();need(sha(refraw)=="a64f673659de4c956bbb11228d86d3eee93ce5912ca4d43e706de2cdae690dda","whole original reference materialization evidence")
    ref=json.loads(refraw);snapraw=(REFERENCE/"snapshot-independence.json").read_bytes();need(sha(snapraw)==ref["snapshot_independence_sha256"],"whole original physical reference index")
    snapshots=json.loads(snapraw);need(ref["status"]=="PASS_PREPARED_INDEPENDENT_ORIGINAL_REFERENCE_SNAPSHOTS"and len(snapshots["files"])==12567,"original reference inputs, no numeric qualification")
    copied_snapshots={}
    for rel,row in snapshots["files"].items():
        old=BASIS/"build/pytorch-reference-installed"/rel;new=CANDIDATE/"build/pytorch-reference-installed"/rel;source=Path(ref["source_repository"])/"build/pytorch-reference-installed"/rel
        need(identity(old)==row["candidate"]["physical"]and identity(source)==row["source"]["physical"],"original source and predecessor snapshot identities remain intact")
        want={k:row["candidate"][k]for k in("bytes","sha256","mode")};need(before[str(new.relative_to(CANDIDATE))]==want and facts(source)=={k:row["source"][k]for k in("bytes","sha256","mode")},"all three complete immutable original member contents")
        x,y=identity(new),identity(source);need(x["st_nlink"]==y["st_nlink"]==1 and (x["st_dev"],x["st_ino"])!=(y["st_dev"],y["st_ino"]),"new candidate remains independent of the original source pool")
        copied_snapshots[rel]=dict(source=row["source"],previous_candidate=row["candidate"],candidate=dict(**want,physical=x))
    put(out/"copied-original-reference-snapshots.json",enc(dict(schema="heptatorch.original35.independent-reference-candidate-copy.v1",installed_members=12567,installed_bytes_per_copy=751277549,files=copied_snapshots,every_link_count_one=True,every_source_candidate_inode_distinct=True,original_reference_preparer_report=pin(refraw),original_source_and_predecessor_pools_unchanged=True,Torch_executed=False,native_executed=False)))
    cfgraw=(CANDIDATE/REL/"run-config.json").read_bytes();derivraw=(CANDIDATE/REL/"derivations.json").read_bytes()
    need(pin(cfgraw)==prior["configuration"]and pin(derivraw)==prior["derivations"]and sha((CANDIDATE/REL/"runtime.py").read_bytes())==RUNTIME,"whole prior actual configuration and complete52 inverse ledger")
    cfg=json.loads(cfgraw);deriv=json.loads(derivraw);oldcfg=json.loads(cfgraw);oldderiv=json.loads(derivraw)
    inventory=json.loads((CANDIDATE/REL/"original-inputs.json").read_bytes());registered={**inventory["original_files"],**cfg["additional_original_inputs"]}
    need(len(registered)==206 and len(deriv["files"])==52,"all unchanged original source denominators")
    recipe=json.loads(owned["observer-inverse.json"]);relative="tests/current_runtime_original35/observer.py"
    previous=(CANDIDATE/relative).read_bytes();new=owned["observer.py"]
    need(previous==owned["basis-observer.py"]and sha(previous)==recipe["original_sha256"]and sha(new)==recipe["derived_sha256"],"entire original observer before one explicit source binding")
    inverse=new
    for e in reversed(recipe["replacements"]):
        b,a0=e["after"].encode(),e["before"].encode();need(e["count"]==1 and inverse.count(b)==1,"unique full observer inverse");inverse=inverse.replace(b,a0,1)
    need(inverse==previous,"every preceding observer byte restored")
    put(out/"basis-observer.py",previous);row=deriv["files"][relative];need(row["derived_sha256"]==sha(previous),"previous whole observer identity");row["stages"].append(recipe);row["derived_sha256"]=sha(new)
    requested={NS+"/"+n:b for n,b in owned.items()}
    for rel,b in requested.items():put(CANDIDATE/rel,b);cfg["helper_inputs"][rel]=sha(b)
    (CANDIDATE/relative).write_bytes(new);newderiv=enc(deriv);(CANDIDATE/REL/"derivations.json").write_bytes(newderiv);cfg["derivations_sha256"]=sha(newderiv);newcfg=enc(cfg);(CANDIDATE/REL/"run-config.json").write_bytes(newcfg)
    restored=json.loads(newderiv);need(restored["files"][relative]["stages"].pop()==recipe,"whole appended stage retained");restored["files"][relative]["derived_sha256"]=recipe["original_sha256"];need(restored==oldderiv,"all previous original inverse ledger entries remain exact")
    restored=json.loads(newcfg);restored["derivations_sha256"]=oldcfg["derivations_sha256"]
    for rel in requested:del restored["helper_inputs"][rel]
    need(restored==oldcfg,"entire previous configuration relationship preserved")
    put(out/"basis-current-config.json",cfgraw);put(out/"basis-current-derivations.json",derivraw)
    commonpath=HERE/"basis-common3700-profile.py";common=module(commonpath,commonpath.read_bytes(),"remaining33_header_original_inputs");inputs=common.Inputs()
    rp=CANDIDATE/REL/"runtime.py";rt=module(rp,inputs.bind(rp,RUNTIME),"remaining33_header_unchanged_runtime");rt.configuration(inputs.bind);proofs={}
    for rel,expected in registered.items():
        current=inputs.bind(CANDIDATE/rel)
        if rel in deriv["files"]:
            recovered,proof=rt.restore_observer(rel,current,inputs.bind);need(sha(recovered)==expected and proof["whole_file_inverse_exact"]is True,"every complete original observer restored")
        else:
            old=inputs.bind(rt.original_path(rel,inputs.bind),expected);need(old==current,"all unchanged original bytes");proof=dict(original_sha256=expected,derived_sha256=expected,whole_file_inverse_exact=True,stages=0)
        proofs[rel]=proof
    inputs.recheck();actual=catalog(CANDIDATE);changed={relative,REL+"/derivations.json",REL+"/run-config.json"}
    need(set(actual)==set(before)|set(requested),"complete new namespace and every old file retained")
    for rel,want in before.items():
        if rel not in changed:need(actual[rel]==want,"all original expected and other source/reference bytes unchanged")
    need(catalog(BASIS)==original and(PRIOR/"report.json").read_bytes()==terminal_raw and(PRIOR/"original33/report.json").read_bytes()==original33raw and(PRIOR/"integrated/report.json").read_bytes()==priorraw,"every preceding failure record and original physical candidate remains unchanged")
    for rel,row in copied_snapshots.items():
        need(identity(CANDIDATE/"build/pytorch-reference-installed"/rel)==row["candidate"]["physical"],"all copied immutable reference identities unchanged")
    report=dict(schema="heptatorch.original35.remaining33-header-complete-integration.v2",status="PASS_ALL206_COMPLETE_INVERSES_AND_COPIED_ORIGINAL_REFERENCE_INPUTS_ONLY",candidate=str(CANDIDATE),basis_candidate=str(BASIS),basis_files=original,root_basis_files=prior["basis_files"],before_files=before,derived_files=actual,all206_original_files_verified=True,actual_original_runtime_inverses_executed=52,unchanged_original_files=154,whole_original_source_inverses=proofs,explicit_changed_observer=relative,all_original_case_expected_and_other_assertion_bytes_unchanged=True,prior_complete_integration=pin(priorraw),prior_complete33=pin(original33raw),prior_terminal_failure=pin(terminal_raw),original_reference_preparation=pin(refraw),new_reference_copy_proof=pin((out/"copied-original-reference-snapshots.json").read_bytes()),frozen_domain_lock=pin(lockraw),prior_configuration=pin(cfgraw),configuration=pin(newcfg),prior_derivations=pin(derivraw),derivations=pin(newderiv),source_sha256="8556f9bf6817808afeaace78bbf7e95288583a2df89607944745827b8a1484d2",native_sha256="b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057",Torch_executed=False,native_executed=False,numerical_qualification=False)
    raw=enc(report);put(out/"report.json",raw);print(json.dumps(dict(status=report["status"],report=pin(raw),files=len(actual),original_sources=206,immutable_reference_members=12567)),flush=True)
if __name__=="__main__":main()

