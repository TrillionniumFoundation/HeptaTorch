#!/usr/bin/env python3
"""Run the complete original canonical six controls under the unchanged resource process."""
import hashlib,importlib.util,json,stat,sys,time,traceback
from pathlib import Path
CONFIG=json.loads("{\"schema\":\"heptatorch.unified3056.original-six-controls.H-execution.v1\",\"root\":\"/tmp/HeptaTorch-unified3056-canonical6-actual-v1\",\"repository\":\"/tmp/HeptaTorch-unified3056-canonical6-actual-v1/repository\",\"build\":\"/tmp/HeptaTorch-unified3056-native-v1/build/native\",\"source_ref\":\"0c0764b6d33b9f5a76efffd0330acd6988cdf0c7\",\"frozen_sources\":{\"tests/typed_training2971_v1/native.py\":{\"bytes\":13839,\"sha256\":\"bcba1b8a6e10c3d8155e85f7a472e2eb1671ace76bf0b6644011a413a23ed977\"},\"tests/typed_training2971_v1/errors.py\":{\"bytes\":13896,\"sha256\":\"120a2c28d88bd5a9b4a30c31683cc6f1057003976460b15e515f5720d38b473c\"},\"tests/typed_training2971_v1/atomic.py\":{\"bytes\":13597,\"sha256\":\"862bf8a5ecf5069cb2b160473d4d0760a3440a3f98b907d5506ff8dc270d73b0\"},\"tests/typed_training2971_v1/controls.py\":{\"bytes\":7391,\"sha256\":\"c1efe4ef4db30c2178f261767dba0df48c869d3825cde342bd516fa928d4aa6e\"},\"tests/f64_unary_input_matmul_v1/reference.py\":{\"bytes\":6738,\"sha256\":\"95a75951d07360b9ca8320ea67fda1d6e4d35732490bbe3f0ba2e3fe1b209253\"},\"tests/f64_partial_matmul_v1/reference.py\":{\"bytes\":5683,\"sha256\":\"259e429cb32c7fab3daa4ab6946f13bb1edcc94a9aa05d27ab1bc73e5d8deafa\"},\"tests/f64_unary_input_matmul_v1/cases.json\":{\"bytes\":37441,\"sha256\":\"83e0e011ee039c2920e3918971a76cf7ec743ef0410b22acaaec086c8517dff9\"},\"tests/f64_partial_matmul_v1/error-cases.json\":{\"bytes\":19552,\"sha256\":\"8f4aae67d74b5740861b92c3b9eb2c8be5d1ebdfe8010a89fe16d13f7579cf03\"},\"tests/f64_clone_input_matmul54_native_v1/basis-clone-input54-image2842.py\":{\"bytes\":12762,\"sha256\":\"e1582b03cebd3815ae33dda480d5b08b005015203640d56d6a789da90298ef59\"},\"tests/f64_clone_input_matmul54_native_v1/basis-clone-tail48.py\":{\"bytes\":11174,\"sha256\":\"6747993eb94c5552af3ea3e671d56789ab46a7ca7d14a5e59b0f4b7deb2b55da\"},\"tests/f64_clone_input_matmul54_native_v1/basis-half-native.py\":{\"bytes\":29406,\"sha256\":\"9c2cd19a5bb04eaa037f5905a52bce2dcc31042101f72d07e71205745160a14f\"},\"tests/f64_clone_input_matmul54_native_v1/basis-image-native48.py\":{\"bytes\":11174,\"sha256\":\"9d0cdaf4567cf725baac9b7f182f5e42f058537b9d1d76a7b941b1b20debd920\"},\"tests/f64_clone_input_matmul54_native_v1/basis-native48-v4.py\":{\"bytes\":10574,\"sha256\":\"38d648200bd1531319aa2a53f7ec1a2332583e9fa9324b2c855b18819ab16f63\"},\"tests/f64_clone_input_matmul54_native_v1/basis-native48-v5.py\":{\"bytes\":10942,\"sha256\":\"e0a8ce680592c6122a8b75aac7cd7ae70f1da081baf15a93818c1b630d81d7b8\"},\"tests/f64_clone_input_matmul54_native_v1/lifetime.py\":{\"bytes\":4315,\"sha256\":\"f04410021c1b9a7ed239f49bbb1314ca9a08d34ca744279b793e8a4c7614689f\"},\"tests/f64_clone_input_matmul54_native_v1/literal_encoding.py\":{\"bytes\":722,\"sha256\":\"bd1e310490b0859ffa523afe770df7031ff767fd33e7f74554fb68264986eaf2\"},\"tests/f64_clone_input_matmul54_native_v1/memory.py\":{\"bytes\":1031,\"sha256\":\"b667dcc5b3537372621acc4b88ccc3f4c61c0bf8b8fe8f489c3bcce754b6f9c3\"},\"tests/f64_clone_input_matmul54_native_v1/native48.py\":{\"bytes\":12762,\"sha256\":\"21b0c37324eea3518c66b790b5db67e2739ad028895a568842e0cd3a1c101a01\"},\"tests/f64_clone_input_matmul54_native_v1/owner_client.py\":{\"bytes\":9780,\"sha256\":\"dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b\"},\"tests/f64_clone_input_matmul54_native_v1/probe.py\":{\"bytes\":12157,\"sha256\":\"bef94f98f3f94a5c81f111b03e27418f14591fa0ceab91e1522b8eede36bee02\"},\"tests/f64_clone_input_matmul54_native_v1/protocol.py\":{\"bytes\":4215,\"sha256\":\"7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9\"},\"tools/diagnostics/f64_nan_operand_order_v1/original-P8-reader.py\":{\"bytes\":13180,\"sha256\":\"4895d17e2b1ecdb093ff63e36f4dc02f2232878480ca93cc0f012826d3f5193e\"},\"tests/unified_training3056_canonical_v1/native.py\":{\"bytes\":13839,\"sha256\":\"dda43381abbf424700a23c24d25981cc4d967ee0ed2e6f49435a91812d169ae2\"},\"tests/unified_training3056_canonical_v1/errors.py\":{\"bytes\":13896,\"sha256\":\"935a28e6caf221f1fcac46ab49887a605ccc183c7de83f9a8c2f34df9104a0a4\"},\"tests/unified_training3056_canonical_v1/atomic.py\":{\"bytes\":13597,\"sha256\":\"885986eeab0a5f6bf9306ed8bc6978e9d61effb2a3c043cab09996d50804e206\"},\"tests/unified_training3056_canonical_v1/controls.py\":{\"bytes\":7391,\"sha256\":\"c08bc25cf831d016c1bdcf3f46f8f980c79a66e1f2565877c3b8c9ddf48da5ec\"},\"tests/unified_training3056_canonical_v1/error-cases.json\":{\"bytes\":19552,\"sha256\":\"8f4aae67d74b5740861b92c3b9eb2c8be5d1ebdfe8010a89fe16d13f7579cf03\"},\"tests/unified_training3056_canonical_v1/source-lock.json\":{\"bytes\":9496,\"sha256\":\"5071cb45419b1163633bb66808fbea75a0912e5faf97842506659de5b710a9e2\"},\"tests/unified_training3056_canonical_v1/check.py\":{\"bytes\":4559,\"sha256\":\"4152242a2f6032b663cba2a3e5cf94a1087710ad7685e7237dc2ec8f45c5c85a\"},\"tests/unified_training3056_canonical_v1/README.md\":{\"bytes\":1532,\"sha256\":\"b716b01ed647563ad0794eb2c90c56e90c5470dbd244c6c5ed97e350614f232e\"},\"tests/current_runtime_process.py\":{\"bytes\":9586,\"sha256\":\"36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523\"},\"tools/ci/common2699_original_groups_v1/resource.py\":{\"bytes\":7709,\"sha256\":\"20b20146ed9bd14c3ebf2f82fe5dd0ac8ecfaa80d8bd3c21994a4ab673a71aa3\"}},\"limits\":{\"schema\":\"heptatorch.unified3056.original-controls6.explicit-primary-resource.v1\",\"startup_disk_bytes\":2348810240,\"disk_reserve_bytes\":2147483648,\"startup_memory_bytes\":3221225472,\"memory_reserve_bytes\":2147483648,\"group_output_cap_bytes\":201326592,\"stop_before_group_bytes\":184549376,\"sample_interval_seconds\":2,\"timeout_seconds\":300,\"original_controls_numeric_Owner_failure_and_lifetime_predicates_unchanged\":true,\"scope\":\"All six original no-reference canonical packet controls, with the unchanged full process resource observer\"},\"request_files\":[\"/tmp/HeptaTorch-canonical3056-controls6-H-request-v1.py\"]}")
ROOT=Path(CONFIG["root"]);REPO=Path(CONFIG["repository"]);BUILD=Path(CONFIG["build"])
def need(value,message):
 if not value:raise ValueError(message)
def read(path):
 p=Path(path);a=p.lstat()
 need(stat.S_ISREG(a.st_mode) and not p.is_symlink(),"ordinary whole input")
 b=p.read_bytes();z=p.lstat()
 need(all(getattr(a,k)==getattr(z,k) for k in ("st_dev","st_ino","st_size","st_mode","st_mtime_ns","st_ctime_ns")),"stable whole input")
 return b
def pin(path):
 b=read(path);return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(path,value):
 with Path(path).open("x") as f:f.write(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+"\n")
def qualify(p):
 need(p.get("started") is True and p.get("exit_code")==0 and p.get("stdout_EOF") is True and p.get("stderr_EOF") is True and p.get("stderr_bytes")==0 and not p.get("resource_violation") and not p.get("timed_out") and not p.get("forced_cleanup") and not p.get("cleanup_errors") and not p.get("running_descendants_after_cleanup") and not p.get("execution_error"),"complete original process with dual EOF/empty stderr/no descendants")
need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,"actual isolated execution")
save(ROOT/"configuration.json",CONFIG)
path=REPO/"tools/ci/common2699_original_groups_v1/resource.py"
spec=importlib.util.spec_from_file_location("canonical6_complete_original_resource",path)
resource=importlib.util.module_from_spec(spec);spec.loader.exec_module(resource)
result=dict(schema=CONFIG["schema"],status="RUNNING",scope="complete_original_six_controls_only",full114=False,Torch_executed=False)
started=time.monotonic()
try:
 before={name:pin(REPO/name) for name in CONFIG["frozen_sources"]}
 need(before==CONFIG["frozen_sources"],"every original/derived/support process source complete")
 before["<driver>"]=pin(Path(__file__))
 before.update({path:pin(Path(path)) for path in CONFIG["request_files"]})
 before.update({str(BUILD/name):pin(BUILD/name) for name in ("runtime.hepta","heptatorch","build.json")})
 save(ROOT/"inputs-before.json",before)
 initial=resource.observation(ROOT,ROOT)
 save(ROOT/"resource-start.json",dict(profile=CONFIG["limits"],actual=initial))
 need(resource.violation(initial,CONFIG["limits"],startup=True) is None,"original complete six-control explicit startup reserve")
 gate=REPO/"tests/unified_training3056_canonical_v1"
 argv=[sys.executable,"-I","-S","-B",str(gate/"check.py"),"--repository",str(REPO),"--output",str(ROOT/"source-preflight")]
 save(ROOT/"source-argv.json",argv)
 source_process=resource.execute(argv,ROOT/"source-control",60,ROOT,ROOT,CONFIG["limits"])
 result["source_process"]=source_process;qualify(source_process)
 source_report=json.loads(read(ROOT/"source-preflight/report.json"))
 need(source_report["status"]=="PASS_COMPLETE_ORIGINAL_TEST_INVERSES_AND_FOUR_ACTUAL_HELP" and len(source_report["inputs_before"])==27 and source_report["all_inputs_unchanged"] is True and len(source_report["whole_file_inverses"])==4 and len(source_report["actual_help"])==4 and source_report["native_executed"] is False and source_report["Torch_executed"] is False,"complete original source preflight and all four actual CLI imports")
 result["source_report"]=pin(ROOT/"source-preflight/report.json")
 fresh=resource.observation(ROOT,ROOT);save(ROOT/"native-resource-start.json",dict(profile=CONFIG["limits"],actual=fresh))
 need(resource.violation(fresh,CONFIG["limits"],startup=True) is None,"fresh original resource reserve before all six native controls")
 argv=[sys.executable,"-I","-S","-B",str(gate/"controls.py"),"--build",str(BUILD),"--support",str(REPO/"tests/f64_clone_input_matmul54_native_v1"),"--output",str(ROOT/"execution")]
 save(ROOT/"native-argv.json",argv)
 process=resource.execute(argv,ROOT/"native-control",300,ROOT,ROOT,CONFIG["limits"])
 result["native_process"]=process;qualify(process)
 report=json.loads(read(ROOT/"execution/report.json"))
 need(report["schema"]=="heptatorch.f64-partial-matmul.packet-controls.v1" and report["status"]=="PASS" and report["cases"]==6 and len(report["rows"])==6 and all(x["status"]=="PASS" for x in report["rows"]) and report["complete_owner_endpoints"]==2*report["frames"] and report["native_executed"] is True and report["source"]==before[str(BUILD/"runtime.hepta")] and report["native"]==before[str(BUILD/"heptatorch")],"all complete six original controls and source/ELF identity")
 after={name:pin(REPO/name) for name in CONFIG["frozen_sources"]}
 after["<driver>"]=pin(Path(__file__));after.update({path:pin(Path(path)) for path in CONFIG["request_files"]});after.update({str(BUILD/name):pin(BUILD/name) for name in ("runtime.hepta","heptatorch","build.json")})
 save(ROOT/"inputs-after.json",after);need(before==after,"all original runtime/source/ELF bytes unchanged")
 final=resource.observation(ROOT,ROOT);need(resource.violation(final,CONFIG["limits"]) is None,"complete resource reserves preserved")
 result.update(status="PASS_ALL_SIX_ORIGINAL_CANONICAL_CONTROLS",complete_original_report=report,original_report=pin(ROOT/"execution/report.json"),all_inputs_unchanged=True,final_resource=final,native_executed=True)
except BaseException:
 result.update(status="FAIL_ORIGINAL_SIX_CONTROLS_RETAINED",traceback=traceback.format_exc());raise
finally:
 result["elapsed_seconds"]=time.monotonic()-started
 save(ROOT/"report.json",result)
print(json.dumps(dict(status=result["status"],cases=report["cases"],frames=report["frames"],complete_owner_endpoints=report["complete_owner_endpoints"],original_report=result["original_report"])),flush=True)
