"""Read the complete current R53 cold pair around the unchanged native observer.

No programs are started here. Original independent reference comparison, full
Owner replay, machine relocation replay and generic engine admission remain
separate required gates; this helper confers no complete ScalarType contract.
"""
import ast, hashlib, importlib.util, json, stat, struct, sys
from pathlib import Path
PROFILE = json.loads("{\"schema\":\"heptatorch.puretype.current-r53.cold-pair-profile.v1\",\"base_commit\":\"e33cc7505f59275b27297608208ecd9434c588f7\",\"repository\":\"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/repository\",\"paired\":\"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/puretype-native-r53-v1/paired\",\"composition_index\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/repository/runtime/integrated_compat_r53/COMPOSITION_INDEX.json\",\"bytes\":23205,\"sha256\":\"6ca4eb49ca8245fd5a1c7c22095b808cc4e7f361f65095f22b6f5eae890515f5\"},\"portable_index\":{\"path\":\"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/repository/runtime/integrated_compat_r53/SOURCE_INDEX.json\",\"bytes\":20161,\"sha256\":\"e951acc9303f80f7c3de9d4d7c521e88c9e1b353d74ba4929743a6a600b4e93d\"},\"source\":{\"bytes\":15699801,\"sha256\":\"cd7bd2193731d36c090addab7d71fdd62619a1e1f0e2cbed31eb5400c7e85d63\"},\"native\":{\"bytes\":16764928,\"sha256\":\"b7c2cf460eacb4fdfdcc75809bb54c5baf2a268bb0eba57a14f989700c9818b6\"},\"functions\":4463,\"first\":{\"root\":\"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/cold-first-r53-v1\",\"build\":{\"bytes\":107522,\"sha256\":\"055a1dc855907db7df69e0b854269759616ab135717c0ca10e364b3cf84e1614\"}},\"second\":{\"root\":\"/home/qian-qi/HeptaTorch-work/r53-puretype-contract-entry-e33cc750-v1/cold-second-r53-v1\",\"build\":{\"bytes\":107588,\"sha256\":\"d6e40b1cc88cce5ec1e894add28e9156faaa2bbff874bb7b1920beb28bd5644a\"}},\"controls\":{\"tests/integrated_compat_r53_v1/common.py\":{\"bytes\":7829,\"sha256\":\"2898490c9c252f2311f504ed287255f018418349e72898fac61c4c7c5ddad392\"},\"tests/integrated_compat_r53_v1/verify.py\":{\"bytes\":15075,\"sha256\":\"cd767a69e8642248ed84c65fb18d67445b5b6890670aa170f11e47570d24379f\"},\"tests/integrated_compat_r53_v1/FROZEN_INPUTS.json\":{\"bytes\":4465,\"sha256\":\"035fa90fb485d4301b05b3492f0e06288a0ff46b28758ad9a7dfa3cc2f4a396e\"},\"tests/integrated_compat_r53_v1/FIXED_PLANS.json\":{\"bytes\":52729,\"sha256\":\"2db1b68d1d2a1721bd0163475d140b1f6eee1181cb1c21d51bc2766e0b04048c\"}},\"builder\":{\"bytes\":18797,\"sha256\":\"7cf056553670ee4c179e449dcfd91cea7c69f8e90ca5ded85a67c6f9c776cd46\"},\"stack_reader\":{\"bytes\":4962,\"sha256\":\"71b72260014417db72ffcebd80c86543e257c80d76cdd6c878b41feaa117cf92\"},\"qualification\":{\"full_contract\":false,\"registry_changed\":false,\"original_SOURCE\":false,\"whole_pytorch\":false}}")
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
    results,products=[],[]
    for role in ("first","second"):
        item=q[role];root=Path(item["root"]);candidate=root/"candidate";native=root/"native"
        build_path=native/"build.json"
        record_raw=read(build_path,item["build"]);record=json.loads(record_raw)
        custody=build(candidate,Path(q["composition_index"]["path"]),q["composition_index"]["sha256"],native/"heptatorch",q["native"]["sha256"],build_path,original)
        for name,identity in {**custody["bound_inputs"],**custody["build_artifacts"]}.items():read(name,identity)
        for name,identity in record["inputs"].items():read(name,identity)
        need(read(root/"SOURCE_INDEX.json")==portable_raw,"cold build retained original source index")
        source_root=candidate/"source82/tools/current_runtime/source"
        builder_path=candidate/"source82/tools/current_runtime/build.py"
        builder=load_source(builder_path,"_puretype_r53_original_builder_"+role,read,q["builder"])
        need(builder.LIMITS==original["limits"] and len(builder.LIMITS)==14,"unchanged fourteen limits")
        manifest=json.loads(read(source_root/"manifest.json"))
        runtime,units,shape=builder.check_sources(manifest,source_root,read)
        need(pin(runtime)==q["source"] and shape["functions"]==q["functions"] and shape["units_planned"]==64,"complete current runtime and original physical gate")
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
        results.append({"role":role,"build":pin(record_raw),"shape":shape,"decoded_stack":stack,"cold_processes":custody["compiler_and_linker_processes"],"toolchain":custody["toolchain_input_pins"]})
        del tables,units,builder,runtime,image,request,custody
    need(products[0]==products[1],"two independently cold-built complete product sets")
    for unit in products[0]["objects"]:
        left=Path(q["first"]["root"])/"native"/(unit+".o");right=Path(q["second"]["root"])/"native"/(unit+".o")
        need(read(left)==read(right),"whole cold object bytes equal")
    for name in ("link.request.bin","heptatorch"):
        need(read(Path(q["first"]["root"])/"native"/name)==read(Path(q["second"]["root"])/"native"/name),"whole cold request and ELF bytes equal")
    need(read(paired/"composed/aggregate.hepta",q["source"])==read(Path(q["first"]["root"])/"candidate/source82/tools/current_runtime/source/runtime.hepta",q["source"]),"observer source is exact cold source")
    need(read(paired/"native-first/heptatorch",q["native"])==read(Path(q["first"]["root"])/"native/heptatorch",q["native"]),"observer executable is exact cold image")
    for name,identity in list(ledger.items()):read(name,identity)
    return {"schema":"heptatorch.puretype.current-r53.cold-pair-readback.v1","source":q["source"],"native":q["native"],"inputs":ledger,"report":{"status":"PASS_CURRENT_R53_ORIGINAL_COLD_PAIR_READBACK","cold_builds":2,"original_processes_per_build":65,"objects_per_build":64,"complete_products_equal":True,"limits":original["limits"],"source_checks":results},"full_contract_qualified":False,"registry_changed":False,"full_SOURCE_admission":False,"whole_pytorch_rewrite_complete":False}
