"""Independent whole transport/Owner decoding and actual prefix-default binding."""
import collections,struct
from common import need,pin,gitsha,document,ungzip,packet,request,response,default,default_word,mode

class Family:
 def __init__(self,cap,family,R,proof):
  self.cap,self.family,self.proof=cap,family,proof;self.name='dtype5-rank5-family%d'%family;self.prefix='output/native/'+self.name+'/';self.bound={};self.replayed={};self.owners={};self.owner_pins={};self.owner_used=set()
  self.trace=cap.json(self.prefix+'capture/frames.json');self.requests=R.streams(cap.get(self.prefix+'transport/requests.frames.bin'),b'HTOWNR01');self.responses=R.streams(cap.get(self.prefix+'transport/responses.frames.bin'),b'HTOWNS01');self.transport=cap.json(self.prefix+'transport/transport.json')
  t=self.transport;need(len(self.trace)==len(self.requests)==len(self.responses)==t['frames']and t['exit_code']==0 and t['responses_before_stdin_eof']is True and t['executable_sha256']==R.NATIVE['sha256'],'complete transport and actual native EOF binding')
  need(t['rows']==[{'frame':i,'pid':t['pid'],'response_bytes':len(raw),'stdin_open':True}for i,raw in enumerate(self.responses,1)],'all physical response-before-EOF transport rows')
  self.decoded={};previous=None
  for i,(trace,req,res)in enumerate(zip(self.trace,self.requests,self.responses),1):
   need(trace['frame']==i and trace['request']==pin(req)and trace['response']==pin(res)and'observation_error'not in trace,'whole raw trace pairing');q=request(req);status,count,records=response(res,q)
   need((status,count,records)==(trace['status'],trace['header_record_count'],[{'opcode':r['opcode'],'error':r['error'],'value':r['value'],'payload':r['payload_hex']}for r in trace['records']]),'independent entire record/payload decoder')
   before=self.endpoint(trace['before']);after=self.endpoint(trace['after'])
   if previous is None:need(before==(0,0,1,b''),'original empty initial Owner')
   else:need(before==previous,'every complete adjacent Owner mapping/extent/live/content')
   previous=after
   if status:need(before==after,'all failed frames preserve actual entire original Owner mapping and bytes')
   self.decoded[i]={'request':req,'response':res,'q':q,'commands':q['commands'],'status':status,'count':count,'records':records,'before':before,'after':after}
   proof.add('whole-physical-frame',{'family':family,'frame':i,'request':trace['request'],'response':trace['response'],'request_valid':q['valid'],'commands':q['commands'],'status':status,'header_record_count':count,'records':records,'before':trace['before'],'after':trace['after'],'adjacent_Owner_link_checked':i>1,'whole_error_rollback_checked':bool(status)})
  need({n[len(self.prefix+'capture/'):]for n in cap.census if n.startswith(self.prefix+'capture/owners/')}==self.owner_used,'all and only captured whole Owner archives')
 def endpoint(self,e):
  need(type(e['pointer'])is int and e['pointer']>=0 and e['live']==1 and e['length']==e['raw']['bytes']and(e['pointer']==0)==(e['length']==0),'complete actual live Owner extent')
  name=e['archive']['path'];want={k:e['archive'][k]for k in('bytes','sha256')};need(name=='owners/'+e['raw']['sha256']+'.gz','content-addressed complete Owner archive');self.owner_used.add(name)
  if name not in self.owners:
   raw=ungzip(self.cap.get(self.prefix+'capture/'+name,want));need(pin(raw)==e['raw'],'entire raw Owner gzip inverse');self.owners[name]=raw;self.owner_pins[name]=(want,e['raw'])
  need(self.owner_pins[name]==(want,e['raw']),'every repeated Owner archive/raw identity');raw=self.owners[name]
  need(not raw or len(raw)>=4096,'actual accessible whole Owner header');need(mode(raw)==e['family']and mode(raw)in(None,0,self.family),'actual original committed-family word')
  if raw:default(raw)
  return e['pointer'],e['length'],e['live'],raw
 def claim(self,frame,kind):
  need(frame in self.decoded and frame not in self.bound,'one semantic population per actual frame');self.bound[frame]=kind;return self.decoded[frame]
 def observed(self,row,kind,commands=None):
  d=self.claim(row['frame'],kind);need(d['q']['valid'],'valid complete observed request')
  if commands is not None:need(d['request']==packet(commands),'independently generated whole command bytes')
  need(row['commands']==d['commands']and row['status']==d['status']and row['header_record_count']==d['count']and row['records']==d['records'],'all observation metadata matches independent actual complete raw records')
  need(row['before_default']==default(d['before'][3])and row['after_default']==default(d['after'][3]),'whole actual before/after default word')
  if 'committed_family'in row:need(row['committed_family']==mode(d['after'][3]),'observed actual family')
  self.replayed[row['frame']]={'commands':d['commands'],'records':d['records'],'status':d['status'],'before_default':row['before_default'],'after_default':row['after_default']};return d
 def pure(self,d):
  need(d['before'][1:]==d['after'][1:],'every original Owner byte/extent/live unchanged for pure operation')
  if d['status']:need(d['before']==d['after'],'entire failed pure Owner mapping unchanged')
 def new_commands(self,d,M,functions,whole_owner=False):
  need(d['q']['valid']and d['before'][3],'immutable accessible request and actual Owner prefix');initial=default(d['before'][3]);transient=initial;computed=[]
  for index,r in enumerate(d['records']):
   command=d['commands'][index];op=command[0]
   if op not in(61102,61103,61104):continue
   start=32+64*index;need(start+64<=len(d['request'])and index<d['q']['count'],'full actual record accessible inside actual command table')
   vm=M.VM(functions);value=vm.run('purescalar_value_v1',[d['request'],start,op,transient]);error=7 if value>=256 else 0;expected={'opcode':op,'error':error,'value':(transient<<16)|value if error else value,'payload':''}
   need(r==expected,'exact source result/error bound to actual same-frame transient Owner default')
   need(all(e[0]=='load'and start<=e[1]<start+64 and e[2]==d['request'][e[1]]for e in vm.events),'every original decoder load within immutable complete64-byte record')
   if error:need(d['status']==7 and index==d['count']==len(d['records'])-1,'terminal diagnostic and exact unexecuted request suffix')
   computed.append({'command_index':index,'record_start':start,'record_end':start+64,'default_before_command':transient,'source_value':value,'actual_record':r,'source_instructions':vm.steps,'source_calls':dict(vm.calls),'complete_original_memory_events':vm.events})
   if not error and op==61103:transient=value
  if d['status']:need(d['before']==d['after'],'actual complete rollback includes all transient setters and old mutations')
  else:
   need(default(d['after'][3])==transient,'actual final Owner default equals executed ordered prefix')
   if whole_owner:
    expected=bytearray(d['before'][3]);struct.pack_into('<Q',expected,4072,default_word(transient));need(d['before'][1:3]==d['after'][1:3]and bytes(expected)==d['after'][3],'success changes only the actual canonical default word')
  self.proof.add('actual-transaction-default-source',{'family':self.family,'request':pin(d['request']),'initial_default':initial,'default_at_end_of_executed_prefix':transient,'committed_default':default(d['after'][3]),'status':d['status'],'all_source_records':computed,'full_failure_rollback':bool(d['status']),'whole_success_default_only':whole_owner and not d['status']})
  return computed
 def complete(self):
  need(set(self.bound)==set(self.decoded),'every actual frame has one full independent population classification')
  return {'family':self.family,'frames':len(self.trace),'complete_Owner_endpoints':2*len(self.trace),'complete_Owner_archives':len(self.owners),'whole_raw_Owner_bytes':sum(len(x)for x in self.owners.values()),'all_frame_groups':dict(collections.Counter(self.bound.values())),'native_pid':self.transport['pid'],'native_exit_code':self.transport['exit_code'],'all_frames_raw_reparsed':True,'all_Owner_chains_full_read':True,'source_runtime_qualification':False}
