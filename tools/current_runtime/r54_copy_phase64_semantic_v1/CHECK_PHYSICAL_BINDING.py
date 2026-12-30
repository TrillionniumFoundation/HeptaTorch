"""Run the actual pure binder over all local source bytes; no model or H process."""
import copy,hashlib,json,resource,signal,time,types,zlib
from pathlib import Path
W=Path('/workspace/scratch/d5c0a953b5f8');D=Path(__file__).resolve().parent
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(name,b):
 p=D/name
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'whole check output readback');return dict(name=name,**pin(b))
def main():
 start=time.monotonic();cpu=time.process_time();resource.setrlimit(resource.RLIMIT_CPU,(30,30));resource.setrlimit(resource.RLIMIT_AS,(2147483648,2147483648));signal.alarm(60)
 br=(D/'COPY_PHASE64_PHYSICAL_SOURCE_BINDING.py').read_bytes();B=types.ModuleType('_whole_copy_phase64_binder');B.__file__=str(D/'COPY_PHASE64_PHYSICAL_SOURCE_BINDING.py');exec(compile(br,B.__file__,'exec'),B.__dict__)
 e=Path('/tmp/heptatorch-copy-materialization-prepared-v2/expected');metadata={n:(e/n).read_bytes()for n in B.COPY_METADATA if n!='REPORT.json'}
 metadata['REPORT.json']=(W/'numeric-recovery-v2/materialization-v2-actual/REPORT.json').read_bytes()
 previous_index=(W/'numeric-recovery-v2/SOURCE_INDEX.json').read_bytes();need(pin(previous_index)==B.METADATA['SOURCE_INDEX.json'],'exact local previous index')
 index=json.loads(metadata['SOURCE_INDEX.json']);base=Path('/tmp/heptatorch-numeric-copy-phase64-v1/candidate');current={};flat={}
 for g,d,n in B.GROUPS:
  current[g]={name:(base/d/name).read_bytes()for name in index[g]}
  for name,raw in current[g].items():need(pin(raw)==B.ident(index[g][name]),'entire actual current member');flat[d+'/'+name]=raw
 patch=json.loads(metadata['PATCH_WITH_WHOLE_INVERSES.json']);old=dict(flat);old['source82/'+B.MANIFEST]=patch['manifest_before_utf8'].encode()
 for s in reversed(patch['whole_file_edits']):
  key=s['path'];a=s['before_utf8'].encode();b=s['after_utf8'].encode();at=s['offset'];raw=old[key]
  need(pin(raw)==s['whole_after']and raw[at:at+len(b)]==b,'exact local inverse source preimage');old[key]=raw[:at]+a+raw[at+len(b):];need(pin(old[key])==s['whole_before'],'exact complete inverse stage')
 previous={g:{name:old[d+'/'+name]for name in index[g]}for g,d,n in B.GROUPS}
 parser=current['source82']['tools/current_runtime/build.py'];bound=B.bind_copy_phase64(parser,previous,current,previous_index,metadata)
 proof_raw=enc(bound['proof']);packed=zlib.compress(proof_raw,1);z=zlib.decompressobj();back=z.decompress(packed,len(proof_raw)+1);need(z.eof and not z.unused_data and not z.unconsumed_tail and back==proof_raw,'complete local proof encoding inverse')
 proof=put('COMPLETE_PHYSICAL_BINDING_LOCAL_PROOF.json.zlib',packed);proof['decoded']=pin(proof_raw)
 del bound
 negatives=[]
 def reject(label,p,c,i,m,expected):
  try:B.bind_copy_phase64(parser,p,c,i,m)
  except AssertionError as error:
   need(str(error)==expected,'exact expected physical refusal '+label);negatives.append(dict(label=label,rejected=True,error_type=type(error).__name__,error_text=str(error)))
  else:raise AssertionError('current physical mutant accepted '+label)
 m=dict(metadata);m.pop('REPORT.json');reject('missing-whole-metadata',previous,current,previous_index,m,'all seven exact copy-phase64 metadata inputs')
 m=dict(metadata);m['REPORT.json']+=b' ';reject('report-trailing-byte',previous,current,previous_index,m,'entire actual copy-phase64 metadata REPORT.json')
 reject('previous-index-byte',previous,current,previous_index+b' ',metadata,'entire original smallint source index')
 c={g:dict(v)for g,v in current.items()};c['client14'].pop('heptatorch/_tensor.py');reject('missing-current-client-member',previous,c,previous_index,metadata,'whole original role population client14')
 c={g:dict(v)for g,v in current.items()};c['client14']['heptatorch/_tensor.py']+=b' ';reject('current-client-byte',previous,c,previous_index,metadata,'every full member pin')
 p={g:dict(v)for g,v in previous.items()};p['canonical_client14']['heptatorch/_tensor.py']+=b' ';reject('previous-client-byte',p,current,previous_index,metadata,'every full member pin')
 c={g:dict(v)for g,v in current.items()};c['source82'][B.RUNTIME]=previous['source82'][B.RUNTIME];reject('old-runtime-at-current-endpoint',previous,c,previous_index,metadata,'every full member pin')
 c={g:dict(v)for g,v in current.items()};c['source82']['extra.hepta']=b'not-a-member';reject('undeclared-current-source-member',previous,c,previous_index,metadata,'whole original role population source82')
 need(len(negatives)==8,'all eight explicit physical refusals')
 need(all(pin((e/n).read_bytes())==B.COPY_METADATA[n]for n in B.COPY_METADATA if n!='REPORT.json'),'all actual fixed metadata final reads')
 need(pin((W/'numeric-recovery-v2/materialization-v2-actual/REPORT.json').read_bytes())==B.COPY_METADATA['REPORT.json'],'entire actual report final read')
 report=dict(schema='r54.copy-phase64.current-physical-binding-local-check.v1',status='PASS_COMPLETE220_MEMBER_BYTES_ORIGINAL64_PARSER_AND8_REFUSALS',scope='local complete byte fixtures; not remote filesystem metadata',binder=pin(br),checker=pin(Path(__file__).read_bytes()),previous_index=pin(previous_index),current_index=pin(metadata['SOURCE_INDEX.json']),metadata={n:pin(b)for n,b in metadata.items()},all110_previous_current_members=True,original64_parser_executed_both_endpoints=True,original14_limits_unchanged=True,complete_proof=proof,negative_controls=negatives,elapsed_seconds=time.monotonic()-start,cpu_seconds=time.process_time()-cpu,maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,semantic_models_executed=False,H_process_executed=False,full_SOURCE_admission=None,native_qualification=None)
 out=put('PHYSICAL_BINDING_LOCAL_CHECK.json',enc(report));signal.alarm(0);print(json.dumps(dict(report=out,status=report['status'],negative_count=len(negatives)),sort_keys=True))
if __name__=='__main__':main()
