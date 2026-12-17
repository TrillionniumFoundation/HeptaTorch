import ast, hashlib, json
from pathlib import Path
OLD=Path('/tmp/HeptaTorch-current-f64-zero-grad-v1/repository/tools/current_runtime/current_f64_zero_grad_v1')
NEW=Path('/tmp/HeptaTorch-current-f64-sgd-nan-v1/repository/tools/current_runtime/current_f64_sgd_nan_v1')
pin=lambda b:{'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def need(ok,msg):
 if not ok:raise ValueError(msg)
def dump(path,value):path.write_text(json.dumps(value,indent=2,sort_keys=True)+'\n')
raw=(OLD/'paired-build-derived.py').read_bytes()
(NEW/'basis-paired3146.py').write_bytes(raw)
edits=[];current=raw.decode()
def change(before,after,count=1):
 global current
 need(current.count(before)==count and after not in current,'exact driver edit '+before)
 current=current.replace(before,after);edits.append(dict(before=before,after=after,count=count))
change('PARENT_SHA = "7c14a4703005a6500274744403f32a5b0a1ce976d3c7f9c92f2324477d842e6c"','PARENT_SHA = "f0b408a350fcf899dcc474a2efed52e7d9ea14a8da0a68d79b59b05d2ecb7824"')
change('== 3143, "complete 3143 parent function census"','== 3146, "complete 3146 parent function census"')
change('"functions": 3143','"functions": 3146')
change('count == 3146','count == 3147')
change('"current-f64-zero3146-v1"','"current-f64-sgd-nan3147-v1"')
change('"hiacurrentzero3146"','"hiacurrentsgdnan3147"')
change('"provided_exact_3143"','"provided_exact_3146"')
change('"heptatorch.current-f64-zero3146.paired-build.v1"','"heptatorch.current-f64-sgd-nan3147.paired-build.v1"')
change('"PASS_CURRENT_F64_ZERO3146_PAIRED_COLD_BUILD_ONLY"','"PASS_CURRENT_F64_SGD_NAN3147_PAIRED_COLD_BUILD_ONLY"')
change('"FAIL_CURRENT_F64_ZERO3146_BUILD"','"FAIL_CURRENT_F64_SGD_NAN3147_BUILD"')
change('for parent_input in ("parent3131", "parent3125", "chain-parent", "saved-donor", "seed-parent", "base3112"):','for parent_input in ("parent3143", "parent3131", "parent3125", "chain-parent", "saved-donor", "seed-parent", "base3112"):')
change('run("compose", HERE / "compose.py", ["--parent", parent,\n','run("compose", HERE / "compose.py", ["--parent", parent,\n            "--parent3143", bind(args.parent3143, {"bytes":10291637,"sha256":"7c14a4703005a6500274744403f32a5b0a1ce976d3c7f9c92f2324477d842e6c"}),\n')
change('help="Exact complete current3143 source; all original ancestors are required separately."','help="Exact complete current3146 source; all original ancestors are required separately."')
change('"the exact whole current3143 parent is required"','"the exact whole current3146 parent is required"')
inverse=current
for e in reversed(edits):
 need(inverse.count(e['after'])==e['count'],'driver inverse count')
 inverse=inverse.replace(e['after'],e['before'])
need(inverse.encode()==raw,'entire original3146 driver inverse')
(NEW/'paired-build-derived.py').write_text(current)
for name in ('basis-paired3143.py','basis-paired3131.py','basis-paired3125.py','basis-paired2806.py',
             'basis3143-inverse.json','basis3131-inverse.json','basis3125-inverse.json','build-dependencies.json'):
 (NEW/name).write_bytes((OLD/name).read_bytes())
prior_raw=(OLD/'paired-build-inverse.json').read_bytes()
(NEW/'basis3146-inverse.json').write_bytes(prior_raw);prior=json.loads(prior_raw)
proof={'schema':'heptatorch.current-f64-sgd-nan3147.paired-whole-inverse.v1',
 'basis':dict(path='basis-paired3146.py',**pin(raw)),
 'derived':dict(path='paired-build-derived.py',**pin(current.encode())),
 'edits':edits,'latest_inverse':pin(prior_raw),
 'latest_complete_original_builder':pin((OLD/'basis-paired3143.py').read_bytes()),
 **{k:prior[k] for k in ('middle_inverse','middle_complete_original_builder','prior_inverse',
                       'prior_complete_original_builder','ancestor_inverse','ancestor_complete_original_builder')},
 'original_cold_predicates_unchanged':True,'whole_compiler_linker_object_comparison_unchanged':True,
 'original_timeout_and_process_implementation_unchanged':True,
 'actual_unit_and_product_counts_observed_at_execution':True,'numerical_qualification_transferred':False}
dump(NEW/'paired-build-inverse.json',proof)
wrapper_raw=(OLD/'build.py').read_bytes();(NEW/'basis-wrapper3146.py').write_bytes(wrapper_raw)
wrapper=wrapper_raw.decode();wrapper_edits=[]
def wrap_change(before,after,count=1):
 global wrapper
 need(wrapper.count(before)==count and after not in wrapper,'exact wrapper edit '+before)
 wrapper=wrapper.replace(before,after);wrapper_edits.append(dict(before=before,after=after,count=count))
wrap_change('HERE/"basis-paired3143.py"','HERE/"basis-paired3146.py"',2)
latest='''    latest_raw=read(HERE/"basis3146-inverse.json")
    need(pin(latest_raw)==proof["latest_inverse"],"complete original3146 builder derivation")
    latest=json.loads(latest_raw);latest_basis=read(HERE/"basis-paired3143.py")
    need(pin(latest_basis)=={k:latest["basis"][k] for k in ("bytes","sha256")}
         and pin(latest_basis)==proof["latest_complete_original_builder"],"entire original3143 builder")
    latest_current=latest_basis.decode()
    for e in latest["edits"]:
        need(latest_current.count(e["before"])==e["count"] and e["after"] not in latest_current,
             "complete original3146 forward transform")
        latest_current=latest_current.replace(e["before"],e["after"])
    latest_inverse=latest_current
    for e in reversed(latest["edits"]):
        need(latest_inverse.count(e["after"])==e["count"],"complete prior3143 inverse count")
        latest_inverse=latest_inverse.replace(e["after"],e["before"])
    need(latest_inverse.encode()==latest_basis and latest_current.encode()==original,
         "entire original3143 and complete actual3146 builders recovered")
'''
wrap_change('    middle_raw=read(HERE/"basis3143-inverse.json")\n',latest+'    middle_raw=read(HERE/"basis3143-inverse.json")\n')
wrap_change('middle_inverse.encode()==middle_basis and middle_current.encode()==original',
            'middle_inverse.encode()==middle_basis and middle_current.encode()==latest_basis')
wrap_change('complete_prior3143_builder_inverse=True','complete_prior3143_builder_inverse=True,complete_prior3146_builder_inverse=True')
inverse=wrapper
for e in reversed(wrapper_edits):
 need(inverse.count(e['after'])==e['count'],'wrapper inverse count')
 inverse=inverse.replace(e['after'],e['before'])
need(inverse.encode()==wrapper_raw,'entire original3146 wrapper inverse')
(NEW/'build.py').write_text(wrapper)
dump(NEW/'build-wrapper-inverse.json',{'schema':'heptatorch.current-f64-sgd-nan3147.wrapper-whole-inverse.v1',
 'basis':dict(path='basis-wrapper3146.py',**pin(wrapper_raw)),
 'derived':dict(path='build.py',**pin(wrapper.encode())),
 'edits':wrapper_edits,'whole_original_wrapper_inverse':True})
(NEW/'build-README.md').write_text('''# Current F64 SGD NaN paired build

The complete current3146 driver and launcher are retained as fixed bases. Fourteen counted driver edits select the complete current3146 parent, all eight source ancestors and the current3147 source census. Four counted launcher edits add verification of the complete original3146 transformation. The full original2806, 3125, 3131, 3143 and 3146 driver inverses execute before the derived driver.

The original compiler, linker, partition, Owner modules, full product inventory, timeout, process capture and paired byte-comparison gates are unchanged. Both builds start with empty output directories. All numerical qualification requires separate execution of the original complete numerical populations.
''')
for path in NEW.glob('*.py'):ast.parse(path.read_bytes(),filename=str(path))
print(json.dumps({'driver_edits':len(edits),'wrapper_edits':len(wrapper_edits),
 'driver':pin(current.encode()),'wrapper':pin(wrapper.encode()),'whole_inverses':True}))
