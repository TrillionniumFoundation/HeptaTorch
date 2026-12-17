#!/usr/bin/env python3
"""Execute the complete original paired cold builder under an explicit bounded profile."""
import hashlib,importlib.util,json,os,stat,sys,time,traceback
from pathlib import Path
ROOT=Path("/tmp/HeptaTorch-current-f64-sgd-parameter-nan-source-v1/repository")
OUT=Path("/tmp/HeptaTorch-current-f64-sgd-parameter-nan-source-v1/paired-cold")
SOURCES=Path("/tmp/HeptaTorch-current-saved3125-paired-H-v1/sources")
PARENT=Path("/tmp/HeptaTorch-current-f64-retained3150-paired-H-v1/paired-cold/build/composed/aggregate.hepta")
PARENT3147=Path("/tmp/HeptaTorch-current-f64-sgd-nan3147-paired-H-v1/paired-cold/build/composed/aggregate.hepta")
PARENT3146=Path("/tmp/HeptaTorch-current-f64-zero3146-paired-H-v1/paired-cold/build/composed/aggregate.hepta")
PARENT3143=Path("/tmp/HeptaTorch-current-f64-clone3143-paired-H-v1/paired-cold/build/composed/aggregate.hepta")
PARENT3131=Path("/tmp/HeptaTorch-unified3131-saved-sgd-paired-H-v2/paired-cold/build/composed/aggregate.hepta")
COMPILER=Path("/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/parent2662/native/toolchain/stack-module-compiler")
LINKER=Path("/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/parent2662/native/toolchain/stack-linker-session")
def need(v,m):
 if not v:raise ValueError(m)
def pin(p):
 p=Path(p);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"ordinary complete input")
 with p.open("rb") as f:digest=hashlib.file_digest(f,"sha256").hexdigest()
 b=p.lstat();need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_mode","st_size","st_mtime_ns","st_ctime_ns")),"stable whole input")
 return dict(bytes=b.st_size,sha256=digest)
def save(p,v):
 with p.open("x") as f:json.dump(v,f,sort_keys=True,indent=2,allow_nan=False);f.write("\n")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"real isolated controller")
OUT.mkdir(exist_ok=False)
paths=sorted(p for p in ROOT.rglob("*") if p.is_file())
paths += [PARENT,PARENT3147,PARENT3146,PARENT3143,PARENT3131,SOURCES/"3125.hepta",SOURCES/"3118.hepta",SOURCES/"3061.hepta",SOURCES/"2812.hepta",SOURCES/"3112.hepta",COMPILER,LINKER,Path(__file__).resolve()]
before={str(p):pin(p) for p in paths};save(OUT/"inputs-before.json",before)
need(before[str(COMPILER)]==dict(bytes=729088,sha256="b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"),"full original compiler")
need(before[str(LINKER)]==dict(bytes=450560,sha256="63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"),"full original linker16")
need(before[str(ROOT/"tools/ci/common2699_original_groups_v1/resource.py")]==dict(bytes=7709,sha256="20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"),"whole original resource implementation")
need(before[str(ROOT/"tests/current_runtime_process.py")]==dict(bytes=9586,sha256="36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"),"whole original precise process supervisor")
spec=importlib.util.spec_from_file_location("current_f64_parameter_nan_complete_resource",ROOT/"tools/ci/common2699_original_groups_v1/resource.py")
resource=importlib.util.module_from_spec(spec);spec.loader.exec_module(resource)
limits=dict(schema="heptatorch.current-f64-parameter-nan3151.explicit-paired-cold-budget.v1",
 startup_disk_bytes=1<<30,disk_reserve_bytes=512<<20,startup_memory_bytes=2<<30,memory_reserve_bytes=2<<30,
 group_output_cap_bytes=512<<20,stop_before_group_bytes=480<<20,sample_interval_seconds=2,timeout_seconds=600)
argv=[sys.executable,"-I","-S","-B",str(ROOT/"tools/current_runtime/current_f64_sgd_parameter_nan_v1/build.py"),
 "--project",str(ROOT),"--parent",str(PARENT),"--parent3147",str(PARENT3147),"--parent3146",str(PARENT3146),"--parent3143",str(PARENT3143),"--parent3131",str(PARENT3131),"--parent3125",str(SOURCES/"3125.hepta"),"--chain-parent",str(SOURCES/"3118.hepta"),"--saved-donor",str(SOURCES/"3061.hepta"),
 "--seed-parent",str(SOURCES/"2812.hepta"),"--base3112",str(SOURCES/"3112.hepta"),
 "--compiler",str(COMPILER),"--linker-image16",str(LINKER),"--output",str(OUT/"build"),"--timeout","600"]
save(OUT/"request.json",dict(argv=argv,profile=limits,original_paired_builder_all_object_comparisons_unchanged=True,
 explicit_new_paired_output_budget=True,not_an_inherited_single_build_budget=True))
started=time.monotonic();report=dict(schema="heptatorch.current-f64-parameter-nan3151.actual-paired-cold.v1",status="RUNNING",native_executed=False,Torch_executed=False,numerical_qualification_claimed=False)
try:
 initial=resource.observation(OUT,OUT);save(OUT/"startup-resource.json",dict(actual=initial,profile=limits))
 need(resource.violation(initial,limits,startup=True) is None,"explicit complete paired cold startup reserves")
 result=resource.execute(argv,OUT/"control",600,OUT,OUT,limits)
 report["process"]=result
 need(result.get("started") and result.get("exit_code")==0 and result.get("stdout_EOF") is True and result.get("stderr_EOF") is True
  and not any(result.get(k) for k in ("timed_out","forced_cleanup","resource_violation","execution_error","cleanup_errors","running_descendants_after_cleanup")),"complete original paired build process")
 build=json.loads((OUT/"build/report.json").read_bytes())
 need(build["status"]=="PASS_CURRENT_F64_SGD_PARAMETER_NAN3151_PAIRED_COLD_BUILD_ONLY" and build["functions"]==3151
  and build["complete_products_identical"] and build["complete_parent_inverse"] and build["all_inputs_unchanged"]
  and build["source"]==dict(bytes=10303788,sha256="23586dda1812e468f875b2cff0e9face38bb750874d0ea7726cd7db248249063"),"complete actual paired products")
 native=pin(OUT/"build/native-first/heptatorch");need(native==pin(OUT/"build/native-second/heptatorch"),"both entire actual native images")
 after={str(p):pin(p) for p in paths};save(OUT/"inputs-after.json",after);need(after==before,"every full source and tool input unchanged")
 final=resource.observation(OUT,OUT);need(resource.violation(final,limits) is None,"all final paired cold reserves")
 report.update(status="PASS_COMPLETE_PAIRED_COLD_BUILD_ONLY",functions=3151,source=build["source"],native=native,
  complete_original_builder_report=pin(OUT/"build/report.json"),complete_products_identical=True,
  units=build["builds"]["native-first"]["units"],paired_artifacts=build["paired_artifacts"],
  all_bound_inputs_unchanged=True,final_resource=final)
except BaseException:
 report.update(status="FAIL_COMPLETE_PAIRED_COLD_RETAINED",traceback=traceback.format_exc());raise
finally:
 report["elapsed_seconds"]=time.monotonic()-started;save(OUT/"report.json",report)
 print(json.dumps({k:v for k,v in report.items() if k not in ("process","traceback","final_resource")}),flush=True)
