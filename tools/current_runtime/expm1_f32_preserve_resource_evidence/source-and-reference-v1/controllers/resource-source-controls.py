#!/usr/bin/env python3
from pathlib import Path
import argparse,ast,copy,hashlib,importlib.util,json,sys
B=Path("/home/qq/heptatorch-work/20261210-96be4b2d")
P=B/"continuation-inputs/run-expm1-preserve-four-c-f-resources-v1.py"
D=P.with_name("run-expm1-preserve-four-c-f-resources-v1-derivation.json")
O=B/"expm1-preserve-resource-controller-source-v1.json"
sha=lambda b:hashlib.sha256(b).hexdigest()
def need(ok,msg):
 if not ok:raise AssertionError(msg)
def module(path,name):
 raw=path.read_bytes();spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec)
 sys.modules[name]=m;exec(compile(raw,str(path),"exec",dont_inherit=True,optimize=0),m.__dict__);return m
need(sys.version_info[:2]==(3,12) and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,"fixed source-only interpreter")
raw=P.read_bytes();need(sha(raw)=="2c664a4bb9038ad18bfb51251b22a92ab2a20c8eed20d4bd96c99ee79f036ae2","whole fixed controller")
proof=json.loads(D.read_bytes());need(sha(D.read_bytes())=="218baf2ee5ccc3b9c7ce865fa6470eeab17b524ba124c93863d119caef987ee0","whole controller inverse")
text=raw.decode()
for e in reversed(proof["edits"]):
 need(text.count(e["after"])==e["count"],"one whole reverse segment");text=text.replace(e["after"],e["before"])
old=Path(proof["original_path"]).read_bytes()
need(text.encode()==old and sha(old)==proof["original_sha256"]=="c8cbab2393146abebea3c9dd518560ff5458739412072bc0bbbc9600df0acbcf","whole original native255/full controller byte inverse")
old_tree=ast.parse(old);tree=ast.parse(raw)
old_fn={x.name:ast.get_source_segment(old.decode(),x) for x in old_tree.body if isinstance(x,ast.FunctionDef)}
new_fn={x.name:ast.get_source_segment(raw.decode(),x) for x in tree.body if isinstance(x,ast.FunctionDef)}
need(all(old_fn[n]==new_fn[n] for n in old_fn if n!="main"),"all original authority, bytes, immutable guards and output helpers unchanged")
a='  stage_name="waiting-unique-repaired-cold-authority"';b='  contract=json.loads(bind(T/"source-contract.json",CONTRACT))'
cold_old=old.decode().split(a)[1].split(b)[0];cold_new=raw.decode().split(a)[1].split(b)[0]
need(cold_old==cold_new,"every original cold wait/inverse/23-unit/382-refusal/whole-artifact predicate byte unchanged")
old_main=next(x for x in old_tree.body if isinstance(x,ast.FunctionDef) and x.name=="main")
new_main=next(x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name=="main")
old_exec=next(x for x in old_main.body if isinstance(x,ast.FunctionDef) and x.name=="execute")
new_exec=next(x for x in new_main.body if isinstance(x,ast.FunctionDef) and x.name=="execute")
need(ast.dump(old_exec,include_attributes=False)==ast.dump(new_exec,include_attributes=False),"same bounded process and EOF handling")
m=module(P,"source_only_expm_resource_controller")
S=B/"expm1-preserve-resource-source-v1"
status=json.loads((S/"authoritative-terminal.json").read_bytes())
log=json.loads((S/"authoritative-output.json").read_bytes())
need(len(m.authority(status,log,"1a263a9f7e6-10ced-7416",1489).encode())==1489,"actual source terminal/log accepted in full")
refusals=[]
def reject(label,s,l):
 try:m.authority(s,l,"1a263a9f7e6-10ced-7416",1489)
 except (AssertionError,ValueError,KeyError,IndexError,TypeError):
  refusals.append(label);return
 raise AssertionError("accepted authority corruption: "+label)
for key,value in (("job_id","unknown"),("state","failed"),("exit_code",1),("output_complete",False),("output_durable",False),
 ("terminal_publication_confirmed",False),("cancelled",True),("timed_out",True)):
 s=copy.deepcopy(status);s[key]=value;reject("terminal:"+key,s,log)
for key,value in (("job_id","unknown"),):
 l=copy.deepcopy(log);l[key]=value;reject("log:"+key,status,l)
for key,value in (("offset",1),("next_offset",1488),("size",1488),("eof",False),("text","incomplete"),("bytes_hex","00")):
 l=copy.deepcopy(log);l["stdout"][key]=value;reject("stdout:"+key,status,l)
for stream in ("stdout","stderr"):
 for key,value in (("log_truncated",True),("log_synced",False)):
  s=copy.deepcopy(status);s[key][stream]=value;reject(key+":"+stream,s,log)
 s=copy.deepcopy(status);s["log_bytes"][stream]["stored"]+=1;reject("stored:"+stream,s,log)
l=copy.deepcopy(log);del l["stderr"]["eof"];reject("missing-stderr-eof",status,l)
scope={}
for node in ast.walk(new_main):
 if isinstance(node,ast.Assign) and any(isinstance(t,ast.Name) and t.id in ("native_argv","pure_argv") for t in node.targets):
  scope[node.targets[0].id]=node.value
env=dict(m.__dict__,NATIVE="1"*64,BUILDS=("2"*64,"3"*64),native_raw=b"source-only-CLI-control")
parsed={}
for key,filename,start,parser_name in (("native_argv","qualify.py",4,"p"),("pure_argv","read_record.py",5,"parser")):
 argv=eval(compile(ast.Expression(scope[key]),"<frozen-declared-argv>","eval"),env)
 source=(m.T/filename).read_bytes();parsed_tree=ast.parse(source)
 tail=next(n for n in parsed_tree.body if isinstance(n,ast.If) and ast.dump(n.test).find("__name__")>=0)
 need(isinstance(tail.body[-1],ast.Expr) and isinstance(tail.body[-1].value,ast.Call),"one final entry call")
 parser_env={"argparse":argparse,"Path":Path,"__doc__":"source-only exact CLI"}
 exec(compile(ast.Module(body=tail.body[:-1],type_ignores=[]),"<original-unmodified-CLI>","exec"),parser_env)
 options=parser_env[parser_name].parse_args([str(x) for x in argv[start:]])
 need(options.expected_native_sha256=="1"*64
  and options.expected_fixture_contract_sha256=="31fca6ff28f7d7370f64aa0739c42ec546dcdba382836697c5a252ac437d281f"
  and options.expected_resource_reference_sha256==m.RESOURCE_REFERENCE,"mandatory whole actual image and complete fixture/reference pins")
 parsed[key]={k:str(v) if isinstance(v,Path) else v for k,v in vars(options).items()}
need("torch" not in sys.modules,"no new Torch or native execution")
result=dict(status="PASS_COMPLETE_CONTROLLER_INVERSE_AUTHORITY_AND_EXACT_NATIVE_PURE_CLI",
 controller_sha256=sha(raw),derivation_sha256=sha(D.read_bytes()),whole_original_inverse=True,
 complete_original_cold_admission_unchanged=True,authority_negative_controls=refusals,
 authority_negative_controls_count=len(refusals),actual_source_success_verified=True,parsed=parsed,
 native_executed=False,Torch_executed=False,resource_limits_changed=False)
with O.open("x") as f:f.write(json.dumps(result,sort_keys=True,indent=2)+"\n")
print(json.dumps(dict(status=result["status"],controls=len(refusals),report_sha256=sha(O.read_bytes())),sort_keys=True),flush=True)
