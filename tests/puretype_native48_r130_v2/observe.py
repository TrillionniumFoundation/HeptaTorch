"""Complete pure-type record parsing and full original transport/Owner capture."""
import gzip,hashlib,json,stat,struct,traceback
from pathlib import Path
TYPE_OPS=(61100,61101)
def need(v,m):
 if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,value):Path(path).write_text(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n')
def read(path):
 p=Path(path);a=p.lstat();need(stat.S_ISREG(a.st_mode) and not p.is_symlink() and a.st_nlink==1,'whole ordinary input '+str(p));raw=p.read_bytes();b=p.lstat()
 need(all(getattr(a,k)==getattr(b,k) for k in ('st_dev','st_ino','st_mode','st_size','st_nlink','st_mtime_ns','st_ctime_ns')) and len(raw)==a.st_size,'stable complete read');return raw
def parse(raw):
 need(len(raw)>=32,'complete response header');magic,version,count,status=struct.unpack_from('<8s3Q',raw)
 need(magic==b'HTORSP03' and version==3,'unchanged complete response magic/version')
 if status and len(raw)==32:
  need(count==0,'exact complete legacy frame refusal');return status,[]
 need(status in (0,7),'only successful or explicitly diagnosed type frame')
 expected=count+(1 if status else 0);rows=[];at=32
 for i in range(expected):
  need(at+32<=len(raw),'complete response record');opcode,error,value,size=struct.unpack_from('<4Q',raw,at);at+=32
  need(at+size<=len(raw),'entire response payload bounds');payload=raw[at:at+size];at+=size
  last_failure=bool(status and i==count)
  need(error==(7 if last_failure else 0),'header count is the exact successful prefix before the final error record')
  if last_failure:need(opcode in TYPE_OPS,'only new pure-type diagnostic record may trail a failed frame')
  if opcode in TYPE_OPS:
   need(size==0,'pure type has no tensor payload')
   if error:need(value==0 or 257<=value<=263,'declared pure-type diagnostic domain')
   else:need(value in (0,1) if opcode==61100 else value<=46,'declared pure-type success encoding')
  rows.append(dict(opcode=opcode,error=error,value=value,payload=payload))
 need(at==len(raw),'exact whole response EOF')
 need(not status or rows and rows[-1]['error']==7,'complete retained error diagnostic')
 return status,rows
def simple(row):return dict(opcode=row['opcode'],error=row['error'],value=row['value'],payload_hex=row['payload'].hex())
def mode(owner):
 need(owner['live']==1 and owner['length']==len(owner['bytes']) and ((owner['pointer']==0)==(owner['length']==0)),'complete live Owner binding')
 if not owner['length']:return None
 need(owner['length']>=4096,'complete materialized header');v=struct.unpack_from('<Q',owner['bytes'],4088)[0]
 need(v in (0,217,220),'actual committed family without pending bits');return v
def traced_session(wire):
 Base=wire.Session
 class Traced(Base):
  def __init__(self,*args,directory=None,**kwargs):
   need(directory is not None,'durable complete raw transport directory');self.capture_root=Path(directory).parent/'capture';self.capture_root.mkdir();(self.capture_root/'owners').mkdir()
   self.trace=[];self.owner_files={};super().__init__(*args,directory=directory,**kwargs)
  def endpoint(self,owner):
   raw=owner['bytes'];p=pin(raw);name=p['sha256']+'.gz';target=self.capture_root/'owners'/name
   if name not in self.owner_files:
    need(not target.exists(),'new immutable full Owner archive');data=gzip.compress(raw,compresslevel=1,mtime=0);target.write_bytes(data)
    need(gzip.decompress(read(target))==raw,'complete Owner gzip inverse');self.owner_files[name]=dict(raw=p,archive=pin(data))
   else:need(self.owner_files[name]['raw']==p,'complete repeated Owner identity')
   return dict(pointer=owner['pointer'],length=owner['length'],live=owner['live'],raw=p,archive=dict(path='owners/'+name,**self.owner_files[name]['archive']),family=mode(owner))
  def exchange(self,packet):
   before=self.owner();raw=super().exchange(packet);after=self.owner()
   row=dict(frame=len(self.trace)+1,request=pin(packet),response=pin(raw),before=self.endpoint(before),after=self.endpoint(after))
   try:
    status,records=parse(raw);row.update(status=status,header_record_count=struct.unpack_from('<Q',raw,16)[0],records=[simple(r) for r in records])
    if not any(r['error'] for r in records):
     old_status,old_records=wire.parse(raw);need(old_status==status and old_records==[{k:r[k] for k in ('opcode','value','payload')} for r in records],'entire unchanged original parser agreement')
    if status:need(before==after,'frame refusal preserves every original Owner byte and mapping')
   except BaseException:row['observation_error']=traceback.format_exc();self.trace.append(row);raise
   self.trace.append(row);return raw
  def finish(self,*args,**kwargs):
   try:return super().finish(*args,**kwargs)
   finally:
    for name,w in self.owner_files.items():
     b=read(self.capture_root/'owners'/name);need(pin(b)==w['archive'] and pin(gzip.decompress(b))==w['raw'],'all complete saved Owner bytes unchanged')
    need({p.name for p in (self.capture_root/'owners').iterdir()}==set(self.owner_files),'all and only complete Owner archives')
    save(self.capture_root/'frames.json',self.trace)
 return Traced
def pure(session,wire,words,label,protocol=None):
 command=tuple(int(x) for x in words);need(len(command)==8,'literal eight-word command')
 before=session.owner();old_mode=mode(before);raw=session.exchange(wire.packet([command]));after=session.owner();status,rows=parse(raw)
 need(before['length']==after['length'] and before['bytes']==after['bytes'] and before['live']==after['live'],'pure-type preserves every full Owner byte and extent')
 if status:need(before==after,'whole-frame refusal also preserves the original Owner mapping')
 need(mode(after)==old_mode,'pure-type does not select or mutate family')
 result=dict(label=label,words=list(command),status=status,header_record_count=struct.unpack_from('<Q',raw,16)[0],records=[simple(r) for r in rows],frame=len(session.trace),family=old_mode,complete_Owner_bytes_unchanged=True,Owner_mapping_unchanged=before['pointer']==after['pointer'])
 if protocol:
  need(status==protocol['status'],'declared wire boundary status')
  if 'records' in protocol:need(not rows and protocol['records']==0,'declared whole-frame refusal')
  else:need(len(rows)==1 and rows[0]['opcode']==command[0] and rows[0]['error']==protocol['error'] and rows[0]['value']==protocol['value'] and len(rows[0]['payload'])==protocol['payload_bytes'],'exact declared wire boundary response')
 else:need(status in (0,7) and len(rows)==1 and rows[0]['opcode']==command[0] and rows[0]['error']==status,'one complete successful or diagnosed pure-type record')
 return result
def semantic(session,wire,spec,label):
 opcode,left,right=spec;return pure(session,wire,(opcode,1,left,right,0,0,0,0),label)
def malformed(session,wire,spec):
 packet=bytearray(wire.packet([(61100,1,6,6,0,0,0,0)]));kind=spec['mutation']
 if kind=='magic_first_byte':packet[0]^=1
 elif kind=='declared_size_plus8':struct.pack_into('<Q',packet,16,len(packet)+8)
 elif kind=='frame_padding_one':struct.pack_into('<Q',packet,24,1)
 elif kind=='count_two_for_one':struct.pack_into('<Q',packet,8,2)
 else:raise ValueError('literal malformed frame')
 before=session.owner();raw=session.exchange(bytes(packet));after=session.owner();status,rows=parse(raw)
 need(status==spec['expected_status'] and not rows and before==after,'entire legacy entry framing refusal and Owner rollback')
 return dict(label=spec['id'],status=status,records=[],frame=len(session.trace),family=mode(after),complete_Owner_bytes_unchanged=True)
def mixed_pure(session,wire,specs,label):
 commands=[(op,1,a,b,0,0,0,0) for op,a,b in specs];before=session.owner();raw=session.exchange(wire.packet(commands));after=session.owner();status,rows=parse(raw)
 need(status in (0,7) and 1<=len(rows)<=len(commands) and [r['opcode'] for r in rows]==[c[0] for c in commands[:len(rows)]],'all observed records form the complete executed prefix')
 need(before['length']==after['length'] and before['bytes']==after['bytes'] and before['live']==after['live'],'complete pure frame Owner bytes unchanged')
 if status:need(before==after and rows[-1]['error']==7 and all(r['error']==0 for r in rows[:-1]),'typed semantic failure aborts the frame and preserves its original mapping')
 else:need(len(rows)==len(commands),'successful mixed frame executes every command')
 return dict(label=label,inputs=[list(s) for s in specs[:len(rows)]],attempted_inputs=[list(s) for s in specs],unexecuted_after_failure=len(commands)-len(rows),status=status,header_record_count=struct.unpack_from('<Q',raw,16)[0],records=[simple(r) for r in rows],frame=len(session.trace),family=mode(after),complete_Owner_bytes_unchanged=True,Owner_mapping_unchanged=before['pointer']==after['pointer'])
