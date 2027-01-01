#!/usr/bin/env python3
"""Pure constructor-failure metadata fixture; no fork, HIA, model or native program."""
import ast,hashlib,json,os,resource,signal,sys,time,types
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return {"bytes":len(b),"sha256":hashlib.sha256(b).hexdigest()}
def main():
 resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));resource.setrlimit(resource.RLIMIT_CPU,(5,5));signal.alarm(5)
 here=Path(__file__).resolve().parent;path=here/"RUN_NATIVE22.v3.py";raw=path.read_bytes()
 need(pin(raw)=={"bytes":28726,"sha256":"6e043821c55d3d98cf0feb5594f6b20991a7433a2a0ed056072853ba023fd8de"},"whole fixed controller")
 tree=ast.parse(raw,filename=str(path));M=types.ModuleType("constructor_failure_readonly_fixture");M.__file__=str(path);exec(compile(tree,str(path),"exec"),M.__dict__)
 fixture={"fixture_only":True};M.resources=lambda:fixture
 def same(before,after,baseline,allow_extra=()):need(before is fixture and after is fixture,"pure resource fixture only")
 M.same_resources=same;called=[]
 class EmptyChildrenFixture:
  def __truediv__(self,part):return self
  def read_text(self):return ""
 M.Path=lambda value:EmptyChildrenFixture()if value=="/proc/self/task"else Path(value)
 class P:
  @staticmethod
  def Observer(*args):called.append(True);raise OSError("fixed constructor failure before returning observer")
 wire=types.SimpleNamespace(transport=types.SimpleNamespace(os=os));out=here/"CONSTRUCTOR_CONTROLS.actual-v2";out.mkdir(exist_ok=False)
 a=M.case(0,{"name":"entered-constructor"},{"status":"RETURNED"},P,wire,None,None,None,Path("/not-executed"),out/"entered",fixture,[],time.monotonic()+2,{"deadline":None})
 need(called==[True]and a["observer_construction_entered"]is True and a["native_process_started"]is None and a["native_executed"]is None,"a nonreturning original constructor cannot prove no fork")
 b=M.case(0,{"name":"not-entered-constructor"},{"status":"RETURNED"},P,wire,None,None,None,Path("/not-executed"),out/"not-entered",fixture,[],time.monotonic()-1,{"deadline":None})
 need(called==[True]and b["observer_construction_entered"]is False and b["native_process_started"]is False and b["native_executed"]is False,"actual preconstruction refusal has not launched an observer")
 mainnode=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name=="main")
 loop=[n for n in ast.walk(mainnode)if isinstance(n,ast.For)and isinstance(n.target,ast.Name)and n.target.id=="role"and isinstance(n.iter,ast.Tuple)]
 need(len(loop)==1,"one exact actual three-state report reduction");compiled=compile(ast.Module(body=loop,type_ignores=[]),str(path)+":actual-aggregate","exec")
 reductions=[]
 for values,want in(([],False),([False],False),([None],None),([False,None],None),([True,None],True),([True,False],True)):
  report={"cases":[{"native_process_started":v,"native_executed":v}for v in values]};scope={"report":report};exec(compiled,scope)
  need(report["native_process_started"]is want and report["native_executed"]is want,"actual aggregate preserves unknown")
  reductions.append({"input":values,"expected":want,"observed":{k:report[k]for k in("native_process_started","native_executed")}})
 need(wire.transport.os is os,"original transport module restored")
 result={"schema":"heptatorch.native22.constructor-unknown.actual-pure-controls.v1","status":"PASS_FULL_CONTROLLER_AST_TWO_CONSTRUCTOR_FIXTURES_SIX_THREESTATE_REDUCTIONS","controller":pin(raw),"rows":[a,b],"aggregate_reductions":reductions,"fixture_resource_observation_only":True,"fixture_child_membership_only":True,"actual_children_started":0,"native_executed":False,"source_VM_executed":False,"original_native22_executed":False}
 b=(json.dumps(result,sort_keys=True,indent=2)+"\n").encode();(out/"REPORT.json").write_bytes(b);need((out/"REPORT.json").read_bytes()==b,"whole exact output")
 signal.alarm(0);print(json.dumps({"status":result["status"],"report":pin(b),"path":str(out/"REPORT.json")}),flush=True)
if __name__=="__main__":main()
