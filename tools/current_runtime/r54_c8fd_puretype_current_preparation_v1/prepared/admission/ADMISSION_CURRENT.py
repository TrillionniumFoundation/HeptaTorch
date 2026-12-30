"""Read the complete current R54 c8fd cold pair around the unchanged native observer.

No programs are started here. Original independent reference comparison, full
Owner replay, machine relocation replay and generic engine admission remain
separate required gates; this helper confers no complete ScalarType contract.
"""
import ast, hashlib, importlib.util, json, re, stat, struct, sys
from pathlib import Path
PROFILE = json.loads("{\"schema\":\"heptatorch.puretype.current-r54-c8fd.cold-pair-profile.v1\",\"base_commit\":\"34ca28b9d5be7ce445fbf466d45e002a59b67664\",\"repository\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/repository\",\"paired\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/puretype-native-r54-v1/paired\",\"composition_index\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-candidate-source-v5b/SOURCE_INDEX.json\",\"bytes\":22939,\"sha256\":\"c8fd9ba14e923944698af07fe164892645bd7074c628b1cf19a483e5ead4e98a\"},\"portable_index\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/repository/runtime/current110_r54/SOURCE_INDEX.json\",\"bytes\":20161,\"sha256\":\"9b2a4d776a78ba49fe08eb9631ec8b2390783b649d23430894d2155a59ae7c4b\"},\"source\":{\"bytes\":15712633,\"sha256\":\"8dda68d14ba883b73ff82eb8d046def26385d5cf98b7e0b8fd6cbbbceb949395\"},\"native\":{\"bytes\":16773120,\"sha256\":\"a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef\"},\"functions\":4470,\"first\":{\"root\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-cold-v4\",\"candidate\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-candidate-source-v5b/candidate\",\"build\":{\"bytes\":109077,\"sha256\":\"c958e7c2c8780429c99aecb705535ddc22ffb7922df9522654f755e761a53254\"}},\"second\":{\"root\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-cold-v5\",\"candidate\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-module80-candidate-source-v5b/candidate\",\"build\":{\"bytes\":109082,\"sha256\":\"40842f42517ef407a5d14a594917d1c35d9e189bf4ecdcd58db885da400fc3ca\"}},\"controls\":{\"tests/integrated_compat_r53_v1/common.py\":{\"bytes\":7829,\"sha256\":\"2898490c9c252f2311f504ed287255f018418349e72898fac61c4c7c5ddad392\"},\"tests/integrated_compat_r53_v1/verify.py\":{\"bytes\":15075,\"sha256\":\"cd767a69e8642248ed84c65fb18d67445b5b6890670aa170f11e47570d24379f\"},\"tests/integrated_compat_r53_v1/FROZEN_INPUTS.json\":{\"bytes\":4465,\"sha256\":\"035fa90fb485d4301b05b3492f0e06288a0ff46b28758ad9a7dfa3cc2f4a396e\"},\"tests/integrated_compat_r53_v1/FIXED_PLANS.json\":{\"bytes\":52729,\"sha256\":\"2db1b68d1d2a1721bd0163475d140b1f6eee1181cb1c21d51bc2766e0b04048c\"}},\"builder\":{\"bytes\":18797,\"sha256\":\"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46\"},\"stack_reader\":{\"bytes\":4962,\"sha256\":\"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92\"},\"qualification\":{\"full_contract\":false,\"registry_changed\":false,\"original_SOURCE\":false,\"whole_pytorch\":false,\"old_R53_native_qualification_transferred\":false},\"canonical_index\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/CANONICAL_SOURCE_INDEX.json\",\"bytes\":41463,\"sha256\":\"e04b67b7dacf2ccb79d0c651e6be942b0d3a00c0db2690d82da5201fb602a672\"},\"origin_index\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/ORIGIN_SOURCE_INDEX.json\",\"bytes\":41460,\"sha256\":\"0dd9e43aae796df57d0469b4817ad83385351ab8da82d34f75885e708214273e\"},\"member_path_map\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-canonical16-source-v2/MEMBER_PATH_MAP.json\",\"bytes\":96385,\"sha256\":\"60ccb3bdcd74ff4d55f79be3ac76faa6f442eaebb7916162557a890020f6a22d\"},\"type_source_relation\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-puretype-contract-v1/SOURCE_RELATION.json\",\"bytes\":196803,\"sha256\":\"4217f0ebe28f1d44e414d1a4e90115a53a8399d28b6b8ee172342325e39bea29\"},\"supervised_native\":{\"path\":\"/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-c8fd-supervised65-actual-v2/cold/heptatorch\",\"bytes\":16773120,\"sha256\":\"a49e2c93863ab5064ffb00fb79996594ba371b588fdf745559507254f618c0ef\"},\"toolchain\":{\"stack-linker-session\":{\"path\":\"/home/qq/heptatorch-work/9104446caa89/r51-fresh/toolchain/stack-linker-session\",\"bytes\":450560,\"sha256\":\"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68\"},\"stack-module-compiler\":{\"path\":\"/home/qq/heptatorch-work/9104446caa89/r51-fresh/toolchain/stack-module-compiler\",\"bytes\":729088,\"sha256\":\"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f\"}}}")
def need(value,message):
    if not value: raise ValueError(message)
def pin(raw): return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}
def load_source(path,name,read,expected):
    raw=read(path,expected)
    spec=importlib.util.spec_from_file_location(name,path)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    need(read(path,expected)==raw,"source-owned imported module stable")
    return module
def build_function(raw,path,common):
    tree=ast.parse(raw,filename=str(path))
    definitions=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name=="build"]
    need(len(definitions)==1 and not definitions[0].decorator_list,"exact original R53 build callable")
    namespace={"C":common,"Path":Path}
    exec(compile(ast.Module(body=definitions,type_ignores=[]),str(path),"exec"),namespace)
    return namespace["build"]
def current_source_binding(q,read,index,portable):
    canonical=json.loads(read(q["canonical_index"]["path"],q["canonical_index"]))
    origin=json.loads(read(q["origin_index"]["path"],q["origin_index"]))
    mapping=json.loads(read(q["member_path_map"]["path"],q["member_path_map"]))
    need(canonical["schema"]=="r54.canonical110.physical-source-input-index.v1"
         and origin["schema"]=="r54.normalized110.original-source-input-index.v1"
         and mapping["schema"]=="r54.canonical110.complete-path-identity-map.v1",
         "exact current canonical/origin/member-map schemas")
    need(canonical["original_index"]==q["origin_index"]
         and canonical["parent_index"]==origin["parent_index"]==origin["original_index"]==q["composition_index"],
         "complete current index ancestry")
    for document in(canonical,origin):
        need((document["functions"],document["blocks"],document["instructions"],document["external_calls"],document["unit_count"])==(4470,44361,211340,26478,64)
             and document["limits"]==index["limits"] and len(document["limits"])==14,
             "all current source counts and original fourteen limits")
        need(all(document[k]is None for k in("actual_native","full_SOURCE_admission","qualification")),
             "normalization has no inherited execution qualification")
    counts={"source82":82,"client14":14,"canonical_client14":14}
    need(mapping["member_counts"]==counts and len(mapping["members"])==110
         and mapping["normalization_preserves_all110_member_bytes"]is True,
         "complete current110 mapping")
    need(mapping["original_source_index"]==mapping["original_index_bytes"]==q["canonical_index"]
         and mapping["original_origin_index"]==mapping["original_origin_index_bytes"]==q["origin_index"]
         and mapping["complete_input_readback"]==canonical["composition"]==origin["composition"],
         "exact complete normalization receipts")
    receipt=mapping["complete_input_readback"];read(receipt["path"],receipt)
    current_files={};member_rows={}
    for row in mapping["members"]:
        key=(row["group"],row["name"]);need(key not in member_rows,"unique complete mapped member")
        member_rows[key]=row
    for group,count in counts.items():
        need(len(canonical[group])==len(origin[group])==count and set(canonical[group])==set(origin[group]),
             "all original82+14+14 members retained")
        prefix="canonical-client14"if group=="canonical_client14"else group
        for name,row in canonical[group].items():
            old=origin[group][name];mapped=member_rows.pop((group,name))
            relative=prefix+"/"+name
            need(mapped["desktop"]==row and mapped["original"]==old
                 and mapped["whole_utf8_roundtrip"]is True and mapped["original_put_fsync_and_full_readback"]is True,
                 "full mapped row identity")
            identity={k:row[k]for k in("bytes","sha256")}
            need(identity=={k:old[k]for k in("bytes","sha256")}==index["files"][relative]==portable["files"][relative],
                 "both source indices and complete canonical member pins")
            raw=read(row["path"],row);need(read(old["path"],old)==raw,"whole origin/canonical bytes")
            for role in("first","second"):
                need(read(q[role]["candidate"]+"/"+relative,identity)==raw,
                     "each independent cold candidate uses the same whole current member")
            current_files[relative]=identity
    need(not member_rows and current_files==index["files"]==portable["files"]and len(current_files)==110,
         "all and only complete current110 source files")
    need(read(q["supervised_native"]["path"],q["supervised_native"])==read(q["first"]["root"]+"/native/heptatorch",q["native"]),
         "observer image equals the separately supervised original65 image")
    return {"canonical":q["canonical_index"],"origin":q["origin_index"],"member_path_map":q["member_path_map"],
            "members":current_files,"all110_whole_bytes_equal":True,"supervised_native":q["supervised_native"]}

def current_type_body_relation(q,read,runtime):
    evidence=json.loads(read(q["type_source_relation"]["path"],q["type_source_relation"]))
    need(pin(runtime)==q["source"]==evidence["source"]and evidence["complete_function_census"]==4470,
         "exact current complete runtime and prior local body audit")
    need(evidence["schema"]=="r54.c8fd.puretype.source-full-byte-binding-review.v1"
         and all(evidence[k]is False for k in("H_process_started","native_executed","original64_gates_executed","original_matrix_reexecuted","full_contract_qualified")),
         "body evidence is a source-only relation without inherited execution")
    functions={}
    for m in re.finditer(rb"^fn ([A-Za-z_][A-Za-z0-9_]*)\([^\n]*\n[\s\S]*?^end\n",runtime,re.M):
        name=m[1].decode();need(name not in functions,"unique whole current function")
        functions[name]=m[0]
    need(len(functions)==4470,"whole current4470 function census")
    rows=evidence["complete_selected_functions"]
    expected=["command","command_argument","entry","frame_valid","getr","getw","object_address","object_command","putw","rankn_inplace_not_command","rankn_inplace_not_previous_command","reply_error","scalartype3294_can_cast","scalartype3294_command","scalartype3294_dense_index","scalartype3294_emit","scalartype3294_is_bare_unsigned","scalartype3294_is_bits","scalartype3294_is_complex","scalartype3294_is_float8","scalartype3294_is_floating","scalartype3294_is_integral","scalartype3294_is_quantized","scalartype3294_promote_table","scalartype3294_promote_types","so_data_base","so_uget","terror","ua2019_entry","ua_frame_family"]
    need([r["function"]for r in rows]==expected,"all thirty complete actual selected bodies")
    by_name={};changed=[];result=[]
    for row in rows:
        name=row["function"];current=row["current"];previous=row["original_r53"]
        raw=current["utf8"].encode();old=previous["utf8"].encode()
        need(pin(raw)=={k:current[k]for k in("bytes","sha256")}and pin(old)=={k:previous[k]for k in("bytes","sha256")}
             and functions[name]==raw and row["signature"]==raw.splitlines()[0].decode(),
             "both complete function self-pins and fresh current body")
        calls=[json.loads(v)["function"]for v in re.findall(rb"\bcall\([^\n]*\) (\{[^\n]*\})",raw)]
        need(calls==row["calls"]and row["whole_equal"]==(raw==old),"entire ordered call list and exact body relation")
        if raw!=old:changed.append(name)
        by_name[name]=row
        result.append(dict(function=name,original=pin(old),current=pin(raw),whole_equal=raw==old,calls=calls))
    roots=["scalartype3294_can_cast","scalartype3294_promote_types"]
    queue=list(roots);closure=set()
    while queue:
        name=queue.pop()
        if name in closure:continue
        need(name in by_name,"every recursively called ScalarType body available")
        closure.add(name);row=by_name[name]
        need(row["whole_equal"]is True,"each full ScalarType implementation body unchanged")
        queue.extend(row["calls"])
    need(sorted(closure)==evidence["recursive_scalar_closure"]==evidence["original_scalar_closure"]
         and len(closure)==11 and changed==["command_argument"],"complete unchanged eleven-body type closure and only selected entry delta")
    argument=by_name["command_argument"];before=argument["original_r53"]["utf8"];after=argument["current"]["utf8"]
    marker="block start(start_s:mutbuf,start_opcode:u64,start_position:u64,start_handle:u64)\n"
    need(before.count(marker)==after.count(marker)==1
         and before[before.index(marker):]==after[after.index(marker):],
         "Module argument prefix retains complete original suffix")
    return dict(schema="r54.c8fd.puretype.current-complete-body-relation.v1",
                source=q["source"],source_relation=q["type_source_relation"],complete_function_count=4470,
                selected=result,scalar_roots=roots,complete_scalar_closure=sorted(closure),
                scalar_bodies_all_equal_original_r53=True,selected_entry_changes=changed,
                original_command_argument_suffix_equal=True,
                whole_entry_semantic_equivalence_claimed=False,
                new_complete_native_observation_required=True,full_contract_qualified=False)

def admit(paired):
    need(sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode and not sys.flags.optimize,"unoptimized Python -I -S -B")
    q=PROFILE
    need(str(paired)==q["paired"] and paired.is_absolute() and not paired.is_symlink(),"explicit isolated current pair")
    ledger={}
    def read(path,expected=None):
        path=Path(path)
        need(path.is_absolute() and str(path)==str(path.resolve(strict=True)) and not path.is_symlink(),"regular absolute current input")
        before=path.stat();need(stat.S_ISREG(before.st_mode),"ordinary whole input")
        raw=path.read_bytes();after=path.stat()
        fields=("st_dev","st_ino","st_size","st_mtime_ns","st_ctime_ns")
        need(tuple(getattr(before,k) for k in fields)==tuple(getattr(after,k) for k in fields) and len(raw)==before.st_size,"whole input stable during read")
        actual=pin(raw)
        if expected is not None:
            need(actual["sha256"]==expected if isinstance(expected,str) else actual=={k:expected[k] for k in ("bytes","sha256")},"complete current identity: "+str(path))
        need(str(path) not in ledger or ledger[str(path)]==actual,"repeated full input unchanged")
        ledger[str(path)]=actual;return raw
    repo=Path(q["repository"])
    for name,identity in q["controls"].items():read(repo/name,identity)
    common=load_source(repo/"tests/integrated_compat_r53_v1/common.py","_puretype_r53_original_common",read,q["controls"]["tests/integrated_compat_r53_v1/common.py"])
    original,plans=common.frozen_inputs()
    for name,identity in original["files"].items():read(repo/name,identity)
    verify_path=repo/"tests/integrated_compat_r53_v1/verify.py"
    build=build_function(read(verify_path,q["controls"]["tests/integrated_compat_r53_v1/verify.py"]),verify_path,common)
    index_raw=read(q["composition_index"]["path"],q["composition_index"])
    portable_raw=read(q["portable_index"]["path"],q["portable_index"])
    index,portable=json.loads(index_raw),json.loads(portable_raw)
    need(index["files"]==portable["files"] and len(index["files"])==110,"distinct original indices bind the same complete physical110")
    current_binding=current_source_binding(q,read,index,portable)
    results,products=[],[]
    for role in ("first","second"):
        item=q[role];root=Path(item["root"]);candidate=Path(item["candidate"]);native=root/"native"
        build_path=native/"build.json"
        record_raw=read(build_path,item["build"]);record=json.loads(record_raw)
        custody=build(candidate,Path(q["composition_index"]["path"]),q["composition_index"]["sha256"],native/"heptatorch",q["native"]["sha256"],build_path,original)
        for name,identity in {**custody["bound_inputs"],**custody["build_artifacts"]}.items():read(name,identity)
        for name,identity in record["inputs"].items():read(name,identity)
        need(read(root/"SOURCE_INDEX.json")==index_raw,"cold build retained original complete composition index")
        source_root=candidate/"source82/tools/current_runtime/source"
        builder_path=candidate/"source82/tools/current_runtime/build.py"
        builder=load_source(builder_path,"_puretype_r53_original_builder_"+role,read,q["builder"])
        need(builder.LIMITS==original["limits"] and len(builder.LIMITS)==14,"unchanged fourteen limits")
        manifest=json.loads(read(source_root/"manifest.json"))
        runtime,units,shape=builder.check_sources(manifest,source_root,read)
        need(pin(runtime)==q["source"] and shape["functions"]==q["functions"] and shape["units_planned"]==64,"complete current runtime and original physical gate")
        current_bodies=current_type_body_relation(q,read,runtime)
        stack_path=candidate/"source82/tools/stack_budget/inspect_stack.py"
        stack_reader=load_source(stack_path,"_puretype_r53_original_stack_"+role,read,q["stack_reader"])
        tables,objects=[],{}
        request=read(native/"link.request.bin");linker=record["processes"][-1]
        need(pin(request)=={"bytes":linker["input_bytes"],"sha256":linker["input_sha256"]} and request[:8]==b"HIACGS01" and struct.unpack_from("<3Q",request,8)==(64,4,0) and request[32:36]==b"step","complete original64 link request")
        offset=36
        for entry,source_raw,parsed in units:
            object_raw=read(native/(entry["name"]+".o"))
            need(offset+8<=len(request),"whole object extent")
            size=struct.unpack_from("<Q",request,offset)[0];offset+=8
            need(size==len(object_raw) and request[offset:offset+size]==object_raw,"all ordered original compiler bytes in linker input")
            offset+=size
            tables.append(stack_reader.inspect(source_raw,object_raw))
            objects[entry["name"]]=pin(object_raw)
        need(offset==len(request) and len(tables)==64,"whole link EOF and all original stack tables")
        stack=stack_reader.longest(tables)
        need({k:stack[k] for k in record["stack"]}==record["stack"] and set(record["stack"])=={"maximum_path_bytes","required_stack_bytes","reserved_helper_and_startup_bytes","sum_all_frames_bytes"} and stack["reserved_helper_and_startup_bytes"]==4096 and stack["maximum_path_bytes"]<=original["limits"]["stack_path_bytes"] and stack["required_stack_bytes"]<=original["limits"]["stack_bytes"],"complete decoded original stack paths and reserve")
        image=read(native/"heptatorch",q["native"])
        products.append({"objects":objects,"link":pin(request),"native":pin(image)})
        results.append({"role":role,"build":pin(record_raw),"shape":shape,"decoded_stack":stack,"cold_processes":custody["compiler_and_linker_processes"],"toolchain":custody["toolchain_input_pins"],"current_body_relation":current_bodies})
        del tables,units,builder,runtime,image,request,custody
    need(products[0]==products[1],"two independently cold-built complete product sets")
    for unit in products[0]["objects"]:
        left=Path(q["first"]["root"])/"native"/(unit+".o");right=Path(q["second"]["root"])/"native"/(unit+".o")
        need(read(left)==read(right),"whole cold object bytes equal")
    for name in ("link.request.bin","heptatorch"):
        need(read(Path(q["first"]["root"])/"native"/name)==read(Path(q["second"]["root"])/"native"/name),"whole cold request and ELF bytes equal")
    need(read(paired/"composed/aggregate.hepta",q["source"])==read(Path(q["first"]["candidate"])/"source82/tools/current_runtime/source/runtime.hepta",q["source"]),"observer source is exact cold source")
    need(read(paired/"native-first/heptatorch",q["native"])==read(Path(q["first"]["root"])/"native/heptatorch",q["native"]),"observer executable is exact cold image")
    for name,identity in list(ledger.items()):read(name,identity)
    return {"schema":"heptatorch.puretype.current-r54-c8fd.cold-pair-readback.v1","source":q["source"],"native":q["native"],"inputs":ledger,"report":{"status":"PASS_CURRENT_R54_C8FD_ORIGINAL_COLD_PAIR_READBACK","cold_builds":2,"original_processes_per_build":65,"objects_per_build":64,"complete_products_equal":True,"limits":original["limits"],"source_checks":results,"current_canonical110_binding":current_binding},"full_contract_qualified":False,"registry_changed":False,"full_SOURCE_admission":False,"whole_pytorch_rewrite_complete":False}
