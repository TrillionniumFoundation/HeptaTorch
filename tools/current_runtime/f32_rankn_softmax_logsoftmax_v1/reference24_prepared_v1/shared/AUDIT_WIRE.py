def audit_wire(C,P,path,row,spec):
 result=P.audit_trace(path);qs=P.frames((path/'requests.frames.bin').read_bytes(),b'HTOWNR01');rs=P.frames((path/'responses.frames.bin').read_bytes(),b'HTOWNS01');audits=[];normalizations=[];backs=[]
 for i,((q,_),(r,_))in enumerate(zip(qs,rs)):
  C.need(q[:8]in(b'HTORCH03',b'HTINSP01',b'HTSTOR01',b'HTOPT066',b'HTOPT067')and struct.unpack_from('<Q',q,16)[0]==len(q),'complete original request envelope');count=struct.unpack_from('<Q',q,8)[0]
  C.need(struct.unpack_from('<8s3Q',r)==(b'HTORSP03',3,count,0),'successful complete lawful response header');at=32
  for j in range(count):
   w=struct.unpack_from('<8Q',q,32+64*j);C.need(at+32<=len(r),'whole reply record');op,error,value,size=struct.unpack_from('<4Q',r,at);at+=32;C.need(op==w[0]and error==0 and at+size<=len(r),'complete associated response');payload=r[at:at+size];at+=size
   if op==53:C.need(value==1 and payload==b'','successful full public53');audits.append(i+1)
   if op==63329 or (op==4 and w[1]in(20,21)):normalizations.append(dict(frame=i+1,words=list(w),value=value,payload=C.pin(payload)))
   if op in(57,58):backs.append(dict(frame=i+1,words=list(w),value=value,payload=C.pin(payload)))
  C.need(at==len(r),'complete response payload EOF')
 C.need(len(normalizations)==2 and len(backs)==0 and len(audits)==3,'two actual high-rank normalizations, no backward and all three public audits')
 C.need(len(row['output_handles'])==len(row['normalization_call_intervals'])==2 and len(set(row['output_handles']))==2,'two distinct retained normalization outputs')
 for normalization,handle,interval,label,operation in zip(normalizations,row['output_handles'],row['normalization_call_intervals'],('softmax_explicit','logsoftmax_explicit'),(20,21)):
  C.need(normalization['words']==[63329,1,row['input_handle'],operation,spec['axis']&((1<<64)-1),0,0,0]and normalization['value']==handle and normalization['payload']==C.pin(b''),'exact public normalization version1, signed dimension and output identity')
  C.need(interval['label']==label and interval['before']<normalization['frame']<=interval['after'],'each normalization inside its observed public call interval')
 C.need([x['label']for x in row['public53']]==['initial','softmax_explicit','logsoftmax_explicit'],'all three exact stage audit intervals')
 for interval,frame in zip(row['public53'],audits):
  C.need(interval['before']<frame<=interval['after'],'public53 is inside its exact observed call interval');interval['actual_frame']=frame
  for k in range(frame,interval['after']):
   q=qs[k][0];C.need(struct.unpack_from('<Q',q,8)[0]==1 and struct.unpack_from('<Q',q,32)[0]==96 and struct.unpack_from('<Q',q,48)[0]==2,'only original trailing read-only graph-classification probe')
 transport=json.loads((path/'transport.json').read_bytes());C.need(transport['binary_before']==transport['binary_after']==dict(bytes=IMAGE[0],sha256=IMAGE[1])and transport['automatic_request_retry']is False,'fixed exact executable and no retry')
 result.update(actual_public53=audits,actual_normalizations=normalizations,actual_backward=backs);return result
