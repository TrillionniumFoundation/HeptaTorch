"""Derive fresh SOURCE27 producer and endpoint checks through whole source inverses."""
import ast,hashlib,json,os
from pathlib import Path
HERE=Path(__file__).parent;TOTAL=HERE.parent/'source-total'
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(n,b):
 p=HERE/n;p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():assert p.read_bytes()==b
 else:
  with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
 assert p.read_bytes()==b
class Change:
 def __init__(self,n,expected):self.name=n;self.original=(TOTAL/n).read_bytes();assert pin(self.original)==expected;self.body=self.original;self.edits=[]
 def replace(self,a,b,reason,count=1):
  a=a.encode()if isinstance(a,str)else a;b=b.encode()if isinstance(b,str)else b;assert a!=b and self.body.count(a)==count,(reason,self.body.count(a));start=0
  for _ in range(count):
   at=self.body.index(a,start);before=self.body;self.body=before[:at]+b+before[at+len(a):];self.edits.append(dict(reason=reason,offset=at,input=pin(before),output=pin(self.body),before_utf8=a.decode(),after_utf8=b.decode()));start=at+len(b)
 def finish(self,name):
  ast.parse(self.body);compile(self.body,name,'exec');v=self.original
  for e in self.edits:
   a,b=e['before_utf8'].encode(),e['after_utf8'].encode();at=e['offset'];assert pin(v)==e['input']and v[at:at+len(a)]==a;v=v[:at]+b+v[at+len(a):];assert pin(v)==e['output']
  assert v==self.body
  for e in reversed(self.edits):
   a,b=e['before_utf8'].encode(),e['after_utf8'].encode();at=e['offset'];assert pin(v)==e['output']and v[at:at+len(b)]==b;v=v[:at]+a+v[at+len(b):];assert pin(v)==e['input']
  assert v==self.original
  put(name,self.body);put('producer-inverses/'+name+'.json',enc(dict(before=dict(**pin(self.original),whole_utf8=self.original.decode()),after=dict(**pin(self.body),whole_utf8=self.body.decode()),edits=self.edits,whole_forward_inverse=True)))
def main():
 p=Change('PREPARE_SOURCE_STAGE.v1.py',dict(bytes=21977,sha256='b56955fe3bbde6c015586e5e567f6ea1602e161d97b5faba8662766889ac3325'))
 p.replace('/query/query-rebind/prepared','/query/query-rebind-v2/prepared','independent frozen Query v2 payloads')
 for a,b in [('r54-matching-inspection-source-controls-v1','r54-matching-inspection-source-controls-v2'),('r54-matching-inspection-source-proposal-v1','r54-matching-inspection-source-proposal-v2'),('r54-matching-inspection-source-actual-v1','r54-matching-inspection-source-actual-v2'),("NAME='r54-matching-inspection-source-v1'","NAME='r54-matching-inspection-source-v2'")]:p.replace(a,b,'fresh source stage, outputs and service identity')
 p.replace("for n in('CURRENT_TARGET_INTEGRATION.py','CURRENT_STATIC_REQUEST.json'):files[n]=(HERE/'prepared'/n).read_bytes()","for n in('CURRENT_TARGET_INTEGRATION.py','CURRENT_STATIC_REQUEST.json','CURRENT_PHYSICAL_GATE.py'):files[n]=(HERE/'prepared'/n).read_bytes()",'include complete physical gate as an explicit stage member')
 p.replace("need(row('CURRENT_TARGET_INTEGRATION.py')==shared['helper']and row('CURRENT_STATIC_REQUEST.json')==shared['static_request']","need(row('CURRENT_TARGET_INTEGRATION.py')==shared['helper']and row('CURRENT_STATIC_REQUEST.json')==shared['static_request']and row('CURRENT_PHYSICAL_GATE.py')==shared['physical_gate']",'bind every complete shared source role')
 p.replace('1b564312812292edf817467d98e0380fe5ddd4179c729e9307e5d9126cbfba8a','e3fe11663dff0116e82aae9f3dc87d658650e7070b729a2e6e0f950443784fcb','whole frozen Query v2 contract')
 p.replace("p.all('963887','1042222'","p.all('963887','1043317'",'exact original26 Query rows including new whole unit inverses')
 p.replace("set(original)|{'CURRENT_TARGET_INTEGRATION.py','CURRENT_STATIC_REQUEST.json'}and len(files)==25","set(original)|{'CURRENT_TARGET_INTEGRATION.py','CURRENT_STATIC_REQUEST.json','CURRENT_PHYSICAL_GATE.py'}and len(files)==26",'all23 original roles plus three explicit shared roles')
 p.replace("added_roles=['CURRENT_STATIC_REQUEST.json','CURRENT_TARGET_INTEGRATION.py']","added_roles=['CURRENT_PHYSICAL_GATE.py','CURRENT_STATIC_REQUEST.json','CURRENT_TARGET_INTEGRATION.py']",'honest three added role manifest')
 p.replace('additional_shared_roles=2,complete_files=26','additional_shared_roles=3,complete_files=27','complete new stage population')
 p.replace('"PAGE_CURSOR_QUERY_INPUTS.json","QUERY_ASSET_UNIT_BINDING.json","CURRENT_TARGET_INTEGRATION.py","CURRENT_STATIC_REQUEST.json"},"all23 original roles plus two exact shared controls and complete manifest"','"PAGE_CURSOR_QUERY_INPUTS.json","QUERY_ASSET_UNIT_BINDING.json","CURRENT_TARGET_INTEGRATION.py","CURRENT_STATIC_REQUEST.json","CURRENT_PHYSICAL_GATE.py"},"all23 original roles plus three exact shared controls and complete manifest"','both complete stage-directory runtime checks retain every original member')
 anchor=" p.replace(a,b,'retain full original construction verification and add exact matching ancestry/raw-index checks')\n"
 addition=" check=(HERE/'OUTER_MATCHING_BINDING_CHECK.py.txt').read_bytes()\n anchor=b' return dict(all_six_original_raw_indexes_verified=True,all110_current_members_verified=True,\\n'\n need(b.count(anchor)==1,'one complete outer matching binder review entry');b=b.replace(anchor,check+anchor,1)\n"
 p.replace(anchor,addition+anchor,'independently verify every actual new binding and retained original binding row in the original outer consumer')
 p.finish('PREPARE_SOURCE_STAGE.v2.py')
 c=Change('CHECK_SHARED_REBIND.v1.py',dict(bytes=7812,sha256='b3c9fb40043b6886ce0cbdab6630b9ff51e35215c854b0516c57b2ee2dcec343'))
 c.replace("QUERY=Path('/dev/shm/heptatorch-d5c0a953b5f8-work/query/query-rebind')","QUERY=Path('/dev/shm/heptatorch-d5c0a953b5f8-work/query/query-rebind-v2')\nPRIOR_QUERY=Path('/dev/shm/heptatorch-d5c0a953b5f8-work/query/query-rebind')",'new Query executable and immutable original ancillary metadata')
 c.replace("QUERY/'inputs/prior_parent.json'","PRIOR_QUERY/'inputs/prior_parent.json'",'unchanged prior endpoint metadata')
 c.replace("QUERY/'inputs/prior_composition.json'","PRIOR_QUERY/'inputs/prior_composition.json'",'unchanged prior composition metadata')
 a=" need(len(table)==234 and set(table)=={r['path']for r in q['matching_revision']['endpoint_input_rows']}|{q['matching_revision'][k]['path']for k in('original_request','original_helper','query_integration')},'exact234 complete finite endpoint inputs')"
 b=" gate=q['matching_revision']['physical_gate_rebind'];gate_before={k:gate['before'][k]for k in('path','bytes','sha256')};gate_after={k:gate['after'][k]for k in('path','bytes','sha256')}\n add(gate_before,(HERE/'inputs/ORIGINAL_CURRENT_PHYSICAL_GATE.py').read_bytes());add(gate_after,(HERE/'prepared/CURRENT_PHYSICAL_GATE.py').read_bytes())\n need(len(table)==236 and set(table)=={r['path']for r in q['matching_revision']['endpoint_input_rows']}|{q['matching_revision'][k]['path']for k in('original_request','original_helper','query_integration')}|{gate_before['path'],gate_after['path']},'exact236 complete finite endpoint and gate inputs')"
 c.replace(a,b,'actual whole old/new physical gate input and complete source inverse checked by production helper')
 c.replace("len(result['matching_inspection_input_rows'])==234","len(result['matching_inspection_input_rows'])==236",'expanded explicit full input closure')
 c.replace("('changed_original_request',q['matching_revision']['original_request'])","('changed_original_request',q['matching_revision']['original_request']),('changed_original_physical_gate',gate_before),('changed_new_physical_gate',gate_after)",'refuse either changed physical gate byte stream')
 c.replace('PASS_COMPLETE_234_INPUT_ENDPOINT_AND_EIGHT_REFUSALS','PASS_COMPLETE_236_INPUT_ENDPOINT_AND_TEN_REFUSALS','accurate local runtime scope')
 c.replace("write('SHARED_LOCAL_CHECK.json'","write('SHARED_LOCAL_CHECK.v2.json'",'preserve original local check')
 c.finish('CHECK_SHARED_REBIND.v2.py')
 s=Change('CHECK_SOURCE_STAGE.v1.py',dict(bytes=12594,sha256='3a7672946909a10fbcec919e23021e7af567d68e12ffa0ef0d1ce4636e51a153'))
 s.replace('/query/query-rebind/prepared','/query/query-rebind-v2/prepared','exact independent Query v2 interface')
 s.replace('r54-matching-inspection-source-controls-v1','r54-matching-inspection-source-controls-v2','fresh stage path')
 s.replace("set(old)|{'CURRENT_TARGET_INTEGRATION.py','CURRENT_STATIC_REQUEST.json'}and len(data)==25","set(old)|{'CURRENT_TARGET_INTEGRATION.py','CURRENT_STATIC_REQUEST.json','CURRENT_PHYSICAL_GATE.py'}and len(data)==26",'all27 complete installed members')
 s.replace('157854904','157855999','actual complete current-input bytes including all new Query inverse bytes',count=2)
 s.replace("CHECK_SHARED_REBIND.v1.py","CHECK_SHARED_REBIND.v2.py",'full236-input physical-gate-aware endpoint fixture')
 s.replace('complete_files=26,original_roles=23,added_roles=2','complete_files=27,original_roles=23,added_roles=3','exact stage population')
 s.replace("write('SOURCE_STAGE_LOCAL_CHECK.json'","write('SOURCE_STAGE_LOCAL_CHECK.v2.json'",'separate whole result')
 s.finish('CHECK_SOURCE_STAGE.v2.py')
 print(json.dumps(dict(producer=pin((HERE/'PREPARE_SOURCE_STAGE.v2.py').read_bytes()),checker=pin((HERE/'CHECK_SHARED_REBIND.v2.py').read_bytes())),sort_keys=True))
if __name__=='__main__':main()
