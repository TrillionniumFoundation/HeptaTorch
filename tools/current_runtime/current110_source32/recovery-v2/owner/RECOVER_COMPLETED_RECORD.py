#!/usr/bin/env python3
"""Verify the already completed original model and finish only its failed JSON comparison.
The first child remains failed. This program does not rerun a model or native code.
"""
import argparse,hashlib,json,os,resource,signal,time,types,zlib
from pathlib import Path
ARTIFACTS={"WAIT4.json":{"bytes":1072,"sha256":"10489148172e513cc3721bb06539300a918315b4b2a2612cc4a2b6996c3bf8aa"},"stderr.log":{"bytes":1886,"sha256":"f3061066b5fb0cab1c809d63ad1721bd2f5519860f6e0419235138f27e47c0cf"},"stdout.log":{"bytes":0,"sha256":"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"},"REQUEST.original.json":{"bytes":1453,"sha256":"b29c76cc5b2fffb47d3aba5743e02ef3fdf560a3fc87f3736c5cae01b5fce364"},"CONTROL.original.py":{"bytes":8979,"sha256":"05bf1a4dd02f2b301d59f24d64de73ec424cf21329e99ba870fb5fe7bfd1629f"},"result/INPUTS.before.json":{"bytes":5703,"sha256":"5b417cc4e73b4baaa101ae8b9edcd4364788a61eac16bf792384460020a38e08"},"result/COMPLETE_OWNER147_RETURNED.json":{"bytes":3024844,"sha256":"4aa57ce2667134d1d0265d9474e6fc9b038d320a0de9b142bc318fcf76c83448"},"result/COMPLETE_OWNER147_RETURNED.json.zlib":{"bytes":334997,"sha256":"2e17ad914588e5889fe768364afb0ffe04f2ab9ee029f182bd32a49130c50886"}}
PATCHED=dict(bytes=8990,sha256="59bff74bfa4c53374ec3227f0a1fbe7a0fcb8a93b778a80f0152139a11f6cf11")
OLD_EXPR='previous=json.loads(inputs["old_owner"]);diff=difference(previous,result);delta_row=put(out/"COMPLETE_OWNER134_TO147_DIFFERENCE.json",enc(diff))'
NEW_EXPR='previous=R.parse(inputs["old_owner"]);diff=difference(previous,R.parse(current_raw));delta_row=put(out/"COMPLETE_OWNER134_TO147_DIFFERENCE.json",enc(diff))'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
def need(v,m):
 if not v:raise ValueError(m)
def load(b,name):
 m=types.ModuleType(name);m.__file__="/complete-fixed-input/"+name+".py";exec(compile(b,m.__file__,"exec"),m.__dict__);return m
def put(p,b):
 with p.open("xb")as f:f.write(b);f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,"whole create-only output");return dict(path=str(p),**pin(b))
def main(a):
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
 start=time.monotonic();cpu=time.process_time();root=Path(a.actual);controls=Path(a.controls);out=Path(a.output);need(not out.exists(),"fresh record verification output")
 original=(root/"CONTROL.original.py").read_bytes();need(pin(original)==ARTIFACTS["CONTROL.original.py"],"original whole failed controller")
 O=load(original,"original_owner_execution")
 reader_raw=Path(controls/"RECOVER_OWNER_INPUTS.py").read_bytes();need(pin(reader_raw)==O.PINS["reader"],"whole original reader")
 R=load(reader_raw,"original_record_reader");read=R.Reader()
 raw={name:read.read(root/name,identity)for name,identity in ARTIFACTS.items()}
 patched=read.read(controls/"RUN_ORIGINAL_OWNER147.v3.py",PATCHED)
 need(original.count(OLD_EXPR.encode())==1 and original.replace(OLD_EXPR.encode(),NEW_EXPR.encode(),1)==patched,"single complete JSON boundary forward")
 need(patched.count(NEW_EXPR.encode())==1 and patched.replace(NEW_EXPR.encode(),OLD_EXPR.encode(),1)==original,"single complete JSON boundary inverse")
 N=load(patched,"patched_owner_execution")
 q=R.parse(raw["REQUEST.original.json"]);wait=R.parse(raw["WAIT4.json"]);before=R.parse(raw["result/INPUTS.before.json"])
 need(wait["exit_code"]==1 and wait["signal"]is None and wait["wall_timeout"]is False and not wait["model_completed"],"original failed child terminal preserved")
 need(wait["controller"]==pin(original)and wait["request"]==pin(raw["REQUEST.original.json"])and wait["stdout"]==pin(raw["stdout.log"])and wait["stderr"]==pin(raw["stderr.log"]),"whole original process evidence identities")
 need(wait["original_child_resource"]==dict(cpu_seconds=115,wall_alarm_seconds=120,memory_max_bytes=2147483648)and wait["parent_wall_limit_seconds"]==125,"original resources unchanged")
 need(wait["user_cpu_seconds"]+wait["system_cpu_seconds"]<=115 and wait["elapsed_ns"]<120000000000,"observed whole original child inside original Owner budget")
 need(raw["stderr.log"].decode().endswith("TypeError: '<' not supported between instances of 'int' and 'str'\n")and 'diff=difference(previous,result)'in raw["stderr.log"].decode(),"exact recorded failure after model result serialization")
 inputs={name:read.read(q["inputs"][name],identity)for name,identity in O.PINS.items()}
 need(before["rows"]==[read.rows[q["inputs"][name]]for name in O.PINS]and before["resource"]==wait["original_child_resource"],"all twelve original inputs identical to their exact pre-model physical versions")
 current_raw=raw["result/COMPLETE_OWNER147_RETURNED.json"];current=R.parse(current_raw)
 packed=raw["result/COMPLETE_OWNER147_RETURNED.json.zlib"];d=zlib.decompressobj();decoded=d.decompress(packed,len(current_raw)+1)
 need(d.eof and not d.unconsumed_tail and not d.unused_data and d.flush()==b""and decoded==current_raw,"exact single original complete model-result stream")
 need(current["status"]=="PASS_TRACKED_COMPLEX_OWNER_MODEL_DRAFT"and current["runtime"]==O.PINS["baseline"]and current["spec"]==O.PINS["union"],"complete original model actually returned PASS on current147")
 need(current["vm"]==O.PINS["SOURCE_MODEL.original.py"]and len(current["complete_real_helpers"])==328 and len(current["full_function_inverses"])==147,"whole original VM and full328/147")
 need(len(current["readonly_controls"])==29 and len(current["named_cases"])==4 and len(current["lifecycles"])==2 and len(current["graph_lifecycles"])==5,"entire original Owner case populations")
 previous=R.parse(inputs["old_owner"]);diff=N.difference(previous,current)
 tests=[]
 def test(label,condition):need(condition,label);tests.append(dict(label=label,passed=True))
 refused=False
 try:O.difference({"1":7},{1:7})
 except TypeError:refused=True
 test("original Python-int versus recorded-JSON-string key failure reproduced",refused)
 test("exact JSON record boundary accepts equivalent integer-key result",N.difference({"1":7},R.parse(enc({1:7})))==[])
 test("changed value remains an exact reported mismatch",N.difference({"1":7},R.parse(enc({1:8})))==[dict(path="/1",before=7,after=8)])
 test("bool and int remain different JSON types",N.difference(True,1)==[dict(path="",before=True,after=1)])
 test("different list lengths retain whole arrays",N.difference([1],[1,2])==[dict(path="",before=[1],after=[1,2])])
 refused=False
 try:R.parse(json.dumps({1:"integer","1":"string"},sort_keys=False).encode())
 except ValueError:refused=True
 test("serialization key collision is rejected by strict parsing",refused)
 test("whole original and patched comparator functions identical",O.difference.__code__.co_code==N.difference.__code__.co_code)
 test("source modification confined to one serialized-record boundary",original.replace(OLD_EXPR.encode(),NEW_EXPR.encode(),1)==patched)
 stable=read.finish();out.mkdir()
 delta=put(out/"COMPLETE_OWNER134_TO147_DIFFERENCE.json",enc(diff));tests_row=put(out/"JSON_BOUNDARY_REGRESSIONS.json",enc(dict(controls=tests,count=len(tests),all_passed=True)))
 report=dict(schema="heptatorch.current110.owner147-completed-record-recovery.v3",status="PASS_COMPLETE_ORIGINAL_MODEL_RESULT_AND_POST_RETURN_COMPARISON_ONLY",
  original_child_preserved=dict(exit_code=1,wall_timeout=False,signal=None,wait4=ARTIFACTS["WAIT4.json"],stderr=ARTIFACTS["stderr.log"],reason="post-return JSON object key types"),
  original_model_returned=ARTIFACTS["result/COMPLETE_OWNER147_RETURNED.json"],original_model_status=current["status"],original_model_reexecuted_by_recovery=False,
  original_controller=ARTIFACTS["CONTROL.original.py"],patched_controller=PATCHED,original_model_and_VM_unchanged=True,
  original_model_populations=dict(executed_helpers=328,complete_function_inverses=147,readonly=29,named=4,lifecycles=2,graph_lifecycles=5),
  all_twelve_pre_model_input_versions_reread_exactly=True,complete_difference=delta,complete_difference_count=len(diff),complete_difference_paths=[r["path"]for r in diff],comparison_normalized=False,
  observed_original_process_cpu_seconds=wait["user_cpu_seconds"]+wait["system_cpu_seconds"],observed_original_process_elapsed_ns=wait["elapsed_ns"],
  individual_model_cpu_ns=None,individual_model_elapsed_ns=None,original_child_resource=wait["original_child_resource"],recovery_resource=dict(cpu_seconds=15,wall_seconds=30,memory_bytes=268435456),
  inputs=stable,ordered_reads=2*len(stable),regressions=tests_row,cpu_seconds=time.process_time()-cpu,elapsed_seconds=time.monotonic()-start,maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
  native_executed=False,full_SOURCE_admission=None,original32_admission=None)
 put(out/"REPORT.json",enc(report));signal.alarm(0)
 print(json.dumps(dict(status=report["status"],difference_count=len(diff),difference_paths=report["complete_difference_paths"],cpu_seconds=report["cpu_seconds"],elapsed_seconds=report["elapsed_seconds"]),sort_keys=True))
if __name__=="__main__":
 p=argparse.ArgumentParser()
 for n in("actual","controls","output"):p.add_argument("--"+n,required=True)
 main(p.parse_args())
