"""Independent bounded sum-overloads32 Torch capture. Historical production gates stay open."""
import argparse,contextlib,fcntl,hashlib,importlib.metadata,importlib.util,io,json,os,stat,sys,traceback
from pathlib import Path
_common_path=Path(__file__).resolve().parent/"common.py"
_common_bytes=_common_path.read_bytes()
if len(_common_bytes)!=3518 or hashlib.sha256(_common_bytes).hexdigest()!="095652791dc6d720542ad4bcc16d34cc3e34ef8e25b4195567fee86ba3236659":raise SystemExit("common exact bytes")
_spec=importlib.util.spec_from_file_location("sum_overloads32_common",_common_path)
common=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(common)
need,read,put,js,line=common.need,common.read,common.put,common.js,common.line

def main():
    os.umask(0o077);common.guard(site=True)
    parser=argparse.ArgumentParser();parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--inputs-sha256",required=True);a=parser.parse_args()
    root=Path(__file__).resolve().parent.parent
    cases,contract,watch=common.fixture(root,a.inputs_sha256)
    lock_path=Path("/var/tmp/HeptaTorch-torch215-finite-oracle-v1.lock")
    lock_fd=os.open(lock_path,os.O_RDWR|os.O_CREAT|os.O_NOFOLLOW,0o600)
    need(stat.S_ISREG(os.fstat(lock_fd).st_mode)and os.fstat(lock_fd).st_nlink==1,"regular single-link shared finite-oracle lock")
    fcntl.flock(lock_fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
    need(a.output.is_absolute()and not a.output.exists(),"new absolute capture namespace")
    a.output.mkdir(parents=True,exist_ok=False)
    rows=[]
    try:
        prefix=Path("/tmp/HeptaTorch-original35-ai395-original-oracle-prefix-v1")
        need(sys.prefix==str(prefix/"oracle")and sys.version_info[:3]==(3,12,16),"same fixed Python prefix and version")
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
        for pin in contract["preserved_node12_inputs"]:
            _,now=read(Path(pin["path"]),pin);watch[now["path"]]=now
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
            raw,pin=read(dist/name);watch[pin["path"]]=pin;put(a.output/"distribution"/name,raw)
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
        observer=common.load(root/"source/observer.py","sum_overloads32_observer")
        with(a.output/"case-results.jsonl").open("xb")as stream:
            for case in cases:
                row=observer.observe(torch,torch,case)
                stream.write(line(row));stream.flush();rows.append(row)
            os.fsync(stream.fileno())
        installed_after={}
        for name,old in installed.items():
            _,now=read(site/name,old);need(now==old,"all installed member bytes and nine fields unchanged")
            installed_after[name]=now
        put(a.output/"installed-after.json",js(installed_after))
        put(a.output/"inputs-after.json",js(common.unchanged(watch)))
        put(a.output/"after.maps",Path("/proc/self/maps").read_bytes())
        validity=[]
        need(len(rows)==32 and len({row["case_id"]for row in rows})==32,"all fixed cases captured once in order")
        for case,row in zip(cases,rows):
            if row["case_id"]!=case["id"]or row["dtype"]!=case["dtype"]or row["scenario"]!=case["scenario"]or row["status"]!="CAPTURED":
                validity.append({"case_id":case["id"],"problem":"setup, observer or case identity","actual":row})
                continue
            actions=[item["action"]for item in row["events"]]
            needed={"input.values","input.shape","input.dtype","sum.call","after_call.base.values","after_call.base.version","after_call.base.grad"}
            call_rows=[item for item in row["events"]if item["action"]=="sum.call"]
            if len(call_rows)==1 and call_rows[0]["status"]=="RETURNED":needed.update({"backward_1","backward_2","before_backward.grad_fn_1","after_backward_2.grad_fn_2","held_nodes_after_backwards"})
            if len(actions)!=len(set(actions))or not needed.issubset(actions):validity.append({"case_id":case["id"],"problem":"incomplete or duplicated operation observations"})
            for item in row["events"]:
                if item["status"]not in("RETURNED","RAISED","UNAVAILABLE"):validity.append({"case_id":case["id"],"problem":"unknown observed status","item":item})
        put(a.output/"population-validity.json",js(validity))
        report={"schema":"heptatorch.sum-overloads32.actual-Torch-reference.r40.v1",
                "status":"COMPLETE_BOUNDED_TORCH_CAPTURE_STRICT_PIP_RECEIPT_NOT_YET_ADMITTED",
                "cases":len(rows),"groups":{"float32":16,"float64":16},"population_valid":not validity,"population_issues":len(validity),
                "torch_version":torch.__version__,"torch_git":torch.version.git_version,
                "source_audit_upstream_git":"31a77fc9c0a7c6fff15a1ff58c743f53b1a9d457","cpu_capability":torch.backends.cpu.get_cpu_capability(),
                "installed_members":12567,"installed_bytes":751277549,"actual_installed_full_bytes_and_nine_fields_unchanged":True,
                "installation_observation_is_new":True,"original_eleven_check_gate_executed":False,
                "original_pip_install_receipt_admitted":False,"official_wheel_archive_read_this_run":False,
                "production_oracle_qualified":False,"no_old_qualification_transferred":True,"native_executed":False,
                "expected_tensor_values_or_node_names_computed_in_Python":False,"all_expected_observations_from_actual_Torch":True,
                "wrapper_identity_type_name_are_observed_Python_semantics":True,"node_kind_mapping_guessed":False,
                "NaN_or_signed_zero_normalization":False,"case_results":read(a.output/"case-results.jsonl")[1],
                "fixture_inputs_sha256":a.inputs_sha256,"process":process,"preserved_node12_inputs_full_bytes_nine_fields_unchanged":True,
                "original12_24_40_28_observers_or_references_modified":False,"full_pytorch_parity_claimed":False}
        put(a.output/"report.json",js(report))
        print(json.dumps({key:report[key]for key in("status","cases","population_valid","population_issues","torch_version","torch_git","case_results")}),flush=True)
        need(not validity,"complete public operation envelopes; no preselected success, error, node name or gradient verdict")
    except BaseException:
        put(a.output/"failure.json",js({"status":"FAIL","completed":len(rows),"traceback":traceback.format_exc()}));raise
    finally:
        fcntl.flock(lock_fd,fcntl.LOCK_UN);os.close(lock_fd)
if __name__=="__main__":main()
