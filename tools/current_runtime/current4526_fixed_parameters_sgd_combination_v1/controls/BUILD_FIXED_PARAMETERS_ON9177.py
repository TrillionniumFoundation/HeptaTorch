"""Combine the fixed eight proven parameter projections with the independent9177 SGD repair.

This is a source-only component.  It executes neither the native toolchain nor
the runtime.  Original SOURCE/Core and native admission are not inherited.
"""
import argparse,collections,copy,hashlib,json,os,re,resource,stat,sys,time,types,zlib
from pathlib import Path,PurePosixPath

PARENT_PROFILE=(75240,"45dba95ba3b5f8d3d2ccf959553d95374f91647f0f7f1787530915672dff078e")
PARENT_RUNTIME=(15856647,"9177c5fbfb5dae63905741c89c014d5a3f6079fc7510cf2b5545ebea430615fb")
FIXED_BASE_PROFILE=(72238,"e02a0ada181e596b540914407566f8146b37f9ee7eee324718ae850976766d54")
FIXED_BASE_RUNTIME=(15851173,"75f042c44e8a5de49429068dc3251fddf0ebc3cce9ed14be82b90386dbb0db46")
FIXED_PROJECTED_PROFILE=(76794,"9f9221e55dce943d449d652dec18344b982ac9e766b49ad214eeef56d20c4895")
FIXED_PROJECTED_RUNTIME=(15850487,"21209fdbf05b46b36051af664b28e1246cf985c21b1aed3769c8533a469488ba")
FIXED_RELATION=(296806,"125276bab53cff771fb10b283b5089542bf8cba89c4ed606875eb50ef4abad45")
FIXED_DECODED=(1704509,"f3223a2e1ba612e458fafad7b4b1008d1a086b3fc2d7f30f37b4ef0a14a9a7aa")
ROOT_RELATION=(99344,"79f12d0a6ca14800bc7e7f2203aa76f0464096f984d65a82a3c2dbdc898f9fb8")
FIXED_FUNCTIONS={"f64dag_execute_buffered_v1","f64matmul2781_index","f64partial_dag_execute_r46_v1",
 "layernorm_original_native_rsqrt_gradient_priority_r46_v1","native_gradient_unary_mul_priority",
 "native_rsqrt_gradient_compare_axes","native_rsqrt_scaled_seed_contiguous",
 "retainedlayout_previous_rankn_clone_ad_identity_gradient"}
FIXED_UNITS={"scan3920v1_02","scan3920v1_08","scan3920v1_13","scan3920v1_15",
 "scan3920v1_18","scan3920v1_20","layernorm_math_r46_v1"}

BASIS={
 "DEAD_FORWARD_PARAMETERS.py":(2750,"acdd4342ec544e682ba024cefbb8c89f144f9ccb574d755440bc93d0a3644dfc"),
 "CHECK_DEAD_FORWARD_PARAMETERS.py":(8359,"fa355cf9ba4a7d4faad3925c279ffef97356f782f5f5642d61d0c6c24db54992"),
 "TOTAL_CONSTANTS_OPTIMIZER.py":(9679,"52118cf0c8e83c051b37d61b8fa72b87f0ffd8aa1256f05d2fb93b60a6112156"),
 "ORIGINAL_SOURCE_VM.py":(7092,"35d62b17da44cf2935e3112639262653d0f1ccc222f2facdb5e7fcc3da230d3c"),
 "FORWARD_TOTAL_SCALAR_CHECK.py":(12145,"ceee3c9bc0481a07e93754171b3f99074d706fe5474f0d6542c659ac908f1f5d"),
 "build.py":(18797,"e669c3dc017a2438b567975df25ede7a4200a0e5f6bcde54321a2e9c1794e14c")}
PROFILE_NAME="current4526-dead-forward-parameters-on9177-v1"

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
    a.add_argument("--graph",type=Path,required=True);a.add_argument("--text-tools",type=Path,required=True)
    a.add_argument("--base-package",type=Path,required=True);a.add_argument("--projected-package",type=Path,required=True)
    a.add_argument("--fixed-relation",type=Path,required=True);a.add_argument("--root-relation",type=Path,required=True)
    a.add_argument("--output",type=Path,required=True);x=a.parse_args()
    source=x.package.resolve(strict=True);out=x.output.resolve();out.mkdir(parents=True,exist_ok=False)
    start=time.monotonic();cpu=time.process_time();inputs={};report={
      "schema":"heptatorch.complete4526.dead-forward-parameters-on9177-source-component.v1","status":"CHECKING",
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
        need(profile["source_counts"]=={"functions":4526,"blocks":44616,"instructions":209865,"units_planned":64},
             "original complete population")
        actual_names={str(p.relative_to(source)) for p in source.rglob("*") if p.is_file()}
        names=set(profile["files"])|{"PROFILE.json",profile["builder"]["path"],profile["stack_inspector"]["path"]}
        need(len(names)==113 and actual_names==names,"exact113 package paths")
        for name,p in profile["files"].items():read(relative(source,name),(p["bytes"],p["sha256"]))
        for role in ("builder","stack_inspector"):
            p=profile[role];read(relative(source,p["path"]),(p["bytes"],p["sha256"]))
        B=load("build.py",source/profile["builder"]["path"])
        V=load("ORIGINAL_SOURCE_VM.py",x.vm);G=load("FORWARD_TOTAL_SCALAR_CHECK.py",x.graph)
        O=load("DEAD_FORWARD_PARAMETERS.py",x.controls/"DEAD_FORWARD_PARAMETERS.py")
        C=load("CHECK_DEAD_FORWARD_PARAMETERS.py",x.controls/"CHECK_DEAD_FORWARD_PARAMETERS.py")
        Text=load("TOTAL_CONSTANTS_OPTIMIZER.py",x.text_tools)
        need(B.LIMITS==profile["original14_limits"] and len(B.LIMITS)==14,"all original14 limits")

        def fixed_package(root,expected_profile,expected_runtime):
            p_raw=read(root/"PROFILE.json",expected_profile);p=json.loads(p_raw)
            n=set(p["files"])|{"PROFILE.json",p["builder"]["path"],p["stack_inspector"]["path"]}
            need(n==names and {str(q.relative_to(root))for q in root.rglob("*")if q.is_file()}==n,"all three complete113 populations")
            need(p["original14_limits"]==B.LIMITS and p["source_manifest"]==profile["source_manifest"],"complete fixed input roles")
            files={}
            for name in sorted(n):
                want=(p["files"][name]["bytes"],p["files"][name]["sha256"])if name in p["files"]else None
                files[name]=read(relative(root,name),want)
            for role in ("builder","stack_inspector"):
                e=p[role];need(same(files[e["path"]],(e["bytes"],e["sha256"])),"fixed package tool bytes")
            m=json.loads(files[p["source_manifest"]])
            runtime_name=str(PurePosixPath(p["source_manifest"]).parent/PurePosixPath(m["runtime"]["path"]))
            need(same(files[runtime_name],expected_runtime),"fixed original runtime")
            return p,files,m,runtime_name
        base_profile,base_files,base_manifest,base_runtime_name=fixed_package(x.base_package,FIXED_BASE_PROFILE,FIXED_BASE_RUNTIME)
        projected_profile,projected_files,projected_manifest,projected_runtime_name=fixed_package(x.projected_package,FIXED_PROJECTED_PROFILE,FIXED_PROJECTED_RUNTIME)
        need(base_runtime_name==projected_runtime_name,"same complete runtime role")
        zraw=read(x.fixed_relation,FIXED_RELATION);zd=zlib.decompressobj()
        fixed_raw=zd.decompress(zraw,FIXED_DECODED[0]+1)
        need(zd.eof and not zd.unused_data and not zd.unconsumed_tail and same(fixed_raw,FIXED_DECODED),"strict complete fixed proof inverse")
        fixed_proof=json.loads(fixed_raw)
        need(fixed_proof["parent_profile"]==pin(base_files["PROFILE.json"]) and
             fixed_proof["parent_runtime"]==pin(base_files[base_runtime_name]) and
             fixed_proof["candidate_runtime"]==pin(projected_files[projected_runtime_name]),"fixed proof exact old role binding")
        need(set(fixed_proof["changed_functions"])==FIXED_FUNCTIONS and
             fixed_proof["removed_internal_parameters"]==42 and fixed_proof["removed_edge_arguments"]==59 and
             fixed_proof["changed_control_lines"]==34,"exact original projection population")
        root_raw=read(x.root_relation,ROOT_RELATION);root_relation=json.loads(root_raw)
        need(root_relation["parent_runtime"]==pin(base_files[base_runtime_name]) and
             root_relation["candidate_runtime"]=={"bytes":PARENT_RUNTIME[0],"sha256":PARENT_RUNTIME[1]} and
             root_relation["original14_limits"]==B.LIMITS,"exact root9177 relation roles")
        root_names=set(root_relation["changed_functions"]);helper=root_relation["new_helper"]
        need(len(root_names)==4 and len(root_names|FIXED_FUNCTIONS)==12 and helper["name"]not in root_names|FIXED_FUNCTIONS,
             "complete function modifications are disjoint")
        root_pairs={n:(r["before_text"].encode(),r["after_text"].encode())for n,r in root_relation["changed_functions"].items()}
        for n,(a,b)in root_pairs.items():
            r=root_relation["changed_functions"][n]
            need(pin(a)==r["before"]and pin(b)==r["after"]and a.split(b"\n",1)[0]==b.split(b"\n",1)[0],"whole root function pair and ABI")
        helper_body=helper["text"].encode();need(pin(helper_body)==helper["pin"],"whole root helper body")
        manifest_path=relative(source,profile["source_manifest"])
        manifest_raw=read(manifest_path);manifest=json.loads(manifest_raw);source_root=manifest_path.parent
        def bind(path,sha=None):
            raw=read(path)
            if sha is not None:need(pin(raw)["sha256"]==sha,"builder full source binding")
            return raw
        runtime,old_units,old_summary=B.check_sources(manifest,source_root,bind)
        need(same(runtime,PARENT_RUNTIME),"fixed complete9177 runtime")
        definitions={};owners={};signatures={}
        for entry,raw,parsed in old_units:
            if entry["name"] in B.SUPPORT:continue
            for name,body in parsed["definitions"].items():
                need(name not in definitions,"unique core definition")
                definitions[name]=body;owners[name]=entry["name"];signatures[name]=parsed["signatures"][name]
        need(len(definitions)==4526,"complete4526 definitions")
        functions={};pairs={};operation_counts=collections.Counter();removed_counts=collections.Counter();all_functions=[]
        removed_parameters=removed_arguments=changed_control_lines=0
        old_rows={r["name"]:r for r in fixed_proof["all4525_function_body_rows"]}
        need(len(old_rows)==4525 and set(definitions)==set(old_rows)|{helper["name"]},"complete root union population")
        need(definitions[helper["name"]]==helper_body,"physical root helper unchanged")
        for name,before in definitions.items():
            after=before
            if name!=helper["name"]:
                want=pin(root_pairs[name][1])if name in root_pairs else old_rows[name]["before"]
                need(pin(before)==want,"every current function is the exact fixed root branch")
            if name in FIXED_FUNCTIONS:
                row=fixed_proof["changed_functions"][name]
                need(before==row["before_text"].encode()and owners[name]==row["unit"],"fixed function complete physical binding")
                after=row["after_text"].encode();certificate=row["certificate"]
                verified=C.verify(before,after,certificate,[pin(before),pin(after)],V)
                need(compact(verified)==compact(row["independent_proof"]),"original independent graph proof exact replay")
                functions[name]={"unit":owners[name],"before_text":before.decode(),"after_text":after.decode(),
                                 "certificate":certificate,"independent_proof":verified}
                pairs[name]=(before,after)
                removed_parameters+=verified["removed_parameter_count"]
                removed_arguments+=sum(len(r["complete_original_arguments"])-len(r["projected_arguments"])for r in verified["all_control_edges"])
                changed_control_lines+=len(verified["changed_control_lines"])
            if name in O.PROTECTED:need(before==after,"complete protected guard/permutation body unchanged")
            all_functions.append({"name":name,"unit":owners[name],"before":pin(before),"after":pin(after),
                                  "complete_header_unchanged":before.split(b"\n",1)[0]==after.split(b"\n",1)[0]})
        need(set(pairs)==FIXED_FUNCTIONS and removed_parameters==42 and removed_arguments==59 and changed_control_lines==34,"exact fixed projection")
        need({owners[n]for n in pairs}==FIXED_UNITS and "scan3920v1_24"not in FIXED_UNITS,"same original seven units")
        def root_inverse(raw):
            need(raw.count(helper_body)==1,"one complete root helper occurrence")
            no_helper=raw.replace(helper_body,b"",1)
            inverse,_=rewrite_complete_source(no_helper,{n:(b,a)for n,(a,b)in root_pairs.items()},B)
            return inverse
        need(root_inverse(runtime)==base_files[base_runtime_name],"whole root9177 runtime inverse to fixed75f")
        need(pairs and removed_parameters>0,"actual nonempty internal parameter reduction")
        new_runtime,runtime_positions=rewrite_complete_source(runtime,pairs,B)
        inverse_runtime,_=rewrite_complete_source(new_runtime,{n:(b,a) for n,(a,b) in pairs.items()},B)
        need(inverse_runtime==runtime,"complete runtime byte inverse")
        need(root_inverse(new_runtime)==projected_files[projected_runtime_name],"both complete runtime transformations commute byte for byte")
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
            need(entry["name"]!="scan3920v1_24"or after==before,"whole unit24 remains exact9177")
            unit_relative=str((source_root/entry["path"]).relative_to(source))
            relative(candidate,unit_relative).write_bytes(after)
            if entry["name"]!="scan3920v1_24":
                need(before==base_files[unit_relative]and after==projected_files[unit_relative],"complete seven-unit graft and all other unit bytes")
            else:
                need(before!=base_files[unit_relative]and before==after,"root-only unit24 branch preserved")
            need("expected_object_sha256" not in new_manifest["units"][i],"no obsolete expected object image")
            new_manifest["units"][i]["sha256"]=pin(after)["sha256"]
            unit_rows.append({"name":entry["name"],"path":unit_relative,"before":pin(before),"after":pin(after),
                              "changed_functions":sorted(local),"positions":positions,"complete_inverse_exact":True,
                              "support_fixed_byte_body":entry["name"] in B.SUPPORT})
        need(set(changed_units)==FIXED_UNITS and len(changed_units)==7,"exact seven modified units")
        manifest_relative=profile["source_manifest"]
        relative(candidate,manifest_relative).write_bytes(encoded(new_manifest))
        def candidate_bind(path,sha=None):
            raw=path.read_bytes()
            if sha is not None:need(pin(raw)["sha256"]==sha,"candidate source SHA")
            return raw
        checked_runtime,new_units,new_summary=B.check_sources(new_manifest,relative(candidate,manifest_relative).parent,candidate_bind)
        need(checked_runtime==new_runtime,"original full64 gate exact runtime")
        need(new_summary["functions"]==4526 and new_summary["units_planned"]==64 and
             new_summary["blocks"]==old_summary["blocks"] and
             old_summary["instructions"]-new_summary["instructions"]==sum(removed_counts.values()),"complete counts")
        for (oe,ob,op),(ne,nb,np) in zip(old_units,new_units):
            need(oe["name"]==ne["name"] and op["signatures"]==np["signatures"] and
                 op["imports"]==np["imports"] and op["exports"]==np["exports"] and op["calls"]==np["calls"],
                 "all64 complete declarations/ABIs/imports/exports/call sets retained")
        changed_files=[r["path"] for r in unit_rows if r["before"]!=r["after"]]+[runtime_relative,manifest_relative,"PROFILE.json"]
        proof={"schema":"heptatorch.complete4526.dead-forward-parameters-on9177.inverse.v1",
               "parent_profile":pin(profile_raw),"parent_runtime":pin(runtime),"candidate_runtime":pin(new_runtime),
               "generator":pin(generator),"fixed_controls":BASIS,
               "fixed_projection_proof":{"compressed":pin(zraw),"decoded":pin(fixed_raw)},
               "root_source_relation":pin(root_raw),"root_changed_functions":sorted(root_names),
               "root_helper":helper,"complete_runtime_commutation":True,"complete_unit24_unchanged":True,
               "all4526_function_body_rows":all_functions,"changed_functions":functions,
               "all64_unit_rows":unit_rows,"runtime_positions":runtime_positions,
               "all_complete_runtime_and_unit_byte_inverses":True,
               "all_ABI_imports_exports_calls_unchanged":True,"original14_limits":B.LIMITS,
               "old_original_builder_summary":old_summary,"new_original_builder_summary":new_summary,
               "folded_operation_counts":dict(operation_counts),"removed_total_operation_counts":dict(removed_counts),
               "removed_internal_parameters":removed_parameters,"removed_edge_arguments":removed_arguments,"changed_control_lines":changed_control_lines,
               "all_original_operation_lines_unchanged":True,"all_original_entry_parameters_preserved":True,
               "semantics_scope":"All typed original scalar values/effects/traps, excluding VM instrumentation step-count and step-limit outcomes",
               "native_qualification":None,"full_SOURCE_admission":False,"Core_gate_grant_issued":False}
        proof_raw=compact(proof);packed=zlib.compress(proof_raw,9)
        (out/"COMPLETE_SOURCE_RELATION.json.zlib").write_bytes(packed)
        proof_pin={"compressed":{"path":"COMPLETE_SOURCE_RELATION.json.zlib",**pin(packed)},"decoded":pin(proof_raw)}
        candidate_profile=copy.deepcopy(profile)
        candidate_profile.update(name=PROFILE_NAME,source_counts={k:new_summary[k] for k in ("functions","blocks","instructions","units_planned")})
        candidate_profile["files"]={n:pin(relative(candidate,n).read_bytes()) for n in profile["files"]}
        candidate_profile["source_derivation"]={
            "schema":"heptatorch.dead-forward-parameters-on9177.complete113-source.v1",
            "parent_profile":pin(profile_raw),"parent_runtime":pin(runtime),
            "parent_source_derivation":profile["source_derivation"],"generator":pin(generator),
            "complete_source_relation":proof_pin,"changed_functions":sorted(pairs),
            "fixed_projection_proof":{"compressed":pin(zraw),"decoded":pin(fixed_raw)},
            "fixed_projected_profile":pin(projected_files["PROFILE.json"]),"root_source_relation":pin(root_raw),
            "complete_runtime_commutation":True,"complete_unit24_unchanged":True,
            "changed_units":changed_units,"folded_operations":sum(operation_counts.values()),
            "removed_total_scalar_operations":sum(removed_counts.values()),
            "removed_internal_parameters":removed_parameters,"removed_edge_arguments":removed_arguments,
            "all_original_operation_lines_unchanged":True,"all_original_entry_parameters_preserved":True,
            "all_original14_limits_unchanged":True,"all4526_ABI_and_full64_declarations_unchanged":True,
            "all_calls_memory_and_potentially_trapping_operations_preserved_in_order":True,
            "only_unobservable_internal_forwarding_parameter_positions_removed":True,
            "protected_guard_and_permutation_complete_body_bytes_preserved":True,
            "native_qualification":None,"full_SOURCE_admission":False,"Core_gate_grant_issued":False,
            "parent_native_qualification_inherited":False}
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
        report.update(status="PASS_COMPLETE4526_DEAD_FORWARD_PARAMETERS_SOURCE_ONLY",candidate_package=str(candidate),
              parent_profile=pin(profile_raw),candidate_profile=pin(candidate_profile_raw),candidate_runtime=pin(new_runtime),
              complete_source_relation=proof_pin,whole_profile_inverse=pin((out/"COMPLETE_PROFILE_INVERSE.json").read_bytes()),
              folded_operations=sum(operation_counts.values()),folded_operation_counts=dict(operation_counts),
              removed_total_scalar_operations=sum(removed_counts.values()),removed_operation_counts=dict(removed_counts),
              changed_functions=len(pairs),changed_units=changed_units,all113_files=inventory,
              removed_internal_parameters=removed_parameters,removed_edge_arguments=removed_arguments,changed_control_lines=changed_control_lines,
              root_source_relation=pin(root_raw),fixed_projection_proof=pin(fixed_raw),complete_runtime_commutation=True,
              complete_unit24_unchanged=True,original14_limits=B.LIMITS,old_original_builder_summary=old_summary,new_original_builder_summary=new_summary,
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
