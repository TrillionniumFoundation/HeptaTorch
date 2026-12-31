from pathlib import Path
import ast,hashlib,json
ROOT=Path(__file__).parent
OUT=ROOT/'prepared'
def enc(x):return (json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(x):return {'bytes':len(x),'sha256':hashlib.sha256(x).hexdigest()}
def inverse(before,edits):
 cur=before;steps=[]
 for label,old,new in edits:
  assert cur.count(old)==1,label
  at=cur.index(old);nxt=cur[:at]+new+cur[at+len(old):]
  steps.append({'label':label,'offset':at,'before':old.decode(),'after':new.decode(),'input':pin(cur),'output':pin(nxt)})
  assert nxt[:at]+old+nxt[at+len(new):]==cur
  cur=nxt
 reverse=cur
 for s in reversed(steps):
  at=s['offset'];a=s['after'].encode();b=s['before'].encode();assert reverse[at:at+len(a)]==a
  reverse=reverse[:at]+b+reverse[at+len(a):]
 assert reverse==before
 return cur,{'schema':'heptatorch.whole-source-positioned-inverse.v1','before':{'whole_utf8':before.decode(),**pin(before)},'after':{'whole_utf8':cur.decode(),**pin(cur)},'steps':steps,'forward_complete':True,'reverse_complete':True}
old=(ROOT/'original/current110_ci.py').read_bytes()
assert pin(old)=={'bytes':66111,'sha256':'cbfc04d73c0c611b51283d0667b6819f3de5a8813cff4cd00dceed35a727b29f'}
tree=ast.parse(old)
observer=ast.get_source_segment(old.decode(),next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=='observe_limits')).encode()
clone,observer_relation=inverse(observer,[('independent capacity observer name',b'def observe_limits(',b'def observe_capacity_limits('),('only five exact capacity service names',b'toolchain|native|source|machine|api112|copy112|fixed208|sgd-lifecycle|original3043-matching|original3043-canonical',b'capacity-semantics|capacity-prepare|capacity-native|capacity-machine|capacity-readback')])
addition=(ROOT/'CAPACITY_ADDITION.py.txt').read_bytes()+b'\n'+clone+b'\n\n'
guard=b'if __name__ == "__main__":\n    raise SystemExit(main())\n'
new,new_relation=inverse(old,[('append independent capacity implementation before original entry',guard,addition+guard),('select only new exact stages while preserving original main',guard,b'if __name__ == "__main__":\n    raise SystemExit(capacity_main() if len(sys.argv)>1 and sys.argv[1] in CAP_STAGES else main())\n')])
ast.parse(new);compile(new,'current110_capacity_ci.py','exec',dont_inherit=True,optimize=0)
nodes={n.name:ast.get_source_segment(new.decode(),n) for n in ast.parse(new).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))}
checks=[]
for n in tree.body:
 if isinstance(n,(ast.FunctionDef,ast.ClassDef)):
  source=ast.get_source_segment(old.decode(),n);assert nodes[n.name]==source,n.name
  checks.append({'name':n.name,**pin(source.encode()),'whole_source_equal':True})
assert new[:old.index(guard)]==old[:old.index(guard)]
(OUT/'current110_capacity_ci.py').write_bytes(new)
(OUT/'WHOLE_DRIVER_INVERSE.json').write_bytes(enc(new_relation))
(OUT/'WHOLE_RESOURCE_OBSERVER_RELATION.json').write_bytes(enc(observer_relation))
(OUT/'ORIGINAL_TEN_STAGE_PRESERVATION.json').write_bytes(enc({'schema':'heptatorch.capacity-original-ten-stages-preserved.v2','original':pin(old),'derived':pin(new),'original_function_class_count':len(checks),'whole_functions':checks,'entire_original_prefix_before_final_guard_equal':True,'original_ten_stage_main_whole_equal':True,'observer_name_and_unit_regex_only':True,'systemd_resource_expressions_unchanged':True,'original_child_EOF_and_no_descendants_checks_unchanged':True,'native_or_CI_executed':False}))
print(json.dumps({'status':'PASS_DRIVER_AST_AND_WHOLE_ORIGINAL_RELATION','new':pin(new),'whole_original_functions':len(checks),'direct_inverses':2,'observer_clone_edits':2},sort_keys=True))
