def complete_population(session,O,cases,DEADLINE):
 observed=[];settings=[];refusals=[];rollback=[];transitions=[];d=6
 O.population_state.update({'matrix':observed,'settings':settings,'default_transitions':transitions,'default_mutation_rollbacks':rollback,'protocol_refusals':refusals})
 def exchange(commands,label):
  need(time.monotonic()<DEADLINE,'original1500 inner deadline');before=session.owner();raw=session.exchange(O.wire.packet(commands));after=session.owner();status,records=parse(raw)
  row={'label':label,'frame':len(session.trace),'commands':[list(x) for x in commands],'status':status,'header_record_count':struct.unpack_from('<Q',raw,16)[0],'records':records_json(records),'before_default':dtype(before),'after_default':dtype(after)}
  return before,after,status,records,row
 def setting(d,label):
  before,after,status,records,row=exchange([(61103,1,d,0,0,0,0,0),(61104,1,0,0,0,0,0,0)],label)
  need(status==0 and records==[{'opcode':op,'error':0,'value':d,'payload':b''} for op in (61103,61104)],'whole actual setter/getter results');mutation(before,after,d);settings.append(row);return row
 for q in cases['rows']:
  if q['default']!=d:setting(q['default'],'matrix-default-%d'%q['id']);d=q['default']
  x=q['a'];y=q['b'];command=(61102,1,x['tag'],x['low'],x['high'],y['tag'],y['low'],y['high'])
  before,after,status,records,row=exchange([command],'matrix-%d'%q['id']);pure(before,after,status);need(status in (0,7) and len(records)==1 and records[0]['opcode']==61102 and records[0]['error']==status,'one whole actual result or diagnostic');need(not status or records[0]['value']>>16==d,'actual full error default context');observed.append({'id':q['id'],'family':q['family'],**row})
  if len(observed)%1000==0:print(json.dumps({'phase':'actual-native-matrix','rows':len(observed),'frames':len(session.trace)}),flush=True)
 for previous in range(48):
  for target in range(48):
   setting(previous,'transition-before-%d-%d'%(previous,target));row=setting(target,'transition-%d-%d'%(previous,target));transitions.append({'previous':previous,'target':target,**row});setting(previous,'rollback-before-%d-%d'%(previous,target))
   commands=[(61103,1,target,0,0,0,0,0),(61102,1,4,1,0,4,0,0),(61102,1,8,0,0,4,0,0),(61104,1,0,0,0,0,0,0)];before,after,status,records,row=exchange(commands,'default-rollback-%d-%d'%(previous,target))
   need(status==7 and len(records)==3 and row['header_record_count']==2 and [r['opcode'] for r in records]==[61103,61102,61102] and [r['error'] for r in records]==[0,0,7] and [r['value'] for r in records]==[target,11,(target<<16)|264],'whole successful prefix/contextual diagnostic/unexecuted getter tail');need(before==after and dtype(after)==previous,'every byte and original mapping of default mutation rolled back');rollback.append({'previous':previous,'attempted':target,**row})
 protocol=[]
 for op in NEW_OPS:
  for ver in (0,2,MASK):protocol.append(('version-%d-%d'%(op,ver),[op,ver,4,1,0,4,0,0] if op==61102 else [op,ver,0,0,0,0,0,0],265))
 for d in (48,49,255,256,(1<<32)-1,1<<63,MASK):protocol.append(('invalid-default-%d'%d,[61103,1,d,0,0,0,0,0],263))
 for op in (61103,61104):
  for at in range(3,8):
   for v in (1,MASK):
    w=[op,1,0,0,0,0,0,0];w[at]=v;protocol.append(('padding-%d-%d-%d'%(op,at,v),w,265))
 for v in (1,47,MASK):protocol.append(('getter-argument-%d'%v,[61104,1,v,0,0,0,0,0],265))
 for side in (0,1):
  for tag in (8,48,MASK):
   w=[61102,1,4,1,0,4,0,0];w[2+side*3]=tag;protocol.append(('invalid-kind-%d-%d'%(side,tag),w,264))
  for tag in (0,1,2,4,5,6,7):
   for padding in (1,MASK):
    w=[61102,1,4,1,0,4,0,0];w[2+side*3]=tag;w[4+side*3]=padding;protocol.append(('scalar-padding-%d-%d-%d'%(side,tag,padding),w,264))
  for v in (2,MASK):
   w=[61102,1,4,1,0,4,0,0];w[3+side*3]=v;protocol.append(('bool-domain-%d-%d'%(side,v),w,264))
 for d in range(48):
  setting(d,'protocol-default-%d'%d)
  for name,w,code in protocol:
   before,after,status,records,row=exchange([w],name+'-default%d'%d);need(status==7 and records==[{'opcode':w[0],'error':7,'value':(d<<16)|code,'payload':b''}],'complete exact malformed command diagnostic');need(before==after,'whole malformed-command Owner mapping and bytes');refusals.append(row)
 setting(6,'final-default-restoration');need(len(observed)==7398 and len(transitions)==len(rollback)==2304 and len(refusals)==48*len(protocol),'all complete planned populations')
 return {'matrix':observed,'settings':settings,'default_transitions':transitions,'default_mutation_rollbacks':rollback,'protocol_refusals':refusals,'whole_protocol_definitions':protocol,'frames_observed_at_finish':len(session.trace)}
