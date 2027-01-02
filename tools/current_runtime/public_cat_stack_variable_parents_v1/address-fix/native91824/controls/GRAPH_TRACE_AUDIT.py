#!/usr/bin/env python3
"""Associate real public audits and variable edges with complete native frames."""
import struct

def audit(C,P,trace,row):
 requests=P.frames((trace/'requests.frames.bin').read_bytes(),b'HTOWNR01')
 responses=P.frames((trace/'responses.frames.bin').read_bytes(),b'HTOWNS01')
 C.need(len(requests)==len(responses),'all requests and responses')
 live={};all_issues=[];edges=[];audits=[];frame_data={}
 root_class=51 if row['spec']['operation']=='stack'else 50
 root_kind=38 if row['spec']['operation']=='stack'else 37
 arity=len(row['spec']['operands'])
 root_logical=None
 for index,((q,qw),(r,rw))in enumerate(zip(requests,responses),1):
  C.need(len(q)>=32 and struct.unpack_from('<Q',q,16)[0]==len(q),'whole request body')
  count=struct.unpack_from('<Q',q,8)[0]
  magic,version,n,status=struct.unpack_from('<8s3Q',r)
  C.need(magic==b'HTORSP03'and version==3 and status==0 and n==count,'whole successful response')
  off=32
  for item in range(count):
   fields=struct.unpack_from('<8Q',q,32+item*64)
   op,error,value,size=struct.unpack_from('<4Q',r,off);off+=32
   C.need(op==fields[0]and error==0 and off+size<=len(r),'complete corresponding record')
   payload=r[off:off+size];off+=size
   if op==53:
    C.need(count==1 and fields==(53,0,0,0,0,0,0,0)and value==1 and not payload,'actual exact public53')
    audits.append(index)
   if op==96 and fields[2]==7 and fields[3]in(0,1):
    C.need(count==1 and q[:8]==b'HTINSP01','original owned graph query')
    source=live.get(fields[1])if fields[3]==1 else None
    if fields[3]==1:
     C.need(source is not None and source['words'][7]!=(1<<64)-1 and fields[4]<source['words'][7],'actual edge query from live bounded lease')
    words=None
    if value:
     C.need(len(payload)==80,'whole owned Node payload');words=list(struct.unpack('<10Q',payload))
     C.need(words[0]==2 and words[1]>0 and words[1]>>32>0 and(words[1]>>24)&255==1 and words[2]>0 and words[3]>0 and words[4]>0,'original owned identity')
     if value in(50,51):
      C.need(value==root_class and words[5]==words[6]==root_kind and words[7]==arity and words[8:]==[0,0],'whole scoped join identity and exact count')
      if root_logical is None:root_logical=words[4]
      C.need(words[4]==root_logical,'same actual output graph logical identity')
     C.need(words[1]not in live,'fresh actual owned lease')
     issue=dict(frame=index,public_class=value,words=words,request=C.pin(qw),response=C.pin(rw))
     live[words[1]]=issue;all_issues.append(issue)
    else:C.need(not payload,'absent graph edge carries no payload')
    if source is not None and source['public_class']in(50,51):
     edges.append(dict(frame=index,parent_index=fields[4],source_lease=fields[1],source_logical=source['words'][4],class_value=value,words=words,request=C.pin(qw),response=C.pin(rw)))
   if op==96 and fields[2:4]==(7,2):
    C.need(count==1 and q[:8]==b'HTINSP01'and fields[4:]==(0,0,0,0)and not payload and value in(0,1),'complete original read-only owner probe')
    C.need(fields[1]in live,'probe of an actually issued still-live graph lease')
   if op==41 and fields[1]in live:del live[fields[1]]
   if count==1:frame_data[index]=dict(words=list(fields),value=value,payload_hex=payload.hex(),request=C.pin(qw),response=C.pin(rw))
  C.need(off==len(r),'complete response body EOF')
 C.need(len(audits)==len(row['public53'])==len(row['stages']),'all actual audits correspond to observed stages')
 associations=[]
 for pos,(actual,recorded)in enumerate(zip(audits,row['public53'])):
  C.need(recorded['label']==row['stages'][pos]['label']and type(recorded['value'])is int and recorded['value']==1 and recorded['payload_hex']=='','same original audit result')
  begin,end=recorded['before_frame'],recorded['completed_counter_after_sync']
  C.need(type(begin)is type(end)is int and actual==begin+1==recorded['frame']and end>=actual,'actual53 starts exact captured interval')
  tails=[]
  for frame in range(actual+1,end+1):
   x=frame_data[frame];w=x['words']
   C.need(w[0]==96 and w[2:]==[7,2,0,0,0,0]and x['value']in(0,1)and not x['payload_hex'],'only source-verified owner-sync action2 follows53')
   tails.append(dict(frame=frame,**x))
  C.need(pos+1==len(audits)or end<audits[pos+1],'ordered disjoint audit intervals')
  associations.append(dict(label=recorded['label'],actual_public53_frame=actual,recorded_before=begin,recorded_after_sync=end,public53=frame_data[actual],exact_readonly_post_sync=tails))
 graph_stages=[x for x in row['stages']if 'graph'in x['observation']]
 expected_edges=sum(x['observation']['graph']['arity']for x in graph_stages)
 C.need(len(edges)==expected_edges,'whole exact public root-edge query population')
 offset=0;cycles=[]
 for stage in graph_stages:
  graph=stage['observation']['graph'];n=graph['arity'];group=edges[offset:offset+n];offset+=n
  C.need([x['parent_index']for x in group]==list(range(n)),'all parent occurrences in order')
  logical=[None if x['words']is None else x['words'][4]for x in group]
  C.need([[a is not None and a==b for b in logical]for a in logical]==graph['same_parent'],'raw logical identities match actual wrapper identity matrix')
  for x,edge in zip(group,graph['edges']):C.need((x['words']is None)==(edge['parent']is None)and edge['input_nr']==0,'exact absent parent and input number')
  cycles.append(dict(label=stage['label'],root=graph['root'],arity=n,edges=group,logical_parent_identity_matrix=graph['same_parent']))
 return dict(schema='heptatorch.cat-stack.complete-variable-parent-wire-association.v1',frames=len(requests),public53_associations=associations,owned_Node_issues=all_issues,complete_parent_cycles=cycles,root_edge_queries=len(edges),remaining_live_graph_leases_at_transport_end=sorted(live),original_session_cleanup_separately_checked=True)
