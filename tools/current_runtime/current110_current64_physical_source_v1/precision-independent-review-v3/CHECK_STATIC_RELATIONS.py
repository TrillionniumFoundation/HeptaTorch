#!/usr/bin/env python3
"""Read complete adapter sources with Python AST; execute no production entry."""
import ast,hashlib,json,os,resource,signal,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
def need(ok,msg):
 if not ok: raise AssertionError(msg)
def pin(raw): return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest())
def functions(raw):
 text=raw.decode();lines=text.splitlines(keepends=True);tree=ast.parse(text)
 return tree,{node.name:("".join(lines[node.lineno-1:node.end_lineno])+"".join(lines[node.end_lineno:node.end_lineno+1]) if node.end_lineno<len(lines) and lines[node.end_lineno]=="\n" else "".join(lines[node.lineno-1:node.end_lineno])) for node in tree.body if isinstance(node,(ast.FunctionDef,ast.AsyncFunctionDef))}
def value(tree,name):
 return next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id==name for t in n.targets))
def calls(node):
 return [dict(line=n.lineno,target=ast.unparse(n.func),arguments=[ast.unparse(a)for a in n.args])for n in ast.walk(node)if isinstance(n,ast.Call)]
def node(tree,name): return next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name)
resource.setrlimit(resource.RLIMIT_CORE,(0,0));resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
start=time.monotonic()
a=(ROOT/"ADAPTER.v1.py").read_bytes();b=(ROOT/"ADAPTER.v3.py").read_bytes()
need(pin(a)["git_blob_sha"]=="cd2cd849e538b19e953a7702ee5624241442f79d","whole reviewed original")
need(pin(b)=={"bytes":48582,"sha256":"cf23441e0aa4ded43ea7093165988fc37cb432190d38ec4bc4b53e6f517951f4","git_blob_sha":"6b6b27cae814524d9ae1a6306364d39ecc55a92f"},"whole current v3")
ta,fa=functions(a);tb,fb=functions(b)
need(fa.keys()==fb.keys(),"all complete function identities")
changed=[name for name in fa if fa[name]!=fb[name]]
need(changed==["builder_relations","main"],"only two complete functions changed")
expected=fa["main"].replace("builder_relations(controls,B)","builder_relations(controls,B,a.controls)",1)
need(expected==fb["main"],"one actual main call argument")
old=fa["builder_relations"]
new=old.replace("def builder_relations(controls, B):","def builder_relations(controls, B, control_root):",1)
before='        old_module = module(a,"_old_builder_"+old,Path("/original-fixed-controls")/old)\n        need(old_module.LIMITS==B.LIMITS==LIMITS and old_module.COMPILER==B.COMPILER\n             and old_module.LINKER==B.LINKER and old_module.INSPECTOR==B.INSPECTOR,\n             "all14 original limits, fixed native tools and inspector unchanged")\n'
after='        old_module = module(a,"_old_builder_"+old,control_root/old)\n        current_module = module(b,"_current_builder_"+new,control_root/new)\n        need(old_module.LIMITS==current_module.LIMITS==B.LIMITS==LIMITS\n             and old_module.COMPILER==current_module.COMPILER==B.COMPILER\n             and old_module.LINKER==current_module.LINKER\n             and old_module.INSPECTOR==current_module.INSPECTOR==B.INSPECTOR,\n             "all14 limits and each builder role\'s own native tool literals unchanged")\n'
need(new.count(before)==1,"entire original relation statement")
new=new.replace(before,after,1)
need(new==fb["builder_relations"],"entire role-specific relation replacement")
derived=a.decode().replace(fa["builder_relations"],new,1).replace(fa["main"],expected,1)
need(derived.encode()==b,"whole forward replacement with no other changed bytes")
inverse=b.decode().replace(fb["builder_relations"],fa["builder_relations"],1).replace(fb["main"],fa["main"],1)
need(inverse.encode()==a,"whole inverse replacement")
pins=value(tb,"CONTROL_PINS");need(len(pins)==13,"all thirteen original control identities")
inputs={"ADAPTER.v1.py":pin(a),"ADAPTER.v3.py":pin(b)}
for name in ("FRESH_READER.py","NATIVE_SSA_CAPACITY_GUARD.py","SSA_CHECK.original.py","SSA_DECLARATION_UNIQUENESS.py","CFG_EQUIVALENCE.py"):
 raw=(ROOT/name).read_bytes();need(pin(raw)==pins[name],"whole independently read control "+name);ast.parse(raw);inputs[name]=pin(raw)
m=node(tb,"main");mc=calls(m)
for name in ("bind_fresh","B.check_sources","physical_union","owner_relation","SG.verify","DU.scan","CFG.all_cfg","DU.negative_controls","CFG.negative_controls","CFG.verify","exercise_ssa_overflow"):
 need(sum(r["target"]==name for r in mc)==1,"one complete production call "+name)
for name in ("R.inspect_production_metadata","R.negative_production_metadata_controls","R.negative_index_controls"):
 need(sum(r["target"]==name for r in calls(node(tb,"bind_fresh")))==1,"same real frozen reader "+name)
need("R.inspect_index(" in fb["bind_fresh"],"real index validator, no mocked provider")
need('len(ssa["rows"])==8996' in fb["main"] and 'len(cfg["rows"])==8996' in fb["main"],"complete aggregate plus physical population")
need('ssa["status"]' in fb["main"] and 'declarations_result["status"]' in fb["main"] and 'cfg["status"]' in fb["main"],"real original statuses consumed")
for stem,key in (("SSA","ssa"),("DECLARATIONS","declarations_result"),("CFG","cfg")):
 need(fb["main"].index('"ORIGINAL_'+stem+'_RESULT.json"')<fb["main"].index('need(statuses=='),"complete original result preserved before pass gate")
need(value(tb,"COUNTS")==dict(functions=4483,blocks=44388,instructions=210013,units_planned=64),"fixed complete aggregate")
need(value(tb,"PHYSICAL")==dict(function_instances=4513,blocks=44573,instructions=210904,calls=51476,external_calls=26550),"fixed complete physical population")
need(len(value(tb,"LIMITS"))==14 and value(tb,"LIMITS")["results"]==3,"original fourteen caps")
need('maximum=="2147483648"' in fb["cgroup"] and 'final["path"]==initial["path"]' in fb["main"],"actual component cgroup predicate retained")
for name in ("full_SOURCE_admission","original32_admission","Owner_semantic_union_admission","fresh65_qualification","machine64_qualification","original3043_qualification"):
 need('"'+name+'":None' in fb["main"],"no prior qualification "+name)
need('"Core_gate_grant_issued":False' in fb["main"] and "Core_gate_grant_issued=True" not in b.decode() and '"Core_gate_grant_issued":True' not in b.decode(),"no literal Core authorization in adapter")
report=dict(schema="heptatorch.current64.precision-independent-static-review.v3",status="PASS_STATIC_SOURCE_RELATIONS_ONLY",inputs=inputs,elapsed_seconds=time.monotonic()-start,
 actual_production_adapter_executed=False,original_source_guards_executed=False,native_executed=False,SOURCE_executed=False,Core_gate_grant_issued=False,full_SOURCE_admission=None,
 complete_function_count=len(fa),changed_complete_functions=changed,unchanged_complete_functions=[n for n in fa if n not in changed],
 complete_function_identities=[dict(name=n,before=pin(fa[n].encode()),after=pin(fb[n].encode()),whole_equal=fa[n]==fb[n])for n in fa],
 complete_two_function_inverse=[dict(name=n,before_utf8=fa[n],after_utf8=fb[n])for n in changed],
 full_forward_and_inverse=True,production_calls=sorted(mc,key=lambda r:r["line"]),fresh_binding_calls=sorted(calls(node(tb,"bind_fresh")),key=lambda r:r["line"]),
 actual_SCOPE_or_population_pass_not_inferred=True,externally_fixed_reader_report_remains_required=True)
raw=(json.dumps(report,indent=2,sort_keys=True,allow_nan=False)+"\n").encode();(ROOT/"STATIC_REPORT.json").write_bytes(raw);need((ROOT/"STATIC_REPORT.json").read_bytes()==raw,"complete report readback")
for name,p in inputs.items():need(pin((ROOT/name).read_bytes())==p,"all inputs unchanged")
signal.alarm(0);print(json.dumps(dict(status=report["status"],report=pin(raw),elapsed_seconds=report["elapsed_seconds"])),flush=True)
