#!/usr/bin/env python3
"""Check frozen CI supervision and execute its actual audit function without children."""
import argparse,ast,hashlib,json
from pathlib import Path

def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def pairs(items):
 result={}
 for key,value in items:
  need(key not in result,"duplicate key");result[key]=value
 return result
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def fragment(text,start,end):
 a=text.index(start);b=text.index(end,a)
 return text[a:b]
def replay(proof,before,after):
 need(proof["before"]["whole_utf8"].encode()==before and proof["after"]["whole_utf8"].encode()==after,"whole endpoints")
 current=before
 for edit in proof["edits"]:
  a=edit["before_utf8"].encode();b=edit["after_utf8"].encode();at=edit["offset"]
  need(pin(current)=={k:edit["input"][k]for k in("bytes","sha256")}and current[at:at+len(a)]==a,"forward whole input and exact offset")
  current=current[:at]+b+current[at+len(a):]
  need(pin(current)=={k:edit["output"][k]for k in("bytes","sha256")},"forward whole output")
 need(current==after,"whole forward result")
 for edit in reversed(proof["edits"]):
  a=edit["before_utf8"].encode();b=edit["after_utf8"].encode();at=edit["offset"]
  need(pin(current)=={k:edit["output"][k]for k in("bytes","sha256")}and current[at:at+len(b)]==b,"inverse whole output and exact offset")
  current=current[:at]+a+current[at+len(b):]
  need(pin(current)=={k:edit["input"][k]for k in("bytes","sha256")},"inverse whole input")
 need(current==before and len(proof["edits"])==4,"entire original controller reconstructed")
 return dict(edits=4,before=pin(before),after=pin(after),all_forward_reverse=True)

def main():
 parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
 parser.add_argument("--controls",type=Path,required=True)
 args=parser.parse_args();root=args.controls.resolve(strict=True)
 code=(root/"SUPERVISE_CURRENT110.py").read_bytes()
 need(pin(code)==dict(bytes=21946,sha256="45ce70d185cc288d6c6b36d8c1afd7974f6787b35f2dcb88504f96f857d88ca7"),"entire fixed supervisor")
 tree=ast.parse(code);compile(tree,"<frozen-CI-supervisor>","exec",dont_inherit=True,optimize=0)
 proofs=[parse((root/name).read_bytes())for name in("ORIGINAL65_WHOLE_INVERSE.json","COMPACT8_WHOLE_INVERSE.json")]
 expected=[dict(bytes=19396,sha256="fc4bedc5644a18fab5feedf04312a7b95394a1cac380302c832db7c2a6da610b"),dict(bytes=13728,sha256="9fd026cf338425b6dd54792b34ac0e43c5c55b319e7c084e51bf34caaa6d6e75")]
 inverses=[];blocks=[]
 for proof,want in zip(proofs,expected):
  before=proof["before"]["whole_utf8"].encode();need(pin(before)==want,"fixed original controller")
  inverses.append(replay(proof,before,code))
  need([row["bytes"]for row in proof["preserved_blocks"]]==[1131,775,1767],"three entire original blocks")
  for row in proof["preserved_blocks"]:
   raw=row["whole_utf8"].encode()
   need(pin(raw)=={k:row[k]for k in("bytes","sha256")}and before.count(raw)==code.count(raw)==1,"original whole block unchanged")
  blocks=proof["preserved_blocks"]
 entry=(root/"current110.py").read_bytes();header=(root/"CHECK_COMPLETE_ORIGINAL_HEADER.py").read_bytes()
 need(pin(entry)==dict(bytes=11424,sha256="8a85e0296fdfbd37f467ce9e61ea79281e7e1a718a61e79ca6f545c9d1493b91"),"canonical entry fixed")
 need(pin(header)==dict(bytes=24974,sha256="039ab78d2d91a4da234262192f33374b02ca8627bc4bf72d212ca3821bd5e39c"),"entire original HIA header model fixed")
 ast.parse(entry);ast.parse(header)
 need(b"setrlimit"not in code and b"RLIMIT_AS"not in code and b"/home/qq"not in code,"new CI identity and external cgroup authority")
 authority=(root/"ORIGINAL_TOOL_AUTHORITY.py").read_bytes()
 need(pin(authority)==dict(bytes=33024,sha256="fe06c0b93d09dfd86ab08488c76f57f7961efc5fb92964b71fe10f48fc494422"),"entire original startup authority")
 fresh=fragment(authority.decode(),"def fresh_image_stack(","\nFRESH_STARTUP_FROZEN=").encode()
 need(len(fresh)==4475 and code.count(fresh)==1,"complete unchanged fresh-image HIA emitter check")
 nodes=[n for n in ast.walk(tree)if isinstance(n,ast.FunctionDef)and n.name=="audit"]
 need(len(nodes)==1,"one actual production audit function")
 scope={"O":Path("/new-ci-frozen-output"),"children":[]}
 exec(compile(ast.fix_missing_locations(ast.Module(body=nodes,type_ignores=[])),"<actual-audit-only>","exec",dont_inherit=True,optimize=0),scope)
 audit=scope["audit"];output=scope["O"];children=scope["children"]
 compiler=str(output/"cold"/"toolchain"/"stack-module-compiler")
 linker=str(output/"cold"/"toolchain"/"stack-linker-session")
 cwd=str(output/"cold");negative=[]
 def reject(label,event,args):
  before=list(children);message=None
  try:audit(event,args)
  except AssertionError as error:message=str(error)
  need(message is not None and children==before,"semantic refusal retained: "+label)
  negative.append(dict(name=label,event=event,refused=True,children_unchanged=True))
 reject("wrong-executable","subprocess.Popen",(compiler+".wrong",[compiler],cwd,{"PATH":""}))
 reject("wrong-argv","subprocess.Popen",(compiler,[compiler,"--extra"],cwd,{"PATH":""}))
 reject("wrong-cwd","subprocess.Popen",(compiler,[compiler],cwd+"/other",{"PATH":""}))
 reject("nonempty-PATH","subprocess.Popen",(compiler,[compiler],cwd,{"PATH":"/bin"}))
 reject("extra-environment","subprocess.Popen",(compiler,[compiler],cwd,{"PATH":"","X":"1"}))
 reject("link-before64","subprocess.Popen",(linker,[linker],cwd,{"PATH":""}))
 for event in("os.system","os.fork","os.forkpty","socket.connect","os.execve","os.spawnv"):
  reject("forbidden-"+event,event,())
 for i in range(65):
  path=compiler if i<64 else linker
  audit("subprocess.Popen",(path,[path],cwd,{"PATH":""}))
  need(children[-1]==dict(executable=path,argv=[path],cwd=cwd,env={"PATH":""}),"entire ordered audit record")
 reject("66th-tool","subprocess.Popen",(linker,[linker],cwd,{"PATH":""}))
 need(len(children)==65 and len(negative)==13,"complete audit population and refusals")
 result=dict(schema="heptatorch.current110.ci65.preflight.v1",status="PASS_STATIC_INVERSES_AND_AUDIT_ONLY",controller=pin(code),inverses=inverses,preserved_original_blocks=[{k:r[k]for k in("bytes","sha256")}for r in blocks],whole_header_emitter_function=pin(fresh),original_header_model=pin(header),canonical_entry=pin(entry),complete_python_AST_checked=True,audit_function_source="exact production function extracted by AST",simulated_ordered_audit_events=children,semantic_audit_refusals=negative,native_tools_executed=False,source_gate_executed=False,native_image=None,qualification=None,historical_H_completion_claimed=False)
 print(json.dumps(result,sort_keys=True,indent=2,allow_nan=False))
 return 0
if __name__=="__main__":raise SystemExit(main())
