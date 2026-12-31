"""Complete independent Scalar/default/protocol population and unchanged C10 join."""
from common import need,mode

def complete_population(F,pop,cases,oracle,cpp,enum,P,M,functions,closure_raw,model_raw,model_path,J):
 need(set(pop)=={'matrix','settings','default_transitions','default_mutation_rollbacks','protocol_refusals','whole_protocol_definitions','frames_observed_at_finish'},'complete original population fields')
 counts={'matrix':7398,'settings':7012,'default_transitions':2304,'default_mutation_rollbacks':2304,'protocol_refusals':3696}
 need({k:len(pop[k])for k in counts}==counts,'whole7398/7012/2304/2304/3696 populations')
 definitions=P.witnesses();need(pop['whole_protocol_definitions']==[[x['label'],x['command'],x['code']]for x in definitions],'entire ordered77 command/error definitions')
 keys=('matrix','settings','default_mutation_rollbacks','protocol_refusals');frames=[r['frame']for k in keys for r in pop[k]];start=min(frames);finish=pop['frames_observed_at_finish'];need(len(frames)==len(set(frames))==20410 and set(frames)==set(range(start,finish+1)),'every one of20410 inserted raw frames exactly once without omissions')
 cursors={k:0 for k in keys};next_frame=start;default=6;transitions=[]
 def take(key,label,commands):
  nonlocal next_frame,default
  at=cursors[key];need(at<len(pop[key]),'whole expected population member');row=pop[key][at];cursors[key]+=1
  need(row['frame']==next_frame and row['label']==label,'independent complete population order/label');next_frame+=1
  d=F.observed(row,'scalar-'+key,commands);need(row['before_default']==default and mode(d['before'][3])==mode(d['after'][3])==F.family,'actual live-family/default at each inserted frame')
  F.new_commands(d,M,functions,whole_owner=True);default=row['after_default'];return row,d
 def setting(dtype,label):
  row,d=take('settings',label,[[61103,1,dtype,0,0,0,0,0],[61104,1,0,0,0,0,0,0]])
  need(d['status']==0 and d['count']==2 and [r['value']for r in d['records']]==[dtype,dtype]and row['after_default']==dtype,'whole actual setter/getter result');return row
 for i,case in enumerate(cases['rows']):
  need(case['id']==i,'full7398 ordered frozen cases')
  if case['default']!=default:setting(case['default'],'matrix-default-%d'%i)
  x,y=case['a'],case['b'];row,d=take('matrix','matrix-%d'%i,[[61102,1,x['tag'],x['low'],x['high'],y['tag'],y['low'],y['high']]])
  need(row['id']==i and row['family']==case['family']and len(d['records'])==1 and d['status']in(0,7),'whole actual Scalar matrix identity');F.pure(d)
 for previous in range(48):
  for target in range(48):
   setting(previous,'transition-before-%d-%d'%(previous,target));row=setting(target,'transition-%d-%d'%(previous,target));transitions.append({'previous':previous,'target':target,**row});setting(previous,'rollback-before-%d-%d'%(previous,target))
   row,d=take('default_mutation_rollbacks','default-rollback-%d-%d'%(previous,target),[[61103,1,target,0,0,0,0,0],[61102,1,4,1,0,4,0,0],[61102,1,8,0,0,4,0,0],[61104,1,0,0,0,0,0,0]])
   need(row['previous']==previous and row['attempted']==target and row['before_default']==row['after_default']==previous and d['status']==7 and d['count']==2 and len(d['records'])==3 and [r['value']for r in d['records']]==[target,11,(target<<16)|264]and d['before']==d['after'],'actual transient setter/error-context/full rollback/unexecuted getter')
 need(pop['default_transitions']==transitions,'all2304 transition aliases exactly equal real setting rows')
 for dtype in range(48):
  setting(dtype,'protocol-default-%d'%dtype)
  for witness in definitions:
   row,d=take('protocol_refusals',witness['label']+'-default'+str(dtype),[witness['command']]);need(row['before_default']==row['after_default']==dtype and d['status']==7 and d['count']==0 and d['records']==[{'opcode':witness['command'][0],'error':7,'value':(dtype<<16)|witness['code'],'payload':''}],'complete expected protocol code and exact default context');F.pure(d)
 setting(6,'final-default-restoration');need(next_frame==finish+1 and all(cursors[k]==len(pop[k])for k in keys),'every complete population exhausted without unclaimed suffix')
 replayed={i:F.replayed[i]for i in range(start,finish+1)};adapter={**pop,'frames':finish};protocol=P.check(adapter,replayed,closure_raw,model_raw,model_path)
 for row in protocol['complete_protocol_rows']:F.proof.add('unchanged-independent-protocol-admission',{'family':F.family,**row})
 protocol_metadata={k:v for k,v in protocol.items()if k!='complete_protocol_rows'};F.proof.add('complete-protocol-admission-summary',{'family':F.family,**protocol_metadata,'adapter':{'frames':finish,'population_frames':20410,'original_check_unchanged':True}})
 join,joined_counts=J.original_complete_C10_join({'matrix':pop['matrix']},cases,oracle,cpp,enum)
 for row in join:F.proof.add('unchanged-complete-C10-join',{'live_family':F.family,**row})
 return {'family':F.family,'first_frame':start,'last_frame':finish,'frames':20410,'matrix':7398,'settings':7012,'ordered_default_transitions':2304,'whole_mutation_rollbacks':2304,'protocol_refusals':3696,'source_protocol_codes':protocol['codes'],'actual_C10_result_and_full_error_counts':joined_counts,'all7398_full_C10_results_and_errors_checked':True,'unchanged_protocol_model_and_C10_join':True}
