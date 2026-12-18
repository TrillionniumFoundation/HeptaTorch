#!/usr/bin/env python3
"""Pure fixture source controls; no HIA or Torch."""
import argparse,hashlib,importlib.util,json
from pathlib import Path
def need(v,m):
 if not v:raise AssertionError(m)
def load(p,name):
 s=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser();p.add_argument('--fixture',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 a.output.mkdir(parents=True,exist_ok=False);fixture=a.fixture.resolve();producer=fixture/'empty_views.py';raw=producer.read_bytes()
 m=load(producer,'original_empty_fixture');before=m.input_records();m.source_predicates()
 need(len(m.plan('debug24'))==24 and len(m.plan('full348'))==348,'both complete plans')
 mutations=[
 ('descriptor-ownership','node[30]==node[38]==1','node[30]==node[38]==0'),
 ('geometry-header','words[:8]==(decoder.GEOMETRY_MAGIC,1,rank,index,node[40],count,geometry_bytes,0)','words[:8]==(0,1,rank,index,node[40],count,geometry_bytes,0)'),
 ('readonly-owner','for k in ("bytes", "length", "live")','for k in ("length", "live")'),
 ('original-factory','call((147,1,1,wire.Payload(g),len(g),wire.Payload(b),len(b),0),label)','call((146,1,1,wire.Payload(g),len(g),wire.Payload(b),len(b),0),label)'),
 ('pristine-owner','raw["pointer"] == 0 and session.frames == 0','raw["pointer"] == 0'),
 ('complete-eight-tables','for kind in range(1,9)),','for kind in range(1,8)),'),
 ('page-hold','hold_row[3:]==(1,0,0,0,0)','hold_row[3:]==(1,0,0,0,1)')]
 rows=[]
 for i,(label,old,new)in enumerate(mutations):
  text=raw.decode();need(text.count(old)==1,'one mutation '+label);text=text.replace(old,new,1)
  path=a.output/('mutation-%02d.py'%i);path.write_text(text);mut=load(path,'empty_mutation_%d'%i);mut.HERE=fixture
  try:mut.source_predicates()
  except AssertionError as error:rows.append(dict(name=label,status='REJECTED',producer=pin(text.encode()),error=str(error)))
  else:raise AssertionError('accepted '+label)
 tests=[('invalid-population',lambda:m.plan('partial')),
 ('duplicate-address',lambda:m.physical_words([1,2],[2],[0],0,2)),
 ('unobserved-hole',lambda:m.physical_words([1,2],[2],[2],0,3)),
 ('incomplete-values',lambda:m.physical_words([1],[2],[1],0,2)),
 ('non-u16-word',lambda:m.physical_words([65536],[1],[1],0,1))]
 for label,call in tests:
  try:call()
  except AssertionError as error:rows.append(dict(name=label,status='REJECTED',error=str(error)))
  else:raise AssertionError('accepted '+label)
 original=m.INPUTS['source/protocol.py'];m.INPUTS['source/protocol.py']=(original[0],'0'*64)
 try:m.input_records()
 except AssertionError as error:rows.append(dict(name='whole-input-pin',status='REJECTED',error=str(error)))
 else:raise AssertionError('accepted altered protocol pin')
 finally:m.INPUTS['source/protocol.py']=original
 need(m.input_records()==before and producer.read_bytes()==raw,'complete original inputs unchanged')
 report=dict(schema='heptatorch.empty348.fixture-source-controls.v1',status='PASS_SOURCE_AND_OWNER_PREDICATE_CONTROLS_ONLY',producer=pin(raw),positive_controls=3,negative_controls=len(rows),negatives=rows,inputs=before,original_owner_and_cleanup_equal=True,native_processes=0,HIA_executed=False,Torch_executed=False)
 (a.output/'report.json').write_text(json.dumps(report,sort_keys=True,indent=2)+'\n')
 print(json.dumps({k:report[k]for k in('status','positive_controls','negative_controls')}))
if __name__=='__main__':main()
