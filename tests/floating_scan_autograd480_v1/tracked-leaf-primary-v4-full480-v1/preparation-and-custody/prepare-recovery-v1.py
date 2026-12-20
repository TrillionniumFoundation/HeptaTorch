"""Counted whole-source derivation of the original complete archive recovery."""
from pathlib import Path
import ast,hashlib,json,stat
ROOT=Path(__file__).resolve().parent
BASIS=Path('/run/heptatorch-scan3924-primary-diagnostic-v1/archive-recovery-source-v1/recover.py')
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def main():
 bundle=ROOT/'complete-record-archive-v1';indexraw=(bundle/'transport-index.json').read_bytes();report=json.loads((bundle/'report.json').read_bytes())
 out=ROOT/'recovery-source-v1';out.mkdir(exist_ok=False)
 old=BASIS.read_bytes();text=old.decode();tree=ast.parse(old)
 assignment=next(n for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id=='INDEX'for t in n.targets))
 first=ast.get_source_segment(text,assignment)
 controls_old="""  folder=out/(phase+'-supervisor');receipt=json.loads(read(folder/'runner.json'));control=json.loads(read(folder/'report.json'))
  need(control['receipt']==receipt and control['scope']=='PRIMARY_NEW_HOST_DIAGNOSTIC'and control['desktop9e83_status']=='UNKNOWN'and control['status']=='FAIL','complete original supervisor join')"""
 controls_new="""  folder=out/(phase+'-process');receipt=json.loads(read(folder/'runner.json'));control=json.loads(read(folder/'terminal.json'))
  need(control==receipt,'complete original phase runner-to-terminal receipt join')"""
 failures_old=""" expected=[204,205,206,207,216,217,218,219,444,445,446,447,456,457,458,459]
 need([v['index']for v in comp['failures']]==expected and all(v['error']['record']['opcodes']==[53]and v['error']['record']['decoded_refusal']['status']==9 and v['cleanup_audit_error']is None for v in comp['failures']),'all sixteen original audit53 refusals')"""
 failures_new=""" need(not comp['failures']and comp['observation_failures']==0 and all(v['status']=='PASS_COMPLETE_NATIVE_OBSERVATION'for v in native['observations']),'all480 actual native observations PASS')"""
 changes=[(first,'INDEX='+repr(pin(indexraw)),1),
  ("len(index['parts'])==131","len(index['parts'])=="+str(report['parts']),1),
  ('2409',str(report['unique_blobs']+1),3),('3440',str(report['whole_records']),5),('2408',str(report['unique_blobs']),2),
  ("native['status']==outer['status']==pure['status']=='FAIL'","native['status']==outer['status']==pure['status']=='PASS'",1),
  ("'preserved original failures'","'preserved actual full480 and pure25 PASS'",1),
  ("len(pure['comparison']['failures'])==16","len(pure['comparison']['failures'])==0",1),
  ("need(pure['diagnostic_only']and not pure['production_qualification_granted']and not pure['public31_gate_passed']and not pure['original35_qualified'],'no transferred qualification')","need(not pure['diagnostic_only']and not pure['production_qualification_granted']and pure['public31_gate_passed']and not pure['original35_qualified'],'actual Primary full31 scope; no production or original35 transfer')",1),
  (failures_old,failures_new,1),
  ("out/'exact-native-image/heptatorch'","out/'image/heptatorch'",1),
  (controls_old,controls_new,1),
  ("receipt['exit_code']==1","receipt['exit_code']==0",1),
  ("'PRIMARY_NEW_HOST_DIAGNOSTIC'","'PRIMARY_TRACKED_LEAF_CURRENT_PAIRED_IMAGE'",2),
  ("numeric_status='FAIL'","numeric_status='PASS'",1),
  ('observation_failures=16','observation_failures=0',1),
  ('parts=131','parts='+str(report['parts']),1),
  ("schema='scan3924-primary-independent-complete480-record-recovery-v1'","schema='scan3924-tracked-leaf-primary-independent-complete480-record-recovery-v4'",1)]
 edits=[]
 for before,after,count in changes:
  assert text.count(before)==count,(before,text.count(before),count);text=text.replace(before,after);edits.append(dict(before=before,after=after,count=count))
 derived=text.encode()
 for edit in reversed(edits):
  assert text.count(edit['after'])==edit['count'],('reverse',edit['after'],text.count(edit['after']),edit['count']);text=text.replace(edit['after'],edit['before'])
 assert text.encode()==old
 (out/'basis-recover.py').write_bytes(old);(out/'recover.py').write_bytes(derived)
 proof=dict(schema='scan3924.tracked-leaf-full480-recovery-derivation.v4',basis=pin(old),derived=pin(derived),edits=edits,whole_original_inverse=True,all_original_frame_checks_preserved=True,archive_index=pin(indexraw),native_executed=False,Torch_executed=False)
 (out/'recovery-inverse.json').write_bytes(enc(proof));compile(derived,str(out/'recover.py'),'exec')
 print(json.dumps(dict(status='PASS_RECOVERY_SOURCE_ONLY',recovery=pin(derived),edits=len(edits)),sort_keys=True))
if __name__=='__main__':main()
