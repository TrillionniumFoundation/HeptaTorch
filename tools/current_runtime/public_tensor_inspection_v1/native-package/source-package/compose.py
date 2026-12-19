#!/usr/bin/env python3
"""Admit the whole immutable parent, then add a separately versioned inspection protocol."""
import argparse,contextlib,importlib.util,io,json,runpy,stat,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
PARENT_MANIFEST={"bytes":2442,"sha256":"d83a060b928cae9179c8576061d77e4b603ec1d9c805f5e6b30e6bba14835a2c"}
def module(path,label):
    spec=importlib.util.spec_from_file_location(label,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
G=module(HERE/"graft.py","typed_view_metadata_graft")
def write(path,raw):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:f.write(raw)
    path.chmod(0o644);G.need(G.read(path)==raw,"entire output readback");return G.pin(raw)
def parent_arguments(output,native,capture):
    request_raw=capture(output.parent/"processes/source/request.json");request=json.loads(request_raw);argv=request["argv"]
    G.need(type(argv) is list and len(argv)==23 and argv[1:4]==["-I","-S","-B"] and
        Path(argv[4]).resolve()==native/"source-package/compose.py" and request["timeout_seconds"]==1200 and
        Path(request["cwd"]).resolve()==output.parent,"complete original source-phase invocation")
    flags=argv[5::2];values=argv[6::2]
    expected={"--parent","--actual-parent","--basis-package","--common-package","--adam-package","--mse-package",
        "--patch-package","--actual-common","--output"}
    G.need(len(flags)==len(set(flags)) and set(flags)==expected,"all nine original source arguments without projection")
    args={k:Path(v).resolve(strict=True) for k,v in zip(flags,values)}
    G.need(args["--output"]==output,"actual parent source output matches its complete invocation")
    return args,request_raw
def compose(parent_output,parent_native,output):
    inputs=G.package(HERE);parent_output=Path(parent_output).resolve(strict=True);parent_native=Path(parent_native).resolve(strict=True)
    output=Path(output).resolve();book={}
    def capture(path,wanted=None):
        path=Path(path);raw=G.read(path);item=G.pin(raw)
        if wanted is not None:G.need(item==wanted,"entire pinned physical input: "+str(path))
        item={**item,"mode":stat.S_IMODE(path.stat().st_mode)};key=str(path.resolve())
        if key in book:G.need(book[key]==item,"complete input identity and mode unchanged")
        book[key]=item;return raw
    manifest_raw=capture(parent_native/"native-source-manifest.json",PARENT_MANIFEST)
    manifest=json.loads(manifest_raw);expected={**manifest["files"],"native-source-manifest.json":PARENT_MANIFEST}
    paths=list(parent_native.rglob("*"))
    G.need(len(expected)==15 and all(not p.is_symlink() for p in paths) and
        {p.relative_to(parent_native).as_posix() for p in paths if p.is_file()}==set(expected),"entire closed original15 native source package")
    for name,wanted in expected.items():
        rel=Path(name);G.need(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==name,"canonical original package member")
        capture(parent_native/rel,wanted)
        G.need(stat.S_IMODE((parent_native/rel).stat().st_mode)==0o644,"original frozen mode0644")
    args,request_raw=parent_arguments(parent_output,parent_native,capture)
    basis=args["--basis-package"];common=args["--common-package"];adam=args["--adam-package"]
    mse=args["--mse-package"];patch=args["--patch-package"];saved=args["--parent"]
    for root in (HERE,parent_native,parent_output,basis,common,adam,mse,patch):
        root=root.resolve()
        G.need(output!=root and root not in output.parents,"fresh output outside all immutable input trees")
    S=module(parent_native/"source_admission.py","typed_view_metadata_whole_parent_admission")
    inherited,parent_physical=S.admit(parent_output,parent_native/"source-package",basis,common,adam,mse,patch,capture,
        saved_parent=saved,actual_parent=args["--actual-parent"],actual_common=args["--actual-common"])
    G.need(inherited["status"]=="PASS_COMPLETE_CORE3675_SOURCE_ONLY" and
        parent_physical["status"]=="PASS_COMPLETE_PHYSICAL3700_ADAM_ORDER_AND_ORIGINAL_COMMON_CHAIN" and
        parent_physical["source"]==G.PARENT and not parent_physical["numerical_qualification_transferred"],
        "complete original physical source chain and all original admission predicates")
    parent_proof_raw=capture(parent_output/"source-admission.json",parent_physical["source_proof"])
    parent_proof=json.loads(parent_proof_raw);parent=capture(parent_output/"aggregate.hepta",G.PARENT)
    candidate,projection=G.apply(parent,inputs)
    old=module(parent_native/"source-package/compose.py","typed_view_metadata_original_composer")
    C=module(basis/old.CHECKS/"basis-call-checker.py","typed_view_metadata_original_calls")
    Q=module(basis/old.CHECKS/"basis-source-checker.py","typed_view_metadata_original_source")
    SSA=module(basis/old.CHECKS/"basis-ssa-slot-checker.py","typed_view_metadata_original_ssa")
    B=module(basis/old.CHECKS/"basis-dense-builder.py","typed_view_metadata_original_dense")
    W=module(basis/"source-package/basis-mse3619-v5/compose.py","typed_view_metadata_original_whole_inverse")
    before=C.functions(parent.decode());current=C.functions(candidate.decode());dense=B.parse_source(candidate)
    G.need(len(before)==3700 and len(current)==dense["functions"]==G.COUNT and
        {n:b.decode() for n,b in dense["definitions"].items()}==current,"complete original dense parser and full3710 census")
    highest=0
    for name,body in current.items():
        Q.check_function(name,body.encode());slot=SSA.highest_slot(body.encode())
        G.need(slot<=2047,"original2047 SSA ceiling");highest=max(highest,slot)
    calls=C.check_calls(before,current)
    origins=old.ancestors(basis,parent_output/"previous3700",capture(saved),C)
    expected_origins={r["name"]:(r["source"],r["functions"]) for r in parent_proof["all_seventeen_direct_whole_source_inverses"]}
    G.need(len(origins)==17 and {n:(G.pin(b),len(C.functions(b.decode()))) for n,b in origins.items()}==expected_origins,
        "all17 entire actual original sources retain their identities")
    direct=[W.whole_inverse(candidate,current,b,C,n) for n,b in origins.items()]
    G.need(all(r["complete_byte_inverse"] for r in direct),"all17 complete direct source inverses")
    del origins
    controls=[]
    def reject(name,callback):
        try:callback()
        except (ValueError,AssertionError) as error:controls.append({"name":name,"status":"REJECTED","error":str(error)})
        else:raise ValueError("corrupted candidate admitted: "+name)
    for name in G.REPLACED:
        reject("restored_original_"+name,lambda name=name:G.project(
            candidate.replace(current[name].encode(),before[name].encode(),1),parent,inputs))
    victim=current["publicinspect_lookup_v1"].encode()
    reject("missing_private_lookup",lambda:G.project(candidate.replace(victim,b"",1),parent,inputs))
    public=current["frame_valid"].encode()
    reject("new_protocol_selects_legacy_magic",lambda:G.project(candidate.replace(public,public.replace(
        str(G.MAGIC_U64).encode(),b"3688527548797375560",1),1),parent,inputs))
    frame=current["publicinspect_frame_v1"].encode()
    reject("unversioned_header_accepted",lambda:G.project(candidate.replace(frame,frame.replace(
        b'v35:u64 = const() {"value":1}',b'v35:u64 = const() {"value":0}',1),1),parent,inputs))
    reject("new_protocol_allows_mutating_opcode",lambda:G.project(candidate.replace(frame,frame.replace(
        b'io_metadata:u64 = const() {"value":96}',b'io_metadata:u64 = const() {"value":100}',1),1),parent,inputs))
    typed=current["publicinspect_typed_body_v1"].encode()
    reject("leaf_field_substituted_for_view",lambda:G.project(candidate.replace(typed,typed.replace(
        b'mv_view_field:u64 = const() {"value":408}',b'mv_view_field:u64 = const() {"value":40}',1),1),parent,inputs))
    reject("duplicate_complete_function",lambda:B.parse_source(candidate+typed))
    G.need(len(controls)==8,"all eight complete-source corruption controls")
    output.mkdir(parents=True,exist_ok=False);write(output/"aggregate.hepta",candidate)
    legacy=S.legacy(common,capture)
    stream=io.StringIO();argv=sys.argv
    sys.argv=[str(basis/old.PARTITION),"--runtime",str(output/"aggregate.hepta"),"--rng",str(basis/old.SUPPORT/"rng03.hepta"),
        "--owners",str(basis/old.SUPPORT/"owners.hepta"),"--name","public-tensor-inspection-v1",
        "--prefix","publicinspect3710","--output",str(output/"partition")]
    try:
        with contextlib.redirect_stdout(stream):
            try:runpy.run_path(str(basis/old.PARTITION),run_name="__main__")
            except SystemExit as end:G.need(end.code in (None,0),"entire original capacity partition exit0")
    finally:sys.argv=argv
    partition_raw=G.read(output/"partition/partition.json");partition=json.loads(partition_raw)
    legacy.capacity(partition,G.pin(candidate),G.COUNT)
    G.need(partition["partition_capacity"]["units"]==32 and
        partition["partition_capacity"]["external_call_sites"]<=32768,"original32 units and32768 external-call capacity")
    manifest_raw=capture(output/"partition/manifest.json");manifest=json.loads(manifest_raw)
    G.need(G.pin(manifest_raw)["sha256"]==partition["manifest_sha256"] and manifest["runtime"]["sha256"]==G.pin(candidate)["sha256"],
        "complete new partition manifest and actual whole runtime")
    units={row["name"]:row for row in partition["partition_capacity"]["source_units"]}
    G.need(len(units)==len(manifest["units"])==32 and set(units)=={row["name"] for row in manifest["units"]},"all32 complete new source units")
    wanted={"manifest.json","partition.json"}
    for row,want in [(manifest["runtime"],G.pin(candidate))]+[(row,{"bytes":units[row["name"]]["bytes"],"sha256":units[row["name"]]["sha256"]}) for row in manifest["units"]]:
        rel=Path(row["path"]);G.need(not rel.is_absolute() and ".." not in rel.parts and rel.as_posix()==row["path"],"canonical complete new partition path")
        G.need(row["sha256"]==want["sha256"],"whole partition member identity")
        capture(output/"partition"/rel,want);wanted.add(row["path"])
    members=list((output/"partition").rglob("*"))
    G.need(all(not p.is_symlink() for p in members) and {p.relative_to(output/"partition").as_posix() for p in members if p.is_file()}==wanted,
        "closed actual new partition source population")
    for name in wanted:G.need(stat.S_IMODE((output/"partition"/name).stat().st_mode)==0o644,"all actual new partition files retain mode0644")
    for name,raw in inputs.items():
        G.need(G.read(HERE/name)==raw and stat.S_IMODE((HERE/name).stat().st_mode)==0o644,"all ten source files unchanged")
    for path,wanted in list(book.items()):
        raw=G.read(path)
        G.need(G.pin(raw)=={"bytes":wanted["bytes"],"sha256":wanted["sha256"]} and
            stat.S_IMODE(Path(path).stat().st_mode)==wanted["mode"],"all complete original physical inputs and modes reread")
    G.need(G.read(parent_output/"aggregate.hepta")==parent and G.read(output/"aggregate.hepta")==candidate,"whole parent and candidate stable")
    report={"schema":"heptatorch.public-tensor-inspection.source.v1","status":"PASS_COMPLETE_VERSIONED_PUBLIC_TENSOR_INSPECTION_SOURCE_ONLY",
        "source":G.pin(candidate),"parent":G.PARENT,"functions":G.COUNT,"changed_functions":list(G.REPLACED),"unchanged_functions":3698,"added_functions":list(G.ADDED),
        "whole_parent_projection":projection,"complete_parent_source_proof":parent_proof,"parent_source_proof_identity":G.pin(parent_proof_raw),
        "complete_parent_physical_admission":parent_physical,"parent_physical_admission_identity":G.pin(G.encode(parent_physical)),
        "complete_parent_source_invocation":json.loads(request_raw),"parent_source_invocation_identity":G.pin(request_raw),
        "all_seventeen_direct_whole_source_inverses":direct,"dense_envelope":{k:dense[k] for k in ("functions","blocks","instructions")},
        "complete_original_call_ABI_and_DAG":calls,"highest_SSA_slot":highest,"original_SSA_ceiling":2047,"original_max_block_arguments":16,
        "complete_original_partition_report":partition,"partition_report_identity":G.pin(partition_raw),"partition_stdout":stream.getvalue(),
        "negative_controls":controls,"source_inputs":{n:G.pin(b) for n,b in sorted(inputs.items())},"physical_inputs":book,
        "old_HTORCH03_complete_entry_and_frame_bodies_preserved":True,"old_opcode96_all_modes_and_refusals_preserved":True,
        "new_protocol_magic":"HTINSP01","new_protocol_version":1,"new_protocol_single_read_only_metadata_command":True,
        "is_view_direct_descriptor_field408":True,"original_response_header32_preserved":True,
        "all_package_directories_closed":True,"all_original_source_modes_preserved":True,"all_complete_inputs_reread":True,
        "native_compilation_executed":False,"native_numeric_executed":False,"Torch_executed":False,
        "Owner_capture_executed":False,"storage_hex_status":"OPEN_NOT_RETURNED","full35_status":"OPEN","numerical_qualification_transferred":False}
    write(output/"source-admission.json",G.encode(report));return candidate,report
def main():
    G.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"invoke Python -I -S -B")
    p=argparse.ArgumentParser(allow_abbrev=False)
    for name in ("parent-output","parent-native","output"):p.add_argument("--"+name,type=Path,required=True)
    a=p.parse_args();raw,d=compose(a.parent_output,a.parent_native,a.output);c=d["complete_original_partition_report"]["partition_capacity"]
    print(json.dumps({"status":d["status"],"source":G.pin(raw),"functions":G.COUNT,"changed_functions":list(G.REPLACED),"added_functions":len(G.ADDED),
        "ancestor_inverses":17,"negative_controls":8,"units":c["units"],"external_call_sites":c["external_call_sites"],
        "global_patch_capacity":32768,"source_proof":G.pin(G.read(a.output/"source-admission.json"))}),flush=True)
if __name__=="__main__":main()
