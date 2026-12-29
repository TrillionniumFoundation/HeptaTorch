#!/usr/bin/env python3
"""Compose R53 compatibility source without inheriting native qualification."""
import argparse, ast, copy, gzip, hashlib, json, re, stat, sys, traceback, types
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPOSITORY = HERE.parents[2]
PREFIX = "source82/tools/current_runtime/source/"
RUNTIME, MANIFEST = PREFIX + "runtime.hepta", PREFIX + "manifest.json"
BUILDER = "source82/tools/current_runtime/build.py"
R51_INDEX = "04598cc6ccb905c4cfb2b6abbc9e6c6a42ff45668328366b32d2c7c6fae9036e"
R51_ARCHIVE = "9b19b91af4b4745c7fa5537d1cfebd5b4f15afc62d0ff6bc61bece3648cbf46a"
SUM_FUNCTIONS = ("softmin_protocol_previous_command", "f32_multiaxis_reduce_nograd_r46_v1")
PAGE_FUNCTION = "native_f32_graph_external_owner_r46_v1"
NATIVE_FUNCTIONS = (*SUM_FUNCTIONS, PAGE_FUNCTION)
GROUPS = ("client14", "canonical-client14")
R50 = "tools/current_runtime/r50.py"
SUM = "tools/current_runtime/f32_multiaxis_sum_r53_v1/apply.py"
PAGE = "tools/current_runtime/page_cursor_portable_r53_v1/apply.py"
BRIDGE = "tools/current_runtime/integrated_compat_r53_v1/PAGE_CURSOR_BRIDGE.json"
SGD = "tools/current_runtime/sgd_lifecycle_r52_v1/apply.py"
ADAM = "tools/current_runtime/adam_gradient_lifecycle_r53_v1/apply.py"
CANONICAL = "tools/current_runtime/canonical_adam_r53_v1/apply.py"
DRAFT = "tools/current_runtime/query_page_cursor_whole_ssa_r47_v1/source-draft/"
GUARD = "tools/current_runtime/alpha_block_capacity_source_r47_v1/original/"
COMPONENT_NAMES = {R50, SUM, PAGE, BRIDGE, SGD, ADAM, CANONICAL,
    *(DRAFT+n for n in ("PAGE_CURSOR_FUNCTION.before.hepta","PAGE_CURSOR_FUNCTION.after.hepta","PAGE_CURSOR_EXACT_DERIVATION.json")),
    *(GUARD+n for n in ("NATIVE_SSA_CAPACITY_GUARD.py","SSA_DECLARATION_UNIQUENESS.py","SSA_CHECK.original.py","SSA_PROFILE.json"))}
LIMITS = {"source_bytes":1048576,"object_bytes":1048576,"functions":256,"blocks":2560,
    "blocks_per_function":256,"instructions":8192,"parameters":16,"results":3,"objects":64,
    "link_bytes":33554432,"image_bytes":16777216,"stack_path_bytes":8384512,
    "stack_bytes":8388608,"stack_reserve_bytes":4096}


def require(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}


def read(path):
    require(path.is_absolute() and ".." not in path.parts, "canonical absolute path required")
    require(not any(p.is_symlink() for p in (path,*path.parents)), "symlink refused")
    a=path.stat()
    require(stat.S_ISREG(a.st_mode),"regular file required")
    raw=path.read_bytes()
    b=path.stat()
    require(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")), "stable input read")
    return raw


def load(name,path,raw):
    result=types.ModuleType(name)
    result.__file__=str(path)
    exec(compile(raw,str(path),"exec"),result.__dict__)
    return result


def write_json(path,value):
    path.write_text(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n")


def gzjson(path,value):
    raw=(json.dumps(value,indent=2,sort_keys=True,allow_nan=False)+"\n").encode()
    compressed=gzip.compress(raw,mtime=0)
    path.write_bytes(compressed)
    require(gzip.decompress(read(path))==raw,"complete proof readback")
    return {"compressed":pin(compressed),"uncompressed":pin(raw)}


def tree(root,names):
    found=set()
    require(root.is_dir() and not root.is_symlink(),"complete input directory")
    for path in root.rglob("*"):
        require(not path.is_symlink(),"source symlink")
        mode=path.stat().st_mode
        require(stat.S_ISDIR(mode) or stat.S_ISREG(mode),"special source file")
        if stat.S_ISREG(mode):
            found.add(path.relative_to(root).as_posix())
    require(found==set(names),"exact complete 110-file tree")


def reduce_only(before,after):
    def masked(raw):
        node=ast.parse(raw)
        functions=[f for f in ast.walk(node) if isinstance(f,ast.FunctionDef) and f.name=="_reduce"]
        require(len(functions)==1,"one tensor _reduce method")
        functions[0].body=[]
        return ast.dump(node,include_attributes=False)
    require(masked(before)==masked(after),"only _reduce body may change")
    compile(after,"heptatorch/_tensor.py","exec")


def page_increment(before,components,page,entry):
    bridge=entry.parse(components[BRIDGE])
    derivation=entry.parse(components[DRAFT+"PAGE_CURSOR_EXACT_DERIVATION.json"])
    original=components[DRAFT+"PAGE_CURSOR_FUNCTION.before.hepta"]
    expected=components[DRAFT+"PAGE_CURSOR_FUNCTION.after.hepta"]
    require(pin(before)==bridge["r51_function"],"exact complete R51 page function")
    require(len(bridge["bridge_edits"])==2 and len(derivation["edits"])==12,"two bridges and original twelve edits")
    require(pin(original)==bridge["combined47_before"] and pin(expected)==bridge["page_cursor_after"]
            and pin(components[DRAFT+"PAGE_CURSOR_EXACT_DERIVATION.json"])==bridge["derivation"],"cursor endpoint identities")
    edits=bridge["bridge_edits"]+derivation["edits"]
    current=before
    stages=[pin(current)]
    for number,edit in enumerate(edits,1):
        current=page.replace_once(current,edit["before"].encode(),edit["after"].encode(),edit["label"])
        stages.append(pin(current))
        if number<=2:
            require(pin(current)==bridge["bridge_stages"][number-1],"bridge intermediate pin")
        if number==2:
            require(current==original,"exact complete combined47 before endpoint")
    require(current==expected,"exact complete cursor after endpoint")
    after=current
    reverse=[]
    for number,edit in enumerate(reversed(edits),1):
        current=page.replace_once(current,edit["after"].encode(),edit["before"].encode(),edit["label"]+" inverse")
        require(pin(current)==stages[-number-1],"all inverse intermediate pins")
        reverse.append(pin(current))
    require(current==before,"all14 recover complete R51 function bytes")
    return after,{"schema":"heptatorch.integrated-page-cursor.r53.v1","bridge_edits":2,
        "original_cursor_edits":12,"forward_stages":stages,"reverse_stages":reverse,
        "complete_forward_and_inverse_exact":True,"native_qualification_inherited":False}


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument("--gradient-source",type=Path,required=True)
    parser.add_argument("--gradient-index-sha256",required=True)
    parser.add_argument("--output",type=Path,required=True)
    args=parser.parse_args(argv)
    output=None
    report={"schema":"heptatorch.integrated-compat.r53.source.v1","status":"PREPARING",
        "compiler_executed":False,"native_executed":False,"actual_cold":None,"actual_native":None,
        "runtime_qualified":False,"full_pytorch_rewrite_complete":False}
    try:
        require(sys.version_info>=(3,12) and sys.flags.isolated and sys.flags.no_site
                and sys.flags.dont_write_bytecode and not sys.flags.optimize,"use unoptimized Python >=3.12 -I -S -B")
        require(re.fullmatch(r"[0-9a-f]{64}",args.gradient_index_sha256),"complete lowercase gradient index SHA256")
        component_path=HERE/"COMPONENT_PINS.json"
        component_raw=read(component_path)
        component_index=json.loads(component_raw)
        require(set(component_index["files"])==COMPONENT_NAMES,"exact component sources")
        components={name:read(REPOSITORY/name) for name in COMPONENT_NAMES}
        require(all(pin(raw)==component_index["files"][name] for name,raw in components.items()),"all component source pins")
        entry=load("integrated_entry",REPOSITORY/R50,components[R50])
        require(entry.LIMITS==LIMITS,"original fourteen limits")
        gradient,target=entry.clean(args.gradient_source),entry.clean(args.output)
        base=gradient/"candidate"
        require(not target.exists() and target!=gradient and gradient not in target.parents
                and target not in gradient.parents and REPOSITORY not in target.parents,"fresh separate output")
        index_path=gradient/"STATIC_SOURCE_INDEX.json"
        index_raw=read(index_path)
        require(pin(index_raw)["sha256"]==args.gradient_index_sha256,"selected gradient source index pin")
        index=entry.parse(index_raw)
        require(index["schema"]=="heptatorch.gradient-state.r53.index.v1"
                and index["status"]=="PASS_GRADIENT_STATE_SOURCE_ONLY" and index["unit_count"]==64
                and index["limits"]==LIMITS,"complete gradient source contract")

        package=REPOSITORY/"runtime/retained_cast_r51"
        original_index,original_index_raw,archive,r51=entry.load_package(package)
        require(pin(original_index_raw)["sha256"]==R51_INDEX and pin(archive)["sha256"]==R51_ARCHIVE,"exact R51 package")
        require(len(index["files"])==110 and set(index["files"])==set(original_index["files"]),"complete 82+14+14 names")
        tree(base,index["files"])
        before={name:read(base/name) for name in index["files"]}
        require(all(pin(raw)=={k:index["files"][name][k] for k in ("bytes","sha256")} for name,raw in before.items()),"all110 input pins")
        require(pin(before[BUILDER])["sha256"]==entry.BUILDER_SHA256,"original complete builder")
        builder=load("integrated_builder",base/BUILDER,before[BUILDER])
        require(builder.LIMITS==LIMITS,"builder original14")
        manifest=entry.parse(before[MANIFEST])
        def checked_read(path,expected):
            raw=read(path)
            require(pin(raw)["sha256"]==expected,"complete source hash binding")
            return raw
        old_runtime,old_units,old_summary=builder.check_sources(manifest,base/PREFIX,checked_read)
        old=builder.parse_source(old_runtime)
        original=builder.parse_source(r51[RUNTIME])
        require(all(old["definitions"][name]==original["definitions"][name] for name in NATIVE_FUNCTIONS),"all3 complete R51 function preimages")
        require(all(old[key]==index[key] for key in ("functions","blocks","instructions")),"complete gradient source counts")
        target.mkdir(parents=True)
        output=target
        report.update(gradient_index=pin(index_raw),gradient_source=str(base),component_index=pin(component_raw),
            components=component_index["files"],original_r51_index=pin(original_index_raw),
            original_r51_archive=pin(archive),implementation=pin(read(Path(__file__).resolve())))
        write_json(output/"REPORT.json",report)
        sums=load("integrated_sum",REPOSITORY/SUM,components[SUM])
        page=load("integrated_page",REPOSITORY/PAGE,components[PAGE])
        replacements={SUM_FUNCTIONS[0]:sums.patch_dispatch(old["definitions"][SUM_FUNCTIONS[0]]),
                      SUM_FUNCTIONS[1]:sums.patch_reduction(old["definitions"][SUM_FUNCTIONS[1]])}
        replacements[PAGE_FUNCTION],page_proof=page_increment(old["definitions"][PAGE_FUNCTION],components,page,entry)
        after=dict(before)
        for name,replacement in replacements.items():
            after[RUNTIME]=page.replace_once(after[RUNTIME],old["definitions"][name],replacement,name)
        changed_units=[]
        for unit,raw,parsed in old_units:
            names=sorted(set(replacements)&set(parsed["definitions"]))
            if not names:
                continue
            path=PREFIX+unit["path"]
            for name in names:
                after[path]=page.replace_once(after[path],old["definitions"][name],replacements[name],path+":"+name)
            admitted=builder.parse_source(after[path],unit=True)
            require(all(admitted[key]==parsed[key] for key in ("signatures","imports","exports")),"unit ABI/imports/exports unchanged")
            changed_units.append({"name":unit["name"],"path":path,"functions_changed":names,
                "before":pin(raw),"after":pin(after[path]),"signatures":len(admitted["signatures"]),
                "blocks":admitted["blocks"],"instructions":admitted["instructions"]})
        require([r["name"] for r in changed_units]==["scan3920v1_22","scan3920v1_27"],"exact two owner units")
        final=builder.parse_source(after[RUNTIME])
        require(final["signatures"]==old["signatures"] and set(final["definitions"])==set(old["definitions"]),"whole native membership and ABI")
        require({name for name in old["definitions"] if old["definitions"][name]!=final["definitions"][name]}==set(NATIVE_FUNCTIONS),"exactly three native function modifications")

        successor=copy.deepcopy(manifest)
        require("expected_native_sha256" not in successor and all("expected_object_sha256" not in row for row in successor["units"]),"no inherited native/object expectations")
        successor["name"]="current_integrated_compat_r53_v1"
        successor["runtime"].update(sha256=pin(after[RUNTIME])["sha256"],**{key:final[key] for key in ("functions","blocks","instructions")})
        for unit in successor["units"]:
            unit["sha256"]=pin(after[PREFIX+unit["path"]])["sha256"]
        after[MANIFEST]=builder.json_bytes(successor)
        for group in GROUPS:
            name=group+"/heptatorch/_tensor.py"
            after[name]=sums.patch_client(before[name],group=="client14")
            reduce_only(before[name],after[name])
        sgd=load("integrated_sgd",REPOSITORY/SGD,components[SGD])
        adam=load("integrated_adam",REPOSITORY/ADAM,components[ADAM])
        canonical=load("integrated_canonical",REPOSITORY/CANONICAL,components[CANONICAL])
        matching_name="client14/heptatorch/optim.py"
        canonical_name="canonical-client14/heptatorch/optim.py"
        require(all(before[name]==r51[name] for name in (matching_name,canonical_name)),"exact R51 optimizer preimages")
        matching=adam.transform(sgd.transform(before[matching_name].decode()))
        canonical_sgd=sgd.transform(before[canonical_name].decode())
        after[matching_name]=matching.encode()
        after[canonical_name]=canonical.canonical_adam(canonical_sgd,matching).encode()
        for name in (matching_name,canonical_name):
            compile(after[name],name,"exec")
        changed_files=sorted(name for name in before if before[name]!=after[name])
        native_paths={RUNTIME,MANIFEST,*(row["path"] for row in changed_units)}
        allowed=native_paths|{matching_name,canonical_name,*(group+"/heptatorch/_tensor.py" for group in GROUPS)}
        require(set(changed_files)==allowed and len(changed_files)==8,"exact eight changed files")
        inverse=dict(after)
        for name,replacement in reversed(list(replacements.items())):
            inverse[RUNTIME]=page.replace_once(inverse[RUNTIME],replacement,old["definitions"][name],name+" inverse")
            for row in changed_units:
                if name in row["functions_changed"]:
                    path=row["path"]
                    inverse[path]=page.replace_once(inverse[path],replacement,old["definitions"][name],path+" inverse")
        inverse[MANIFEST]=before[MANIFEST]
        for name in allowed-native_paths:
            require(inverse[name]==after[name],"complete inverse client preimage")
            inverse[name]=before[name]
        require(inverse==before,"all110 exact composition inverse")
        for name,raw in after.items():
            path=output/"candidate"/name
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(raw)
        runtime,units,summary=builder.check_sources(successor,output/"candidate"/PREFIX,checked_read)
        require(runtime==after[RUNTIME] and len(units)==64 and summary["complete_core_bodies_matched"]==final["functions"],"complete original64 source check")
        old_by_name={unit["name"]:parsed for unit,raw,parsed in old_units}
        for unit,raw,parsed in units:
            require(all(parsed[key]==old_by_name[unit["name"]][key] for key in ("signatures","imports","exports")),"all64 interfaces preserved")
        capacity=load("integrated_capacity",REPOSITORY/(GUARD+"NATIVE_SSA_CAPACITY_GUARD.py"),components[GUARD+"NATIVE_SSA_CAPACITY_GUARD.py"])
        unique=load("integrated_unique",REPOSITORY/(GUARD+"SSA_DECLARATION_UNIQUENESS.py"),components[GUARD+"SSA_DECLARATION_UNIQUENESS.py"])
        ssa=capacity.verify(builder,runtime,units,components[GUARD+"SSA_CHECK.original.py"],components[GUARD+"SSA_PROFILE.json"])
        declarations=unique.scan(builder,runtime,units)
        require(ssa["status"]=="PASS_ORIGINAL_NATIVE_SSA_CAPACITY" and ssa["limit_highest_slot"]==2047 and declarations["status"]=="PASS_COMPLETE_DECLARATION_UNIQUENESS","full original SSA and declaration gates")
        ssa_proof=gzjson(output/"NATIVE_SSA.json.gz",ssa)
        declaration_proof=gzjson(output/"DECLARATIONS.json.gz",declarations)

        tree(base,before)
        tree(output/"candidate",after)
        require(all(read(base/name)==before[name] and read(output/"candidate"/name)==after[name] for name in before),"all110 physical before/after readbacks")
        require(read(index_path)==index_raw and read(component_path)==component_raw
                and all(read(REPOSITORY/name)==raw for name,raw in components.items()),"all component sources and selected index unchanged")
        require(read(package/"SOURCE_INDEX.json")==original_index_raw and read(package/"SOURCE.tar.xz")==archive,"original R51 package unchanged")
        output_index={"schema":"heptatorch.integrated-compat.source110.r53.v1","status":"PASS_INTEGRATED_SOURCE_ONLY",
            "files":{name:pin(raw) for name,raw in sorted(after.items())},"gradient_index":pin(index_raw),
            "components":component_index["files"],"limits":LIMITS,"unit_count":64,"source":successor["runtime"],
            "actual_source":True,"actual_cold":None,"actual_native":None,"runtime_qualified":False,
            "full_pytorch_rewrite_complete":False}
        write_json(output/"SOURCE_INDEX.json",output_index)
        custody={"schema":"heptatorch.integrated-compat.custody110.r53.v1",
            "files":[{"path":name,"before":pin(before[name]),"after":pin(after[name]),"byte_identical":before[name]==after[name]} for name in sorted(before)],
            "all110_inverse_exact":True,"all110_inputs_and_outputs_rechecked":True}
        write_json(output/"CUSTODY.json",custody)
        write_json(output/"PAGE_CURSOR_PROOF.json",page_proof)
        report.update(status="PASS_INTEGRATED_SOURCE_ONLY",assembly=str(output/"candidate"),source=summary,
            source_index=pin(read(output/"SOURCE_INDEX.json")),source_files=110,changed_files=changed_files,
            changed_units=changed_units,native_functions_changed=list(NATIVE_FUNCTIONS),native_functions_added=0,
            unchanged_native_functions=old["functions"]-3,limits=LIMITS,all64_ABIs_imports_exports_preserved=True,
            all110_inverse_exact=True,all110_inputs_and_outputs_rechecked=True,all_component_sources_rechecked=True,
            page_cursor_forward_and_inverse_steps=14,maximum_ssa_slot=ssa["maximum_highest_slot"],
            native_ssa=ssa_proof,declaration_uniqueness=declaration_proof,inherited_native_qualification=False,
            optimizer_arithmetic_changed=False,old_source_summary=old_summary)
    except Exception as error:
        report.update(status="FAIL_INTEGRATED_SOURCE_ONLY",error={"type":type(error).__name__,
            "message":str(error),"traceback":traceback.format_exc()})
    if output is not None:
        write_json(output/"REPORT.json",report)
    print(json.dumps({"status":report["status"],"output":str(output) if output else None,
        "error":report.get("error",{}).get("message"),"source":report.get("source")},sort_keys=True))
    return 0 if report["status"]=="PASS_INTEGRATED_SOURCE_ONLY" else 1


if __name__=="__main__":
    raise SystemExit(main())
