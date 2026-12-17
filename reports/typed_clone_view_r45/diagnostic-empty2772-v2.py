#!/usr/bin/env python3
"""Fresh, bounded native diagnostic of empty view capture, never a qualification."""
import importlib.util,json,hashlib,traceback
from pathlib import Path
def module(name,path):
 spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
root=Path(__file__).resolve().parent
driver=module('empty_diagnostic_driver',root/'numeric-clone-view2772-v4.py')
wire=module('empty_diagnostic_wire',root/'protocol.py')
binary=root/'native2772-paired-v1/native-first/heptatorch'
assert hashlib.sha256(binary.read_bytes()).hexdigest()=='c24648c23bed4bb177ad4f5454c7c3aff5f2296a459fa3115c61a2010ca05558'
out=root/'diagnostic2772-empty-retain-v2';out.mkdir()
for name,keep_clone,keep_view in [('neither',False,False),('clone',True,False),('view',False,True),('both',True,True)]:
 run=driver.Run(binary,out/name,wire);error=None;result=None
 try:
  run.call([],'init')
  leaf=run.create(5,[1,1,1,2,3],[0,1,-1,0.5,-0.5,2],'leaf')
  run.call([(202,1,1,leaf)],'require')
  clone=run.call([(60020,1,1,leaf)],'clone')[0]['value']
  geo=driver.geometry(5,[1,1,1,0,3],[3,3,3,3,1],0,6)
  view=run.call([(211,1,1,clone,wire.Payload(geo),len(geo))],'view')[0]['value']
  if keep_clone:run.call([(60025,1,8,clone)],'retain-clone')
  if keep_view:run.call([(60025,1,8,view)],'retain-view')
  seed=run.create(5,[1,1,1,0,3],[],'seed')
  result=[dict(opcode=x['opcode'],value=x['value'],payload_hex=x['payload'].hex()) for x in run.call([(217,1,1,view,seed)],'backward')]
 except Exception as e:error=dict(type=type(e).__name__,message=str(e),traceback=traceback.format_exc())
 finally:run.finish(result,error)
 print(json.dumps(dict(diagnostic=name,result=result,error=error,qualification=False)),flush=True)

