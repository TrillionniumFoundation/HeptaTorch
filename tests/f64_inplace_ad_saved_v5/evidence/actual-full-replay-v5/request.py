import hashlib,json,os
from pathlib import Path
ROOT=Path("/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch")
PINS={
  "tests/common2814_native_v1/binding.py": {
    "bytes": 11546,
    "sha256": "ec644ddd0e9d4e3e55c5a95f5017b203ca7c6cda2d85f37b96c7e44255848112"
  },
  "tests/common2814_native_v1/binding-origin.json": {
    "bytes": 9212,
    "sha256": "0922327c2c79e0ae22e79bb5df85a8d6669af0a6aa1f6f81b0a03780946ea37c"
  },
  "tests/common2814_native_v1/build-profile.json": {
    "bytes": 1456,
    "sha256": "7a97abc5088046c9cf4df5329afa92f0110893813a62941fa0ea767bc61f47e0"
  },
  "tests/common2814_native_v1/source-lock.json": {
    "bytes": 2679,
    "sha256": "8f9106f4e7b87442cabc90b4cf104a7454da73dd82b460d2522c982dcf4dd664"
  },
  "tests/common2814_native_v1/observe_build.py": {
    "bytes": 1579,
    "sha256": "436192fdda71c6b12d8d688abce96e5c5eb57be920f45e5c703f43b9eec53a66"
  },
  "tests/common2814_native_v1/source_preflight.py": {
    "bytes": 4866,
    "sha256": "b7a36feec7749404e9d37a5d469e02f5347a48718d592237f6aaa6f3dada671f"
  },
  "tests/f64_inplace_ad_saved_v5/adapter.py": {
    "bytes": 4466,
    "sha256": "b61f9958f01108153711776482539f22741f8fd8753d025f94d9e08614db5e3a"
  },
  "tests/f64_inplace_ad_saved_v5/run.py": {
    "bytes": 196,
    "sha256": "5946cf664008bb2394d5ab5bc5993fe745b12b3bbace98d43ac3a61a8d204784"
  },
  "tests/f64_inplace_ad_saved_v5/gate_stage.py": {
    "bytes": 180,
    "sha256": "51af1b24d55de447244aee67e9a23d0aef332a4f11b3fd4f13c9915bd5a1d5c2"
  },
  "tests/f64_inplace_ad_saved_v5/source-lock.json": {
    "bytes": 4369,
    "sha256": "b9d96e41ab74ac7fa65425b2c71e65844c7f8802c67da775fdef43dc0d735065"
  },
  "tests/f64_inplace_ad_saved_v5/check.py": {
    "bytes": 2494,
    "sha256": "e5498afa68892510c522cc2041b29f40024b189d0f570e4eeeae06982d2042b4"
  }
}
def identity(p):
 b=Path(p).read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
for name,expected in PINS.items():
 if identity(ROOT/name)!=expected:raise ValueError("complete frozen new source "+name)
p=Path("/tmp/HeptaTorch-f64-seed-singleton2814-test-source-preflight-v1/report.json")
if identity(p)!={"bytes":4551,"sha256":"9e8603d88378ab735dd881fa1c2b0632c84c23d0be022f7cb8be5abb94f27e38"}:raise ValueError("whole actual source preflight")
r=json.loads(p.read_bytes())
if r["status"]!="PASS_COMPLETE_SHARED15_AND_BOUND105_SOURCE_ONLY" or r["all_sources_unchanged"] is not True or len(r["stages"])!=2 or any(x["exit_code"]!=0 or x["stderr"]["bytes"]!=0 or x["stdout_EOF"] is not True or x["stderr_EOF"] is not True for x in r["stages"]):raise ValueError("both original full source checks")
if identity("/tmp/HeptaTorch-f64-seed-singleton2814-native-v1/build/native/heptatorch")!={"bytes":10649600,"sha256":"2f85c419adbfb046c7aff393cc1a4054f7aec98d0f4aad46fb6465a39c159ced"}:raise ValueError("entire observed current ELF")
if identity("/tmp/HeptaTorch-f64-seed-singleton2814-native-v1/build/native/build.json")!={"bytes":83240,"sha256":"9e52cb9d773856d428632476a8b22f128f2c6e04f1b124f60f3f5b7f1dd85921"}:raise ValueError("entire actual complete fresh native build")
NATIVE=Path("/tmp/HeptaTorch-f64-saved105-native-v5")
h=hashlib.sha256();size=0
with (NATIVE/"execution/report.json").open("rb") as stream:
 while True:
  block=stream.read(1024*1024)
  if not block:break
  h.update(block);size+=len(block)
if {"bytes":size,"sha256":h.hexdigest()}!={"bytes":76195785,"sha256":"d7bae42a7226a70fda4ee06a6d3d3985e125abf1d12c16b928b2eb73cd4a31de"}:raise ValueError("complete actual105 native report")
native=json.loads((NATIVE/"report.json").read_bytes())
if native["status"]!="PASS_105_NATIVE_F64_SAVED_CASES" or native["mode"]!="native" or native["all_inputs_unchanged"] is not True:raise ValueError("original complete native outer")
process=native["process"]
if process.get("exit_code")!=0 or process.get("stdout_EOF") is not True or process.get("stderr_EOF") is not True or process.get("stderr_bytes")!=0 or any(process.get(k) for k in ("resource_violation","timed_out","forced_cleanup","cleanup_errors","running_descendants_after_cleanup","execution_error")):raise ValueError("whole original exact-PID terminal")
if (NATIVE/"control/runner.stderr").read_bytes()!=b"":raise ValueError("strict native stderr")
if (NATIVE/"inputs-before.json").read_bytes()!=(NATIVE/"inputs-after.json").read_bytes():raise ValueError("all actual native before/after inputs")
ARGV=["/usr/bin/python3","-I","-S","-B","/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch/tests/f64_inplace_ad_saved_v5/gate_stage.py","--mode","replay","--binary","/tmp/HeptaTorch-f64-seed-singleton2814-native-v1/build/native/heptatorch","--build-report","/tmp/HeptaTorch-f64-seed-singleton2814-native-v1/build/native/build.json","--previous-build-report","/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2764-build/native/build.json","--parent-source","/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2712-build/aggregate.hepta","--parent-build-report","/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2712-build/native/build.json","--seed-parent-source","/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2711-build/aggregate.hepta","--seed-parent-build-report","/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2711-build/native/build.json","--ancestor-source","/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2699-build/aggregate.hepta","--ancestor-build-report","/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2699-build/native/build.json","--base-build-report","/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2678-build/native/build.json","--common-build-report","/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2671-build/native/build.json","--donor-parent-source","/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/donor2553/aggregate.hepta","--layout-build-report","/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2713-build/native/build.json","--parent2778-build-report","/tmp/HeptaTorch-common2778-native-v1/native/build.json","--parent2784-build-report","/tmp/HeptaTorch-inplace-not2784-native-v1/native/build.json","--float-noad-build-report","/tmp/HeptaTorch-inplace-logical-float2788-native-v1/native/build.json","--float-grad-build-report","/tmp/HeptaTorch-inplace-logical-float-grad2788-native-v2/native/build.json","--float-lookup-build-report","/tmp/HeptaTorch-inplace-logical-float-lookup2789-native-v2/native/build.json","--candidate-kind","f64","--f64-parent-build-report","/tmp/HeptaTorch-f64-inplace-ad2805-native-v1/build/native/build.json","--saved-fix-parent-build-report","/tmp/HeptaTorch-f64-saved-fix2812-native-v1/build/native/build.json","--reference","/tmp/HeptaTorch-f64-saved105-reference-v1/reference","--output","/tmp/HeptaTorch-f64-saved105-replay-v5","--evidence","/tmp/HeptaTorch-f64-saved105-native-v5/execution"]
os.execv(ARGV[0],ARGV)
