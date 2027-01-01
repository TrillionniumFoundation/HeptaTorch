#!/usr/bin/env python3
"""Independent read-only admission of a completed package, not its failed constructor."""
import argparse,hashlib,json,os,resource,signal,stat,time,types
from pathlib import Path,PurePosixPath
RP="source82/tools/current_runtime/source/runtime.hepta"
UP="source82/tools/current_runtime/source/units/scan3920v1_24.hepta"
def need(x,m):
    if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(b)).encode()+b"\0"+b).hexdigest())
def enc(x):return(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def unique(pairs):
    out={}
    for k,v in pairs:need(k not in out,"duplicate JSON key");out[k]=v
    return out
def dec(b):return json.loads(b,object_pairs_hook=unique)
def physical(p):
    s=p.lstat();need(stat.S_ISREG(s.st_mode)and not p.is_symlink(),"regular source entity")
    return{k:getattr(s,"st_"+k)for k in("dev","ino","size","mtime_ns","ctime_ns","mode","nlink")}
def read(p,w=None):
    before=physical(p);b=p.read_bytes();need(physical(p)==before,"stable whole read");h=pin(b)
    if w:
        for k in("bytes","sha256","git_blob_sha"):
            if k in w:need(h[k]==w[k],"whole identity "+str(p)+" "+k)
    return b,dict(content=h,physical=before)
def save(p,b):
    with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,"whole output readback");return pin(b)
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for k in("package","source-preparation","constructor-terminal","constructor-proof","output"):ap.add_argument("--"+k,type=Path,required=True)
    a=ap.parse_args();resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15);os.nice(max(0,19-os.nice(0)))
    started=time.monotonic();cpu=time.process_time();a.output.mkdir(parents=True,exist_ok=False)
    pr,prow=read(a.package/"PROFILE.json",dict(bytes=94435,sha256="e34eeb63596169a7c49cf62c4980d097485a3e6c7c90415335a63b19f4f2e8f2"));P=dec(pr)
    need(enc(P["source_counts"])==enc(dict(functions=4540,blocks=44565,instructions=210296,units_planned=64)),"exact source population")
    need(P["expected_native_sha256"]is None,"no inherited native image")
    roles=dict(P["files"])
    for key in("builder","stack_inspector"):
        row=P[key];need(row["path"]not in roles,"distinct source role");roles[row["path"]]={k:row[k]for k in("bytes","sha256")}
    need(len(roles)==112,"whole112 nonprofile roles")
    actual={p.relative_to(a.package).as_posix()for p in a.package.rglob("*")if p.is_file()or p.is_symlink()}
    need(actual==set(roles)|{"PROFILE.json"},"exact113 physical population")
    rows={"PROFILE.json":prow}
    for name,w in sorted(roles.items()):
        p=PurePosixPath(name);need(not p.is_absolute()and str(p)==name and".."not in p.parts,"normalized role")
        for i in range(1,len(p.parts)+1):need(not(a.package/Path(*p.parts[:i])).is_symlink(),"no symlink traversal")
        _,rows[name]=read(a.package/name,w)
    br,brow=read(a.package/P["builder"]["path"],dict(git_blob_sha="bd9ff2bc0dc08fbf8a82267e4e6fa92b4c48b376"))
    B=types.ModuleType("unchanged_original_builder");B.__file__=str(a.package/P["builder"]["path"]);exec(compile(br,B.__file__,"exec"),B.__dict__)
    need(enc(B.LIMITS)==enc(P["original14_limits"])and len(B.LIMITS)==14,"exact original14 limits")
    def bind(p,sha=None):
        name=p.relative_to(a.package).as_posix();raw,row=read(p,roles[name]);need(row==rows[name],"same source entity at original gate")
        if sha:need(row["content"]["sha256"]==sha,"original manifest digest")
        return raw
    mb=bind(a.package/P["source_manifest"]);M=dec(mb)
    runtime,units,summary=B.check_sources(M,a.package/"source82/tools/current_runtime/source",bind)
    need(pin(runtime)==dict(bytes=15869839,sha256="3625a03be0d08625fca7ada37424ba972606e3f1ed75e9d31353c97510823547",git_blob_sha="9e79041d9cd1ed498e3179595a1304d3a55246bd"),"exact new runtime")
    need(len(units)==64 and summary["complete_core_bodies_matched"]==4540,"all4540 full bodies and64 units")
    for k in("functions","blocks","instructions","units_planned"):need(type(summary[k])is int and summary[k]==P["source_counts"][k],"original gate count "+k)
    sr,srow=read(a.source_preparation/"REPORT.json",dict(git_blob_sha="43fa05f90225e502cab3f247c681160ba886e1a3"));S=dec(sr)
    relation_raw,rrow=read(a.source_preparation/"COMPLETE_SOURCE_RELATION.json",S["files"]["COMPLETE_SOURCE_RELATION.json"]);relation=dec(relation_raw)
    need(relation["changed_functions"]==["r57_sgd_lowp_loop_v5"]and relation["added_functions"]==[],"single existing function")
    inverse=runtime.decode()
    for edit in reversed(relation["complete_runtime_edits"]):
        off=edit["offset"];before=edit["before"];after=edit["after"];need(inverse[off:off+len(after)]==after,"exact inverse span");inverse=inverse[:off]+before+inverse[off+len(after):]
    need(pin(inverse.encode())["sha256"]=="502e99cd1a3ae0675d701e2a5adf21e74aba6fd5ce69b6e5201c1307ed91da5b","whole inverse to frozen502")
    terminal,trow=read(a.constructor_terminal,dict(git_blob_sha="7681dfb14235598ff6f43a5475fc38510e5428ed"));T=dec(terminal)
    proof,proofrow=read(a.constructor_proof);Q=dec(proof)
    need(Q["after_profile"].encode()==pr and Q["after_manifest"].encode()==mb and Q["after_unit"].encode()==bind(a.package/UP),"completed constructor proof has exact new files")
    oldunit=B.parse_source(Q["before_unit"].encode(),unit=True);newunit=next(u for e,r,u in units if e["name"]=="scan3920v1_24")
    need(oldunit["signatures"]==newunit["signatures"]and oldunit["imports"]==newunit["imports"]and oldunit["exports"]==newunit["exports"],"all exact imports exports signatures")
    different=[n for n in oldunit["definitions"]if oldunit["definitions"][n]!=newunit["definitions"][n]]
    need(different==["r57_sgd_lowp_loop_v5"]and len(oldunit["definitions"])==len(newunit["definitions"])==111,"exact111 bodies one change")
    need(Q["all109_other_files_equal"]is True,"completed unchanged file relation")
    for name,row in rows.items():need(read(a.package/name,row["content"])[1]==row,"all113 final whole read")
    for p,row in((a.source_preparation/"REPORT.json",srow),(a.source_preparation/"COMPLETE_SOURCE_RELATION.json",rrow),(a.constructor_terminal,trow),(a.constructor_proof,proofrow)):need(read(p,row["content"])[1]==row,"all fixed evidence final read")
    report=dict(status="PASS_INDEPENDENT_READONLY_COMPLETE4540_64_SOURCE_COMPONENT_ONLY",source_counts=P["source_counts"],all_original14=B.LIMITS,original_gate_summary=summary,whole113=rows,source_preparation=srow,source_relation=rrow,constructor_terminal=trow,constructor_proof=proofrow,old_constructor_atomic_resource_PASS=False,old_constructor_failure_preserved=True,whole_unit_import_export_ABI_equal=True,only_changed_function=different,source_VM_executed=False,native_executed=False,Torch_executed=False,whole_Owner_qualification=False,new_declaration_qualification=False,full_SOURCE_admission=False,Core_gate_grant_issued=False,aggregate_cgroup_observed=False,CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-started,limits=dict(CPU=10,wall=15,AS=268435456,nice=19))
    need(report["CPU_seconds"]<=10 and report["wall_seconds"]<=15,"original read-only component budget")
    h=save(a.output/"REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=h,CPU_seconds=report["CPU_seconds"],wall_seconds=report["wall_seconds"])),flush=True)
if __name__=="__main__":main()
