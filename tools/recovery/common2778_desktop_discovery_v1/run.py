"""Run all three complete original discovery populations in the qualified physical H Oracle."""
import argparse,gzip,hashlib,importlib.util,json,sys,time,traceback
from pathlib import Path
SOURCE=Path("/tmp/HeptaTorch-common2778-desktop-discovery-source-v1")
ROOT=SOURCE/"HeptaTorch"
ORACLE=Path("/tmp/HeptaTorch-common2778-desktop-oracle-v8")
READBACK=Path("/tmp/HeptaTorch-common2778-P8-complete-readback-v1/report.json")
LOCK=Path("/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/build/strict-oracle.lock")
def need(x,m):
    if not x:raise ValueError(m)
def pin(p):
    p=Path(p);a=p.stat()
    with p.open("rb") as f:h=hashlib.file_digest(f,"sha256").hexdigest()
    b=p.stat();need((a.st_dev,a.st_ino,a.st_size,a.st_mode,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_size,b.st_mode,b.st_mtime_ns,b.st_ctime_ns),"whole unchanged input")
    return dict(bytes=b.st_size,sha256=h)
def load(p,n):
    spec=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def save(p,x):
    with p.open("x") as f:json.dump(x,f,sort_keys=True,indent=2);f.write("\n")
def main():
    parser=argparse.ArgumentParser(allow_abbrev=False);parser.add_argument("--output",type=Path,required=True);args=parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode,"real isolated coordinator")
    need(not args.output.exists(),"fresh new physical reference roots")
    before=json.loads((SOURCE/"source-preflight.json").read_bytes())
    need(before["status"]=="PASS_FULL_ORIGINAL_SOURCE_INVERSES_AND_ALL_POPULATIONS_SOURCE_ONLY","complete actual source preflight")
    inputs=before["source_inputs"]
    def source_check():need(all(pin(p)==v for p,v in inputs.items()),"every full original and explicit path-only producer")
    source_check()
    original=json.loads((ORACLE/"verification/report.json").read_bytes());readback=json.loads(READBACK.read_bytes())
    need(original["status"]=="PASS_COMPLETE_FIXED_ORACLE_INSTALLATION" and original["fresh_install"]
      and not original["copied_old_environment"] and original["full_wheel_crc_verified"]
      and original["full_wheel_member_count"]==13337 and original["immutable_installed_members"]==12567
      and len(original["oracle_provenance"]["checks"])==11 and all(original["oracle_provenance"]["checks"].values()),"all original actual P8 Oracle predicates")
    need(readback["status"]=="PASS_ORIGINAL_ELEVEN_ALL12567_CURRENT_MEMBERS_AND_COMPLETE_PROCESS_CUSTODY","complete independent P8 physical custody")
    ri=load(ORACLE/"source/tests/rankn_float_unary_v1/reference_identity.py","whole_original_physical_reader")
    def physical_check():
        inv=ORACLE/"verification/installed-after.json"
        need(ri.file_identity(inv)==original["complete_installed_after"],"complete original inventory bytes and physical identity")
        values=json.loads(inv.read_bytes());need(len(values)==12567,"all current installed members")
        need(all(ri.file_identity(x["path"])==x for x in values.values()),"every current physical installed member")
        need(ri.file_identity(original["whole_wheel"]["path"])==original["whole_wheel"],"whole fixed official wheel")
        need(all(ri.file_identity(x["path"])==x for x in original["loaded_members_after"].values()),"entire actual loaded original files")
    physical_check()
    module=load(ROOT/"tests/current_runtime_process.py","full_original_bounded_process")
    py=ORACLE/"environment/bin/python"
    plans=[
      ("base289","tests/rankn_inplace_not_v1/discovery_resource.py","tests/rankn_inplace_not_v1/discover_reference.py",289,578),
      ("float226","tests/rankn_inplace_logical_float_discovery_v1/resource.py","tests/rankn_inplace_logical_float_discovery_v1/producer.py",226,238),
      ("AD48","tests/rankn_inplace_logical_ad_discovery_v2/resource.py","tests/rankn_inplace_logical_ad_discovery_v2/producer.py",48,48)]
    args.output.mkdir(parents=True,exist_ok=False)
    complete={}
    save(args.output/"request.json",dict(original_oracle_report=pin(ORACLE/"verification/report.json"),independent_Oracle_readback=pin(READBACK),interpreter=str(py),source_inputs=inputs,lock=str(LOCK),native_executed=False))
    try:
        for name,wrapper,producer,cases,rows in plans:
            source_check();reference=args.output/name;control=args.output/(name+"-control")
            child=[str(py),"-I","-B",str(ROOT/producer),"--output",str(reference),"--oracle-lock",str(LOCK)]
            argv=["/usr/bin/python3","-I","-S","-B",str(ROOT/wrapper),"--kind","reference-discovery","--output",str(reference),"--control",str(control),"--"]+child
            save(args.output/(name+"-argv.json"),dict(actual_outer_argv=argv,actual_child_argv=child,original_inner_timeout_seconds=300,original_numeric_and_resource_bodies_unchanged=True))
            rec=module.execute(argv,args.output/(name+"-process"),360,cwd=ROOT)
            save(args.output/(name+"-process.json"),rec)
            need(rec["started"] and rec["exit_code"]==0 and rec["stdout_EOF"] and rec["stderr_EOF"] and rec["stderr_bytes"]==0
              and not rec.get("timed_out") and not rec.get("resource_violation") and not rec["forced_cleanup"]
              and not rec["cleanup_errors"] and not rec["running_descendants_after_cleanup"],"whole actual original discovery process "+name)
            actual=json.loads((reference/"report.json").read_bytes())
            expected={"base289":"PASS_COMPLETE_ACTUAL_DISCOVERY_CAPTURE","float226":"PASS_COMPLETE_ACTUAL_FLOATING_DISCOVERY_CAPTURE","AD48":"PASS_COMPLETE_ACTUAL_AD_GRAPH_CAPTURE"}[name]
            need(actual["status"]==expected and actual["cases"]==cases and actual["observation_rows"]==rows,"complete original fixed population")
            need(actual["interpreter"]==str(py) and actual["torch_version"]=="2.15.0+cpu" and actual["torch_git"]=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e" and actual["cpu_capability"]=="AVX2","actual new physical P8 Oracle")
            need(actual["loaded_members_before"]==actual["loaded_members_after"],"all original actual loaded-file observations")
            with gzip.open(reference/"observations.jsonl.gz","rt",encoding="utf-8") as stream:
                observed=[json.loads(line) for line in stream]
            need(len(observed)==rows and len({(x["id"],x.get("operator")) for x in observed})==rows,"every complete row through gzip EOF")
            for p,value in actual["outputs"].items():need(pin(reference/p)==value,"every complete original captured output")
            if name=="base289":need(actual["actual_Torch_calls"]==1156,"all original base calls")
            elif name=="float226":need(actual["actual_inplace_Torch_calls"]==476,"all original floating calls")
            else:
                need(actual["counts"]["logical_not"]==96 and actual["counts"]["graph_construction"]==288 and actual["counts"]["nonleaf_neg"]==12 and actual["counts"]["backward"]==384,"all original AD graph/mutation/backward calls")
                need(actual["physical_sources_before"]==actual["physical_sources_after"],"entire original AD source census")
            source_check()
            complete[name]=dict(report=pin(reference/"report.json"),path=str(reference),process=rec,cases=cases,rows=rows,actual_status=actual["status"])
            print(json.dumps(dict(stage=name,status=actual["status"],cases=cases,rows=rows)),flush=True)
        physical_check();source_check()
        save(args.output/"report.json",dict(schema="heptatorch.common2778.desktop-fresh-discovery.v1",status="PASS_ALL_ORIGINAL_289_226_48_FRESH_H_CAPTURES",populations=complete,
          actual_original_installed_members_rechecked_before_after=12567,all_original_source_inputs_unchanged=True,source_inputs=inputs,
          original_numeric_resource_predicates_unchanged=True,existing_Primary_references_modified=False,qualification_transferred=False,
          actual_interpreter=str(py),native_executed=False,numeric_native_qualification=False,full_pytorch_rewrite_complete=False))
    except BaseException:
        save(args.output/"failure.json",dict(status="FAIL_FRESH_H_DISCOVERY_RETAINED",completed=complete,traceback=traceback.format_exc()));raise
if __name__=="__main__":main()
