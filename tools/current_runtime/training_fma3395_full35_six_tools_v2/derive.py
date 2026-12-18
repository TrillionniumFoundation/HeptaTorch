from pathlib import Path
import ast,hashlib,json
T=Path('/tmp/HeptaTorch-I64-full35-next-v1')
OLD=T/'repository/tools/current_runtime/training_fma3395_full35_six_tools_v1'
NEW=T/'repository/tools/current_runtime/training_fma3395_full35_six_tools_v2'
NEW.mkdir(parents=True,exist_ok=False)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def write(n,b):
 p=NEW/n;p.write_bytes(b);p.chmod(0o644)
def enc(x):return(json.dumps(x,indent=2,sort_keys=True)+'\n').encode()
old=(OLD/'driver.py').read_bytes()
assert pin(old)==dict(bytes=8123,sha256='e8ecc030164f26844c166d3af49fe74bdade322cac246cffb4807a3fb8f88b35')
helper=(T/'runtime_admission.py').read_bytes();h=pin(helper)['sha256']
edits=[
 ("PYTHON = Path('/data/heptatorch-fixed215-r33-gh-transport-v4/environment-v1/private/bin/python3.12')","PYTHON = Path('/tmp/HeptaTorch-cpython31216-full35-runtime-v1/runtime/bin/python3.12')"),
 ("PYTHON_SHA = 'e50d468e8b0adfb05733f5b87b3cff34829c4a8c1aea50c865aa8bdfe4bb150f'","PYTHON_SHA = 'ffa91f4fb142089dcfe1b2b874ce8641ef1a6f55c2505b8a81ca687ed7b8e796'"),
 ("need(len(inputs.bind(PYTHON, PYTHON_SHA)) == 8020928, 'actual fixed physical Python3.12.16 complete bytes')","need(len(inputs.bind(PYTHON, PYTHON_SHA)) == 13363368, 'actual fixed physical Python3.12.16 complete bytes')"),
 ("schema='heptatorch.I64full35.six-original-tools.actual.v1'","schema='heptatorch.I64full35.six-original-tools.actual.v2'"),
 ("    try:\n        ROOT.mkdir()","    try:\n        runtime_reader = original.load(HERE / 'runtime_admission.py', inputs, 'whole_copied_cpython31216_runtime',\n                                       '"+h+"')\n        report['complete_runtime_admission'] = runtime_reader.admit(PYTHON, payload['runtime_report'], inputs.bind)\n        ROOT.mkdir()")]
s=old.decode()
for a,b in edits:assert s.count(a)==1 and b not in s;s=s.replace(a,b,1)
new=s.encode();inverse=s
for a,b in reversed(edits):assert inverse.count(b)==1;inverse=inverse.replace(b,a,1)
assert inverse.encode()==old
olddef={x.name:ast.get_source_segment(old.decode(),x)for x in ast.parse(old).body if isinstance(x,(ast.FunctionDef,ast.ClassDef))};newdef={x.name:ast.get_source_segment(s,x)for x in ast.parse(s).body if isinstance(x,(ast.FunctionDef,ast.ClassDef))}
assert set(olddef)==set(newdef) and all(v==newdef[k]for k,v in olddef.items()if k!='main')
write('basis-driver-v1.py',old);write('driver.py',new);write('runtime_admission.py',helper)
write('basis-original-full35-joint-controller.py',(OLD/'basis-original-full35-joint-controller.py').read_bytes())
inv=dict(schema='heptatorch.original-six-tools.runtime-physical-successor.v1',original=pin(old),derived=pin(new),edits=[dict(original=a,derived=b,count=1)for a,b in edits],original_helper_functions_byte_identical=True,original_controller_functions_classes_and_resource_predicates_byte_identical=True,runtime_copy_only=True)
write('driver-inverse.json',enc(inv))
base=(OLD/'evidence/request-v3/bootstrap.py').read_bytes();needle='runpy.run_path(str(root/"driver.py"),run_name="__main__")\n'
addition='''inv=json.loads((root/"driver-inverse.json").read_bytes());base=(root/"basis-driver-v1.py").read_bytes();candidate=(root/"driver.py").read_bytes()
assert len(base)==inv["original"]["bytes"] and hashlib.sha256(base).hexdigest()==inv["original"]["sha256"]
assert len(candidate)==inv["derived"]["bytes"] and hashlib.sha256(candidate).hexdigest()==inv["derived"]["sha256"]
text=base.decode()
for edit in inv["edits"]:
 assert edit["count"]==1 and text.count(edit["original"])==1;text=text.replace(edit["original"],edit["derived"],1)
assert text.encode()==candidate
for edit in reversed(inv["edits"]):
 assert text.count(edit["derived"])==1;text=text.replace(edit["derived"],edit["original"],1)
assert text.encode()==base
import ast
for raw in (base,candidate):ast.parse(raw)
'''
assert base.decode().count(needle)==1
boot=base.decode().replace(needle,addition+needle,1).encode();assert boot.decode().replace(addition+needle,needle,1).encode()==base
write('basis-bootstrap-v3.py',base);write('bootstrap.py',boot);write('bootstrap-inverse.json',enc(dict(original=pin(base),derived=pin(boot),edits=[dict(original=needle,derived=addition+needle,count=1)])))
write('original-inputs.json',(OLD/'input.json').read_bytes())
write('README.md',b'''# Original six native tools with the complete actual CPython 3.12.16 runtime\n\nThe complete original six-tool driver is derived by five exact reversible changes: actual copied interpreter path/hash/size, result schema, and additional whole-runtime admission. The complete original controller, every resource predicate, 20 GiB floor plus 2 GiB reserve, 3 GiB memory startup, original 900-second six-tool stage, six 120-second builds and 30-second entry checks remain unchanged.\n\nThe exact existing fixed215 interpreter is 3.12.3. Its original attempted run and strict rejection are retained. This successor does not relabel that runtime or transfer its reference qualification. It uses the independent complete 3.12.16 copy and binds all 1,012 copied files, 68 directory modes, three internal links and the actual H system dependencies from the complete restore report. The request must pin that actual report before execution.\n\nThe old unknown v1 request remains future-fenced and historically unknown. The bootstrap still performs its original absence and live-process checks, preserves every existing file, uses a new output root, and additionally reruns the complete driver forward and reverse derivation before execution. All original fourteen tool sources, original process supervisor and complete original six-tool reader remain intact. No application, Torch, original33 or original35 qualification is assigned by source preparation.\n''')
for p in NEW.glob('*.py'):compile(p.read_bytes(),str(p),'exec',dont_inherit=True,optimize=0)
locked={p.name:pin(p.read_bytes())for p in NEW.iterdir()if p.is_file()}
write('source-lock.json',enc(dict(schema='heptatorch.original-six-tools.runtime-successor-source.v1',files=locked)))
write('source-check.json',enc(dict(status='PASS_SOURCE_ONLY',original_driver=pin(old),driver=pin(new),runtime_reader=pin(helper),bootstrap=pin(boot),driver_whole_forward_inverse=True,bootstrap_whole_forward_inverse=True,all_original_nonmain_helpers_byte_identical=True,original_resources_and_process_bodies_byte_identical=True,actual_runtime_report_pin_pending=True,H_native_tools_executed=False)))
print(json.dumps(dict(package=str(NEW),files=len(list(NEW.iterdir())),driver=pin(new),source_only=True),sort_keys=True))
