def audit_linear_frame(q,count,w,value,payload,frame):
 need(count==1 and q[:8]==b'HTORCH03'and w[1]==3 and w[2]in(0,1)and w[6]in(0,1),'one native typed LinearLR command')
 off=w[7];need(off>=96 and off%8==0 and off+48<=len(q),'whole LinearLR typed factor header')
 groups,sk,sw,ek,ew,tk=struct.unpack_from('<6Q',q,off)
 need(sk in(0,1,2)and ek in(0,1,2)and tk in(0,1,2)and off+48+32*groups==len(q),'all LinearLR scalar records consumed')
 need((sk!=2 or sw<2)and(ek!=2 or ew<2)and(tk!=2 or w[5]<2),'legal boolean scalar words')
 need((sk==0 or sw==1)and(ek==0 or ew<2),'bounded legal integer start/end factors')
 for k in range(groups):
  ck,cw,bk,bw=struct.unpack_from('<4Q',q,off+48+32*k)
  need(ck in(0,1,2)and bk in(0,1,2)and(ck!=2 or cw<2)and(bk!=2 or bw<2),'every complete typed LinearLR group')
 need(value==3 and len(payload)>=32,'new version3 native HIA result')
 epoch,counter,semantic,nout=struct.unpack_from('<4Q',payload)
 need(epoch==w[3]and counter==w[4],'numerical query retains native supplied epoch and step counter')
 need(semantic in range(9)and len(payload)==32+16*nout and(semantic==0 and nout==groups or semantic!=0 and nout==0),'whole atomic LinearLR result or complete semantic error')
 for k in range(nout):
  tag,word=struct.unpack_from('<2Q',payload,32+16*k)
  need(tag in(0,1,2)and(tag!=2 or word<2),'complete native LinearLR result types')
 return dict(frame=frame,version=3,mode=w[2],epoch_in=w[3],counter_in=w[4],total_iters_word=w[5],total_iters_kind=tk,is_initial=w[6],start_kind=sk,start_word=sw,end_kind=ek,end_word=ew,groups=groups,epoch_out=epoch,counter_out=counter,semantic_error=semantic,request_payload=pin(q[off:]),reply_payload=pin(payload))
