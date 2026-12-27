#!/usr/bin/env python3
"""Assemble frozen unified68ce from published0387 with complete source/client inverses; static checks only."""
import argparse,ast,hashlib,json,os,stat,sys,types
from pathlib import Path,PurePosixPath
ROOT=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(p):return {k:p[k]for k in("bytes","sha256")}
def unique(pairs):
    out={}
    for k,v in pairs:need(k not in out,"duplicate JSON key");out[k]=v
    return out
def parse(b):return json.loads(b,object_pairs_hook=unique)
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def member(root,name):
    need(type(name)is str and name and "\\"not in name,"member string")
    p=PurePosixPath(name);need(not p.is_absolute()and ".."not in p.parts and str(p)==name,"relative member")
    result=root
    for part in p.parts:
        result=result/part;need(not result.is_symlink(),"symlink member")
    return result
def read(path,expected=None):
    path=Path(path);need(not any(p.is_symlink()for p in(path,*path.parents)),"symlink input")
    with path.open("rb")as f:
        a=os.fstat(f.fileno());need(stat.S_ISREG(a.st_mode),"regular input")
        b=f.read();z=os.fstat(f.fileno())
    fs=("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")
    need(all(getattr(a,k)==getattr(z,k)==getattr(path.lstat(),k)for k in fs),"stable complete input")
    if expected is not None:need(pin(b)==ident(expected),"input identity: "+str(path))
    return b
def members(root):
    result=set()
    for parent,dirs,files in os.walk(root,followlinks=False):
        for n in dirs+files:need(not(Path(parent)/n).is_symlink(),"symlink tree")
        result.update((Path(parent)/n).relative_to(root).as_posix()for n in files)
    return result
def tree(root,pins):
    need(members(root)==set(pins),"complete tree membership")
    return {r:read(member(root,r),p)for r,p in pins.items()}
def write(root,name,b):
    p=member(root,name);p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(read(p)==b,"complete output readback");return pin(b)
def module(raw,name,path):
    m=types.ModuleType(name);m.__file__=str(path);exec(compile(raw,str(path),"exec"),m.__dict__);return m
def audit(event,args):
    if event=="subprocess.Popen"or event in("os.system","os.fork","os.forkpty")or event.startswith(("socket.connect","os.exec","os.spawn")):
        raise ValueError("offline replay cannot execute native, compiler, Torch subprocess or network")
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--base-assembly",type=Path,required=True);ap.add_argument("--output",type=Path,required=True);args=ap.parse_args()
    need(not sys.flags.optimize and sys.flags.isolated and sys.flags.no_site,"original -I -S flags and enabled assertions")
    sys.addaudithook(audit)
    lockraw=read(ROOT/"LOCK.json");lock=parse(lockraw);mfraw=read(ROOT/"PACKAGE_MANIFEST.json",lock["manifest"]);mf=parse(mfraw)
    need(members(ROOT)==set(mf["files"])|{"LOCK.json","PACKAGE_MANIFEST.json"},"complete lean package membership")
    files={name:read(member(ROOT,name),e)for name,e in mf["files"].items()}
    need(files["apply.py"]==read(Path(__file__).resolve())and pin(files["apply.py"])==lock["entry"],"exact executing entry")
    need(pin(files["PATCH.json"])==lock["patch"]and pin(files["PAYLOADS.json"])==lock["payloads"],"fixed lean controls")
    patch=parse(files["PATCH.json"]);payloads=parse(files["PAYLOADS.json"])
    A=module(files["archive.py"],"original_archive",ROOT/"archive.py")
    D=module(files["delta.py"],"original_delta",ROOT/"delta.py")
    E=module(files["delta_overlay.py"],"explicit_complete_overlay",ROOT/"delta_overlay.py")
    # This uses the original complete strict-zlib decoder without changing its predicates.
    def decode(row):
        return A.Archive.decode(types.SimpleNamespace(member=lambda name:files[name]),row)
    sd=parse(decode(payloads["source_delta"]));cd=parse(decode(payloads["client_delta"]));effects=parse(decode(payloads["effects"]));final=parse(decode(payloads["source_index"]))
    spec=parse(files["SPEC.json"])
    need(spec["source_delta"]==pin(decode(payloads["source_delta"]))and spec["client_delta"]==pin(decode(payloads["client_delta"])),"complete inverse payload identities")
    need(spec["effects"]==pin(decode(payloads["effects"]))and spec["source_index"]==patch["source_index"]and ident(spec["source_index"])==pin(decode(payloads["source_index"])),"effects and final source index identities")
    need(len(D.LIMITS)==14 and D.LIMITS==patch["limits"]==final["limits"],"all original fourteen limits")
    base=args.base_assembly.resolve(strict=True);out=args.output.absolute()
    need(not out.exists()and not any(p.is_symlink()for p in(out,*out.parents)),"fresh assembly output")
    bf=parse(read(base/"ASSEMBLED_FILES.json",patch["base_assembled_files"]))
    need(D.identities(bf["source82"])==sd["before"]and len(sd["before"])==len(sd["after"])==82,"complete published0387 source82 preimage")
    before=tree(base/"source82",sd["before"])
    clients0={side:tree(base/folder,cd["clients"][side]["before"])for side,folder in(("canonical","canonical-client14"),("matching","client14"))}
    need(D.identities(bf["canonical_client14"])==cd["clients"]["canonical"]["before"]and D.identities(bf["client14"])==cd["clients"]["matching"]["before"],"complete published two14 preimage")
    M=D.builder(before[D.BUILDER],base/"source82"/D.BUILDER)
    source=E.apply_source(D,M,before,sd);clients=D.apply_clients(clients0,cd)
    need(E.apply_source(D,M,source,sd,True)==before and D.apply_clients(clients,cd,True)==clients0,"whole82 and both14 forward/reverse")
    facts=E.verify_source_delta(D,M,before,source,sd)
    need(facts==effects["source"]and facts["after_counts"]==patch["counts"],"all original64 source/ABI/DAG/budget checks")
    need(len(facts["changed_functions"])==60 and len(facts["added_functions"])==16 and not facts["removed_functions"]and len(facts["moved_functions"])==8 and len(facts["changed_files"])==23,"complete source change membership")
    need(D.pins(source)==D.identities(final["source82"]),"exact frozen68ce source82")
    for side,key in(("canonical","canonical_client14"),("matching","client14")):
        need(len(clients[side])==14 and D.pins(clients[side])==D.identities(final[key]),"exact MF2 whole client14")
    negatives=[]
    def reject(label,fn):
        try:fn()
        except ValueError as e:negatives.append(dict(label=label,error_type=type(e).__name__,message=str(e)))
        else:raise ValueError("incorrect overlay accepted: "+label)
    bad_source=dict(before);bad_source[D.RUNTIME]+=b"\n"
    reject("wrong complete runtime preimage",lambda:E.apply_source(D,M,bad_source,sd))
    bad=parse(enc(sd));bad["template_after"]=bad["template_after"][:-2]+bad["template_after"][-1:]
    reject("missing complete function template record",lambda:E.apply_source(D,M,before,bad))
    bad=parse(enc(sd));bad["facts"]["added_functions"]=bad["facts"]["added_functions"][:-1]
    reject("incomplete added function accounting",lambda:E.verify_source_delta(D,M,before,source,bad))
    need(negatives==effects["negative_controls"],"all original source negative controls unchanged")

    summary=parse(files["RECORDED_SUMMARY.json"]);scope=parse(files["QUALIFICATION_SCOPE.json"])
    need(summary["native"]==scope["native"]==patch["native"]and summary["source_index"]==patch["source_index"],"same frozen source/image summary")
    need(summary["original65"]["compiler_processes"]==64 and summary["original65"]["linker_processes"]==1 and summary["original65"]["all_exit0"],"recorded complete original65")
    need(summary["live_dtype"]["cases_each"]==35 and summary["live_dtype"]["checks_each"]==263 and summary["iteration"]["cases_each"]==144,"recorded finite populations")
    need(scope["full_SOURCE_admission"]is None and scope["long_main"]=="OPEN"and scope["retained_chain_48"]["passed_each"]==0 and scope["retained_chain_48"]["failed_each"]==48,"explicit unclosed obligations")
    need(scope["high_rank_cast_autograd"]["status"]=="OPEN"and not summary["raw_record_replay_performed_by_this_entry"],"summaries do not replace actual record replay")
    historical=parse(files["history/ACTUAL_65_35_HANDOFF.json"])
    cold=parse(files["history/ORIGINAL65_READBACK_HANDOFF.json"]);live=parse(files["history/ACTUAL35_HANDOFF.json"]);it=parse(files["history/ACTUAL144_HANDOFF.json"])
    need(historical["source_index"]==cold["source_index"]==live["source_index"]==it["source_index"]==patch["source_index"],"summary source custody")
    need(ident(historical["native"])==ident(cold["native"])==ident(live["native"])==ident(it["native"])==patch["native"],"summary native custody")
    need(cold["all14limits"]==D.LIMITS and cold["original65"]==summary["original65"]["build"],"original65 summary custody")
    need(live["frames"]==1581 and all(r["cases_total"]==r["cases_passed"]==35 and r["checks_total"]==r["checks_passed"]==263 and r["exit_code"]==0 and r["complete_wire_replay"]for r in live["runs"].values()),"original35 summary custody")
    need(it["total_original_frames"]==it["total_replayed_frames"]==9695 and all(r["cases"]==r["passed"]==144 and r["all_replay_bytes_equal"]and r["all_original_and_replay_terminals0"]for r in it["groups"].values()),"original144 summary custody")
    out.mkdir(parents=True,exist_ok=False);assembled=dict(source82={},client14={},canonical_client14={})
    for r,b in source.items():assembled["source82"][r]=write(out,"source82/"+r,b)
    for side,folder,key in(("matching","client14","client14"),("canonical","canonical-client14","canonical_client14")):
        for r,b in clients[side].items():assembled[key][r]=write(out,folder+"/"+r,b)
    write(out,"ASSEMBLED_FILES.json",enc(assembled))
    need(tree(base/"source82",sd["before"])==before and tree(out/"source82",sd["after"])==source,"complete source before/after readback")
    for side,folder in(("canonical","canonical-client14"),("matching","client14")):
        need(tree(base/folder,cd["clients"][side]["before"])==clients0[side]and tree(out/folder,cd["clients"][side]["after"])==clients[side],"complete client before/after readback")
    for name,b in files.items():need(read(member(ROOT,name))==b,"lean package unchanged")
    need(read(ROOT/"LOCK.json")==lockraw and read(ROOT/"PACKAGE_MANIFEST.json")==mfraw and members(ROOT)==set(mf["files"])|{"LOCK.json","PACKAGE_MANIFEST.json"},"complete fixed controls")
    report=dict(schema="heptatorch.current96.unified68ce.lean-source-assembly.v1",status="PASS_UNIFIED68CE_LEAN_SOURCE_ASSEMBLY_ONLY",
        source_files=82,matching_client_files=14,canonical_client_files=14,all110_expected_bytes_equal=True,
        counts=facts["after_counts"],original14limits=D.LIMITS,all64_typed_ABI_DAG_and_budget_checks=True,
        exact_whole_source82_and_client28_inverse=True,source_effects=facts,original_structural_negative_controls=negatives,
        recorded_summary=summary,qualification_scope=scope,full_raw_record_replay_performed=False,
        compiler_executed=False,linker_executed=False,native_executed=False,Torch_executed=False,
        same_image_original3918=None,same_image_final_six=None,actual_SOURCE_admission=None,full_PyTorch_qualification=False)
    rp=write(out,"REPORT.json",enc(report))
    print(json.dumps(dict(status=report["status"],report=dict(path=str(out/"REPORT.json"),**rp),
        source82=82,client28=28,all64_original_checks=True,original_limits=14,compiler_executed=False,native_executed=False),sort_keys=True))
if __name__=="__main__":main()
