"""Independent read-only closure of the actual P8 Oracle and every original process/source identity."""
import hashlib,importlib.util,json,os,shutil,stat,sys,time,traceback
from pathlib import Path
P=Path("/tmp/HeptaTorch-common2778-desktop-oracle-v8")
S=Path("/tmp/HeptaTorch-common2778-desktop-constraint-source-v8")
N=Path("/tmp/HeptaTorch-common2778-numpy-ranges-v1")
OUT=Path("/tmp/HeptaTorch-common2778-P8-complete-readback-v1")
def need(x,m):
    if not x:raise ValueError(m)
def ident(p):
    p=Path(p);a=p.stat()
    need(p.is_file() and not p.is_symlink(),"regular immutable input")
    with p.open("rb") as f:h=hashlib.file_digest(f,"sha256").hexdigest()
    b=p.stat()
    need((a.st_dev,a.st_ino,a.st_mode,a.st_size,a.st_mtime_ns,a.st_ctime_ns)==(b.st_dev,b.st_ino,b.st_mode,b.st_size,b.st_mtime_ns,b.st_ctime_ns),"input changed while read")
    return dict(bytes=b.st_size,sha256=h,mode=stat.S_IMODE(b.st_mode),device=b.st_dev,inode=b.st_ino,mtime_ns=b.st_mtime_ns,ctime_ns=b.st_ctime_ns)
def save(name,value):
    with (OUT/name).open("x") as f:json.dump(value,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
def load(path,name):
    p=Path(path);pin=ident(p)
    spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    need(ident(p)==pin,"complete imported source unchanged");return m
def no_execution(event,args):
    if event in ("subprocess.Popen","os.system","os.exec","os.posix_spawn"):raise RuntimeError("pure readback never starts native, Torch or child execution")
sys.addaudithook(no_execution)
need(__debug__ and sys.flags.isolated and sys.flags.dont_write_bytecode,"real isolated reader")
need(not OUT.exists(),"fresh complete readback output")
OUT.mkdir()
started=time.monotonic()
try:
    mem=int(next(x.split()[1] for x in Path("/proc/meminfo").read_text().splitlines() if x.startswith("MemAvailable:")))*1024
    need(shutil.disk_usage(OUT).free>=2<<30 and mem>=2<<30,"explicit read-only2GiB disk/memory startup")
    initial=dict(disk_free_bytes=shutil.disk_usage(OUT).free,memory_available_bytes=mem)
    report=json.loads((P/"report.json").read_bytes());permissions=json.loads((P/"permissions-execution/report.json").read_bytes())
    need(report["status"]=="PASS_FRESH_OFFICIAL_ORACLE_INSTALLATION" and report["sources_unchanged"] is True,"actual original installation terminal")
    need(permissions["status"]=="PASS_FRESH_ORIGINAL_ORACLE_EXPLICIT_0022_AND_ACTUAL_P5_URL_CONSTRAINTS"
      and permissions["actual_current_creation_mask"]==0o022 and permissions["whole_original_installer_source_preserved"]
      and permissions["whole_original_installer_inverse"]["whole_original_installer_inverse"]
      and permissions["actual_Torch_invocation_adds_standard_fixed_constraints"]
      and permissions["all_original_modes_and_eleven_predicates_unchanged"] and not permissions["manual_installed_file_permission_repair"],"explicit P8 creation profile")
    need(ident(P/"report.json")==permissions["original_installation_report"],"complete installation receipt identity")
    need(not (P/"failure.json").exists() and not (P/"permissions-execution/failure.json").exists(),"new actual environment succeeded without hidden failure")
    before={}
    def capture(p):
        p=Path(p);pin=ident(p);before[str(p)]=pin;return pin
    for path,pin in permissions["source_inputs"].items():
        need(ident(path)==pin,"every original and added permission producer");before[path]=pin
    for path,pin in json.loads((P/"frozen-installation-inputs.json").read_bytes()).items():
        actual=capture(P/path);need(actual["bytes"]==pin["bytes"] and actual["sha256"]==pin["sha256"],"whole original installer fixed input")
    static_lock=json.loads((P/"permissions/source-lock.json").read_bytes())
    old_creation=Path("/tmp/HeptaTorch-common2778-desktop-creation-mask-source-v7")
    for name,pin in static_lock["original_v7_sources"].items():
        value=capture(old_creation/name);need(value["bytes"]==pin["bytes"] and value["sha256"]==pin["sha256"],"all complete prior creation-profile producers retained")
    constraint_file=P/"permissions/resolved-dependencies.txt";capture(constraint_file)
    cp=load(P/"permissions/constraint_profile.py","P8_actual_standard_constraint_reader")
    selected=cp.check_constraints(constraint_file.read_bytes(),(P/"actual-P5-dependency-census.json").read_bytes())
    need(len(selected)==9,"only all actual nine fixed dependencies")
    plan=json.loads((P/"plan.json").read_bytes());capture(P/"plan.json")
    actual_plan={x["name"]:x for x in plan["stages"]}
    process_summaries={}
    expected=("fresh-venv","official-torch-install","official-numpy-install","complete-reference-verification")
    need(tuple(report["processes"])!=() and set(report["processes"])==set(expected),"every original actual stage")
    timeouts=(120,600,180,240)
    for name,deadline in zip(expected,timeouts):
        directory=P/"processes"/name
        runner=json.loads((directory/"runner.json").read_bytes());request=json.loads((directory/"request.json").read_bytes())
        need(runner==report["processes"][name] and request["timeout_seconds"]==deadline
          and runner["argv"]==request["argv"]==actual_plan[name]["argv"]
          and actual_plan[name]["timeout"]==deadline,"original exact actual plan/process/argv and deadline")
        need(runner["started"] and runner["exit_code"]==0 and runner["stdout_EOF"] and runner["stderr_EOF"]
          and not runner.get("timed_out") and not runner.get("resource_violation") and not runner["forced_cleanup"]
          and not runner["cleanup_errors"] and not runner["running_descendants_after_cleanup"],"every complete original process predicate")
        if name=="complete-reference-verification":need(runner["stderr_bytes"]==0,"strict original verification stderr")
        for stream in ("stdout","stderr"):
            pin=capture(directory/("runner."+stream))
            need((pin["bytes"],pin["sha256"])==(runner[stream+"_bytes"],runner[stream+"_sha256"]),"whole process stream")
        resources=json.loads((directory/"resources.json").read_bytes());profile=resources["profile"]
        need(resources["final_violation"] is None and resources["actual_process_resource_violation"] is None
          and profile["startup_disk_bytes"]==3<<30 and profile["startup_memory_bytes"]==3<<30
          and profile["running_disk_reserve_bytes"]==2<<30 and profile["running_memory_reserve_bytes"]==2<<30
          and profile["output_cap_bytes"]==1280<<20 and profile["stop_before_output_bytes"]==1216<<20
          and profile["sampling_seconds"]==2,"all complete original stage resource predicates")
        capture(directory/"runner.json");capture(directory/"request.json");capture(directory/"resources.json")
        process_summaries[name]=dict(elapsed_seconds=runner["elapsed_seconds"],stdout_bytes=runner["stdout_bytes"],stderr_bytes=runner["stderr_bytes"],original_timeout_seconds=deadline)
    v=json.loads((P/"verification/report.json").read_bytes());capture(P/"verification/report.json")
    need(v["status"]=="PASS_COMPLETE_FIXED_ORACLE_INSTALLATION" and len(v["oracle_provenance"]["checks"])==11
      and all(x is True for x in v["oracle_provenance"]["checks"].values()) and v["oracle_provenance"]["status"]=="PASS","all actual original eleven provenance predicates")
    need(v["immutable_installed_members"]==12567 and v["immutable_installed_bytes"]==751277549
      and v["full_wheel_member_count"]==13337 and v["full_wheel_crc_verified"] and v["fresh_install"]
      and not v["copied_old_environment"] and not v["native_executed"],"entire original fixed installation scope")
    ri=load(P/"source/tests/rankn_float_unary_v1/reference_identity.py","P8_original_file_reader")
    left=P/"verification/installed-before.json";right=P/"verification/installed-after.json"
    need(ri.file_identity(left)==v["complete_installed_before"] and ri.file_identity(right)==v["complete_installed_after"],"full inventories unchanged")
    a=json.loads(left.read_bytes());b=json.loads(right.read_bytes());need(a==b and len(a)==12567,"every complete original before/after identity")
    for pin in a.values():need(ri.file_identity(pin["path"])==pin,"current exact physical installed member")
    need(v["loaded_members_before"]==v["loaded_members_after"] and len(v["loaded_members_after"])==3,"all complete loaded identities")
    for pin in v["loaded_members_after"].values():need(ri.file_identity(pin["path"])==pin,"actual loaded original file remains exact")
    for key in ("maps_before","maps_after"):
        pin=v[key];need(ri.file_identity(pin["path"])==pin,"complete actual original maps")
    need(ri.file_identity(v["whole_wheel"]["path"])==v["whole_wheel"],"actual whole official wheel remains exact")
    for path in (left,right,P/"verification/loaded-before.maps",P/"verification/loaded-after.maps",P/"permissions-execution/start.json",P/"permissions-execution/creation-mask-final.json"):
        capture(path)
    np_report=json.loads((N/"report.json").read_bytes());capture(N/"report.json")
    dependency=load(P/"dependency_cache.py","P8_complete_original_dependency_reader")
    for path,pin in np_report["source_inputs"].items():
        dependency.check_file(path,pin);before[path]=ident(path)
    np_status=np_report["status"];need(np_status=="PASS_BOUNDED_EXACT_URL_RANGE_TRANSPORT","actual complete NumPy transport")
    capture(P/"permissions-execution/report.json");capture(P/"report.json");capture(P/"frozen-installation-inputs.json")
    need(all(ident(path)==pin for path,pin in before.items()),"complete before/after producer and report identity")
    pip_now=json.loads((P/"source/build/pytorch-install.json").read_bytes())
    pip_old=json.loads((dependency.ROOT/"original-P5-pip-report.json").read_bytes())
    def norm(name):return name.lower().replace("_","-")
    old_rows={norm(x["metadata"]["name"]):x for x in pip_old["install"]}
    now_rows={norm(x["metadata"]["name"]):x for x in pip_now["install"]}
    need(set(old_rows)==set(now_rows) and len(now_rows)==10,"all actual real ten installed distributions")
    site=P/"environment/lib/python3.12/site-packages"
    from email.parser import BytesParser
    dist={}
    for directory in site.glob("*.dist-info"):
        m=BytesParser().parsebytes((directory/"METADATA").read_bytes())
        name=norm(m["Name"])
        need(name not in dist,"unique actual installed distribution");dist[name]=directory
    metadata_effects=[]
    for name,row in now_rows.items():
        old_row=old_rows[name]
        need(row["metadata"]==old_row["metadata"] and row["requested"]==old_row["requested"]
          and row["download_info"]["url"]==old_row["download_info"]["url"]
          and row["download_info"]["archive_info"]["hashes"]==old_row["download_info"]["archive_info"]["hashes"],"whole actual genuine pip METADATA/URL/SHA/requested")
        need(row["is_direct"] is True,"actual explicit URL candidate report")
        direct=dist[name]/"direct_url.json";raw=json.loads(direct.read_bytes());capture(direct)
        need(raw["url"]==row["download_info"]["url"]
          and raw["archive_info"]["hashes"]==row["download_info"]["archive_info"]["hashes"],"actual pip-generated complete dependency PEP610 URL/hash")
        metadata_effects.append(dict(name=name,previous_is_direct=old_row["is_direct"],actual_is_direct=row["is_direct"],
          requested=row["requested"],actual_PEP610=str(direct),manual_metadata_written=False))
    capture(P/"source/build/pytorch-install.json");capture(P/"source/build/pytorch-reference-support-install.json")
    need(all(ident(path)==pin for path,pin in before.items()),"entire original and explicit new lineage remains exact after actual metadata readback")
    need("torch" not in sys.modules and "numpy" not in sys.modules,"reader did not import Oracle or execute numerical work")
    result=dict(schema="heptatorch.common2778.P8.complete-readback.v1",
      status="PASS_ORIGINAL_ELEVEN_ALL12567_CURRENT_MEMBERS_AND_COMPLETE_PROCESS_CUSTODY",
      interpreter=report["interpreter"],original_installation_report=before[str(P/"report.json")],
      explicit_creation_mask_profile=permissions["status"],original_eleven_checks=v["oracle_provenance"]["checks"],
      complete_installed_members=12567,complete_installed_bytes=751277549,
      original_wheel_members=13337,whole_wheel=v["whole_wheel"],loaded_members=v["loaded_members_after"],
      original_processes=process_summaries,actual_dependency_metadata_effects=metadata_effects,complete_numpy_external_source_inputs=np_report["source_inputs"],
      inputs=before,all_inputs_unchanged=True,initial_resources=initial,elapsed_seconds=time.monotonic()-started,
      Torch_imports=0,native_executed=False,new_numeric_qualification=False,
      old_P5_P6_P7_failures_reclassified=False,installed_files_modified=False)
    save("report.json",result);print(json.dumps({k:result[k] for k in ("status","complete_installed_members","elapsed_seconds","interpreter")}),flush=True)
except BaseException:
    save("failure.json",dict(status="FAIL_P8_INDEPENDENT_READBACK_RETAINED",traceback=traceback.format_exc()));raise
