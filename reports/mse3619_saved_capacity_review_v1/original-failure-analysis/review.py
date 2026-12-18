#!/usr/bin/env python3
"""Read-only audit of frozen MSE source and captured public192 differences.
Does not import Torch, execute the HIA runtime, invoke native tools or modify inputs.
"""
import argparse, collections, hashlib, importlib.util, json, pathlib, stat, sys

SOURCE_PIN = (11638206, "99cef7bcb2abdc3a9c8d8886041512035ac727a8b478fedf516ed1d265ecfc8b")
REPORT_PIN = (387303, "f31d51a5ace220607a3f1fe7a516338bf690ea5fbfe9981228a7275de5973b8f")
SELECTED = ["mse3602_tensor","mse3602_binary","mse3602_scalar_binary","mse3602_previous_command","command","mse3602_emit","mse3602_command","l1loss3595_reduce","tnew","descriptor","typed_descriptor","unifiedhalf2876_previous_typed_descriptor","f64ad_previous_typed_descriptor","scalar_previous_typed_descriptor","private_hold","record","view_previous_record","mixed_original_record","history_original_record","record_body","node_retain","gradient_parent_count","graph_parent_at","graph_edge_enabled","gradient_parent_at","gradient_direct","classnll3410_previous_gradient_direct","triangle60011_previous_gradient_direct","sd_previous_gradient_direct","shape_previous_gradient_direct","view_previous_gradient_direct","to_original_gradient_direct","gradient_prepare","gradient_finish","gradient_apply","gradient_accumulate","incoming_describe","classnll3410_previous_incoming_describe","sd_previous_incoming_describe","scalar_previous_incoming_describe","shape_previous_incoming_describe","dview_previous_incoming_describe","toggle_previous_incoming_describe","view_previous_incoming_describe","to_original_incoming_describe","negative_layout_previous_incoming_describe","rsqrt_previous_incoming_describe","expm1_previous_incoming_describe","incoming_describe_alias","incoming_merge_edge","tanhshrink_previous_incoming_merge_edge","incoming_version_bump","incoming_construct","dview_previous_incoming_construct","toggle_previous_incoming_construct","incoming_can_accumulate","incoming_adopt_gradient","incoming_obeys_contract","partial_apply_node","classnll3410_previous_partial_apply_node","dtype_original_partial_apply_node","partial_apply_node_gradient","back_binary","scalar_previous_back_binary","incoming_gadd_first","incoming_gadd_second","incoming_gadd_selected","saved_create","saved_release","graph_saved_check","so_saved_check","release_backward_saved_body","rankn_views_geometry_valid","partial_check_node","classnll3410_previous_partial_check_node","triangle60011_previous_partial_check_node"]

def need(ok, why):
    if not ok:
        raise ValueError(why)

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def read(path, pin=None):
    path = pathlib.Path(path)
    need(not path.is_symlink(), "symlink input")
    with path.open("rb") as f:
        a = __import__("os").fstat(f.fileno())
        need(stat.S_ISREG(a.st_mode), "regular input")
        raw = f.read()
        b = __import__("os").fstat(f.fileno())
    identity = lambda x: (x.st_dev, x.st_ino, x.st_size, x.st_mtime_ns, x.st_ctime_ns)
    need(identity(a) == identity(b), "input changed during read")
    if pin is not None:
        need((len(raw), sha(raw)) == tuple(pin), "input whole pin")
    return raw, {"path":str(path), "bytes":len(raw), "sha256":sha(raw)}

def dump(path, value):
    raw = (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
    pathlib.Path(path).write_bytes(raw)
    return {"bytes":len(raw), "sha256":sha(raw)}

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--source",required=True)
    p.add_argument("--report",required=True)
    p.add_argument("--parser",required=True)
    p.add_argument("--official-root",required=True)
    p.add_argument("--output",required=True)
    a=p.parse_args()
    out=pathlib.Path(a.output)
    out.mkdir(parents=True,exist_ok=False)
    source,sp=read(a.source,SOURCE_PIN)
    raw,rp=read(a.report,REPORT_PIN)
    parser_raw,pp=read(a.parser)
    s=importlib.util.spec_from_file_location("frozen_mse_dense_parser",a.parser)
    m=importlib.util.module_from_spec(s)
    sys.dont_write_bytecode=True
    s.loader.exec_module(m)
    parsed=m.parse_source(source)
    need(len(parsed["definitions"])==3608 and not parsed["imports"] and not parsed["exports"], "whole exact3608 source")
    need(set(SELECTED)<=set(parsed["definitions"]), "all selected complete functions present")
    bodies={n:{"bytes":len(parsed["definitions"][n]),"sha256":sha(parsed["definitions"][n]),"body":parsed["definitions"][n].decode(),"calls":sorted(parsed["calls"][n])} for n in SELECTED}
    body_pin=dump(out/"complete-current-functions.json",{"source":sp,"parser":pp,"functions":len(parsed["definitions"]),"selected_count":len(bodies),"missing":[],"scope":"Complete selected bodies, not a claim that every transitive callee has been independently reviewed.","selected":bodies})
    report=json.loads(raw)
    need(report["cases"]==192 and report["frames"]==6624 and report["cycles"]==288, "original public192 population")
    ds=report["differences"]
    need(len(ds)==648 and report["difference_count"]==648, "all original differences")
    versions=[d for d in ds if d["path"].endswith(".version")]
    storage=[d for d in ds if d["path"].endswith(".storage_bytes")]
    numeric=[d for d in ds if d["path"].rsplit(".",1)[-1].split("[",1)[0]=="logical_hex"]
    need((len(versions),len(storage),len(numeric))==(270,96,282), "exact complete difference classes")
    need(all(d["path"].split(".",1)[1] in ("cycles[0].input.snapshot.version","cycles[1].input.snapshot.version","held.input.version") for d in versions), "Version roles")
    need(all(d["path"].endswith(".loss.storage_bytes") for d in storage), "all storage differences are loss")
    grouped={}
    for d in versions:
        case,role=d["path"].split(".",1)
        grouped.setdefault(case,{})[role]=(d["native"],d["reference"])
    expected={"cycles[0].input.snapshot.version":(1,0),"cycles[1].input.snapshot.version":(2,1),"held.input.version":(2,1)}
    need(len(grouped)==90 and all(g==expected for g in grouped.values()), "90 complete three-observation Version sequences")
    storage_counts=collections.Counter((d["native"],d["reference"]) for d in storage)
    need(storage_counts=={(4,16):32,(4,24):56,(4,48):8}, "all loss storage value pairs")
    counts=collections.Counter(d["path"].rsplit(".",1)[-1].split("[",1)[0] for d in ds)
    need(counts=={"version":270,"storage_bytes":96,"logical_hex":282}, "no omitted difference")
    original_pin=dump(out/"difference-classification.json",{
      "source":sp,"original_report":rp,"original_status":report["status"],
      "all_original_differences_preserved":True,"cases":192,"frames":6624,"cycles":288,
      "counts":dict(counts),"version_case_count":90,"version_cases":grouped,
      "storage_pairs":[{"native":x,"reference":y,"count":c} for (x,y),c in sorted(storage_counts.items())],
      "storage_differences":storage,"all_original_differences":ds,
      "math_difference_review":"Outside this metadata review; all 282 original logical_hex differences are retained."
    })
    (out/"original-pure-report.json").write_bytes(raw)
    (out/"basis-dense-builder.py").write_bytes(parser_raw)
    official=pathlib.Path(a.official_root)
    official_files={}
    (out/"official").mkdir()
    for name in ("Loss.cpp","source-index.json","LICENSE"):
        br,pin=read(official/name)
        (out/"official"/name).write_bytes(br)
        official_files[name]=pin
    for path,pin in ((a.source,sp),(a.report,rp),(a.parser,pp)):
        reread,_=read(path,(pin["bytes"],pin["sha256"]))
        need(reread==({a.source:source,a.report:raw,a.parser:parser_raw}[path]), "whole physical input reread")
    result={"schema":"heptatorch.mse3608.readonly-metadata-review.v1","status":"PASS","source":sp,"original_report":rp,"parser":pp,
      "selected_complete_functions":len(bodies),"complete_function_capture":body_pin,"classification":original_pin,
      "official_files":official_files,"original_failures_unchanged":True,"all_primary_inputs_fully_reread":True,
      "Torch_executed":False,"HIA_native_executed":False,"compiler_executed":False,"root_production_files_modified":False,
      "qualification":"source and captured-output review only; repair has not been executed or qualified"}
    result_pin=dump(out/"verification.json",result)
    print(json.dumps({"status":"PASS","selected_complete_functions":len(bodies),"cases":192,"differences":648,"version":270,"storage_bytes":96,"logical_hex":282,"report":result_pin,"output":str(out)},sort_keys=True))

if __name__=="__main__":
    main()

