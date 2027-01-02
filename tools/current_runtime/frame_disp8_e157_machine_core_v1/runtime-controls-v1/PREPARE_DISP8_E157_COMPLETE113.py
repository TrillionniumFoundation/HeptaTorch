#!/usr/bin/env python3
"""Create new113 and tool entities; preserve every old source and original build bound."""
from pathlib import Path
import hashlib,json,time,types
R=Path('/workspace/library-files/heptatorch-execution-cp175/source/frame-disp8-compiler-v1')
O=R/"runtime-e157-binding-v1"
def p(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
raw=(R/"runtime-controls-v1/ORIGINAL_E157_LOCAL65.py").read_bytes()
assert p(raw)=={"bytes":12284,"sha256":"0a4c284a93b1c60faf823a40f631c567c24cb03b99b7f0ab68695bb845196191"}
E=types.ModuleType("_fixed_original65");E.__file__=str(R/"runtime-controls-v1/ORIGINAL_E157_LOCAL65.py");exec(compile(raw,E.__file__,"exec"),E.__dict__)
start=time.monotonic();assert not O.exists()
bootstrap,bootstrap_entity=E.read(R/"native-bootstrap-v1/REPORT.json",{"bytes":48076,"sha256":"601f969aa872220ebf8a83a9f816b57976e6712530af0d0b6d8728cce8a10d08"})
bj=json.loads(bootstrap);assert bj["status"]=="PASS_NATIVE_MOV32_DISP8_BOOTSTRAP_COMPONENT" and bj["actual_native_processes"]==17 and bj["self_hosted_generation1_equals_generation2"]is True and bj["all_fixed_inputs_physically_unchanged"]is True
assert bj["all_actual_CPU_seconds_including_parent"]<=600 and bj["elapsed_seconds"]<=600 and bj["RLIMIT_AS_bytes"]==4294967296
assert all(x["status"]=="PASS" and x["wait_returned"]is True and x["stdout_EOF"]is True and x["stderr_EOF"]is True and x["actual_resource_pass"]is True and x["process_group_observed_absent"]is True and x["total_CPU_seconds"]<=60 and x["elapsed_seconds"]<=60 for x in bj["processes"])
assert {k:bj["new_compiler"][k]for k in("bytes","sha256")}=={'bytes': 704512, 'sha256': '4472d348bd698a5c5a498344f00c371fb8e886b14a99876fbd9aac43fa94d337'}
parent,watched=E.inspect_inputs();pr=E.read(E.PACKAGE/"PROFILE.json",E.EXPECTED_PROFILE)[0]
old=E.read(E.PACKAGE/parent["builder"]["path"])[0]
new=E.read(R/"runtime-controls-v1/DISP8_BUILD.py",{"bytes":18797,"sha256":"e918a00a34f8c20adb8fad2756ec825d3c7264d35f6bd06b0561c2af5488be59"})[0]
profile=E.read(R/"runtime-controls-v1/DISP8_PROFILE.json",{"bytes":38681,"sha256":"9e011b4591ddf7185a15fca11e118f493d03806fa6b1332d7f49bc8cb258442b"})[0]
a=b'COMPILER = "fba16d8bd2f605344ae2f2937fa9af35f7c176ecd0edcd4b7650f98999f9d26d"\n'
z=b'COMPILER = "4472d348bd698a5c5a498344f00c371fb8e886b14a99876fbd9aac43fa94d337"\n'
assert old.count(a)==new.count(z)==1 and old.replace(a,z)==new and new.replace(z,a)==old
compiler,cp=E.read(R/"native-bootstrap-v1/products/disp8-generation-2-compiler",{"bytes":704512,"sha256":"4472d348bd698a5c5a498344f00c371fb8e886b14a99876fbd9aac43fa94d337"})
candidate=json.loads(pr);candidate["toolchain"]["compiler"]=p(compiler);candidate["builder"]["sha256"]=p(new)["sha256"]
assert E.enc(candidate)==E.enc(json.loads(profile))
wanted={**parent["files"],parent["builder"]["path"]:parent["builder"],parent["stack_inspector"]["path"]:parent["stack_inspector"]}
assert len(wanted)==112
O.mkdir();rows={}
for name,w in wanted.items():
 body=E.read(E.PACKAGE/name,w)[0]
 rows[name]=E.put(O/"package"/name,new if name==parent["builder"]["path"]else body)
rows["PROFILE.json"]=E.put(O/"package/PROFILE.json",profile)
assert len(rows)==113 and sum(rows[n]["sha256"]!=w["sha256"]for n,w in wanted.items())==1
tools={}
for name,body in(("stack-module-compiler",compiler),("stack-linker-session",E.read(E.TOOLS/"stack-linker-session",parent["toolchain"]["linker"])[0])):
 path=O/"toolchain"/name;E.put(path,body);path.chmod(0o700);tools[name]=E.read(path)[1]
M=types.ModuleType("_new_bound_original_builder");M.__file__=str(O/"package/tools/current_runtime/build.py");exec(compile(new,M.__file__,"exec"),M.__dict__)
assert M.LIMITS==parent["original14_limits"] and M.COMPILER==p(compiler)["sha256"]
source=O/"package/source82/tools/current_runtime/source"
runtime,units,summary=M.check_sources(json.loads((source/"manifest.json").read_bytes()),source,lambda path,sha:E.read(Path(path),{"bytes":Path(path).stat().st_size,"sha256":sha})[0])
assert len(units)==64 and summary["complete_core_bodies_matched"]==4634 and all(summary[k]==v for k,v in parent["source_counts"].items())
assert p(runtime)==E.SOURCE
relation=E.put(O/"COMPLETE_RELATION.json",{"before_profile_complete_utf8":pr.decode(),"after_profile_complete_utf8":profile.decode(),"before_builder_complete_utf8":old.decode(),"after_builder_complete_utf8":new.decode(),"profile_fields_changed":["toolchain.compiler","builder.sha256"],"builder_literal_before":a.decode(),"builder_literal_after":z.decode(),"whole_forward_and_inverse":True,"all111_other_bodies_equal":True})
for n,w in watched.items():assert E.read(Path(n),w)[1]==w
assert E.read(Path(cp["path"]),cp)[1]==cp
for w in rows.values():assert E.read(Path(w["path"]),w)[1]==w
assert E.read(Path(bootstrap_entity["path"]),bootstrap_entity)[1]==bootstrap_entity
report={"schema":"heptatorch.disp8.e157-local-complete113-preparation.v1","status":"PASS_COMPLETE113_COMPILER_BINDING_ONLY","original_inputs":watched,"new113":rows,"compiler_original":cp,"actual_bootstrap_report":bootstrap_entity,"tools":tools,"source_check":summary,"complete_relation":relation,"native_executed":False,"runtime_qualified":False,"full_SOURCE_admission":None,"elapsed_seconds":time.monotonic()-start}
row=E.put(O/"REPORT.json",report);print(json.dumps({"status":report["status"],"report":row,"profile":rows["PROFILE.json"]},sort_keys=True),flush=True)
