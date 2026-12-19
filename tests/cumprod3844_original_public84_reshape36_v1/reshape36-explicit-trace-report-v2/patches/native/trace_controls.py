"""Focused controls for the one explicit elapsed-only whole-report inverse."""
import copy,json
def run(Q):
 trace=''.join(json.dumps(dict(moves=m,calls=c,elapsed=t))+'\n'for m,c,t in [(16,31500,1.0),(32,31400,2.0),(48,31300,3.0)])
 original=dict(source=dict(bytes=1,sha256='s'),native=dict(bytes=2,sha256='n'),inputs={'p':dict(physical=[1,2,3,33188,1,4,5],sha256='i')},
  complete_repair=dict(refinement_trace=trace,moves=[dict(name='whole-function')]),audit=dict(process_attempts=0,Torch_import_attempts=0))
 raw=Q.encode(original);actual=copy.deepcopy(original);del actual['audit']
 def lines(o):return [json.loads(x)for x in o['complete_repair']['refinement_trace'].splitlines()]
 def setlines(o,rs):o['complete_repair']['refinement_trace']=''.join(json.dumps(x)+'\n'for x in rs)
 changed=copy.deepcopy(actual);rs=lines(changed)
 for r in rs:r['elapsed']+=.25
 setlines(changed,rs);passed=Q.compare_parent(changed,raw);Q.need(passed['all_other_fields_identical'],'valid exact elapsed-only inverse')
 refused=[]
 def reject(name,mutate):
  current=copy.deepcopy(changed);mutate(current)
  try:Q.compare_parent(current,raw)
  except(ValueError,TypeError,KeyError,AssertionError):refused.append(name);return
  raise ValueError('accepted forbidden parent mutation '+name)
 def row(o,key,value):
  r=lines(o);r[1][key]=value;setlines(o,r)
 reject('source-pin',lambda o:o['source'].update(sha256='changed'))
 reject('native-pin',lambda o:o['native'].update(sha256='changed'))
 reject('physical-identity',lambda o:o['inputs']['p']['physical'].__setitem__(1,9))
 reject('extra-parent-field',lambda o:o.update(extra=True))
 reject('unexpected-API-audit',lambda o:o.update(audit=dict(process_attempts=1,Torch_import_attempts=0)))
 reject('different-move',lambda o:row(o,'moves',33))
 reject('different-calls',lambda o:row(o,'calls',31401))
 reject('negative-time',lambda o:row(o,'elapsed',-1))
 reject('over-original-budget',lambda o:row(o,'elapsed',1201))
 reject('infinite-time',lambda o:row(o,'elapsed',float('inf')))
 reject('NaN-time',lambda o:row(o,'elapsed',float('nan')))
 reject('bool-time',lambda o:row(o,'elapsed',True))
 reject('backwards-time',lambda o:row(o,'elapsed',0))
 reject('extra-trace-field',lambda o:row(o,'extra',1))
 reject('missing-line',lambda o:setlines(o,lines(o)[:-1]))
 reject('duplicate-line',lambda o:setlines(o,lines(o)+lines(o)[-1:]))
 reject('serialization-change',lambda o:o['complete_repair'].update(refinement_trace=' '+o['complete_repair']['refinement_trace']))
 reject('nontrace-repair-change',lambda o:o['complete_repair']['moves'][0].update(name='changed'))
 Q.need(len(refused)==18,'all explicit timing-helper rejection controls')
 return dict(status='PASS_SYNTHETIC_COMPLETE_REPORT_INVERSE_CONTROLS_ONLY',valid=1,rejected=refused,
  actual_physical_admission=False,native_executed=False,Torch_executed=False)
