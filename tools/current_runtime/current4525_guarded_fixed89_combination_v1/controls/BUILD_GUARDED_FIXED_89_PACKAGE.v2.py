"""Construct fixed9f61 complete113 by replaying the89 original proven function relations.

This is a source-only component.  It executes neither the native toolchain nor
the runtime.  Original SOURCE/Core and native admission are not inherited.
"""
import argparse,collections,copy,hashlib,json,os,re,resource,stat,sys,time,types,zlib
from pathlib import Path,PurePosixPath

PARENT_PROFILE=(52455,"56110f047fb1bc7118d6bbfd755cd2d356c312f03d5b9c6b1e31bdcd06cbcefb")
PARENT_RUNTIME=(15737580,"9f61ade1f6edbd4fac6da38f5afd55889e5717d413ba7c8b16be10642077604d")
BASIS={
 "REPLAY_FIXED_89_RELATIONS.v2.py":(2429,"d9046dc9890cf6b924889c18459dc8b6403533d82ec5430831c3998547827e3b"),
 "CHECK_FIXED_89_COMPOSITION.v2.py":(3781,"792afcbc19346ba36b5cc417fb809341d7c6f8a94c2006cbf6d7f8ba60f844d6"),
 "ORIGINAL_SOURCE_VM.py":(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
 "FORWARD_TOTAL_SCALAR_CHECK.py":(12145,"ceee3c9bc0481a07e93754171b3f99074d706fe5474f0d6542c659ac908f1f5d"),
 "build.py":(18797,"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c"),
 "CHECK_TOTAL_CONSTANTS_RELATION.py":(12896,"fb6fe79bb13d6462893bab8884b9dacd9933e9edc6c9ed4159d9a34a87337868"),
 "CHECK_COMMON_TOTAL_VALUES.py":(10945,"40ede8a1b1bdd1907f6fdc52022bc4169a6b7c7f4e0e6c3999078864175d33df"),
 "FIXED_CF_RELATION.json.zlib":(497216,"0e1098deca152409408e98e6e1299e062ce70c55ac8dde8cd2c0aa1908f188b7"),
 "FIXED_CSE_RELATION.json.zlib":(788771,"2203d3f6c52f3cf6feeac33608a102291a69b7c9a7716d958d4b505929771af6")}
PROFILE_NAME="current4525-guarded-fixed89-scalar-combination-v1"

def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def same(raw,expected):return (len(raw),hashlib.sha256(raw).hexdigest())==tuple(expected)
def encoded(obj):return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def compact(obj):return (json.dumps(obj,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()
def nine(s):return {k:getattr(s,k) for k in ("st_dev","st_ino","st_mode","st_nlink","st_uid","st_gid","st_size","st_mtime_ns","st_ctime_ns")}
def relative(root,name):
    p=PurePosixPath(name);need(not p.is_absolute() and str(p)==name and ".." not in p.parts and "\\" not in name,"relative path")
    r=root
    for part in p.parts:r/=part;need(not r.is_symlink(),"no symlink in input path")
    return r

def rewrite_complete_source(raw,pairs,builder):
    """Parse the entire envelope and splice every complete changed body once."""
    first=re.match(rb"hia-asm.v1 hepta.hia.program.v8 "+builder.NAME+rb"\n",raw)
    need(first is not None,"whole source envelope");cursor=first.end();prefix_end=cursor
    if raw[cursor:cursor+8]==b"exports(":
        end=raw.find(b")\n",cursor);need(end>=0,"whole exports");cursor=end+2;prefix_end=cursor
    pieces=[raw[:prefix_end]];seen=set();rows=[]
    while cursor<len(raw):
        match=builder.HEADER.match(raw,cursor);need(match is not None,"whole declaration cursor")
        name=match[1].decode()
        if match[5]==b"external()":end=match.end()
        else:
            ending=raw.find(b"\nend\n",match.end());need(ending>=0,"complete function ending");end=ending+5
        body=raw[cursor:end]
        if name in pairs:
            before,after=pairs[name];need(name not in seen and body==before,"exact unique complete body")
            need(before.split(b"\n",1)[0]==after.split(b"\n",1)[0],"complete function ABI/effects retained")
            pieces.append(after);seen.add(name)
            rows.append({"function":name,"before":pin(before),"after":pin(after),"before_offset":cursor})
        else:pieces.append(body)
        cursor=end
    need(seen==set(pairs),"every requested body appears exactly once")
    return b"".join(pieces),rows

def main():
    a=argparse.ArgumentParser();a.add_argument("--package",type=Path,required=True)
    a.add_argument("--controls",type=Path,required=True);a.add_argument("--vm",type=Path,required=True)
    a.add_argument("--graph",type=Path,required=True);a.add_argument("--output",type=Path,required=True);x=a.parse_args()
    source=x.package.resolve(strict=True);out=x.output.resolve();out.mkdir(parents=True,exist_ok=False)
    start=time.monotonic();cpu=time.process_time();inputs={};report={
      "schema":"heptatorch.complete4525.guarded-fixed89-composition-source-component.v1","status":"CHECKING",
      "native_toolchain_executed":False,"native_runtime_executed":False,"Torch_executed":False,
      "full_SOURCE_admission":False,"Core_gate_grant_issued":False,"native_qualification":None,
      "aggregate_cgroup_qualification":False,"parent_native_qualification_inherited":False,
      "parent_package":str(source),"output":str(out)}
    def save(): (out/"REPORT.json").write_bytes(encoded(report))
    def read(path,expected=None):
        path=Path(path);need(not path.is_symlink(),"regular non-symlink input")
        with path.open("rb") as f:
            before=nine(os.fstat(f.fileno()));need(stat.S_ISREG(before["st_mode"]),"regular input")
            raw=f.read();after=nine(os.fstat(f.fileno()))
        need(before==after,"input changed during read")
        if expected is not None:need(same(raw,expected),"fixed complete input: "+str(path))
        key=str(path.resolve());entry={"pin":pin(raw),"nine_fields":before}
        if key in inputs:need(inputs[key]==entry,"input readback changed")
        inputs[key]=entry;return raw
    def load(name,path):
        raw=read(path,BASIS[name]);m=types.ModuleType("fixed_"+name.replace(".","_"));m.__file__=str(path)
        exec(compile(raw,str(path),"exec"),m.__dict__);return m
    try:
        generator=read(Path(__file__).resolve())
        profile_raw=read(source/"PROFILE.json",PARENT_PROFILE);profile=json.loads(profile_raw)
        need(profile["source_origin_index"] is None and profile["expected_native_sha256"] is None and
             profile["runtime_qualified"] is False and profile["full_pytorch_rewrite_complete"] is False,
             "fixed unqualified source profile")
        need(profile["source_counts"]=={"functions":4525,"blocks":44599,"instructions":210366,"units_planned":64},
             "original complete population")
        actual_names={str(p.relative_to(source)) for p in source.rglob("*") if p.is_file()}
        names=set(profile["files"])|{"PROFILE.json",profile["builder"]["path"],profile["stack_inspector"]["path"]}
        need(len(names)==113 and actual_names==names,"exact113 package paths")
        for name,p in profile["files"].items():read(relative(source,name),(p["bytes"],p["sha256"]))
        for role in ("builder","stack_inspector"):
            p=profile[role];read(relative(source,p["path"]),(p["bytes"],p["sha256"]))
        B=load("build.py",source/profile["builder"]["path"])
        V=load("ORIGINAL_SOURCE_VM.py",x.vm);G=load("FORWARD_TOTAL_SCALAR_CHECK.py",x.graph)
        O=load("REPLAY_FIXED_89_RELATIONS.v2.py",x.controls/"REPLAY_FIXED_89_RELATIONS.v2.py")
        C=load("CHECK_FIXED_89_COMPOSITION.v2.py",x.controls/"CHECK_FIXED_89_COMPOSITION.v2.py")
        CF=load("CHECK_TOTAL_CONSTANTS_RELATION.py",x.controls/"CHECK_TOTAL_CONSTANTS_RELATION.py")
        CS=load("CHECK_COMMON_TOTAL_VALUES.py",x.controls/"CHECK_COMMON_TOTAL_VALUES.py")
        def proof_bytes(name,size,sha):
            packed=read(x.controls/name,BASIS[name]);d=zlib.decompressobj()
            raw=d.decompress(packed,size+1)
            need(d.eof and not d.unused_data and not d.unconsumed_tail and same(raw,(size,sha)),
                 "whole fixed original proof EOF "+name)
            return raw
        cfraw=proof_bytes("FIXED_CF_RELATION.json.zlib",3770655,"d01599a5ff033c3ee2868401465cc38e04c6cae07609b98b002979bb99e58787")
        csraw=proof_bytes("FIXED_CSE_RELATION.json.zlib",7411088,"ba8fb58d0a0cd9d0d8640feaeeabdb9589d904111e58d71de02a109ff30aeb8a")
        producer_binding=O.configure(json.loads(cfraw),json.loads(csraw))
        checker_binding=C.configure(json.loads(cfraw),json.loads(csraw),CF,CS)
        need(producer_binding["union_count"]==checker_binding["union_count"]==89,"independent complete89 binding")
        del cfraw,csraw
        need(B.LIMITS==profile["original14_limits"] and len(B.LIMITS)==14,"all original14 limits")
        manifest_path=relative(source,profile["source_manifest"])
        manifest_raw=read(manifest_path);manifest=json.loads(manifest_raw);source_root=manifest_path.parent
        def bind(path,sha=None):
            raw=read(path)
            if sha is not None:need(pin(raw)["sha256"]==sha,"builder full source binding")
            return raw
        runtime,old_units,old_summary=B.check_sources(manifest,source_root,bind)
        need(same(runtime,PARENT_RUNTIME),"fixed complete9f61 runtime")
        definitions={};owners={};signatures={}
        for entry,raw,parsed in old_units:
            if entry["name"] in B.SUPPORT:continue
            for name,body in parsed["definitions"].items():
                need(name not in definitions,"unique core definition")
                definitions[name]=body;owners[name]=entry["name"];signatures[name]=parsed["signatures"][name]
        need(len(definitions)==4525,"complete4525 definitions")
        protected_before={n:definitions[n] for n in O.PROTECTED}
        need(len(protected_before)==2 and not set(protected_before)&set(producer_binding["fixed_functions"]),
             "two full guard bodies excluded")
        functions={};pairs={};operation_counts=collections.Counter();removed_counts=collections.Counter();all_functions=[]
        for name,before in definitions.items():
            middle,after,folds,removed=O.optimize(before,V)
            if after!=before or middle!=before:
                verified=C.verify(before,middle,after,[pin(v) for v in (before,middle,after)],V,G)
                need(len(verified["folds"])==len(folds),"independent fold count")
                need(verified["deletion"]["ordinals"]==removed,"independent removal census")
                functions[name]={"unit":owners[name],"before_text":before.decode(),
                                 "intermediate_text":middle.decode(),"after_text":after.decode(),
                                 "independent_proof":verified}
                if after!=before:pairs[name]=(before,after)
                for item in verified["folds"]:operation_counts[item["totality"]["opcode"]]+=1
                for item in verified["deletion"]["totality"]:removed_counts[item["opcode"]]+=1
            all_functions.append({"name":name,"unit":owners[name],"before":pin(before),"after":pin(after),
                                  "complete_header_unchanged":before.split(b"\n",1)[0]==after.split(b"\n",1)[0]})
        need(set(pairs)==set(producer_binding["fixed_functions"]) and len(pairs)==89 and
             sum(operation_counts.values())==110 and sum(removed_counts.values())==137,
             "all89 exact fixed changes and complete110-fold137-deletion population")
        need(not set(pairs)&set(protected_before),"guard bodies not transformed")
        new_runtime,runtime_positions=rewrite_complete_source(runtime,pairs,B)
        need(len(new_runtime)==15729781,"complete expected source byte reduction")
        inverse_runtime,_=rewrite_complete_source(new_runtime,{n:(b,a) for n,(a,b) in pairs.items()},B)
        need(inverse_runtime==runtime,"complete runtime byte inverse")
        new_manifest=copy.deepcopy(manifest);new_manifest["name"]=PROFILE_NAME
        new_manifest["runtime"].update(sha256=pin(new_runtime)["sha256"],instructions=new_runtime.count(b" = "))
        need(new_runtime.count(b"fn ")==runtime.count(b"fn ") and
             new_runtime.count(b"\nblock ")==runtime.count(b"\nblock "),"whole function/block count preserved")
        candidate=out/"package";candidate.mkdir()
        for name in sorted(names):
            dest=relative(candidate,name);dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_bytes(read(relative(source,name)))
        runtime_relative=str((source_root/manifest["runtime"]["path"]).relative_to(source))
        relative(candidate,runtime_relative).write_bytes(new_runtime)
        unit_rows=[];changed_units=[]
        for i,(entry,before,parsed) in enumerate(old_units):
            local={n:pairs[n] for n in parsed["definitions"] if n in pairs and entry["name"] not in B.SUPPORT}
            after,positions=rewrite_complete_source(before,local,B)
            inverse,_=rewrite_complete_source(after,{n:(b,a) for n,(a,b) in local.items()},B)
            need(inverse==before,"complete unit byte inverse")
            if local:changed_units.append(entry["name"])
            unit_relative=str((source_root/entry["path"]).relative_to(source))
            relative(candidate,unit_relative).write_bytes(after)
            need("expected_object_sha256" not in new_manifest["units"][i],"no obsolete expected object image")
            new_manifest["units"][i]["sha256"]=pin(after)["sha256"]
            unit_rows.append({"name":entry["name"],"path":unit_relative,"before":pin(before),"after":pin(after),
                              "changed_functions":sorted(local),"positions":positions,"complete_inverse_exact":True,
                              "support_fixed_byte_body":entry["name"] in B.SUPPORT})
        manifest_relative=profile["source_manifest"]
        relative(candidate,manifest_relative).write_bytes(encoded(new_manifest))
        def candidate_bind(path,sha=None):
            raw=path.read_bytes()
            if sha is not None:need(pin(raw)["sha256"]==sha,"candidate source SHA")
            return raw
        checked_runtime,new_units,new_summary=B.check_sources(new_manifest,relative(candidate,manifest_relative).parent,candidate_bind)
        need(checked_runtime==new_runtime,"original full64 gate exact runtime")
        need(new_summary["functions"]==4525 and new_summary["units_planned"]==64 and
             new_summary["blocks"]==old_summary["blocks"] and
             old_summary["instructions"]-new_summary["instructions"]==sum(removed_counts.values()),"complete counts")
        for (oe,ob,op),(ne,nb,np) in zip(old_units,new_units):
            need(oe["name"]==ne["name"] and op["signatures"]==np["signatures"] and
                 op["imports"]==np["imports"] and op["exports"]==np["exports"] and op["calls"]==np["calls"],
                 "all64 complete declarations/ABIs/imports/exports/call sets retained")
        protected_after={n:body for _,_,parsed in new_units for n,body in parsed["definitions"].items() if n in protected_before}
        need(protected_after==protected_before,"both complete guard bodies unchanged after whole64 gate")
        guarded_rows={n:{"before":pin(body),"after":pin(protected_after[n]),"before_text":body.decode(),
                         "after_text":protected_after[n].decode()} for n,body in protected_before.items()}
        changed_files=[r["path"] for r in unit_rows if r["before"]!=r["after"]]+[runtime_relative,manifest_relative,"PROFILE.json"]
        proof={"schema":"heptatorch.complete4525.guarded-fixed89-composition.inverse.v1",
               "parent_profile":pin(profile_raw),"parent_runtime":pin(runtime),"candidate_runtime":pin(new_runtime),
               "generator":pin(generator),"fixed_controls":BASIS,
               "all4525_function_body_rows":all_functions,"changed_functions":functions,
               "fixed_original_relation_producer_binding":producer_binding,
               "independent_original_relation_checker_binding":checker_binding,
               "both_guard_bodies_full_byte_inverse":guarded_rows,
               "all64_unit_rows":unit_rows,"runtime_positions":runtime_positions,
               "all_complete_runtime_and_unit_byte_inverses":True,
               "all_ABI_imports_exports_calls_unchanged":True,"original14_limits":B.LIMITS,
               "old_original_builder_summary":old_summary,"new_original_builder_summary":new_summary,
               "folded_operation_counts":dict(operation_counts),"removed_total_operation_counts":dict(removed_counts),
               "semantics_scope":"All typed original scalar values/effects/traps, excluding VM instrumentation step-count and step-limit outcomes",
               "native_qualification":None,"full_SOURCE_admission":False,"Core_gate_grant_issued":False}
        proof_raw=compact(proof);packed=zlib.compress(proof_raw,9)
        (out/"COMPLETE_SOURCE_RELATION.json.zlib").write_bytes(packed)
        proof_pin={"compressed":{"path":"COMPLETE_SOURCE_RELATION.json.zlib",**pin(packed)},"decoded":pin(proof_raw)}
        candidate_profile=copy.deepcopy(profile)
        candidate_profile.update(name=PROFILE_NAME,source_counts={k:new_summary[k] for k in ("functions","blocks","instructions","units_planned")})
        candidate_profile["files"]={n:pin(relative(candidate,n).read_bytes()) for n in profile["files"]}
        candidate_profile["source_derivation"]={
            "schema":"heptatorch.guarded-fixed89-composition.complete113-source.v1",
            "parent_profile":pin(profile_raw),"parent_runtime":pin(runtime),
            "parent_source_derivation":profile["source_derivation"],"generator":pin(generator),
            "complete_source_relation":proof_pin,"changed_functions":sorted(pairs),
            "changed_units":changed_units,"folded_operations":sum(operation_counts.values()),
            "removed_total_scalar_operations":sum(removed_counts.values()),
            "all_original14_limits_unchanged":True,"all4525_ABI_and_full64_declarations_unchanged":True,
            "all_calls_memory_and_potentially_trapping_operations_preserved_in_order":True,
            "native_qualification":None,"full_SOURCE_admission":False,"Core_gate_grant_issued":False,
            "parent_native_qualification_inherited":False,
            "fixed_original_CF_functions":69,"fixed_original_CSE_functions":28,"union_functions":89,
            "protected_guard_bodies":{n:pin(b) for n,b in protected_before.items()}}
        candidate_profile_raw=encoded(candidate_profile);(candidate/"PROFILE.json").write_bytes(candidate_profile_raw)
        allowed={"name","source_counts","files","source_derivation"}
        need({k:v for k,v in profile.items() if k not in allowed}==
             {k:v for k,v in candidate_profile.items() if k not in allowed},"all other profile metadata unchanged")
        profile_inverse={"schema":"heptatorch.complete-profile-field-inverse.v1","allowed_changed_top_level_fields":sorted(allowed),
                         "before_text":profile_raw.decode(),"after_text":candidate_profile_raw.decode(),
                         "before":pin(profile_raw),"after":pin(candidate_profile_raw),
                         "all_other_top_level_values_exactly_equal":True}
        (out/"COMPLETE_PROFILE_INVERSE.json").write_bytes(encoded(profile_inverse))
        inventory=[]
        for name in sorted(names):
            old=read(relative(source,name));new=relative(candidate,name).read_bytes()
            if name not in changed_files:need(new==old,"unlisted package byte change")
            inventory.append({"path":name,"before":pin(old),"after":pin(new),"changed":old!=new})
        need(len(inventory)==113 and {str(p.relative_to(candidate)) for p in candidate.rglob("*") if p.is_file()}==names,
             "exact candidate113 inventory")
        for name,p in candidate_profile["files"].items():need(pin(relative(candidate,name).read_bytes())==p,"whole profile output pin")
        for path,observation in list(inputs.items()):
            raw=read(Path(path));need(pin(raw)==observation["pin"],"all input bodies unchanged at final read")
        report.update(status="PASS_COMPLETE4525_GUARDED_FIXED89_SOURCE_ONLY",candidate_package=str(candidate),
              parent_profile=pin(profile_raw),candidate_profile=pin(candidate_profile_raw),candidate_runtime=pin(new_runtime),
              complete_source_relation=proof_pin,whole_profile_inverse=pin((out/"COMPLETE_PROFILE_INVERSE.json").read_bytes()),
              folded_operations=sum(operation_counts.values()),folded_operation_counts=dict(operation_counts),
              removed_total_scalar_operations=sum(removed_counts.values()),removed_operation_counts=dict(removed_counts),
              changed_functions=len(pairs),changed_units=changed_units,all113_files=inventory,
              original14_limits=B.LIMITS,old_original_builder_summary=old_summary,new_original_builder_summary=new_summary,
              all_original_source_inputs_unchanged=True,inputs=inputs)
    except BaseException as e:
        report.update(status="FAIL",error_type=type(e).__name__,error=str(e));raise
    finally:
        report.update(elapsed_seconds=time.monotonic()-start,process_CPU_seconds=time.process_time()-cpu,
                      observed_RLIMIT_CPU=list(resource.getrlimit(resource.RLIMIT_CPU)),
                      observed_RLIMIT_AS=list(resource.getrlimit(resource.RLIMIT_AS)),observed_nice=os.getpriority(os.PRIO_PROCESS,0))
        save()
    print(json.dumps({k:report[k] for k in ("status","candidate_package","candidate_runtime","candidate_profile",
           "folded_operations","removed_total_scalar_operations","changed_functions","elapsed_seconds","process_CPU_seconds")}))
if __name__=="__main__":main()
