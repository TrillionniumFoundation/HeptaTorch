import hashlib,json,os,resource,subprocess,sys,time,traceback
from pathlib import Path
ROOT=Path("/tmp/HeptaTorch-common2764-root-20261216/HeptaTorch")
OUT=Path("/tmp/HeptaTorch-f64-seed-singleton2814-test-source-preflight-v1")
SOURCE_PINS={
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
ARGS=["--binary","/tmp/HeptaTorch-f64-seed-singleton2814-native-v1/build/native/heptatorch","--build-report","/tmp/HeptaTorch-f64-seed-singleton2814-native-v1/build/native/build.json","--previous-build-report","/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2764-build/native/build.json","--parent-source","/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2712-build/aggregate.hepta","--parent-build-report","/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2712-build/native/build.json","--seed-parent-source","/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2711-build/aggregate.hepta","--seed-parent-build-report","/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2711-build/native/build.json","--ancestor-source","/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2699-build/aggregate.hepta","--ancestor-build-report","/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2699-build/native/build.json","--base-build-report","/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2678-build/native/build.json","--common-build-report","/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2671-build/native/build.json","--donor-parent-source","/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/donor2553/aggregate.hepta","--layout-build-report","/tmp/HeptaTorch-common2764-native-only-20261216-v1/execution/common2713-build/native/build.json","--parent2778-build-report","/tmp/HeptaTorch-common2778-native-v1/native/build.json","--parent2784-build-report","/tmp/HeptaTorch-inplace-not2784-native-v1/native/build.json","--float-noad-build-report","/tmp/HeptaTorch-inplace-logical-float2788-native-v1/native/build.json","--float-grad-build-report","/tmp/HeptaTorch-inplace-logical-float-grad2788-native-v2/native/build.json","--float-lookup-build-report","/tmp/HeptaTorch-inplace-logical-float-lookup2789-native-v2/native/build.json","--candidate-kind","f64","--f64-parent-build-report","/tmp/HeptaTorch-f64-inplace-ad2805-native-v1/build/native/build.json","--saved-fix-parent-build-report","/tmp/HeptaTorch-f64-saved-fix2812-native-v1/build/native/build.json"]
def need(x,m):
 if not x:raise ValueError(m)
def identity(path):
 b=Path(path).read_bytes();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def save(path,obj):
 with Path(path).open("x") as f:json.dump(obj,f,sort_keys=True,indent=2);f.write(chr(10))
OUT.mkdir(parents=True,exist_ok=False);started=time.monotonic()
mem={x.split()[0][:-1]:int(x.split()[1])*1024 for x in Path("/proc/meminfo").read_text().splitlines() if x.split()[0]=="MemAvailable:"}
fs=os.statvfs(OUT)
save(OUT/"startup.json",dict(disk_free_bytes=fs.f_bavail*fs.f_frsize,memory_available_bytes=mem["MemAvailable"],source_only=True))
need(fs.f_bavail*fs.f_frsize>=900000000 and mem["MemAvailable"]>=2147483648,"source-only actual disk/memory admission")
before={p:identity(ROOT/p) for p in SOURCE_PINS};need(before==SOURCE_PINS,"all eleven exact frozen new producer files")
save(OUT/"inputs-before.json",before)
for p in SOURCE_PINS:
 raw=(ROOT/p).read_bytes()
 if p.endswith(".py"):compile(raw,str(ROOT/p),"exec",dont_inherit=True,optimize=0)
 else:json.loads(raw)
result=dict(schema="heptatorch.f64-seed15.full-source-preflight-execution.v1",status="RUNNING",stages=[],native_executed=False,Torch_executed=False)
try:
 for name,cmd in [
  ("shared15",[sys.executable,"-I","-S","-B",str(ROOT/"tests/common2814_native_v1/source_preflight.py"),*ARGS,"--output",str(OUT/"shared15")]),
  ("observer105",[sys.executable,"-I","-S","-B",str(ROOT/"tests/f64_inplace_ad_saved_v5/check.py"),"--output",str(OUT/"observer105")])]:
  process=subprocess.run(cmd,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=600,check=False)
  (OUT/(name+".stdout")).write_bytes(process.stdout);(OUT/(name+".stderr")).write_bytes(process.stderr)
  record=dict(name=name,argv=cmd,exit_code=process.returncode,stdout=identity(OUT/(name+".stdout")),stderr=identity(OUT/(name+".stderr")),stdout_EOF=True,stderr_EOF=True)
  result["stages"].append(record);need(process.returncode==0 and not process.stderr,"entire actual source check "+name)
  record["report"]=identity(OUT/name/"report.json")
 after={p:identity(ROOT/p) for p in SOURCE_PINS};save(OUT/"inputs-after.json",after);need(after==before,"entire frozen source census unchanged")
 result.update(status="PASS_COMPLETE_SHARED15_AND_BOUND105_SOURCE_ONLY",all_sources_unchanged=True)
except BaseException:
 result.update(status="FAIL_SOURCE_PREFLIGHT_RETAINED",traceback=traceback.format_exc());raise
finally:
 result["elapsed_seconds"]=time.monotonic()-started;result["peak_rss_bytes"]=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss*1024
 save(OUT/"report.json",result)
print(json.dumps(result,sort_keys=True),flush=True)
