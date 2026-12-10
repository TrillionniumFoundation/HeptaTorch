#!/usr/bin/env python3
"""Pure complete actual case8 Owner topology, explicitly bounded to public frame boundaries."""
from pathlib import Path
import hashlib,importlib.util,json,lzma,struct,sys
ROOT=Path(__file__).resolve().parents[4]
BASE=ROOT.parent/'mixed1052'
PINS={
 'original':('diagnostic-scan-v1','bb39a4853c11362319eb7413394d31afa0a6f125099369b42724662f4c4334e7'),
 'ownership_v1':('ownership-v1-diagnostic244','13a709d2ba5d3b0d51ad8516c22a7f19022416b85d91cdb7bb700d9ee32f67f3')}
READ={}
def sha(raw):return hashlib.sha256(raw).hexdigest()
def read(path,pin=None):
 raw=path.read_bytes();digest=sha(raw);assert pin is None or digest==pin
 READ[str(path)]=dict(bytes=len(raw),sha256=digest);return raw
def load(path,pin):
 raw=read(path,pin);spec=importlib.util.spec_from_file_location('case8_exact_owner_helpers',path)
 mod=importlib.util.module_from_spec(spec);sys.modules[spec.name]=mod
 exec(compile(raw,str(path),'exec',dont_inherit=True,optimize=0),mod.__dict__);return mod
def frames(raw,magic):
 offset=0;rows=[]
 while offset<len(raw):
  assert raw[offset:offset+8]==magic
  n=struct.unpack_from('<Q',raw,offset+8)[0]
  assert offset+16+n<=len(raw)
  rows.append(raw[offset+16:offset+16+n]);offset+=16+n
 assert offset==len(raw);return rows
def owner(directory,ref):
 packed=read(directory/ref['path'],ref['compressed_sha256']);raw=lzma.decompress(packed)
 assert len(raw)==ref['bytes'] and sha(raw)==ref['sha256'];return raw
def describe(raw,Memory):
 m=Memory(raw);base=Memory.__init__.__globals__['BASE'];mask=(1<<63)-1
 rows={}
 for kind in (1,2,3,4,5,6,7,8):
  table={}
  for slot in range(1,m.slots+1):
   offset=base+128+((kind-1)*m.slots+slot-1)*64
   values=struct.unpack_from('<8Q',raw,offset)
   if values[1]!=1:continue
   token=(values[0]<<32)|(kind<<24)|slot
   assert m.row(kind,token)==values
   table[str(token)]=list(values)
  rows[str(kind)]=table
 nodes={}
 for index in range(1,m.q(8)):
  page=m.q(4096+(index>>8)*8);assert page>>63==1
  at=m.start+(page&mask)+(index&255)*672
  assert at+672<=len(raw)
  d=struct.unpack_from('<84Q',raw,at)
  if not d[38]:continue
  n=dict(internal_node_id=index,descriptor_byte_offset=at,descriptor_sha256=sha(raw[at:at+672]),
    all_84_words=list(d),rank=d[0],numel=d[1],requires_grad=d[4],graph=d[5],
    parent_a=d[6],parent_b=d[7],edge_a_enabled=d[9],edge_b_enabled=d[10],
    public_token=d[24],public_live=d[25],storage_token=d[27],version_token=d[28],storage_offset=d[29],
    saved_tokens=list(d[35:38]),live_descriptor_references=d[38],retain_grad=d[45],
    canonical_cache=dict(address=d[20],hold_token=d[32],storage_token=d[67],version_token=d[60]),
    alternate_cache=dict(address=d[68],hold_token=d[69],storage_token=d[70],version_token=d[71]),
    incoming=dict(storage_token=d[56],version_token=d[57],offset=d[58],kind=d[59],source_node=d[61],
                  strides=list(d[62:66]),source_holds=d[66]),dtype=d[72])
  if d[27]:
   storage=m.row(2,d[27]);n['physical_storage']=dict(bytes=storage[3],references=storage[5],
      complete_row=list(storage),physical_sha256=sha(raw[m.start+storage[2]:m.start+storage[2]+storage[3]]))
  if d[28]:
   version=m.row(3,d[28]);n['physical_version']=dict(value=version[2],references=version[3],complete_row=list(version))
  nodes[str(index)]=n
 return dict(owner_sha256=sha(raw),owner_bytes=len(raw),owner_node_id_limit=m.q(8),
  nodes=nodes,all_live_typed_tables=rows,errno=m.q(0))
def main():
 assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
 helper=load(ROOT/'tools/current_runtime/empty_saved_view_lifetime/qualify.py',
  '9f5996a4020a146b441ecdc4340f3c9b88ffca2bb3abca42f421cfed359496e7')
 ctx=helper.helpers();wire=ctx['wire'];results={}
 for label,(name,pin) in PINS.items():
  directory=BASE/name;outcomes=[json.loads(x) for x in read(directory/'outcomes.jsonl',pin).splitlines()]
  outcome=next(x for x in outcomes if x['original_index']==8)
  assert outcome['error'] and outcome['geometry']=='direct-special17'
  process=outcome['process'];child=directory/process['path']
  requests=frames(read(child/'requests.frames.bin',process['requests_sha256']),b'HTOWNR01')
  responses=frames(read(child/'responses.frames.bin',process['responses_sha256']),b'HTOWNS01')
  events=[json.loads(x) for x in read(child/'owner-events.jsonl',process['owner_events_sha256']).splitlines()]
  assert len(requests)==len(responses)==len(events)==process['frames']
  failed=events[-2];assert failed['frame']==process['frames']-1
  after=describe(owner(directory,failed['after']),ctx['Memory'])
  public={int(n['public_token']):n for n in after['nodes'].values() if n['public_live'] and n['public_token']}
  outputs=[t for t,n in public.items() if n['graph']==72];assert len(outputs)==1
  matches=[]
  for token,node in public.items():
   request=wire.packet([(29,outputs[0],token)])
   matches.extend((i,token) for i,data in enumerate(requests) if data==request)
  assert len(matches)==1
  position,seed=matches[0];event=events[position]
  assert event['frame']==position+1 and event['phase']=='mixed-0008-matrix-backward-1'
  before=describe(owner(directory,event['before']),ctx['Memory'])
  target=public[outputs[0]]
  hidden=[n for n in after['nodes'].values() if n['graph']==73];assert len(hidden)==1
  tanh=hidden[0];root=after['nodes'][str(tanh['parent_a'])]
  assert tanh['parent_a']==tanh['parent_b'] and tanh['edge_a_enabled']==tanh['edge_b_enabled']==1
  assert root['graph']==0 and root['requires_grad']==1
  results[label]=dict(candidate_native_sha256=process.get('native_sha256'),process=process,
   original_error=outcome['error'],labels=dict(output_node=target['internal_node_id'],
    tanhshrink_node=tanh['internal_node_id'],root_node=root['internal_node_id'],seed_public_token=seed),
   failed_metadata_frame=failed['frame'],backward_frame=position+1,
   before_backward=before,after_failed_metadata=after,
   boundary_semantics='Both snapshots are between native wire commands; after snapshot is after backward returned and final cleanup ran. No intermediate incoming/refcount values are claimed.')
 result=dict(schema='heptatorch.mixed1052.case8-complete-owner-topology.v1',
  status='COMPLETE_RECORDED_BOUNDARY_TOPOLOGY_ONLY',cases=1,
  observations=results,read_files=READ,
  intermediate_incoming_counts_observed=False,native_executed=False,Torch_executed=False,
  native_qualification_transferred=False,full_pytorch_rewrite_complete=False)
 path=BASE/'ownership-v1-case8-owner-topology.json'
 with path.open('x') as f:json.dump(result,f,sort_keys=True,indent=2);f.write('\n')
 for label,row in results.items():
  print(json.dumps(dict(label=label,labels=row['labels'],before_owner_sha256=row['before_backward']['owner_sha256'],
   after_owner_sha256=row['after_failed_metadata']['owner_sha256'],
   requested_nodes={name:row['after_failed_metadata']['nodes'][str(node)]
      for name,node in row['labels'].items() if name.endswith('_node')}),sort_keys=True),flush=True)
 print(json.dumps(dict(report_path=str(path),report_bytes=path.stat().st_size,report_sha256=sha(path.read_bytes()),
  intermediate_incoming_counts_observed=False),sort_keys=True),flush=True)
if __name__=='__main__':main()
