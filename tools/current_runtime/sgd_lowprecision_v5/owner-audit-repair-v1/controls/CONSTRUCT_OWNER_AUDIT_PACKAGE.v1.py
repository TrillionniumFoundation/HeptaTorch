#!/usr/bin/env python3
"""Propagate the isolated unit11 public53 audit repair through all113 and original64 gates."""
import argparse,copy,hashlib,json,os,resource,signal,stat,time,types
from pathlib import Path
RP="source82/tools/current_runtime/source/runtime.hepta"
UP="source82/tools/current_runtime/source/units/scan3920v1_11.hepta"
def need(x,m):
    if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def physical(p):
    s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"regular source entity")
    return{k:getattr(s,"st_"+k)for k in("dev","ino","size","mtime_ns","ctime_ns","mode","nlink")}
def read(p,w=None):
    before=physical(p);b=p.read_bytes();need(physical(p)==before,"stable complete read");identity=pin(b)
    if w:
        for k in("bytes","sha256","git_blob_sha"):
            if k in w:need(identity[k]==w[k],"whole input "+str(p)+" "+k)
    return b,dict(content=identity,physical=before)
def save(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,"whole output readback")
    return dict(content=pin(b),physical=physical(p))
def roles(p):
    r=copy.deepcopy(p["files"])
    for key in("builder","stack_inspector"):
        row=p[key];need(row["path"]not in r,"distinct role");r[row["path"]]={k:row[k]for k in("bytes","sha256")}
    need(len(r)==112,"all112 nonPROFILE files");return r
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for k in("package","candidate","output","cache"):ap.add_argument("--"+k,type=Path,required=True)
    a=ap.parse_args();resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
    start=time.monotonic();cpu=time.process_time();a.output.mkdir(parents=True,exist_ok=False);dest=a.output/"package"
    pr,prow=read(a.package/"PROFILE.json",dict(bytes=52455,sha256="56110f047fb1bc7118d6bbfd755cd2d356c312f03d5b9c6b1e31bdcd06cbcefb"));P=json.loads(pr)
    sr,srow=read(a.candidate/"REPORT.json",dict(git_blob_sha="03fef0b3af63bc9988ebd9f3fa799c40c2244c6a"));S=json.loads(sr)
    need(S["status"]=="PASS_ISOLATED_PUBLIC53_GRADIENT_AUDIT_SOURCE_AND_COMPLETE_INVERSES","actual fixed source preparation")
    relraw,relrow=read(a.candidate/"COMPLETE_SOURCE_RELATION.json",S["files"]["COMPLETE_SOURCE_RELATION.json"]);relation=json.loads(relraw)
    nr,nrrow=read(a.candidate/"runtime.hepta",S["files"]["runtime.hepta"]);nu,nurow=read(a.candidate/"unit11.hepta",S["files"]["unit11.hepta"])
    br,brow=read(a.package/P["builder"]["path"],P["builder"]);need(pin(br)["git_blob_sha"]=="bd9ff2bc0dc08fbf8a82267e4e6fa92b4c48b376","whole original builder")
    B=types.ModuleType("original_builder");B.__file__=str(a.package/P["builder"]["path"]);exec(compile(br,B.__file__,"exec"),B.__dict__)
    need(B.LIMITS==P["original14_limits"]and len(B.LIMITS)==14,"all original14")
    cache_raw,cache_input=read(a.cache,dict(bytes=4020,sha256="b7a9dd3e1e8e3aadbead36adb7f4ada3a34c73236c7af1d6214a23423c65f0e8"))
    cache_module=types.ModuleType("fixed_aggregate_byte_cache");cache_module.__file__=str(a.cache);exec(compile(cache_raw,str(a.cache),"exec"),cache_module.__dict__)
    cache=cache_module.AggregateParseCache(br,B.LIMITS);cache.install(B,br,"one-original-builder")
    mp=P["source_manifest"];mb,mrow=read(a.package/mp,P["files"][mp]);M0=json.loads(mb)
    parent_rows={"PROFILE.json":prow};oldroles=roles(P)
    for path,want in sorted(oldroles.items()):
        need(not Path(path).is_absolute()and".."not in Path(path).parts,"safe role");b,row=read(a.package/path,want);parent_rows[path]=row
    def old_bind(path,sha=None):
        rel=path.relative_to(a.package).as_posix();b,row=read(path,oldroles[rel]);need(row==parent_rows[rel],"original physical identity")
        if sha:need(row["content"]["sha256"]==sha,"original source digest")
        return b
    rb,oldunits,oldsummary=B.check_sources(M0,a.package/"source82/tools/current_runtime/source",old_bind)
    need(oldsummary["complete_core_bodies_matched"]==4525 and len(oldunits)==64,"whole parent4525/64")
    oldparsed=B.parse_source(rb);newparsed=B.parse_source(nr);newunit=B.parse_source(nu,unit=True)
    oldunit=next(x[2]for x in oldunits if x[0]["name"]=="scan3920v1_11")
    changed=set(relation["changed_functions"]);added=set(relation["added_functions"])
    need(set(newparsed["definitions"])==set(oldparsed["definitions"])|added,"complete new population")
    inverse=nr.decode()
    for edit in reversed(relation["complete_runtime_edits"]):
        at=edit["offset"];before=edit["before"];after=edit["after"];need(inverse[at:at+len(after)]==after,"full inverse span");inverse=inverse[:at]+before+inverse[at+len(after):]
    need(inverse.encode()==rb,"whole reverse to physical parent")
    retained=[]
    for name,body in oldparsed["definitions"].items():
        after=newparsed["definitions"][name];need(newparsed["signatures"][name]==oldparsed["signatures"][name],"all4525 original ABI")
        need(name in changed or body==after,"every other body equal");retained.append(dict(name=name,before=pin(body),after=pin(after),ABI_equal=True,unchanged=body==after))
    for name,body in newunit["definitions"].items():need(newparsed["definitions"][name]==body,"whole owning-unit equality")
    need(set(oldunit["definitions"])<=set(newunit["definitions"])and set(newunit["definitions"])-set(oldunit["definitions"])==added,"all unit bodies retained plus exact additions")
    for name,sig in oldunit["signatures"].items():need(newunit["signatures"][name]==sig,"all old unit signatures")
    need([n for n in newunit["exports"]if n in oldunit["exports"]]==oldunit["exports"],"old export order")
    M1=copy.deepcopy(M0);M1["name"]="current113-public53-highrank-half-bound-leaf-audit-v1";M1["runtime"].update(sha256=pin(nr)["sha256"],**{k:newparsed[k]for k in("functions","blocks","instructions")})
    unit=next(x for x in M1["units"]if x["name"]=="scan3920v1_11");need("expected_object_sha256"not in unit,"no inherited object");unit["sha256"]=pin(nu)["sha256"];nm=enc(M1)
    NP=copy.deepcopy(P);NP["name"]=M1["name"];need(NP["expected_native_sha256"]is None,"no inherited image")
    for path,b in((RP,nr),(UP,nu),(mp,nm)):NP["files"][path]={k:pin(b)[k]for k in("bytes","sha256")}
    NP["source_counts"]={k:newparsed[k]for k in("functions","blocks","instructions")};NP["source_counts"]["units_planned"]=64
    NP["source_derivation"]=dict(schema="heptatorch.public53-highrank-half-bound-leaf.complete113.v1",parent_profile=pin(pr),parent_runtime=pin(rb),parent_source_derivation=P["source_derivation"],complete_source_relation=pin(relraw),constructor=pin(Path(__file__).read_bytes()),changed_functions=relation["changed_functions"],added_functions=relation["added_functions"],old_public_versions=[1,2,3,4],new_public_version=None,existing_dtype_codes=[5,6],changed_public_opcode=53,all_original14_limits_unchanged=True,all_old_ABIs_preserved=True,source_VM_executed=False,native_executed=False,Torch_executed=False,parent_native_qualification_inherited=False,new_declaration_qualification=False,whole_Owner_qualification=False,full_SOURCE_admission=False,Core_gate_grant_issued=False)
    npr=enc(NP);back=copy.deepcopy(NP)
    for key in("name","source_counts","source_derivation"):back[key]=P[key]
    for path in(RP,UP,mp):back["files"][path]=P["files"][path]
    need(enc(back)==enc(P),"whole profile inverse")
    backm=copy.deepcopy(M1);backm["name"]=M0["name"];backm["runtime"]=M0["runtime"]
    next(x for x in backm["units"]if x["name"]=="scan3920v1_11")["sha256"]=next(x for x in M0["units"]if x["name"]=="scan3920v1_11")["sha256"]
    need(enc(backm)==enc(M0),"whole manifest inverse")
    del inverse,oldunits
    changes={RP:nr,UP:nu,mp:nm};newrows={}
    for path,want in sorted(oldroles.items()):
        if path in changes:b=changes[path]
        else:b,row=read(a.package/path,want);need(row==parent_rows[path],"all unchanged inputs during copy")
        newrows[path]=save(dest/path,b)
    newrows["PROFILE.json"]=save(dest/"PROFILE.json",npr);expected=roles(NP)
    def new_bind(path,sha=None):
        rel=path.relative_to(dest).as_posix();b,row=read(path,expected[rel]);need(row==newrows[rel],"new physical identity")
        if sha:need(row["content"]["sha256"]==sha,"new checker source digest")
        return b
    checked,units,summary=B.check_sources(M1,dest/"source82/tools/current_runtime/source",new_bind)
    need(checked==nr and len(units)==64 and summary["complete_core_bodies_matched"]==4526,"whole new4526/64 original gates")
    for path,row in parent_rows.items():need(read(a.package/path,row["content"])[1]==row,"all113 original final read")
    for path,row in newrows.items():need(read(dest/path,row["content"])[1]==row,"all113 new final read")
    need((a.candidate/"REPORT.json").read_bytes()==sr and(a.candidate/"COMPLETE_SOURCE_RELATION.json").read_bytes()==relraw and(a.candidate/"runtime.hepta").read_bytes()==nr and(a.candidate/"unit11.hepta").read_bytes()==nu,"all candidate inputs final full read")
    need(read(a.cache,cache_input["content"])[1]==cache_input,"full cache source final binding")
    cache_stats=cache.snapshot();need(cache_stats["original_aggregate_calls"]==2 and cache_stats["aggregate_cache_hits"]==2 and cache_stats["unit_original_calls"]==129,"two exact aggregate identities, two repeated aggregate calls, all129 original unit parses")
    proof=dict(aggregate_parse_cache=cache_stats,complete_cache_input=cache_input,schema="heptatorch.public53-highrank-half-bound-leaf.complete-profile-inverse.v1",source_relation=pin(relraw),before_profile=pr.decode(),after_profile=npr.decode(),before_manifest=mb.decode(),after_manifest=nm.decode(),before_unit=(a.package/UP).read_text(),after_unit=nu.decode(),retained_4525_ABIs_and_bodies=retained,parent_all113=parent_rows,candidate_all113=newrows,old64_source_report=oldsummary,new64_source_report=summary,all_original14_limits=B.LIMITS,changed_file_roles=["PROFILE.json",RP,UP,mp],all109_other_files_equal=all(parent_rows[n]["content"]==newrows[n]["content"]for n in oldroles if n not in changes))
    proofrow=save(a.output/"COMPLETE_PACKAGE_INVERSES.json",enc(proof))
    report=dict(aggregate_parse_cache=cache_stats,complete_cache_input=cache_input,status="PASS_COMPLETE4526_AND_ALL64_ORIGINAL_SOURCE_GATES",parent_profile=pin(pr),profile=pin(npr),runtime=pin(nr),unit=pin(nu),source_counts=NP["source_counts"],original14=B.LIMITS,old64=oldsummary,new64=summary,package_inverse=proofrow,source_VM_executed=False,native_executed=False,Torch_executed=False,new_declaration_qualification=False,whole_Owner_qualification=False,full_SOURCE_admission=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,limits=dict(CPU=10,wall=15,AS=268435456,nice=19))
    need(report["CPU_seconds"]<=10 and report["wall_seconds"]<=15,"original source budget")
    rr=save(a.output/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rr["content"],profile=report["profile"],runtime=report["runtime"],counts=report["source_counts"],CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"])),flush=True)
if __name__=="__main__":main()
