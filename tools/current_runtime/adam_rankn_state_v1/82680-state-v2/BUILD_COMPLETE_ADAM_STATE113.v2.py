#!/usr/bin/env python3
"""Compose only three Adam state bodies into fixed88f4 complete113; no native/VM arithmetic."""
import argparse,copy,hashlib,json,os,re,resource,signal,stat,time,types,zlib
from pathlib import Path,PurePosixPath
ROOT=Path("/workspace/library-files/heptatorch-execution-cp175")
PARENT_PROFILE=(107174,"378cee32b8536f1b519912b9fa0982aa7958dee7a55e96fa2507cfcebc7c97c0")
PARENT_RUNTIME=(15863089,"88f4da161e3c179e31072d55d199d7c8fec517155cd20f66a85f43c6b8a0ba81")
PATCH=(6083,"792527f49fcd32f120ed96ab062f1c6c30fd3a00603d6a5b6648f03a88115766")
BASIS={"builder":(18797,"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"),"vm":(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),"ssa":(14212,"04975914cdf7c81a70add5de3073a7ea48ecd352a8fcc4bc1a16c7490f746c93")}
NAME="current4540-adam-rankn-public-state-v2"
OWNER="scan3920v1_26"
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def same(b,p):return(len(b),hashlib.sha256(b).hexdigest())==tuple(p)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def compact(v):return(json.dumps(v,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def nine(s):return{k:getattr(s,k)for k in("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def relative(root,name):
    p=PurePosixPath(name);need(not p.is_absolute()and str(p)==name and ".."not in p.parts and "\\"not in name,"safe relative role")
    r=root
    for part in p.parts:r/=part;need(not r.is_symlink(),"no symlink in role")
    return r
def put(p,b):
    p.parent.mkdir(parents=True,exist_ok=True)
    with p.open("xb")as f:need(f.write(b)==len(b),"whole create-only write");f.flush()
    need(p.read_bytes()==b,"whole write close readback")
def rewrite(raw,pairs,B):
    first=re.match(rb"hia-asm.v1 hepta.hia.program.v8 "+B.NAME+rb"\n",raw);need(first is not None,"complete source envelope");at=first.end()
    if raw[at:at+8]==b"exports(":end=raw.find(b")\n",at);need(end>=0,"exports end");at=end+2
    out=[raw[:at]];seen=set();rows=[]
    while at<len(raw):
        m=B.HEADER.match(raw,at);need(m is not None,"whole declaration boundary");name=m[1].decode()
        end=m.end()if m[5]==b"external()"else raw.find(b"\nend\n",m.end())+5
        need(end>at and end<=len(raw),"complete declared body");body=raw[at:end]
        if name in pairs:
            before,after=pairs[name];need(name not in seen and body==before,"exact whole target once");out.append(after);seen.add(name);rows.append(dict(name=name,offset=at,before=pin(before),after=pin(after)))
        else:out.append(body)
        at=end
    need(seen==set(pairs),"all complete requested bodies");return b"".join(out),rows
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    for n in("package","output"):ap.add_argument("--"+n,type=Path,required=True)
    a=ap.parse_args();parent=a.package.resolve(strict=True);out=a.output.resolve();out.mkdir(parents=True,exist_ok=False)
    resource.setrlimit(resource.RLIMIT_CPU,(60,60));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));os.nice(max(0,19-os.nice(0)))
    def expired(*unused):raise TimeoutError("original90-second source component")
    signal.signal(signal.SIGALRM,expired);signal.alarm(90);start,cpu=time.monotonic(),time.process_time();watched={}
    report=dict(schema="heptatorch.adam-rankn.complete113-source.v1",status="FAIL",native_executed=False,source_VM_executed=False,Torch_executed=False,frontend_modified=False,full_SOURCE_admission=False,Core_gate_grant_issued=False,native_qualification=None,aggregate_cgroup_qualification=False,limits=dict(CPU_seconds=60,wall_seconds=90,AS_bytes=2147483648,nice=19))
    def read(p,w=None):
        p=Path(p);need(not any(q.is_symlink()for q in(p,*p.parents)),"ordinary input path")
        with p.open("rb")as f:
            st=nine(os.fstat(f.fileno()));need(stat.S_ISREG(st["st_mode"]),"regular file");b=f.read();end=nine(os.fstat(f.fileno()))
        need(st==end==nine(p.stat())and len(b)==st["st_size"],"same whole input entity")
        if w is not None:need(same(b,w),"fixed whole input "+str(p))
        row=dict(content=pin(b),physical=st)
        if str(p)in watched:need(watched[str(p)]==row,"stable reread")
        else:watched[str(p)]=row
        return b
    def module(path,name,w):
        b=read(path,w);m=types.ModuleType(name);m.__file__=str(path);exec(compile(b,str(path),"exec"),m.__dict__);return m
    try:
        generator=read(Path(__file__).resolve());pr=read(parent/"PROFILE.json",PARENT_PROFILE);P=json.loads(pr)
        need(P["source_origin_index"]is None and P["expected_native_sha256"]is None and P["runtime_qualified"]is False and P["full_pytorch_rewrite_complete"]is False,"isolated source-only parent")
        counts=dict(functions=4540,blocks=44496,instructions=210296,units_planned=64);need(P["source_counts"]==counts,"fixed parent population")
        roles=dict(P["files"])
        for role in("builder","stack_inspector"):
            v=P[role];need(v["path"]not in roles,"distinct original tool role");roles[v["path"]]=v
        names=set(roles)|{"PROFILE.json"};need(len(roles)==112 and len(names)==113 and {str(p.relative_to(parent))for p in parent.rglob("*")if p.is_file()}==names,"whole exact113 input")
        original={n:read(relative(parent,n),(roles[n]["bytes"],roles[n]["sha256"]))for n in sorted(roles)};original["PROFILE.json"]=pr
        B=module(parent/P["builder"]["path"],"original_builder",BASIS["builder"])
        V=module(ROOT/"ci-pure-frozen-v1/ORIGINAL_SOURCE_VM.py","original_VM_parser",BASIS["vm"])
        S=module(ROOT/"precision/metadata-address-cache-v1/PREPARE_METADATA_CACHE.v2.py","original_SSA_checker",BASIS["ssa"])
        D=module(Path(__file__).with_name("ADAM_RANKN_HIA_PATCH.v2.py"),"fixed_Adam_patch",PATCH)
        need(B.LIMITS==P["original14_limits"]and len(B.LIMITS)==14,"all original14 caps")
        mr=P["source_manifest"];M=json.loads(original[mr]);mp=relative(parent,mr)
        def bind(p,sha=None):
            b=read(p)
            if sha is not None:need(pin(b)["sha256"]==sha,"complete original source SHA")
            return b
        runtime,units,old_summary=B.check_sources(M,mp.parent,bind)
        need(same(runtime,PARENT_RUNTIME)and {k:old_summary[k]for k in counts}==counts,"original full64 parent gate")
        old_defs=B.parse_source(runtime)["definitions"];need(len(old_defs)==4540,"complete4540 parent definitions")
        old={n:old_defs[n]for n in D.TARGETS};new,hunks=D.derive(old);pairs={n:(old[n],new[n])for n in old}
        helper=old_defs[D.CALLEE];helper_header=helper.split(b"\n",1)[0];need(helper_header.endswith(b" entry(start)"),"fixed original shape helper header")
        declaration=helper_header[:-len(b" entry(start)")]+b" external()\n"
        need(declaration==b"fn ranknmmad3128_shape_equal(start_s:mutbuf,start_a:u64,start_b:u64) -> (u64) effects(read,write,trap) external()\n","exact new imported ABI")
        resolver=old_defs[D.RESOLVER];resolver_header=resolver.split(b"\n",1)[0]
        resolver_declaration=resolver_header[:resolver_header.rindex(b" entry(")]+b" external()\n"
        need(resolver_declaration==b"fn rankn_previous_public_node(v0:mutbuf,v1:u64) -> (u64) effects(read,write,trap) external()\n","complete original public resolver ABI")
        declaration+=resolver_declaration
        owners={}
        for e,b,p in units:
            if e["name"]not in B.SUPPORT:
                for n in p["definitions"]:need(n not in owners,"unique original owner");owners[n]=e["name"]
        need(set(owners)==set(old_defs)and {owners[n]for n in old}=={OWNER},"all three original functions in unit26")
        original_parsed={n:S.check_ssa(V,b.decode())for n,b in old.items()}
        candidate_parsed={n:S.check_ssa(V,b.decode())for n,b in new.items()}
        for n,f in candidate_parsed.items():
            seen=set();todo=[f["entry"]]
            while todo:
                label=todo.pop()
                if label in seen:continue
                seen.add(label);term=f["blocks"][label]["code"][-1]
                if term[0]=="jump":todo.append(term[1])
                elif term[0]=="branch":todo.extend((term[2],term[4]))
            need(seen==set(f["blocks"]),"no unreachable candidate blocks")
            need(f["params"]==original_parsed[n]["params"]and f["returns"]==original_parsed[n]["returns"],"whole original public ABI")
        nr,rpositions=rewrite(runtime,pairs,B);inverse,_=rewrite(nr,{n:(v,u)for n,(u,v)in pairs.items()},B);need(inverse==runtime,"whole runtime inverse")
        new_counts=dict(counts,blocks=counts["blocks"]+7,instructions=counts["instructions"]+27)
        need(nr.count(b"\nblock ")-runtime.count(b"\nblock ")==7 and nr.count(b" = ")-runtime.count(b" = ")==27,"exact seven blocks/twenty-seven operations")
        package=out/"package";package.mkdir();updated=dict(original);prefix=PurePosixPath(mr).parent
        rr=str(prefix/PurePosixPath(M["runtime"]["path"]));updated[rr]=nr
        NM=copy.deepcopy(M);NM["name"]=NAME;NM["runtime"].update(sha256=pin(nr)["sha256"],blocks=new_counts["blocks"],instructions=new_counts["instructions"])
        unit_rows=[]
        for i,(e,b,p)in enumerate(units):
            local=pairs if e["name"]==OWNER else {};nb,positions=rewrite(b,local,B);added=False
            if e["name"]==OWNER:
                need(not set(D.CALLEES)&set(p["signatures"]),"two fixed helper imports not already declared")
                marker=b"fn resolve_handle(";offset=nb.index(marker);nb=nb[:offset]+declaration+nb[offset:];added=True
            reverse=nb
            if added:need(reverse.count(declaration)==1,"unique new external");reverse=reverse.replace(declaration,b"",1)
            reverse,_=rewrite(reverse,{n:(v,u)for n,(u,v)in local.items()},B);need(reverse==b,"whole unit exact inverse")
            path=str(prefix/PurePosixPath(e["path"]));updated[path]=nb;NM["units"][i]["sha256"]=pin(nb)["sha256"]
            unit_rows.append(dict(name=e["name"],path=path,before=pin(b),after=pin(nb),positions=positions,added_shape_helper_external=added,whole_inverse_exact=True))
        nmr=enc(NM);updated[mr]=nmr
        for n,b in updated.items():
            if n!="PROFILE.json":put(relative(package,n),b)
        def newbind(p,sha=None):
            b=p.read_bytes()
            if sha is not None:need(pin(b)["sha256"]==sha,"complete candidate source SHA")
            return b
        checked,new_units,new_summary=B.check_sources(NM,relative(package,mr).parent,newbind)
        need(checked==nr and {k:new_summary[k]for k in new_counts}==new_counts,"original full64 candidate source gate")
        declaration_proof=[]
        for (oe,ob,op),(ne,nb,np)in zip(units,new_units):
            need(oe["name"]==ne["name"],"same complete64 order")
            if oe["name"]!=OWNER:need(ob==nb,"all other63 units byte-exact")
            else:
                need(op["exports"]==np["exports"]and set(op["imports"])|set(D.CALLEES)==set(np["imports"]),"only two fixed existing helper imports added")
                need(set(op["calls"])==set(np["calls"])and all(np["calls"][n]==(v|set(D.CALLEES)if n=="adam_public_state_tensor_r46_v1"else v)for n,v in op["calls"].items()),"only tensor validator gains the fixed shape and public resolver callees")
                need(set(np["signatures"])-set(op["signatures"])==set(D.CALLEES)and all(op["signatures"][n]==np["signatures"][n]for n in op["signatures"]),"all original unit26 signatures exact")
            declaration_proof.append(dict(unit=oe["name"],before_imports=sorted(op["imports"]),after_imports=sorted(np["imports"]),before_calls={n:sorted(v)for n,v in op["calls"].items()},after_calls={n:sorted(v)for n,v in np["calls"].items()},exports_unchanged=op["exports"]==np["exports"]))
        new_defs=B.parse_source(nr)["definitions"];need(set(new_defs)==set(old_defs),"same whole runtime population")
        rows=[]
        for n,b in old_defs.items():
            v=new_defs[n];need(v==(new[n]if n in new else b),"all4537 other complete bodies unchanged");need(b.split(b"\n",1)[0]==v.split(b"\n",1)[0],"all4540 whole ABI/effect headers")
            rows.append(dict(name=n,unit=owners[n],before=pin(b),after=pin(v),changed=n in new))
        for n in old:
            put(out/"before"/(n+".hepta"),old[n]);put(out/"after"/(n+".hepta"),new[n])
        put(out/"frozen"/(D.CALLEE+".hepta"),helper)
        put(out/"frozen"/(D.RESOLVER+".hepta"),resolver)
        ur=next(x["path"]for x in unit_rows if x["name"]==OWNER)
        put(out/"before"/(OWNER+".hepta"),original[ur]);put(out/"after"/(OWNER+".hepta"),updated[ur])
        proof=dict(schema="heptatorch.adam-rankn.three-state-functions.complete-source-inverse.v1",generator=pin(generator),patch=pin(read(Path(__file__).with_name("ADAM_RANKN_HIA_PATCH.v2.py"))),parent_profile=pin(pr),parent_runtime=pin(runtime),candidate_runtime=pin(nr),complete_function_relations=hunks,complete_original_shape_helper=dict(pin=pin(helper),text=helper.decode()),complete_original_public_resolver=dict(pin=pin(resolver),text=resolver.decode()),new_external_declaration=declaration.decode(),runtime_positions=rpositions,all4540_function_rows=rows,all64_unit_rows=unit_rows,all64_declaration_rows=declaration_proof,manifest=dict(before_text=original[mr].decode(),after_text=nmr.decode(),before=pin(original[mr]),after=pin(nmr)),old_summary=old_summary,new_summary=new_summary,original14_limits=B.LIMITS,whole_runtime_inverse=True,whole64_inverse=True,all4537_other_bodies_unchanged=True,all63_other_units_unchanged=True,new_functions=0,new_blocks=7,new_operations=27,changed_public_ABIs=False,native_qualification=None,full_SOURCE_admission=False)
        proofraw=compact(proof);packed=zlib.compress(proofraw,9);put(out/"COMPLETE_SOURCE_RELATION.json.zlib",packed)
        pp=dict(compressed=pin(packed),decoded=pin(proofraw))
        NP=copy.deepcopy(P);NP.update(name=NAME,source_counts=new_counts)
        NP["files"]={n:pin(updated[n])for n in P["files"]}
        NP["source_derivation"]=dict(schema="heptatorch.adam-rankn.public-state-source.v1",parent_profile=pin(pr),parent_runtime=pin(runtime),parent_source_derivation=P["source_derivation"],generator=pin(generator),patch=pin(read(Path(__file__).with_name("ADAM_RANKN_HIA_PATCH.v2.py"))),complete_source_relation=pp,changed_functions=sorted(new),changed_units=[OWNER],added_functions=0,added_blocks=7,added_operations=27,added_imports=list(D.CALLEES),all_other63_units_unchanged=True,all4537_other_function_bodies_unchanged=True,all_public_ABI_headers_unchanged=True,all_original14_limits_unchanged=True,frontend_modified=False,original_F32_dtype_constraint_preserved=True,native_qualification=None,parent_native_qualification_inherited=False,full_SOURCE_admission=False,Core_gate_grant_issued=False)
        npr=enc(NP);updated["PROFILE.json"]=npr;put(package/"PROFILE.json",npr)
        allowed={"name","source_counts","files","source_derivation"};need(compact({k:v for k,v in P.items()if k not in allowed})==compact({k:v for k,v in NP.items()if k not in allowed}),"all other profile fields type-sensitive exact")
        profile_inverse=enc(dict(before_text=pr.decode(),after_text=npr.decode(),before=pin(pr),after=pin(npr),allowed_fields=sorted(allowed),all_other_top_level_values_exact=True));put(out/"COMPLETE_PROFILE_INVERSE.json",profile_inverse)
        changed={n for n in names if updated[n]!=original[n]};need(changed=={rr,ur,mr,"PROFILE.json"},"only runtime/unit26/manifest/profile change")
        inventory=[]
        for n in sorted(names):
            b=relative(package,n).read_bytes();need(b==updated[n],"every output whole reread");inventory.append(dict(path=n,before=pin(original[n]),after=pin(b),changed=n in changed))
        need({str(p.relative_to(package))for p in package.rglob("*")if p.is_file()}==names,"complete113 candidate")
        for p,w in list(watched.items()):need(pin(read(Path(p)))==w["content"],"all original inputs whole reread")
        need(time.monotonic()-start<90 and time.process_time()-cpu<=60,"original actual source component bounds")
        report.update(status="PASS_THREE_ADAM_STATE_HIA_FULL113_AND_ORIGINAL64_SOURCE_ONLY",candidate_package=str(package),candidate_profile=pin(npr),candidate_runtime=pin(nr),source_counts=new_counts,complete_source_relation=pp,complete_profile_inverse=pin(profile_inverse),all113_files=inventory,inputs=watched,changed_functions=sorted(new),changed_files=sorted(changed),new_functions=0,new_blocks=7,new_operations=27,new_external_declaration=declaration.decode(),all_original_inputs_unchanged=True,original14_limits=B.LIMITS,old_original_builder_summary=old_summary,new_original_builder_summary=new_summary)
    except BaseException as e:report.update(status="FAIL",error_type=type(e).__name__,error=str(e));raise
    finally:
        signal.alarm(0);report.update(CPU_seconds=time.process_time()-cpu,wall_seconds=time.monotonic()-start,observed_RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),observed_RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)),observed_nice=os.nice(0));put(out/"REPORT.json",enc(report))
    print(json.dumps({k:report[k]for k in("status","candidate_package","candidate_runtime","candidate_profile","source_counts","CPU_seconds","wall_seconds")}),flush=True)
if __name__=="__main__":main()
