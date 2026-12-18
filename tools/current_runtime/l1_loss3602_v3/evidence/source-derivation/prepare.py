from pathlib import Path
import hashlib,importlib.util,json,shutil
ROOT=Path("/tmp/HeptaTorch-root-recovery-v1")
OLD=ROOT/"frozen-l1-v2";NEW=ROOT/"l1_loss3602_v3"
PARENT=ROOT/"parent3595/aggregate.hepta"
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def save(path,b):
 if isinstance(b,str):b=b.encode()
 path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b)
 need(path.read_bytes()==b,"write readback "+str(path))
def js(d):return json.dumps(d,sort_keys=True,indent=2)+"\n"
raw=PARENT.read_bytes();need(pin(raw)==dict(bytes=11610531,sha256="44ccd9f062f180a3e9a540f9e83b04396ddf0b554a5e88e555f1431676002b15"),"complete parent")
sp=importlib.util.spec_from_file_location("C",OLD/"basis-call-checker.py");C=importlib.util.module_from_spec(sp);sp.loader.exec_module(C);base=C.functions(raw.decode())
need(len(base)==3595,"parent population")
manifest=json.loads((OLD/"native-source-manifest.json").read_bytes())
for name,want in manifest["files"].items():need(pin((OLD/name).read_bytes())==want,"frozen L1 v2 "+name)
shutil.copytree(OLD,NEW)
derivations={"schema":"heptatorch.l1-loss3602.exact-local-math-derivations.v1","source_parent":pin(raw),"derived_helpers":{}}
specs=[
 ("binary.hepta","f64_previous_binary","l1loss3595_binary",[('"function":"scalar_binary"','"function":"l1loss3595_scalar_binary"')]),
 ("scalar-binary.hepta","scalar_binary","l1loss3595_scalar_binary",[('"function":"subf"','"function":"native_softmax_exact_sub"')]),
 ("reduce.hepta","reduce","l1loss3595_reduce",[('"function":"addf"','"function":"native_softmax_exact_add"'),('"function":"divf"','"function":"native_softmax_exact_div"')]),
]
for filename,original,newname,changes in specs:
 steps=[("fn "+original+"(","fn "+newname+"(")]+changes;before=base[original];body=before;rows=[]
 for a,b in steps:
  need(body.count(a)==1,"single complete helper change "+original);body=body.replace(a,b,1);rows.append(dict(before=a,after=b,count=1))
 restored=body
 for row in reversed(rows):
  need(restored.count(row["after"])==1,"unique inverse");restored=restored.replace(row["after"],row["before"],1)
 need(restored==before,"whole original helper inverse")
 header="hia-asm.v1 hepta.hia.program.v8 l1_loss3602_"+filename.replace(".","_").replace("-","_")+"\n"
 full=(header+body).encode();save(NEW/filename,full)
 derivations["derived_helpers"][filename]=dict(original_function=original,new_function=newname,header=header,original=pin(before.encode()),derived_body=pin(body.encode()),file=pin(full),steps=rows,whole_parent_function_inverse=True)
before_tensor=(OLD/"tensor.hepta").read_bytes();save(NEW/"basis-l1-v2-tensor.hepta",before_tensor)
tensor=before_tensor.decode();tsteps=[]
for a,b in [('"function":"binary"','"function":"l1loss3595_binary"'),('"function":"reduce"','"function":"l1loss3595_reduce"')]:
 need(tensor.count(a)==1,"one L1 route");tensor=tensor.replace(a,b,1);tsteps.append(dict(before=a,after=b,count=1))
save(NEW/"tensor.hepta",tensor)
derivations["tensor"]=dict(basis="basis-l1-v2-tensor.hepta",original=pin(before_tensor),candidate=pin(tensor.encode()),steps=tsteps)
derivations["unchanged_exact_word_helpers"]={n:pin(base[n].encode()) for n in ("native_softmax_exact_sub","native_softmax_exact_add","native_softmax_exact_div","opt_in_word_abs_f32")}
save(NEW/"derivations.json",js(derivations))
old_compose=(OLD/"compose.py").read_bytes();save(NEW/"basis-l1-v2-compose.py",old_compose)
code=old_compose.decode();changes=[]
def change(a,b,count=1):
 global code
 need(code.count(a)==count,"exact composer edit "+repr(a))
 code=code.replace(a,b,count);changes.append(dict(before=a,after=b,count=count))
change('Append the normal F32 L1-loss route with a complete 3595 source inverse.','Build the F32 L1 route with local NaN-preserving math and a complete 3595 inverse.')
change('NEW = {"l1loss3595_tensor", "l1loss3595_emit", "l1loss3595_command", "l1loss3595_previous_command"}','NEW = {"l1loss3595_tensor", "l1loss3595_emit", "l1loss3595_command", "l1loss3595_previous_command",\n       "l1loss3595_binary", "l1loss3595_scalar_binary", "l1loss3595_reduce"}')
change('"emit.hepta", "interface.json", "official/Loss.cpp", "official/LICENSE", "official/source-index.json"}','"emit.hepta", "interface.json", "official/Loss.cpp", "official/LICENSE", "official/source-index.json",\n        "binary.hepta", "scalar-binary.hepta", "reduce.hepta", "derivations.json",\n        "basis-l1-v2-compose.py", "basis-l1-v2-tensor.hepta", "composition-inverse.json"}')
extra='''    recipe = json.loads(inputs["composition-inverse.json"])
    original = inputs["basis-l1-v2-compose.py"]
    need(pin(original) == recipe["basis"], "entire prior composer")
    derived = original.decode()
    for row in recipe["steps"]:
        need(derived.count(row["before"]) == row["count"], "whole composer transformation")
        derived = derived.replace(row["before"], row["after"], row["count"])
    need(derived.encode() == inputs["compose.py"] and pin(derived.encode()) == recipe["candidate"],
         "whole current composer derived from previous original")
'''
change('    return inputs\n',extra+'    return inputs\n')
extra2='''    derivations = json.loads(inputs["derivations.json"])
    helper_inverses = {}
    for filename, original_name, new_name in (
            ("binary.hepta", "f64_previous_binary", "l1loss3595_binary"),
            ("scalar-binary.hepta", "scalar_binary", "l1loss3595_scalar_binary"),
            ("reduce.hepta", "reduce", "l1loss3595_reduce")):
        row = derivations["derived_helpers"][filename]
        need(row["original_function"] == original_name and row["new_function"] == new_name,
             "declared isolated helper derivation")
        original = base[original_name]; body = original
        need(pin(original.encode()) == row["original"], "whole original helper")
        for step in row["steps"]:
            need(body.count(step["before"]) == step["count"], "complete helper transformation")
            body = body.replace(step["before"], step["after"], step["count"])
        need(pin(body.encode()) == row["derived_body"] and
             (row["header"] + body).encode() == inputs[filename] and
             pin(inputs[filename]) == row["file"], "entire derived helper")
        restored = body
        for step in reversed(row["steps"]):
            need(restored.count(step["after"]) == step["count"], "unique helper inverse")
            restored = restored.replace(step["after"], step["before"], step["count"])
        need(restored == original, "entire parent helper byte inverse")
        helper_inverses[new_name] = dict(original=row["original"], derived=row["derived_body"],
                                         complete_original_inverse=True)
    tensor_row = derivations["tensor"]
    tensor_original = inputs["basis-l1-v2-tensor.hepta"]
    need(pin(tensor_original) == tensor_row["original"], "whole previous L1 tensor source")
    tensor = tensor_original.decode()
    for step in tensor_row["steps"]:
        need(tensor.count(step["before"]) == step["count"], "complete L1 route change")
        tensor = tensor.replace(step["before"], step["after"], step["count"])
    need(tensor.encode() == inputs["tensor.hepta"] and pin(tensor.encode()) == tensor_row["candidate"],
         "only the two intended L1 internal routes changed")
    for name, expected in derivations["unchanged_exact_word_helpers"].items():
        need(pin(base[name].encode()) == expected, "complete unchanged exact word helper")
'''
change('    replacement = C.functions(inputs["command.hepta"].decode())\n',extra2+'    replacement = C.functions(inputs["command.hepta"].decode())\n')
change('for filename in ("tensor.hepta", "emit.hepta", "wire.hepta"):','for filename in ("tensor.hepta", "emit.hepta", "wire.hepta", "binary.hepta", "scalar-binary.hepta", "reduce.hepta"):')
change('"all four declared new functions"','"all seven declared new functions"')
change('3599','3602',code.count('3599'))
change('        original_numeric_saved_and_autograd_bodies_unchanged=True)','        original_numeric_saved_and_autograd_bodies_unchanged=True,\n        complete_local_math_helper_inverses=helper_inverses,\n        original_finite_math_and_graph_recording_retained=True)')
save(NEW/"compose.py",code)
recipe=dict(schema="heptatorch.l1-loss3602.composer-whole-inverse.v1",basis=pin(old_compose),candidate=pin(code.encode()),steps=changes,whole_original_retained=True)
restored=code
for row in reversed(changes):
 need(restored.count(row["after"])==row["count"],"composer reverse occurrence");restored=restored.replace(row["after"],row["before"],row["count"])
need(restored.encode()==old_compose,"whole old composer inverse")
save(NEW/"composition-inverse.json",js(recipe))
lock=json.loads((OLD/"source-lock.json").read_bytes())
names=set(lock["files"])|{"binary.hepta","scalar-binary.hepta","reduce.hepta","derivations.json","basis-l1-v2-compose.py","basis-l1-v2-tensor.hepta","composition-inverse.json"}
lock["files"]={n:pin((NEW/n).read_bytes()) for n in sorted(names)}
save(NEW/"source-lock.json",js(lock))
print(json.dumps({"status":"PREPARED_LOCAL_L1_MATH_SOURCE","path":str(NEW),"locked_inputs":len(names),"added_parent_functions":7,"whole_three_helper_inverses":True,"whole_composer_inverse":True,"native_executed":False}),flush=True)
