#!/usr/bin/env python3
"""Construct a fixed lowprecision Adam candidate from the complete 8b83 source package.
This runs only original source parsing and SSA checks. It grants no numerical,
native, Owner, full SOURCE, or aggregate resource qualification.
"""
import argparse,copy,hashlib,json,os,re,resource,signal,stat,time,types,zlib
from pathlib import Path,PurePosixPath
PARENT_PROFILE=(129472,"6bcb9635dfc935c44239150c7507d83093bc7f72d0c28a94ad22ff33a8dd3b1b")
PARENT_RUNTIME=(15869210,"8b83e0a19c9142758dd3c590645e15e236c5a51871d4c4f2c91490d99e41e6fd")
PATCH=(484144,"d18d56bd00c4127f0f7b7e64105fc84ab0fbd98cab597eed6d0e9cfc478d10c8")
FIXED={
 "ORIGINAL_SOURCE_VM.py":(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
 "PREPARE_METADATA_CACHE.v2.py":(14212,"04975914cdf7c81a70add5de3073a7ea48ecd352a8fcc4bc1a16c7490f746c93")}
BUILDER=(18797,"6b9d620b5dae4ee5b7ba175018ed5086738dd3d0ee95c063b7e731033e885251")
NAME="current4581-adam-lowprecision-inline-nan-boundaries-v7"
COUNT_KEYS=("functions","blocks","instructions","units_planned")
ALLOWED_PROFILE={"name","source_counts","files","source_derivation"}
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def same(b,p):
    if isinstance(p,dict):p=(p["bytes"],p["sha256"])
    return(len(b),hashlib.sha256(b).hexdigest())==tuple(p)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def compact(v):return(json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def nine(s):return{k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def relative(root,name):
    p=PurePosixPath(name)
    need(not p.is_absolute()and str(p)==name and ".."not in p.parts and "\\"not in name,"safe relative role")
    r=root
    for part in p.parts:
        r/=part;need(not r.is_symlink(),"no symlink in role")
    return r
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only write");f.flush()
    need(p.read_bytes()==b,"whole write close readback")
def rewrite(raw,pairs,B):
    first=re.match(rb"hia-asm.v1 hepta.hia.program.v8 "+B.NAME+rb"\n",raw)
    need(first is not None,"complete runtime envelope");at=first.end()
    need(not raw[at:].startswith(b"exports("),"aggregate has no exports")
    out=[raw[:at]];seen=set();positions=[]
    while at<len(raw):
        m=B.HEADER.match(raw,at);need(m is not None,"whole declaration boundary")
        name=m[1].decode();need(m[5]!=b"external()","aggregate contains only definitions")
        mark=raw.find(b"\nend\n",m.end());need(mark>=0,"complete declared body")
        end=mark+5;body=raw[at:end]
        if name in pairs:
            before,after=pairs[name];need(name not in seen and body==before,"exact whole target once")
            out.append(after);seen.add(name);positions.append({"name":name,"offset":at,"before":pin(before),"after":pin(after)})
        else:out.append(body)
        at=end
    need(seen==set(pairs),"all complete requested bodies")
    return b"".join(out),positions
def source_edits(raw,edits,reverse=False):
    result=raw
    for e in(reversed(edits)if reverse else edits):
        before=e["after"if reverse else"before"].encode()
        after=e["before"if reverse else"after"].encode()
        at=e["offset"]
        need(type(at)is int and 0<=at<=len(result)and result[at:at+len(before)]==before,"exact full-source edit segment")
        result=result[:at]+after+result[at+len(before):]
    return result
def reachable(f):
    reached=set();todo=[f["entry"]]
    while todo:
        label=todo.pop()
        if label in reached:continue
        reached.add(label);code=f["blocks"][label]["code"];need(bool(code),"nonempty block")
        term=code[-1]
        need(term[0]in("jump","branch","ret"),"terminal opcode")
        need(all(i[0]not in("jump","branch","ret")for i in code[:-1]),"terminal is last")
        if term[0]=="jump":todo.append(term[1])
        elif term[0]=="branch":todo.extend((term[2],term[4]))
    need(reached==set(f["blocks"]),"all complete blocks reachable")
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in("package","frozen","output"):ap.add_argument("--"+n,type=Path,required=True)
    a=ap.parse_args();parent=a.package.resolve(strict=True);frozen=a.frozen.resolve(strict=True);out=a.output.resolve()
    need(not out.exists(),"new source identity")
    need(out!=parent and parent not in out.parents and out not in parent.parents,"output separate from parent")
    resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648))
    os.nice(max(0,19-os.nice(0)))
    def expired(*unused):raise TimeoutError("original90-second source component")
    signal.signal(signal.SIGALRM,expired);signal.alarm(90)
    started,cpu=time.monotonic(),time.process_time();out.mkdir(parents=True,exist_ok=False);watched={}
    report={"schema":"heptatorch.adam-lowprecision.complete113-source.v7","status":"FAIL",
      "native_executed":False,"source_VM_executed":False,"Torch_executed":False,
      "numerical_qualified":False,"full_SOURCE_admission":False,"Core_gate_grant_issued":False,
      "native_qualification":None,"aggregate_cgroup_qualification":False,
      "limits":{"CPU_seconds":60,"wall_seconds":90,"AS_bytes":2147483648,"nice":19}}
    def read(p,w=None):
        p=Path(p);need(not any(q.is_symlink()for q in(p,*p.parents)),"ordinary input path")
        with p.open("rb")as f:
            st=nine(os.fstat(f.fileno()));need(stat.S_ISREG(st["st_mode"]),"regular file")
            b=f.read();end=nine(os.fstat(f.fileno()))
        need(st==end==nine(p.stat())and len(b)==st["st_size"],"same whole input entity")
        if w is not None:need(same(b,w),"fixed whole input "+str(p))
        row={"content":pin(b),"physical":st}
        if str(p)in watched:need(watched[str(p)]==row,"stable reread")
        else:watched[str(p)]=row
        return b
    def module(path,name,w):
        raw=read(path,w);m=types.ModuleType(name);m.__file__=str(path)
        exec(compile(raw,str(path),"exec"),m.__dict__);return m
    try:
        generator=read(Path(__file__).resolve())
        patch_raw=read(frozen/"PATCH.json",PATCH);D=json.loads(patch_raw)
        need(D["schema"]=="heptatorch.adam-lowprecision.prepared-complete-patch.v7","fixed patch schema")
        pr=read(parent/"PROFILE.json",PARENT_PROFILE);P=json.loads(pr)
        need(P["source_origin_index"]is None and P["expected_native_sha256"]is None and P["runtime_qualified"]is False and P["full_pytorch_rewrite_complete"]is False,"isolated source-only parent")
        old_counts=D["basis"]["source_counts"];new_counts=D["candidate"]["source_counts"]
        need(P["source_counts"]==old_counts=={"functions":4540,"blocks":44506,"instructions":210363,"units_planned":64},"fixed whole parent population")
        need(new_counts=={"functions":4581,"blocks":44685,"instructions":211173,"units_planned":64},"fixed whole candidate population")
        roles=dict(P["files"])
        for role in("builder","stack_inspector"):
            v=P[role];need(v["path"]not in roles,"distinct original tool role");roles[v["path"]]=v
        names=set(roles)|{"PROFILE.json"}
        need(len(roles)==112 and len(names)==113,"complete113 role count")
        need({str(p.relative_to(parent))for p in parent.rglob("*")if p.is_file()}==names,"whole exact113 input")
        original={n:read(relative(parent,n),roles[n])for n in sorted(roles)};original["PROFILE.json"]=pr
        B=module(parent/P["builder"]["path"],"fixed_original_builder",BUILDER)
        V=module(frozen/"ORIGINAL_SOURCE_VM.py","fixed_source_parser",FIXED["ORIGINAL_SOURCE_VM.py"])
        S=module(frozen/"PREPARE_METADATA_CACHE.v2.py","fixed_original_SSA",FIXED["PREPARE_METADATA_CACHE.v2.py"])
        need(B.LIMITS==P["original14_limits"]==D["basis"]["original14_limits"]and len(B.LIMITS)==14,"all original14 caps")
        mr=P["source_manifest"];M=json.loads(original[mr]);mp=relative(parent,mr)
        def oldbind(p,sha=None):
            raw=read(p)
            if sha is not None:need(pin(raw)["sha256"]==sha,"complete parent source SHA")
            return raw
        runtime,units,old_summary=B.check_sources(M,mp.parent,oldbind)
        need(same(runtime,PARENT_RUNTIME)and same(runtime,D["basis"]["runtime"]),"whole fixed parent runtime")
        need({k:old_summary[k]for k in COUNT_KEYS}==old_counts,"original full64 parent source gate")
        old_defs=B.parse_source(runtime)["definitions"]
        pairs={n:(v["before"].encode(),v["after"].encode())for n,v in D["replacements"].items()}
        additions={n:v.encode()for n,v in D["additions"].items()}
        need(len(pairs)==10 and len(additions)==41 and not(set(additions)&set(old_defs)),"complete candidate function inventory")
        owners={}
        for e,b,p in units:
            if e["name"]not in B.SUPPORT:
                for n in p["definitions"]:
                    need(n not in owners,"unique old owner");owners[n]=e["name"]
        need(set(owners)==set(old_defs),"complete parent core ownership")
        parsed=[]
        for n,(before,after)in pairs.items():
            need(old_defs[n]==before and owners[n]+".hepta"==D["replacements"][n]["unit"],"whole original body and owner")
            need(before.split(b"\n",1)[0]==after.split(b"\n",1)[0],"original ABI and effects unchanged")
            oldf=S.check_ssa(V,before.decode());newf=S.check_ssa(V,after.decode());reachable(newf)
            need(oldf["params"]==newf["params"]and oldf["returns"]==newf["returns"],"complete original public ABI")
            parsed.append({"name":n,"before":pin(before),"after":pin(after),"new_blocks":len(newf["blocks"]),"new_SSA_and_reachability":True})
        for n,body in additions.items():
            f=S.check_ssa(V,body.decode());need(f["name"]==n,"addition header name");reachable(f)
            parsed.append({"name":n,"before":None,"after":pin(body),"new_blocks":len(f["blocks"]),"new_SSA_and_reachability":True})
        nr_base,rpositions=rewrite(runtime,pairs,B);addition_raw=b"".join(additions.values());nr=nr_base+addition_raw
        need(nr.endswith(addition_raw),"exact complete additions suffix")
        inverse,_=rewrite(nr[:-len(addition_raw)],{n:(v,u)for n,(u,v)in pairs.items()},B)
        need(inverse==runtime,"complete aggregate forward and inverse")
        new_defs=B.parse_source(nr)["definitions"]
        need(set(new_defs)==set(old_defs)|set(additions),"whole candidate population")
        function_rows=[]
        for n,body in old_defs.items():
            expected=pairs[n][1]if n in pairs else body
            need(new_defs[n]==expected,"every old complete body expected")
            need(body.split(b"\n",1)[0]==new_defs[n].split(b"\n",1)[0],"all4540 old ABI headers exact")
            function_rows.append({"name":n,"old_owner":owners[n],"before":pin(body),"after":pin(new_defs[n]),"changed":n in pairs})
        for n,body in additions.items():need(new_defs[n]==body,"every complete added body")
        aggregate=B.parse_source(nr)
        need({k:aggregate[k]for k in("functions","blocks","instructions")}=={k:new_counts[k]for k in("functions","blocks","instructions")},"exact candidate aggregate counts")
        package=out/"package";package.mkdir();updated=dict(original);prefix=PurePosixPath(mr).parent
        rr=str(prefix/PurePosixPath(M["runtime"]["path"]));updated[rr]=nr
        NM=copy.deepcopy(M);NM["name"]=NAME
        NM["runtime"].update(sha256=pin(nr)["sha256"],**{k:new_counts[k]for k in("functions","blocks","instructions")})
        unit_specs={x["unit"]:x for x in D["complete_units"]};need(len(unit_specs)==3,"fixed three units")
        touched=set();unit_rows=[]
        for i,(e,b,p)in enumerate(units):
            filename=PurePosixPath(e["path"]).name;U=unit_specs.get(filename);nb=b
            if U is not None:
                need(same(b,U["before"]),"exact parent unit")
                nb=source_edits(b,U["edits"]);need(same(nb,U["after"]),"exact candidate full unit")
                need(source_edits(nb,U["edits"],True)==b,"complete full-unit inverse");touched.add(filename)
            path=str(prefix/PurePosixPath(e["path"]));updated[path]=nb;NM["units"][i]["sha256"]=pin(nb)["sha256"]
            unit_rows.append({"name":e["name"],"path":path,"before":pin(b),"after":pin(nb),"changed":b!=nb,"whole_inverse_exact":True})
        need(touched==set(unit_specs)and sum(x["changed"]for x in unit_rows)==3,"only exact three complete units")
        nmr=enc(NM);updated[mr]=nmr
        for n,b in updated.items():
            if n!="PROFILE.json":put(relative(package,n),b)
        def newbind(p,sha=None):
            raw=p.read_bytes()
            if sha is not None:need(pin(raw)["sha256"]==sha,"complete candidate source SHA")
            return raw
        checked,new_units,new_summary=B.check_sources(NM,relative(package,mr).parent,newbind)
        need(checked==nr and {k:new_summary[k]for k in COUNT_KEYS}==new_counts,"original full64 candidate source and acyclic module gate")
        new_owners={};declaration_rows=[]
        moved=set(D["relocated_definitions"]);need(moved=={"owned_adam_initialize","owned_amsgrad_initialize4","adam_scalar66_element"},"exact three relocated wrappers")
        for (oe,ob,op),(ne,nb,np)in zip(units,new_units):
            need(oe["name"]==ne["name"],"same complete64 order")
            if oe["name"]not in B.SUPPORT:
                for n in np["definitions"]:
                    need(n not in new_owners,"unique candidate owner");new_owners[n]=oe["name"]
            old_owned=set(op["definitions"]);new_owned=set(np["definitions"])
            for n in old_owned&new_owned:
                need(op["signatures"][n]==np["signatures"][n],"every retained local ABI exact")
                if n not in pairs:need(op["definitions"][n]==np["definitions"][n]and op["calls"][n]==np["calls"][n],"every retained unmodified body and calls exact")
            if oe["name"]+".hepta"not in unit_specs:need(ob==nb,"all other61 complete units exact")
            declaration_rows.append({"unit":oe["name"],"before_imports":sorted(op["imports"]),"after_imports":sorted(np["imports"]),"before_exports":op["exports"],"after_exports":np["exports"],"before_calls":{n:sorted(v)for n,v in op["calls"].items()},"after_calls":{n:sorted(v)for n,v in np["calls"].items()}})
        need(set(new_owners)==set(new_defs),"complete new global owners")
        for n,old_owner in owners.items():
            want="scan3920v1_26"if n in moved else old_owner
            need(new_owners[n]==want,"only three exact provider relocations")
        need(all(new_owners[n]=="scan3920v1_26"for n in additions),"all41 helper owners")
        for n,(before,after)in pairs.items():put(out/"before"/(n+".hepta"),before);put(out/"after"/(n+".hepta"),after)
        for n,body in additions.items():put(out/"added"/(n+".hepta"),body)
        for row in unit_rows:
            if row["changed"]:put(out/"before"/(row["name"]+".hepta"),original[row["path"]]);put(out/"after"/(row["name"]+".hepta"),updated[row["path"]])
        proof={"schema":"heptatorch.adam-lowprecision.complete-source-inverse.v7","generator":pin(generator),"patch":pin(patch_raw),"parent_profile":pin(pr),"parent_runtime":pin(runtime),"candidate_runtime":pin(nr),"complete_patch":D,"runtime_positions":rpositions,"all4540_original_function_rows":function_rows,"all64_unit_rows":unit_rows,"all64_declaration_rows":declaration_rows,"manifest":{"before_text":original[mr].decode(),"after_text":nmr.decode(),"before":pin(original[mr]),"after":pin(nmr)},"old_summary":old_summary,"new_summary":new_summary,"original14_limits":B.LIMITS,"original_SSA_checks":parsed,"whole_runtime_inverse":True,"whole64_inverse":True,"all4530_other_bodies_unchanged":True,"all61_other_units_unchanged":True,"original_ABIs_unchanged":True,"three_provider_relocations":sorted(moved),"new_functions":41,"new_blocks":179,"new_operations":810,"numerical_qualified":False,"native_qualification":None,"full_SOURCE_admission":False}
        proofraw=compact(proof);packed=zlib.compress(proofraw,9);put(out/"COMPLETE_SOURCE_RELATION.json.zlib",packed);pp={"compressed":pin(packed),"decoded":pin(proofraw)}
        NP=copy.deepcopy(P);NP.update(name=NAME,source_counts=new_counts);NP["files"]={n:pin(updated[n])for n in P["files"]}
        NP["source_derivation"]={"schema":"heptatorch.adam-lowprecision.inline-source.v7","parent_profile":pin(pr),"parent_runtime":pin(runtime),"parent_source_derivation":P["source_derivation"],"generator":pin(generator),"patch":pin(patch_raw),"complete_source_relation":pp,"changed_functions":sorted(pairs),"added_functions":sorted(additions),"changed_units":sorted(unit_specs),"relocated_definitions":sorted(moved),"all4530_other_function_bodies_unchanged":True,"all61_other_units_unchanged":True,"all_original_ABI_headers_unchanged":True,"all_original14_limits_unchanged":True,"frontend_modified":False,"new_lowprecision_rank_scope":[0,4],"scalar_step_dtype":"F32","moment_dtype_matches_parameter":True,"numerical_qualified":False,"open_verification":D["open_verification"],"native_qualification":None,"parent_native_qualification_inherited":False,"full_SOURCE_admission":False,"Core_gate_grant_issued":False}
        npr=enc(NP);updated["PROFILE.json"]=npr;put(package/"PROFILE.json",npr)
        need(compact({k:v for k,v in P.items()if k not in ALLOWED_PROFILE})==compact({k:v for k,v in NP.items()if k not in ALLOWED_PROFILE}),"all other profile fields type-sensitive exact")
        profile_inverse=enc({"before_text":pr.decode(),"after_text":npr.decode(),"before":pin(pr),"after":pin(npr),"allowed_fields":sorted(ALLOWED_PROFILE),"all_other_top_level_values_exact":True});put(out/"COMPLETE_PROFILE_INVERSE.json",profile_inverse)
        changed={n for n in names if updated[n]!=original[n]};unit_changed={x["path"]for x in unit_rows if x["changed"]}
        need(changed=={rr,mr,"PROFILE.json"}|unit_changed and len(changed)==6,"only six complete package members changed")
        inventory=[]
        for n in sorted(names):
            b=relative(package,n).read_bytes();need(b==updated[n],"every output whole reread")
            inventory.append({"path":n,"before":pin(original[n]),"after":pin(b),"changed":n in changed})
        need({str(p.relative_to(package))for p in package.rglob("*")if p.is_file()}==names,"complete113 candidate")
        for p,w in list(watched.items()):need(pin(read(Path(p)))==w["content"],"all fixed inputs whole reread")
        need(time.monotonic()-started<90 and time.process_time()-cpu<=60,"original actual source component bounds")
        report.update(status="PASS_PREPARED_HIA_COMPLETE113_ORIGINAL64_SOURCE_ONLY",candidate_package=str(package),candidate_profile=pin(npr),candidate_runtime=pin(nr),source_counts=new_counts,complete_source_relation=pp,complete_profile_inverse=pin(profile_inverse),all113_files=inventory,inputs=watched,changed_files=sorted(changed),original14_limits=B.LIMITS,old_original_builder_summary=old_summary,new_original_builder_summary=new_summary,open_verification=D["open_verification"],all_original_inputs_unchanged=True)
    except BaseException as e:report.update(status="FAIL",error_type=type(e).__name__,error=str(e));raise
    finally:
        signal.alarm(0);report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-started,observed_RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),observed_RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)),observed_nice=os.nice(0))
        put(out/"REPORT.json",enc(report))
    print(json.dumps({k:report[k]for k in("status","candidate_package","candidate_runtime","candidate_profile","source_counts","CPU_seconds","wall_seconds")}),flush=True)
if __name__=="__main__":main()
