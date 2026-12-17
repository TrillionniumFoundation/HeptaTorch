import hashlib, importlib.util, json, os, stat, sys, time, traceback
from pathlib import Path
C={"repository":"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch","parent":"/tmp/HeptaTorch-inplace-logical-float-lookup2789-source-v4/aggregate.hepta","group":"/tmp/HeptaTorch-f64-inplace-ad2805-native-v1","source":{"bytes":9197173,"sha256":"a7a5169c2285ad407f4c327297cb9f859de9e17dcc748fdca02757ff9756b9fd"},"inputs":{"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tests/common2019_original35_v1/source-contract.json":{"bytes":23557,"sha256":"1ea5a01c8b3f4994b53d1a4db3a9c7a6aeb6915ee92d063421460a7c8b7aa063"},"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/common2764_bool_bitwise_v1/compose.py":{"bytes":17145,"sha256":"f0f665a343d022cfdd7ce4d5a7ad3f21fea991da62126979fbd0addbb6444194"},"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/f64_autograd_retained_v1/compose.py":{"bytes":11897,"sha256":"814686a474b4b3935a8563e08023e1ebbbc840117657afb972db7f5b06b4779c"},"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/f64_autograd_retained_v1/source-checker.py":{"bytes":9493,"sha256":"9e0dcb82dfe9f048207bd89e1060ad1923da74a028dce8bc45516ce094bd0ae7"},"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/f64_unary_autograd_v1/emit.py":{"bytes":37691,"sha256":"67ac190c307b1cd251f3739571d533bfbe50aac197fd1066718297449f8e1aa1"},"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/integrated_is_set_to1317_v1/build_portable.py":{"bytes":18770,"sha256":"6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead"},"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/integrated_is_set_to1317_v1/owners.hepta":{"bytes":19708,"sha256":"eaa78a22dd04e10a534c02257a8f196e3bc6f721b86e6cd41fbea1f09f0bee1e"},"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/integrated_is_set_to1317_v1/partition_portable.py":{"bytes":6372,"sha256":"ecade981c0a02e9f4588a8491e84da01d9b8a2a674372b53a9b64461caea52de"},"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/integrated_is_set_to1317_v1/rng03.hepta":{"bytes":23515,"sha256":"7c32981c916bc277e16221cce1c3dd2381ce0018642e21b20836d861cf585865"},"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/linker_image16_v1/portable.py":{"bytes":3844,"sha256":"2e7ab60d526a2f201af23ab7f7ea1486c2f971b23cb75f7aeb2692219988171d"},"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/rankn_f64_inplace_ad_support_v1/build-derivation.json":{"bytes":2990,"sha256":"286c4fdf36ec8478098ebfe6a6ece864ed1be63afd013e86ec1a2965a3da66e8"},"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/rankn_f64_inplace_ad_support_v1/build.py":{"bytes":4888,"sha256":"f8ac75a008609af4e4fee2d60a4403ff5d8983cab72970cb5973ab8b02a7f239"},"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/rankn_f64_inplace_ad_support_v1/compose.py":{"bytes":14742,"sha256":"8e02c9875c0040a36d03a1c8c97b5f9c7fd899e2fbd8b49816171f8319b29c1f"},"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/rankn_f64_inplace_ad_support_v1/emission.json":{"bytes":10214,"sha256":"61ed7a3f3b6eaadd97a8f3183787635e6646b120e01709d0dc777e044bc94939"},"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/rankn_f64_inplace_ad_support_v1/emit.py":{"bytes":28840,"sha256":"9d4efacdc6aa19da94ebc250a8f5c68ea806f4b84e5db13457e7ec331e0359b4"},"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/rankn_f64_inplace_ad_support_v1/kernels.hepta":{"bytes":69878,"sha256":"a49723fd7afce9741f6575a2c548a21637170b5f90219b9b30378e672806d411"},"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/rankn_f64_inplace_ad_support_v1/source-lock.json":{"bytes":177684,"sha256":"f27ab0f5ff0b4e41e01b1f2a36b1270aad8ca1c019262495508bf8bc4b30af4b"},"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/rankn_logical_not_v2/build.py":{"bytes":6543,"sha256":"0d45916d2cce89457e690a78ea240b4bf2fd11272ff5ce425908666f4fc37213"},"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/rankn_readonly_validation_v1/compose.py":{"bytes":7186,"sha256":"9a14f24faa5c6f5a94302cfa7d997d071a5baf8e3c79e4165751c8608868d073"},"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/current_runtime/unified_isfinite_logical_not_v1/routes_original.py":{"bytes":8062,"sha256":"3f20cad1c9c0f25241ffafeb3920d29443cc2cf13efd9745e9f33be27fcdba12"},"/tmp/HeptaTorch-inplace-logical-float-lookup2789-source-v4/aggregate.hepta":{"bytes":9145425,"sha256":"b12572ac9b6c9ba8c9e36247c3343ef99c9a2a11bbd4a00f31c20d8139d7fec9"}},"tools":{"compiler":{"path":"/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/parent2662/native/toolchain/stack-module-compiler","bytes":729088,"sha256":"b1c851a0896fa6071f800e1146c3c27d0c6cf85059e9a6281b46d42908a3f59f"},"linker":{"path":"/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/parent2662/native/toolchain/stack-linker-session","bytes":450560,"sha256":"63ccc847f9e0ae61f2642922d8023e3e75d71ae5a37d66d7a994ee009947fc68"}},"resource":{"path":"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tools/ci/common2699_original_groups_v1/resource.py","bytes":7709,"sha256":"20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3"},"process":{"path":"/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tests/current_runtime_process.py","bytes":9586,"sha256":"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"}}
def need(ok,message):
    if not ok: raise ValueError(message)
def identity(path):
    path=Path(path);a=path.lstat()
    need(stat.S_ISREG(a.st_mode) and not path.is_symlink(),"ordinary input "+str(path))
    with path.open("rb") as f: h=hashlib.file_digest(f,"sha256").hexdigest()
    b=path.lstat()
    need(all(getattr(a,k)==getattr(b,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"stable whole input")
    return {"bytes":b.st_size,"sha256":h}
def save(path,value):path.write_text(json.dumps(value,sort_keys=True,indent=2)+chr(10))
root=Path(C["repository"]);group=Path(C["group"]);group.mkdir(exist_ok=False)
save(group/"request.json",C)
allpins=dict(C["inputs"])
for v in (*C["tools"].values(),C["resource"],C["process"]):
    allpins[v["path"]]={k:v[k] for k in ("bytes","sha256")}
before={p:identity(p) for p in allpins};need(before==allpins,"all exact complete input pins")
save(group/"inputs-before.json",before)
spec=importlib.util.spec_from_file_location("f64_ad_native_cold_exact_resource",C["resource"]["path"])
resource=importlib.util.module_from_spec(spec);spec.loader.exec_module(resource)
limits=dict(schema="heptatorch.f64-inplace-ad-support.cold-resource.v1",
 startup_disk_bytes=900000000,disk_reserve_bytes=512*(1<<20),
 startup_memory_bytes=2*(1<<30),memory_reserve_bytes=2*(1<<30),
 group_output_cap_bytes=128*(1<<20),stop_before_group_bytes=120*(1<<20),
 sample_interval_seconds=2,timeout_seconds=600,
 original_native_compiler_linker_fresh_object_predicates_unchanged=True)
initial=resource.observation(group,group);save(group/"startup-resource.json",dict(profile=limits,actual=initial))
need(resource.violation(initial,limits,startup=True) is None,"actual full original startup disk/memory guards")
argv=[sys.executable,"-I","-S","-B",str(root/"tools/current_runtime/rankn_f64_inplace_ad_support_v1/build.py"),
 "--repository",str(root),"--parent",C["parent"],"--output",str(group/"build"),
 "--compiler",C["tools"]["compiler"]["path"],"--linker-image16",C["tools"]["linker"]["path"],"--timeout","600"]
save(group/"argv.json",argv)
started=time.monotonic();report={"schema":"heptatorch.f64-inplace-ad-support.cold-attempt.v1","status":"RUNNING","native_numerical_qualification":False}
try:
    process=resource.execute(argv,group/"control",600,group,group,limits)
    after={p:identity(p) for p in allpins};save(group/"inputs-after.json",after)
    need(after==before,"all exact complete inputs unchanged")
    final=resource.observation(group,group);need(resource.violation(final,limits) is None,"full original running reserve/output cap")
    need(process.get("exit_code")==0 and process.get("resource_violation") is None and process.get("stdout_EOF") is True and process.get("stderr_EOF") is True and not process.get("timed_out") and not process.get("forced_cleanup") and not process.get("cleanup_errors") and not process.get("running_descendants_after_cleanup") and not process.get("execution_error"),"successful complete exact-PID cold process and cleanup")
    need((group/"control/runner.stderr").read_bytes()==b"","complete empty cold stderr")
    outer=json.loads((group/"build/build.json").read_bytes())
    native=json.loads((group/"build/native/build.json").read_bytes())
    need(outer["status"]=="PASS_COMPLETE_NATIVE_BUILD_ONLY" and native["status"]=="PASS_NATIVE_BUILD_ONLY" and native["objects_reused"] is False,"actual full fresh native build")
    need(identity(group/"build/aggregate.hepta")==C["source"] and native["source_sha256"]==C["source"]["sha256"] and native["functions"]==2805,"entire exact candidate source")
    binary=identity(group/"build/native/heptatorch")
    report.update(status="PASS_COMPLETE_COLD_BUILD_ONLY",source=C["source"],native=binary,functions=native["functions"],units=native["units_planned"],
      process=process,outer_build_report=identity(group/"build/build.json"),native_build_report=identity(group/"build/native/build.json"),
      before=before,after=after,all_complete_inputs_unchanged=True,final_resource=final)
except BaseException:
    report.update(status="FAIL_COLD_ATTEMPT_RETAINED",traceback=traceback.format_exc())
    raise
finally:
    report["elapsed_seconds"]=time.monotonic()-started
    save(group/"report.json",report)
print(json.dumps({k:report[k] for k in ("status","source","native","functions","units","elapsed_seconds")},sort_keys=True))
