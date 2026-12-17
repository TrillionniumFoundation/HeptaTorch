#!/usr/bin/env python3
"""Record eight real rank5/rank64 detach refusals without altering any observer."""
import argparse,hashlib,importlib.util,json,sys,traceback
from pathlib import Path
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def need(v,m):
 if not v:raise ValueError(m)
def load(p,n):
 s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
def save(p,v):p.write_text(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n')
def case(binary,out,spec,O):
 n=O.Observer(binary,out,O.wire,O.memory,O.life);handles=[];released=set();row=dict(name=spec['name'],spec=spec,status='FAIL',error=None)
 try:
  a,held=n.create(spec['a']);handles+=held;row['a_before']=n.tensor(a);O.P.literal(spec['a'],row['a_before']);initial=O.life.capture(O.memory,n.after['bytes']);target=a
  if spec['kind']=='graph':
   b,held=n.create(spec['b']);handles+=held;row['b_before']=n.tensor(b);O.P.literal(spec['b'],row['b_before']);target=n.one((32,a,b))['value'];need(target>0,'actual high-rank matmul output');handles.insert(0,target)
  row['target_before']=n.tensor(target);need(n.one((53,))['value']==1,'complete live Owner audit')
  before=n.after['bytes'];status,records=n.issue(O.wire.packet([(19,target)]),'current_rankn_detach')
  row['actual_detach_status']=status;row['actual_detach_records']=records;row['whole_owner_equal_after_detach']=n.after['bytes']==before
  need(status==7 and not records and n.after['bytes']==before,'current actual bounded opcode19 refusal and complete rollback')
  row['target_after']=n.tensor(target);need(row['target_after']==row['target_before'],'every public target field unchanged after refusal')
  if spec['kind']=='graph':
   seed,held=n.create(spec['seed']);handles+=held;need(n.one((57,target,seed,0))['value']==1,'original graph remains usable after detach refusal')
   gradient=n.one((91,a))['value'];need(gradient>0,'actual high-rank leaf gradient after original backward');handles.insert(0,gradient);row['gradient_after_original_backward']=n.tensor(gradient)
  for h in handles:
   if h not in released:n.release(h);released.add(h)
  need(n.one((53,))['value']==1,'all public handles released and audit');row['final_lifetime']=O.life.finish(O.memory,n.after['bytes'],initial);row['status']='PASS_ACTUAL_DETACH_GAP_AND_COMPLETE_ROLLBACK'
 except BaseException:row['error']=traceback.format_exc()
 finally:
  for h in handles:
   if h not in released:
    try:n.release(h);released.add(h)
    except BaseException:row.setdefault('cleanup_errors',[]).append(traceback.format_exc());break
  try:n.finish()
  except BaseException:row['finish_error']=traceback.format_exc();row['status']='FAIL'
  row.update(frames=len(n.frames),complete_Owner_endpoints=2*len(n.frames),actual_native_pid=n.s.pid,native_exit_code=n.s.exit_code)
  if n.s.exit_code!=0:row['status']='FAIL'
  save(out/'report.json',row)
 return row
def main():
 need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'actual isolated gap probe')
 ap=argparse.ArgumentParser(allow_abbrev=False)
 for name in ('admission','paired','owner-root','cases','output'):ap.add_argument('--'+name,type=Path,required=True)
 a=ap.parse_args();a.output.mkdir(parents=True,exist_ok=False);need(pin(a.admission.read_bytes())==dict(bytes=6756,sha256='0d770ea40d00c4f2e8dde32cfde266448137b0031a652c3137fdd694a51e75e3'),'complete combined admission')
 A=load(a.admission,'rankn_detach_exact_image');before=A.admit(a.paired);save(a.output/'admission-before.json',before)
 index_raw=(a.owner_root/'source-index.json').read_bytes();need(pin(index_raw)==dict(bytes=3773,sha256='8607f8e365f7fae7508400256043cc6eb0cf681c16cb79d542d146a34c241a21'),'entire original owner package')
 index=json.loads(index_raw);need({p.relative_to(a.owner_root).as_posix() for p in a.owner_root.rglob('*') if p.is_file()}==set(index['files'])|{'source-index.json'},'all25 original observer files')
 for name,w in index['files'].items():need(pin((a.owner_root/name).read_bytes())==w,'whole original observer input')
 need(pin((a.owner_root/'owner.py').read_bytes())==dict(bytes=2761,sha256='8d08af02cb71ecdf82bcb1ae3e17fe21e83480d474097297e1787cdd66b1ac80'),'same exact original Owner implementation')
 O=load(a.owner_root/'owner.py','rankn_detach_original_owner');need(O.INVERSE['whole_original_inverse'],'complete owner inverse')
 raw=a.cases.read_bytes();cases=json.loads(raw)['cases'];need(len(cases)==8,'all literal rank/dtype/leaf-output combinations');rows=[]
 for i,spec in enumerate(cases):
  row=case(a.paired/'native-first/heptatorch',a.output/('%02d'%i),spec,O);rows.append(row);print(json.dumps(dict(index=i,name=row['name'],status=row['status'],detach_status=row.get('actual_detach_status'),frames=row['frames'])),flush=True)
 need(before==A.admit(a.paired) and a.cases.read_bytes()==raw,'all exact native and literal inputs unchanged')
 for name,w in index['files'].items():need(pin((a.owner_root/name).read_bytes())==w,'all original observer inputs unchanged')
 failed=[r['name'] for r in rows if r['status']!='PASS_ACTUAL_DETACH_GAP_AND_COMPLETE_ROLLBACK']
 report=dict(status='PASS_EIGHT_ACTUAL_RANKN_DETACH_REFUSALS' if not failed else 'FAIL_PRESERVED_DETACH_GAP',source=A.SOURCE,native=A.NATIVE,functions=3227,cases=8,case_source=pin(raw),rows=rows,failed=failed,frames=sum(r['frames'] for r in rows),complete_Owner_endpoints=sum(r['complete_Owner_endpoints'] for r in rows),actual_detach_supported=False,native_executed=True,Torch_executed=False,full_pytorch_rewrite_complete=False)
 save(a.output/'report.json',report);print(json.dumps({k:report[k] for k in ('status','cases','failed','frames','complete_Owner_endpoints')},sort_keys=True),flush=True);return int(bool(failed))
if __name__=='__main__':raise SystemExit(main())
