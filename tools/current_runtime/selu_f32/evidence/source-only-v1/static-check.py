import pathlib,re,importlib.util,sys,json,hashlib
base=pathlib.Path("/home/qq/heptatorch-work/20261210-96be4b2d");owned=base/"HeptaTorch/tools/current_runtime/selu_f32"
spec=importlib.util.spec_from_file_location("selu_static_native_checks",owned/"project.py");p=importlib.util.module_from_spec(spec);sys.modules[spec.name]=p
exec(compile((owned/"project.py").read_bytes(),str(owned/"project.py"),"exec",dont_inherit=True,optimize=0),p.__dict__)
parent=p.read(base/"integrated-activation1063/attempt-v1/sealed-v1/aggregate.hepta",p.PARENT)
source=p.apply_extension(parent);bodies=p.bodies(source)
def params(raw):
 return [] if not raw else [tuple(x.strip().decode().split(":")) for x in raw.split(b",")]
signatures={n:params(re.match(rb"fn [^(]+\(([^)]*)\)",v)[1]) for n,v in bodies.items()}
report=[]
for name in sorted(p.ADDED):
 body=bodies[name];blocks={n.decode():params(a) for n,a in re.findall(rb"(?m)^block (\w+)\(([^)]*)\)",body)}
 live=None;calls=edges=0;entry=re.search(rb"entry\((\w+)\)",body)[1].decode()
 assert [t for _,t in signatures[name]]==[t for _,t in blocks[entry]]
 def use(raw):
  vals=[] if not raw else [x.strip().decode() for x in raw.split(b",")]
  assert all(v in live for v in vals),(name,"undefined",vals,sorted(live))
  return vals
 def edge(target,raw):
  args=use(raw);expected=blocks[target.decode()]
  assert len(args)==len(expected) and all(live[x]==kind for x,(_,kind) in zip(args,expected)),(name,target,args,expected)
 for line in body.splitlines():
  b=re.fullmatch(rb"block (\w+)\(([^)]*)\)",line)
  if b:live=dict(params(b[2]));continue
  a=re.match(rb"  (\w+):(\w+) = ([^(]+)\(([^)]*)\)",line)
  if a:
   args=use(a[4]);identifier=a[1].decode();kind=a[2].decode();assert identifier not in live,(name,"redefined",identifier)
   if a[3]==b"call":
    target=re.search(rb'\{"function":"([^"]+)"\}',line)[1].decode();expected=signatures[target]
    assert len(args)==len(expected) and all(live[x]==t for x,(_,t) in zip(args,expected)),(name,target,args,expected)
    calls+=1
   live[identifier]=kind;continue
  a=re.fullmatch(rb"  branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",line)
  if a:
   assert live[a[1].decode()]=="bool";edge(a[2],a[3]);edge(a[4],a[5]);edges+=2;continue
  a=re.fullmatch(rb"  jump (\w+)\(([^)]*)\)",line)
  if a:edge(a[1],a[2]);edges+=1;continue
  a=re.fullmatch(rb"  ret\(([^)]*)\)",line)
  if a:assert [live[x] for x in use(a[1])]==["u64"];continue
  assert line.startswith(b"fn ") or line==b"end",(name,"unparsed",line)
 report.append(dict(function=name,sha256=p.sha(body),native_calls=calls,block_edges=edges,blocks=len(blocks)))
assert sum(r["native_calls"] for r in report)>20
result=dict(status="PASS_NATIVE_SSA_SCOPE_CALL_AND_BLOCK_TYPES_ONLY",source_sha256=p.sha(source),functions=len(bodies),rows=report,
 native_runtime_executed=False,compiler_executed=False)
path=base/"selu-source-v1/static-native-checks.json";path.write_text(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps(result,sort_keys=True))
