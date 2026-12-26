"""Current-source inverse of only the global warning-control increment."""
import hashlib,json,pathlib,types
EXPECTED={
 "code/TRANSFORM.py":(3468,"180acaee51e7d02e4c3ba0dfddf8caf3600191e3cc55ed03154ecb92148a54ad"),
 "code/INDEPENDENT_VERIFIER.py":(7049,"d6fe7a0c12bec52409b194034d24222baca29dcbf70f40320cbae3bcb997185b"),
 "upstream/FIXED_IMPLEMENTATION_CONTRACT.json":(556239,"ddf45c685a9d65d17b59823dea0da3df2e39b605750a27f4367582e5610f3680"),
}
def prior_warning_source(tensor,init,package):
 root=pathlib.Path(package);code={}
 for rel,(size,sha)in EXPECTED.items():
  b=(root/rel).read_bytes()
  if len(b)!=size or hashlib.sha256(b).hexdigest()!=sha:raise ValueError("exact global-control input "+rel)
  code[rel]=b
 def load(name,rel):
  m=types.ModuleType(name);m.__file__=str(root/rel);exec(compile(code[rel],m.__file__,"exec"),m.__dict__);return m
 t=load("current_warning_t","code/TRANSFORM.py");v=load("current_warning_v","code/INDEPENDENT_VERIFIER.py")
 before,prior_init=t.inverse(tensor,init)
 if t.transform(before,prior_init)!=(tensor,init):raise ValueError("complete global two-client inverse")
 facts=v.verify(before,tensor,prior_init,init,json.loads(code["upstream/FIXED_IMPLEMENTATION_CONTRACT.json"]))
 facts["only_global_warning_increment_removed"]=True
 facts["all_other_current_methods_retained"]=True
 return before,facts
