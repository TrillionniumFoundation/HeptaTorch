"""Full-record mutations of the conditional frame proof checker."""
import copy
import caller_frame_composition as F
E,L,P=F.E,F.L,F.P
def prove(proof):
 cases=[]
 def rejected(name,changed):
  try:F.release_frame(changed)
  except ValueError as e:cases.append(dict(name=name,rejected=True,reason=str(e)))
  else:raise ValueError('accepted unsound frame change '+name)
 def first(p):return next(w for s in p['complete_segments'].values()for q in s['paths']for w in q['writes']if w['source']=='so_uput')
 mutations=[]
 p=copy.deepcopy(proof);first(p)['address']['expression']=['const',E.H+16];mutations.append(('changed-write-targets-capacity-header',p))
 p=copy.deepcopy(proof);first(p)['length']['expression']=['const',16];mutations.append(('changed-eight-byte-store-length',p))
 p=copy.deepcopy(proof);first(p)['owner']['expression']=['var','other-owner'];mutations.append(('unproved-different-owner',p))
 p=copy.deepcopy(proof);extra=copy.deepcopy(first(p));extra['address']['expression']=['const',E.H+32];path=next(q for q in p['complete_segments']['entry']['paths']if q['kind']=='return'and q['value']['expression']==['const',9]);path['writes'].append(extra);mutations.append(('failure-status-after-mutation',p))
 p=copy.deepcopy(proof);path=next(q for q in p['complete_segments']['adjacency-loop']['paths']if any(w['source']=='so_extent_remove:conditional-enclosing-footprint'for w in q['writes']));J,FC=P.var('index'),P.var('free_count');condition=L.normal(E.compare('lt',(J+1).word(),FC.word()).term);path['guards']=[(g,t)for g,t in path['guards']if L.normal(F.tup(g))!=condition];mutations.append(('remove-without-valid-next-index',p))
 for name,changed in mutations:rejected(name,changed)
 return dict(status='PASS_FRAME_EFFECT_CONTROLS',controls=cases,full_mutated_proofs={name:p for name,p in mutations},source_body_mutations_in_prior_caller_packet=True)
