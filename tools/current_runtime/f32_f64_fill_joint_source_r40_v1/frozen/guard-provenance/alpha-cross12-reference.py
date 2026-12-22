"""Bounded actual Torch alpha_cross12 capture; historical production-oracle gates stay open."""
import argparse,contextlib,fcntl,importlib.metadata,importlib.util,io,json,os,stat,sys,traceback
from pathlib import Path
_spec=importlib.util.spec_from_file_location("alpha_common",Path(__file__).with_name("common.py"))
common=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(common)
need,read,put,js,line=common.need,common.read,common.put,common.js,common.line

def main():
    common.guard(site=True)
    parser=argparse.ArgumentParser();parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--inputs-sha256",required=True);a=parser.parse_args()
    root=Path(__file__).parent.parent
    cases,contract,watch=common.fixture(root,a.inputs_sha256)
    lock=open("/var/tmp/HeptaTorch-torch215-finite-oracle-v1.lock","a")
    fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
    a.output.mkdir(parents=True,exist_ok=False)
    rows=[]
    try:
        prefix=Path("/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1")
        raw,manifest_pin=read(prefix/"complete-official-installed-members.json",
          {"bytes":3162732,"sha256":"e4bc12aebab86923dc4226cce46e22101e52fbb86133271e17f6312ab6ac2fd9"})
        watch[manifest_pin["path"]]=manifest_pin
        original=json.loads(raw);members=original["installed_members"]
        need(len(members)==12567 and original["installed_count"]==12567 and original["installed_bytes"]==751277549,
             "complete pinned current installed-member manifest")
        site=prefix/"oracle/lib/python3.12/site-packages";installed={}
        for name,pin in sorted(members.items()):
            _,now=read(site/name,pin)
            need(stat.S_IMODE(int(now["physical"]["st_mode"]))==pin["mode"],"complete installed member mode")
            installed[name]=now
        need(sum(row["bytes"]for row in installed.values())==751277549,"complete installed extent")
        put(a.output/"installed-before.json",js(installed))
        _,exe=read(Path(sys.executable).resolve());watch[exe["path"]]=exe
        for key in("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS"):os.environ[key]="1"
        os.environ["ATEN_CPU_CAPABILITY"]="avx2"
        captured_out,captured_err=io.StringIO(),io.StringIO()
        with contextlib.redirect_stdout(captured_out),contextlib.redirect_stderr(captured_err):
            import torch
        put(a.output/"torch-import.stdout",captured_out.getvalue().encode())
        put(a.output/"torch-import.stderr",captured_err.getvalue().encode())
        need(captured_out.getvalue()==captured_err.getvalue()=="","clean actual fixed Torch import")
        need(torch.__version__=="2.15.0+cpu"and torch.version.git_version=="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
             "actual fixed loaded Torch wheel version and git")
        need(Path(torch.__file__).resolve()==site/"torch/__init__.py","actual fixed installation import")
        torch.set_num_threads(1);torch.set_num_interop_threads(1);torch.manual_seed(1729)
        torch.backends.mkldnn.enabled=False;torch.use_deterministic_algorithms(True)
        need(torch.set_flush_denormal(False)is True,"explicit denormal-preserving reference mode")
        need(torch.backends.cpu.get_cpu_capability()=="AVX2","fixed AVX2 dispatch")
        dist=Path(importlib.metadata.distribution("torch")._path).resolve()
        need(dist==site/"torch-2.15.0+cpu.dist-info","fixed Torch distribution")
        for name in("METADATA","WHEEL","RECORD","direct_url.json","INSTALLER","REQUESTED"):
            raw,row=read(dist/name);watch[row["path"]]=row;put(a.output/"distribution"/name,raw)
        direct=json.loads((dist/"direct_url.json").read_bytes())
        need(direct["url"]=="https://download-r2.pytorch.org/whl/cpu/torch-2.15.0%2Bcpu-cp312-cp312-manylinux_2_28_x86_64.whl"
             and direct["archive_info"]["hashes"]["sha256"]=="0955c7e3446326293f48af18fad67872fa31dee5a36a87690eb9e5be8b465be3",
             "fixed actual distribution wheel origin")
        process={"pid":str(os.getpid()),"cwd":str(Path.cwd()),"argv":list(sys.orig_argv),
                 "sys_executable":sys.executable,"sys_prefix":sys.prefix,"sys_base_prefix":sys.base_prefix,
                 "python_version":sys.version,"environment":{key:os.environ.get(key)for key in
                 ("OMP_NUM_THREADS","MKL_NUM_THREADS","OPENBLAS_NUM_THREADS","ATEN_CPU_CAPABILITY")},
                 "threads":1,"interop_threads":1,"deterministic_algorithms":True,
                 "mkldnn_enabled":False,"flush_denormal":False,"population_processes":1,
                 "warning_once_state":"fresh process, fixed complete case order"}
        put(a.output/"actual-process.json",js(process));put(a.output/"before.maps",Path("/proc/self/maps").read_bytes())
        put(a.output/"inputs-before.json",js(watch))
        observer=common.load(root/"source/observer.py","frozen_real_alpha_observer")
        with(a.output/"case-results.jsonl").open("xb")as stream:
            for index,case in enumerate(cases):
                row=observer.observe(torch,None,case)
                need(row["semantic"]["case_id"]==case["id"],"exact frozen case identity")
                stream.write(line(row));stream.flush();rows.append(row)
                if index%64==0:print(json.dumps({"completed":index+1,"mode":"actual-Torch","cases":12}),flush=True)
            os.fsync(stream.fileno())
        installed_after={}
        for name,old in installed.items():
            _,now=read(site/name,old);need(now==old,"all installed member bytes and nine fields unchanged")
            installed_after[name]=now
        put(a.output/"installed-after.json",js(installed_after))
        put(a.output/"inputs-after.json",js(common.unchanged(watch)))
        put(a.output/"after.maps",Path("/proc/self/maps").read_bytes())
        validity=[]
        for case,row in zip(cases,rows):
            semantic=row["semantic"];issues=[]
            if "body_error"in semantic:issues.append({"body_error":semantic["body_error"]})
            operation=semantic.get("operation_result",{})
            if operation.get("status")not in("RAISED","RETURNED"):issues.append({"operation_envelope":operation})
            if operation.get("status")=="RAISED"and not all(isinstance(operation.get(k),str)for k in("type","message")):issues.append({"operation_exception":operation})
            if any(item["status"]!="RELEASED"for item in semantic["cleanup"]):issues.append({"cleanup":semantic["cleanup"]})
            if operation.get("status")=="RETURNED":
                steps=semantic.get("backwards",[])
                if len(steps)!=case["backwards"]:issues.append({"backward_population":len(steps)})
                for step in steps:
                    backward=step["backward"]
                    if backward["status"]not in("RAISED","RETURNED"):issues.append({"backward_envelope":step})
                    for grad in step["gradients"]:
                        if grad.get("status")not in("RAISED","RETURNED"):issues.append({"gradient_envelope":grad})
                        elif grad["status"]=="RETURNED"and(type(grad.get("defined"))is not bool or(grad["defined"]is False)!=(grad.get("gradient")is None)):
                            issues.append({"gradient_definition_envelope":grad})
            if issues:validity.append({"case_id":case["id"],"issues":issues})
        put(a.output/"population-validity.json",js(validity))
        report={"schema":"heptatorch.alpha-viewcross12.actual-Torch-capture.r39.v1",
                "status":"COMPLETE_BOUNDED_TORCH_CAPTURE_STRICT_PIP_RECEIPT_NOT_YET_ADMITTED",
                "cases":len(rows),"groups":contract["groups"],"population_valid":not validity,
                "population_issues":len(validity),"torch_version":torch.__version__,
                "torch_git":torch.version.git_version,"source_audit_upstream_git":"31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457",
                "cpu_capability":torch.backends.cpu.get_cpu_capability(),"installed_members":12567,
                "installed_bytes":751277549,"actual_installed_full_bytes_and_nine_fields_unchanged":True,
                "installation_observation_is_new":True,"original_eleven_check_gate_executed":False,
                "original_pip_install_receipt_admitted":False,"official_wheel_archive_read_this_run":False,
                "production_oracle_qualified":False,"no_old_qualification_transferred":True,
                "native_executed":False,"expected_numerical_outputs_computed_in_Python":False,
                "all_numerical_expected_observations_from_actual_Torch":True,
                "NaN_or_signed_zero_normalization":False,"case_results":read(a.output/"case-results.jsonl")[1],
                "fixture_inputs_sha256":a.inputs_sha256,"process":process,
                "historical68_reexecuted_or_modified":False,"full_pytorch_parity_claimed":False}
        put(a.output/"report.json",js(report))
        print(json.dumps({key:report[key]for key in("status","cases","population_valid","population_issues","torch_version","torch_git")}),flush=True)
        need(not validity,"complete actual public outcome envelopes; no preselected success, rejection, or defined-gradient verdict")
    except BaseException:
        put(a.output/"failure.json",js({"status":"FAIL","completed":len(rows),"traceback":traceback.format_exc()}))
        raise
    finally:
        fcntl.flock(lock,fcntl.LOCK_UN);lock.close()
if __name__=="__main__":main()
