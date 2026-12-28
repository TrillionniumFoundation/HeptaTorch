import cProfile,hashlib,json,pstats,re,resource,signal,sys,time,types,zlib
from pathlib import Path
resource.setrlimit(resource.RLIMIT_CPU,(10,10))
resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912))
signal.alarm(30)
def need(x,m):
 if not x:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def read(d):
 b=Path(d["path"]).read_bytes();need(pin(b)=={k:d[k]for k in("bytes","sha256")},"whole input");return b
def module(name,d):
 b=read(d)if"path"in d else d["whole_utf8"].encode();need(pin(b)==(d["pin"]if"pin"in d else {k:d[k]for k in("bytes","sha256")}),"whole controller")
 m=types.ModuleType(name);m.__file__=d.get("path",name+".py");exec(compile(b,m.__file__,"exec"),m.__dict__);return m,b
q=json.loads(sys.argv[1]);D=Path(q["output"]);D.mkdir(exist_ok=False)
def put(name,b):
 with (D/name).open("xb")as f:f.write(b);f.flush();__import__("os").fsync(f.fileno())
 need((D/name).read_bytes()==b,"whole diagnostic output")
 return dict(path=str(D/name),**pin(b))
def enc(x):return(json.dumps(x,sort_keys=True,indent=2)+"\n").encode()
put("SOURCE.py",sys.orig_argv[5].encode());put("INPUTS.json",enc(q))
b=read(q["proof"]["compressed"]);z=zlib.decompressobj();raw=z.decompress(b,q["proof"]["decoded"]["bytes"]+1)
need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(raw)==q["proof"]["decoded"],"bounded complete original Owner proof")
F=json.loads(raw);rows=dict(F["visited_functions"]);functions={}
for alias,r in rows.items():
 need(pin(r["whole_utf8"].encode())==r["pin"]and alias==r["context"]+"__"+r["name"],"whole visited original helper")
 edges={c["name"]:c["context"]for c in r["calls"]}
 text=re.sub(r"^fn "+re.escape(r["name"])+r"\(","fn "+alias+"(",r["whole_utf8"],count=1)
 text=re.sub(r'"function":"([^"]+)"',lambda m:'"function":"'+edges[m[1]]+"__"+m[1]+'"',text);functions[alias]=text
for alias,r in F["primitive_projection"]["complete_proof"]["functions"].items():
 need(pin(r["whole_original_utf8"].encode())==r["original"]and pin(r["whole_aliased_utf8"].encode())==r["aliased"],"whole original primitive relation")
 calls=[]
 for target in re.findall(r'"function":"([^"]+)"',r["whole_aliased_utf8"]):
  name=r["callee_inverse"][target];context=target[:-(len(name)+2)];calls.append(dict(name=name,context=context))
 original=dict(context=r["context"],name=r["name"],pin=r["original"],whole_utf8=r["whole_original_utf8"],calls=calls)
 if alias in rows:need(rows[alias]==original and functions[alias]==r["whole_aliased_utf8"],"same exact complete relation")
 rows[alias]=original;functions[alias]=r["whole_aliased_utf8"]
V,vr=module("PROFILE_VM",q["vm"]);L,lr=module("PROFILE_CACHE",q["cache"]);P,pr=module("PROFILE_PRIMITIVE",q["projection"])
L.install(V,vr,"exact immutable fixture comparison")
Xraw=q["fixture_inverse"]["whole_utf8"].encode();need(pin(Xraw)==q["fixture_inverse"]["pin"],"whole fixture control inverse");X=json.loads(Xraw)
oldraw=read(q["original_projection"]);need(X["whole_before"].encode()==oldraw and X["whole_after"].encode()==pr and pin(oldraw)==X["before"]and pin(pr)==X["after"],"fixed complete primitive controllers")
need(len(X["exact_edits"])==1,"one exact boundary-only edit");e=X["exact_edits"][0]
need(X["whole_before"].count(e["before"])==X["whole_after"].count(e["after"])==1 and X["whole_before"].replace(e["before"],e["after"],1)==X["whole_after"]and X["whole_after"].replace(e["after"],e["before"],1)==X["whole_before"],"whole controller inverse")
need(X["whole_before"].split("def boundary(",1)[0]==X["whole_after"].split("def boundary(",1)[0],"all complete primitive dispatch and methods unchanged")
def factory(span):
 code="def make():\n"+span+"\n return memory\n";ns={};exec(compile(code,"EXACT_ORIGINAL_BOUNDARY_MEMORY_FACTORY.py","exec"),ns);return ns["make"]()
def check_factory(f):
 a=f();b=f();need(type(a)is bytearray and type(b)is bytearray and a is not b,"fresh distinct mutable initialization")
 need(pin(a)==pin(b)==q["fixture"],"complete exact original initial bytes")
 a[0]^=1;c=f();need(type(c)is bytearray and c is not a and c is not b and pin(b)==pin(c)==q["fixture"],"fresh memory unaffected by earlier model mutation")
 va=V.VM(functions,b);vb=V.VM(functions,c);need(va.memory is not vb.memory and bytes(va.memory)==bytes(vb.memory)==bytes(b),"independent original VM Owner buffers")
 va.memory[-1]^=1;need(bytes(vb.memory)==bytes(c),"no shared mutable VM state")
 return dict(fixture=q["fixture"],distinct_three_bytearrays=True,prior_mutation_does_not_affect_next_fixture=True,independent_VM_and_Owner_memory=True)
positive=[check_factory(factory(e["before"])),check_factory(factory(e["after"]))]
mutants=[
 ("shared mutable buffer",e["after"].replace(" def memory():return bytearray(immutable_memory_template)"," shared=bytearray(immutable_memory_template)\n def memory():return shared")),
 ("readonly raw object",e["after"].replace("return bytearray(immutable_memory_template)","return immutable_memory_template")),
 ("changed original byte generator",e["after"].replace("(i*17+3)","(i*17+4)")),
 ("changed original descriptor end",e["after"].replace("(4).to_bytes","(5).to_bytes")),
 ("changed original complete buffer length",e["after"].replace("range(180000)","range(179999)"))]
negative=[]
for label,text in mutants:
 need(text!=e["after"],"actual changed factory")
 try:check_factory(factory(text))
 except AssertionError as error:negative.append(dict(label=label,detected=True,error=str(error),whole_mutant_utf8=text,pin=pin(text.encode())))
 else:raise AssertionError("fixture mutation undetected "+label)
bb=read(q["baseline"]["compressed"]);z=zlib.decompressobj();braw=z.decompress(bb,q["baseline"]["decoded"]["bytes"]+1)
need(z.eof and not z.unused_data and not z.unconsumed_tail and pin(braw)==q["baseline"]["decoded"],"exact full previous actual profile")
baseline=json.loads(braw)["primitive_projection"]["boundary"]
started=time.process_time_ns();current=P.boundary(V,vr,functions,rows);cpu=time.process_time_ns()-started
oldpin=put("BASELINE_BOUNDARY.json",enc(baseline));newpin=put("ACTUAL_BOUNDARY.json",enc(current))
need(enc(current)==enc(baseline),"all original 110 cases, 13 mutants and whole primitive proof identical")
need(pin(q["identity"]["whole_utf8"].encode())==q["identity"]["pin"],"full identity controller")
identity_module=types.ModuleType("FIXED_CODE_IDENTITY");exec(compile(q["identity"]["whole_utf8"],"INSTRUCTION_PLAN.py","exec"),identity_module.__dict__)
reference=types.ModuleType("REFERENCE_VM");reference.__file__=V.__file__;exec(compile(vr,V.__file__,"exec"),reference.__dict__)
fullcode=identity_module.complete_code_identity(identity_module.code_map(V),identity_module.code_map(reference))
lex=L.finish()
proof=enc(dict(schema="r47.fp8-original-primitive-immutable-fixture-boundary-proof.v1",whole_inverse=X,positive=positive,negative=negative,whole_original_boundary=baseline,whole_actual_boundary=current,complete_typed_original_code_identity=fullcode,original_lexical_finish=lex,source=q["baseline"],all_110_original_cases_and_13_mutations_retained=True,no_dynamic_owner_state_result_or_branch_cache=True,full_repeat_executed=False,source_gate_executed=False,compiler_executed=False,native_executed=False))
zp=put("COMPLETE_PROOF.json.zlib",zlib.compress(proof,6))
report=dict(schema="r47.fp8-original-primitive-immutable-fixture-boundary-report.v1",status="PASS_FIXTURE_AND_ORIGINAL_PRIMITIVE_BOUNDARY_ONLY",actual_boundary_cpu_ns=cpu,original_boundary=oldpin,actual_boundary=newpin,positive_controls=len(positive),fixture_negative_controls=len(negative),original_cases=len(current["results"]),original_mutations=len(current["negative_controls"]),proof=dict(compressed=zp,decoded=pin(proof)),full_repeat_executed=False,source_gate_executed=False,compiler_executed=False,native_executed=False)
rp=put("REPORT.json",enc(report));print(json.dumps(dict(status=report["status"],report=rp,cpu_ns=cpu,original_cases=report["original_cases"],original_mutations=report["original_mutations"],fixture_negative_controls=len(negative)),sort_keys=True),flush=True)
