import ast,hashlib,json
from pathlib import Path
OLD=Path('/tmp/HeptaTorch-current-f64-sgd-nan-v1/repository/tools/current_runtime/current_f64_sgd_nan_v1')
NEW=OLD.parent/'current_f64_retained_optimizer_v1'
pin=lambda b:{'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def need(v,m):
 if not v:raise ValueError(m)
def dump(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2)+'\n')
raw=(OLD/'paired-build-derived.py').read_bytes();(NEW/'basis-paired3147.py').write_bytes(raw)
edits=[];current=raw.decode()
def change(before,after,count=1):
 global current
 need(current.count(before)==count and after not in current,'exact driver edit '+before)
 current=current.replace(before,after);edits.append(dict(before=before,after=after,count=count))
change('PARENT_SHA = "f0b408a350fcf899dcc474a2efed52e7d9ea14a8da0a68d79b59b05d2ecb7824"','PARENT_SHA = "3fa8d7224fb9223b925b8fc4c35cac1fdf33bb5e93d69dfb169f5f6557b93ef0"')
change('== 3146, "complete 3146 parent function census"','== 3147, "complete 3147 parent function census"')
change('"functions": 3146','"functions": 3147')
change('count == 3147','count == 3150')
change('"current-f64-sgd-nan3147-v1"','"current-f64-retained-optimizer3150-v1"')
change('"hiacurrentsgdnan3147"','"hiacurrentretained3150"')
change('"provided_exact_3146"','"provided_exact_3147"')
change('"heptatorch.current-f64-sgd-nan3147.paired-build.v1"','"heptatorch.current-f64-retained-optimizer3150.paired-build.v1"')
change('"PASS_CURRENT_F64_SGD_NAN3147_PAIRED_COLD_BUILD_ONLY"','"PASS_CURRENT_F64_RETAINED_OPTIMIZER3150_PAIRED_COLD_BUILD_ONLY"')
change('"FAIL_CURRENT_F64_SGD_NAN3147_BUILD"','"FAIL_CURRENT_F64_RETAINED_OPTIMIZER3150_BUILD"')
change('for parent_input in ("parent3143", "parent3131", "parent3125", "chain-parent", "saved-donor", "seed-parent", "base3112"):','for parent_input in ("parent3146", "parent3143", "parent3131", "parent3125", "chain-parent", "saved-donor", "seed-parent", "base3112"):')
change('run("compose", HERE / "compose.py", ["--parent", parent,\n','run("compose", HERE / "compose.py", ["--parent", parent,\n            "--parent3146", bind(args.parent3146, {"bytes":10296955,"sha256":"f0b408a350fcf899dcc474a2efed52e7d9ea14a8da0a68d79b59b05d2ecb7824"}),\n')
change('help="Exact complete current3146 source; all original ancestors are required separately."','help="Exact complete current3147 source; all original ancestors are required separately."')
change('"the exact whole current3146 parent is required"','"the exact whole current3147 parent is required"')
inverse=current
for e in reversed(edits):
 need(inverse.count(e['after'])==e['count'],'driver inverse count');inverse=inverse.replace(e['after'],e['before'])
need(inverse.encode()==raw,'whole original3147 driver inverse')
(NEW/'paired-build-derived.py').write_text(current)
for name in ('basis-paired3146.py','basis-paired3143.py','basis-paired3131.py','basis-paired3125.py','basis-paired2806.py','basis3146-inverse.json','basis3143-inverse.json','basis3131-inverse.json','basis3125-inverse.json','build-dependencies.json'):
 (NEW/name).write_bytes((OLD/name).read_bytes())
prior_raw=(OLD/'paired-build-inverse.json').read_bytes();prior=json.loads(prior_raw);(NEW/'basis3147-inverse.json').write_bytes(prior_raw)
proof=dict(prior)
proof.update(schema='heptatorch.current-f64-retained-optimizer3150.paired-whole-inverse.v1',
 basis=dict(path='basis-paired3147.py',**pin(raw)),derived=dict(path='paired-build-derived.py',**pin(current.encode())),edits=edits,
 newest_inverse=pin(prior_raw),newest_complete_original_builder=pin((OLD/'basis-paired3146.py').read_bytes()))
dump(NEW/'paired-build-inverse.json',proof)
wrapper_raw=(OLD/'build.py').read_bytes();(NEW/'basis-wrapper3147.py').write_bytes(wrapper_raw)
wrapper=wrapper_raw.decode();we=[]
def wc(before,after,count=1):
 global wrapper
 need(wrapper.count(before)==count and after not in wrapper,'exact wrapper edit '+before)
 wrapper=wrapper.replace(before,after);we.append(dict(before=before,after=after,count=count))
wc('HERE/"basis-paired3146.py"','HERE/"basis-paired3147.py"',2)
newest='''    newest_raw=read(HERE/"basis3147-inverse.json")
    need(pin(newest_raw)==proof["newest_inverse"],"complete original3147 builder derivation")
    newest=json.loads(newest_raw);newest_basis=read(HERE/"basis-paired3146.py")
    need(pin(newest_basis)=={k:newest["basis"][k] for k in ("bytes","sha256")}
         and pin(newest_basis)==proof["newest_complete_original_builder"],"entire original3146 builder")
    newest_current=newest_basis.decode()
    for e in newest["edits"]:
        need(newest_current.count(e["before"])==e["count"] and e["after"] not in newest_current,
             "complete original3147 forward transform")
        newest_current=newest_current.replace(e["before"],e["after"])
    newest_inverse=newest_current
    for e in reversed(newest["edits"]):
        need(newest_inverse.count(e["after"])==e["count"],"complete prior3146 inverse count")
        newest_inverse=newest_inverse.replace(e["after"],e["before"])
    need(newest_inverse.encode()==newest_basis and newest_current.encode()==original,
         "entire original3146 and complete actual3147 builders recovered")
'''
wc('    latest_raw=read(HERE/"basis3146-inverse.json")\n',newest+'    latest_raw=read(HERE/"basis3146-inverse.json")\n')
wc('latest_inverse.encode()==latest_basis and latest_current.encode()==original','latest_inverse.encode()==latest_basis and latest_current.encode()==newest_basis')
wc('complete_prior3146_builder_inverse=True','complete_prior3146_builder_inverse=True,complete_prior3147_builder_inverse=True')
inverse=wrapper
for e in reversed(we):
 need(inverse.count(e['after'])==e['count'],'wrapper inverse count');inverse=inverse.replace(e['after'],e['before'])
need(inverse.encode()==wrapper_raw,'whole original3147 wrapper inverse')
(NEW/'build.py').write_text(wrapper)
dump(NEW/'build-wrapper-inverse.json',dict(schema='heptatorch.current-f64-retained-optimizer3150.wrapper-whole-inverse.v1',basis=dict(path='basis-wrapper3147.py',**pin(wrapper_raw)),derived=dict(path='build.py',**pin(wrapper.encode())),edits=we,whole_original_wrapper_inverse=True))
(NEW/'build-README.md').write_text('# Retained F64 optimizer paired build\n\nFourteen counted driver edits add the complete current3147 parent and select the 3150-function source. Four counted launcher edits verify the entire3147 driver derivation in addition to all previous complete2806,3125,3131,3143,3146 inverses. The original compiler, linkers, object comparisons, resources, timeout and process capture are unchanged. Numerical qualification requires independent full execution.\n')
for p in NEW.glob('*.py'):ast.parse(p.read_bytes(),filename=str(p))
print(json.dumps(dict(driver_edits=len(edits),wrapper_edits=len(we),driver=pin(current.encode()),wrapper=pin(wrapper.encode()),whole_inverses=True)))

