"""Isolate the actual replay helper by AST; test byte inverses and refusal controls."""
import ast,copy,hashlib,json,resource,signal,time
from pathlib import Path
R=Path("/workspace/library-files/heptatorch-execution-cp175/source/optimized-c9a-v1")
PIN={"bytes":14736,"sha256":"16a3e74659045b7ba6fe5e04ab09c558bba5bc5ca25472c7f83ea0d889b0b875"}
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def load(text):
 tree=ast.parse(text);nodes=[n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name in ("need","pin","replay_disjoint_complete_bodies")]
 assert len(nodes)==3
 scope={"hashlib":hashlib};exec(compile(ast.Module(body=nodes,type_ignores=[]),"<exact-helper-ast>","exec"),scope)
 return scope["replay_disjoint_complete_bodies"]
def fn(n,extra=True):
 return ("fn f"+str(n)+"(x:u64) -> (u64) effects() entry(start)\nblock start(x:u64)\n"+
         ('  y:u64 = const() {"value":1}\n'if extra else "")+"  ret(x)\nend\n").encode()
def suite(F):
 rows=[];parts=[fn(n)for n in range(4)];source=b"hia-asm.v1 hepta.hia.program.v8 probe\n"+b"".join(parts)
 for count in range(5):
  pairs={"f"+str(n):(parts[n],fn(n,False))for n in range(count)}
  expected=source
  for a,b in pairs.values():expected=expected.replace(a,b,1)
  actual,records=F(source,pairs);assert actual==expected and len(records)==count
  back,_=F(actual,{n:(b,a)for n,(a,b)in reversed(list(pairs.items()))});assert back==source
  alternate,_=F(source,dict(reversed(list(pairs.items()))));assert alternate==actual
  rows.append({"case":"complete forward/inverse and input order "+str(count),"before":pin(source),"after":pin(actual),"ranges":records})
 bad=[
  ("duplicate original",source+parts[0],{"f0":(parts[0],fn(0,False))}),
  ("missing before",source,{"f9":(fn(9),fn(9,False))}),
  ("wrong named frame",source,{"f9":(parts[0],fn(0,False))}),
  ("changed signature",source,{"f0":(parts[0],fn(0,False).replace(b"-> (u64)",b"-> (u8)"))}),
  ("incomplete body",source,{"f0":(parts[0][:-5],fn(0,False))}),
  ("midline match",b"X"+parts[0],{"f0":(parts[0],fn(0,False))}),
  ("overlapping complete spans",parts[0]+parts[1],{"f0":(parts[0]+parts[1],parts[0]+parts[1]),"f1":(parts[1],fn(1,False))}),
  ("duplicated resulting body",parts[0]+parts[1],{"f0":(parts[0],fn(0,False)+fn(1,False)),"f1":(parts[1],fn(1,False))})
 ]
 for label,raw,pairs in bad:
  try:F(raw,pairs)
  except AssertionError as e:rows.append({"case":label,"rejected":str(e),"complete_original":raw.decode(),"pairs":{n:[a.decode(),b.decode()]for n,(a,b)in pairs.items()}})
  else:raise AssertionError("accepted negative: "+label)
 return rows
def main():
 resource.setrlimit(resource.RLIMIT_CPU,(10,10));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(15)
 start=time.monotonic();cpu=time.process_time();raw=(R/"TRANSFORM_FROZEN85_BATCH_TEMPLATE.py").read_bytes();assert pin(raw)==PIN;text=raw.decode()
 proof=suite(load(text));mutants=[]
 for label,old,new in [
  ("drop untouched prefix","prefix=original[cursor:at]","prefix=b\"\""),
  ("drop untouched suffix","parts.append(original[cursor:])","parts.append(b\"\")"),
  ("remove disjointness gate",'need(at>=cursor,"all replacement ranges disjoint")','need(True,"all replacement ranges disjoint")')]:
  assert text.count(old)==1;changed=text.replace(old,new,1)
  try:suite(load(changed))
  except AssertionError as e:mutants.append({"name":label,"before":old,"after":new,"updated_program_pin":pin(changed.encode()),"caught":str(e)})
  else:raise AssertionError("code mutant survived: "+label)
 out=R/"replay-fixtures-v1";out.mkdir(exist_ok=False)
 report={"schema":"heptatorch.singlepass-fullbody-replay.helper-check.v1","status":"PASS","actual_source":PIN,
         "complete_function_from_AST":ast.get_source_segment(text,next(n for n in ast.parse(text).body if isinstance(n,ast.FunctionDef)and n.name=="replay_disjoint_complete_bodies")),
         "cases":proof,"code_mutants":mutants,"elapsed_seconds":time.monotonic()-start,"cpu_seconds":time.process_time()-cpu,
         "limits":{"CPU":list(resource.getrlimit(resource.RLIMIT_CPU)),"AS":list(resource.getrlimit(resource.RLIMIT_AS)),"wall_alarm":15},
         "native_executed":False,"full_SOURCE_admission":None,"full85_production_execution":False}
 b=(json.dumps(report,sort_keys=True,indent=2)+"\n").encode();(out/"REPORT.json").write_bytes(b);signal.alarm(0);print(json.dumps({"status":"PASS","report":pin(b),"cases":len(proof),"mutants":len(mutants),"elapsed_seconds":report["elapsed_seconds"]}))
if __name__=="__main__":main()
