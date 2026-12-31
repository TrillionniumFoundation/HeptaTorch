"""Decode all retained original Owners and reconstruct all physical censuses."""
import ast,hashlib,json,lzma,re,struct,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
AUDIT=Path('/dev/shm/heptatorch-physical-formal-failure-audit-v1/full-audit')
def need(value,message):
 if not value:raise ValueError(message)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:f.write(b)
 need(p.read_bytes()==b,'complete owner audit output');return pin(b)
def version(p):
 s=p.stat();return(s.st_dev,s.st_ino,s.st_size,s.st_mtime_ns,s.st_ctime_ns)
def main():
 start=time.monotonic();report_raw=(AUDIT/'REPORT.json').read_bytes();report=json.loads(report_raw)
 need(report['status']=='PASS_COMPLETE_ORIGINAL_FAILURE_CUSTODY_AUDIT'and report['all_zip_members']==9750 and pin(report_raw)==dict(bytes=39411,sha256='89bf003ec47fadbfaac5e6a1c2d88ab12778839cdf3291843cc0d86fb6256e08'),'complete original ZIP and wire audit')
 context_raw=(ROOT/'OWNER_PHYSICAL_CONTEXT.json').read_bytes();need(pin(context_raw)=={'bytes': 991, 'sha256': '0cdbcbd105e9919389bf5f9d9f5032fc265bc76d8dba5c6f103f30ba7e2e7a44'},'whole observed Owner physical population context')
 rows=json.loads((AUDIT/'COMPLETE_ZIP_CENSUS.json').read_bytes())['members'];by={r['name']:r for r in rows};retained=AUDIT/'retained'
 original=(ROOT/'original-owner-observer.py').read_bytes();need(pin(original)==dict(bytes=14175,sha256='663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318'),'whole frozen original Owner decoder')
 src=original.decode();tree=ast.parse(src);names={'Memory','indexed_node','live_rows','descriptor_only_contract'}
 defs={n.name:ast.get_source_segment(src,n)for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names};need(set(defs)==names,'all original pure decoder functions')
 namespace=dict(BASE=139264,MASK=(1<<64)-1,struct=struct,require=need)
 for name in('Memory','indexed_node','live_rows','descriptor_only_contract'):exec(compile(defs[name],str(ROOT/'original-owner-observer.py'),'exec'),namespace)
 begin=src.index('        tables={str(kind):');end=src.index('        cname=',begin);body=src[begin:end]
 need(body.count('self.native._completed')==1,'one frame input in original pure census body')
 function='def census_from_raw(raw,frame,label):\n    memory=Memory(raw)\n'+''.join('    '+line[8:]+'\n'for line in body.replace('self.native._completed','frame').splitlines())+'    return census\n'
 exec(compile(function,'<original-pure-census>','exec'),namespace)
 decoder=namespace['census_from_raw'];contract=namespace['descriptor_only_contract']
 derivation=dict(schema='heptatorch.capacity-physical-cursor.original-owner-decoder-derivation.v1',original=dict(pin(original),whole_utf8=src),unchanged_complete_definitions=defs,complete_original_census_block=body,complete_pure_wrapper=function,changes=['Replace the original live-session frame lookup by the explicit captured frame argument.','Take complete raw Owner bytes as an explicit input; omit live-process access and writes.'],native_executed=False)
 dp=put(ROOT/'COMPLETE_OWNER_DECODER_DERIVATION.json',enc(derivation))
 versions={};cache={};physical={};links=[];sessions=[];actual_census=set();partial_links=[];partial_sessions=[]
 def read(name):
  need(name in by,'declared original ZIP member');p=retained/name;v=version(p);b=p.read_bytes();need(version(p)==v and pin(b)=={k:by[name][k]for k in('bytes','sha256')},'whole physical original member '+name);versions[name]=v;return b
 def decode(name,length,sha):
  packed=read(name);key=pin(packed)['sha256']
  if key not in cache:
   d=lzma.LZMADecompressor();raw=d.decompress(packed,max_length=length+1)
   need(d.eof and not d.unused_data and pin(raw)==dict(bytes=length,sha256=sha),'complete single original Owner xz decode')
   core=decoder(raw,0,'');cache[key]=dict(compressed=pin(packed),decoded=pin(raw),core=core,core_pin=pin(enc(core)))
  item=cache[key];need(item['decoded']==dict(bytes=length,sha256=sha),'same complete content for every physical reference')
  physical[name]=dict(name=name,compressed=item['compressed'],decoded=item['decoded'],complete_decoded_content_key=key)
  return item,key
 native={s['prefix']:s for s in report['sessions']if s['prefix'].endswith('/native/')}
 indexes=sorted(n for n in by if n.endswith('/native/owners/index.json'));need(len(indexes)==4,'all four completed original native Owner indexes')
 for index_name in indexes:
  prefix=index_name.removesuffix('owners/index.json');owner_prefix=prefix+'owners/';index_raw=read(index_name);index=json.loads(index_raw);summary_name=owner_prefix+'SUMMARY.json';summary_raw=read(summary_name);summary=json.loads(summary_raw)
  need(summary['index']==pin(index_raw)and summary['full_owner_reads']==len(index)==1282 and summary['all_eight_tables_checked']and summary['only_descriptor_pages_remain'],'entire original Owner summary/index')
  last_frame=-1;first_core=None;last_raw_name=None
  for ordinal,row in enumerate(index):
   need(type(row['frame'])is int and last_frame<=row['frame']<=native[prefix]['events'],'original nondecreasing physical Owner frames');last_frame=row['frame']
   need(re.fullmatch('[0-9a-f]{64}\\.owner\\.xz',row['raw'])and row['raw']==row['sha256']+'.owner.xz','exact digest-named original Owner')
   need(type(row['length'])is int and row['length']>0 and type(row['pointer'])is int and row['pointer']>0,'original complete Owner extent and pointer')
   name=owner_prefix+row['raw'];item,key=decode(name,row['length'],row['sha256']);last_raw_name=name
   cp=row['census'];need(cp['path']=='census-%04d.json'%ordinal,'all original census ordinals');cname=owner_prefix+cp['path'];craw=read(cname);need(pin(craw)=={k:cp[k]for k in('bytes','sha256')},'whole census index binding')
   computed=dict(item['core'],frame=row['frame'],label=row['label']);need(enc(computed)==craw,'all complete original census fields reconstructed from actual raw Owner')
   actual_census.add(cname)
   if first_core is None:first_core=computed
   links.append(dict(index=index_name,ordinal=ordinal,frame=row['frame'],label=row['label'],raw_member=name,original_pointer=row['pointer'],original_live=row['live'],census_member=cname,census=pin(craw),complete_decoded_content_key=key,complete_census_equal=True))
  first_rows=first_core['all_eight_live_tables']['1'];need(len(first_rows)==1,'one original root Tensor at first capture');token,rootrow=next(iter(first_rows.items()));node=first_core['all_live_descriptors84'][str(rootrow[6])]
  final_packed=read(last_raw_name);d=lzma.LZMADecompressor();final_raw=d.decompress(final_packed,max_length=index[-1]['length']+1);need(d.eof and not d.unused_data and pin(final_raw)==dict(bytes=index[-1]['length'],sha256=index[-1]['sha256']),'whole final owner for original descriptor-only contract')
  need(contract(final_raw,rootrow[6],node[27],node[28])is True,'unchanged original complete descriptor-only cleanup contract')
  replay_name=prefix.replace('/native/','/replay/')+'full-owner-replay.json';replay=None
  if replay_name in by:
   rr=read(replay_name);r=json.loads(rr);expected=[dict(frame=x['frame'],sha256=x['sha256'],bytes=x['length'],equal=True)for x in index]
   need(r['status']=='PASS'and r['reads']==r['expected_reads']==len(index)and r['records']==expected,'every full original replay Owner record exactly bound')
   replay=dict(name=replay_name,whole=pin(rr),reads=len(index),all_original_records_equal=True)
  sessions.append(dict(prefix=prefix,index=pin(index_raw),summary=pin(summary_raw),physical_records=len(index),first_frame=index[0]['frame'],last_frame=index[-1]['frame'],last_owner=pin(final_raw),descriptor_only_contract=True,complete_replay_report=replay,partial_replay_owner_read_count_inferred=False))
  print(json.dumps(dict(owner_session=prefix,physical_records=len(index),unique_decoded_contents=len(cache),elapsed_seconds=time.monotonic()-start)),flush=True)
 # This run has no interrupted native Owner session; both interrupted sessions are replay.
 # Decode every real compressed member and compare every whole retained census.
 # Preserve all possible raw-content matches instead of inventing index rows.
 def decode_unindexed(name):
  packed=read(name);key=pin(packed)['sha256']
  if key not in cache:
   dec=lzma.LZMADecompressor();head=dec.decompress(packed,max_length=139264+144)
   need(len(head)==139264+144 and head[64:72]==b'HTSINT02'and head[139264:139272]==b'HTOSIN02','whole partial Owner prefix')
   slots,pool=struct.unpack_from('<2Q',head,139264+16)
   need(4<=slots<=65536 and slots&(slots-1)==0 and 16<=pool<=1<<30 and pool%16==0,'unchanged original Owner extent bounds')
   extent=139264+144+552*slots+pool
   raw=head+dec.decompress(b'',max_length=extent-len(head)+1)
   need(dec.eof and not dec.unused_data and len(raw)==extent,'entire single partial-session Owner xz and exact header extent')
   core=decoder(raw,0,'');cache[key]=dict(compressed=pin(packed),decoded=pin(raw),core=core,core_pin=pin(enc(core)))
  item=cache[key]
  need(Path(name).name==item['decoded']['sha256']+'.owner.xz','complete decoded raw Owner matches its original filename')
  physical[name]=dict(name=name,compressed=item['compressed'],decoded=item['decoded'],complete_decoded_content_key=key)
  return item,key
 partial_prefixes=sorted(p for p,s in native.items()if s['transport']is None)
 need(partial_prefixes==[],'all exact actual unfinished native sessions')
 for prefix in partial_prefixes:
  owner_prefix=prefix+'owners/'
  need(owner_prefix+'index.json'not in by and owner_prefix+'SUMMARY.json'not in by,'missing original final index remains missing')
  raw_names=sorted(n for n in by if n.startswith(owner_prefix)and n.endswith('.owner.xz'))
  census_names=sorted(n for n in by if n.startswith(owner_prefix+'census-')and n.endswith('.json'))
  need((len(raw_names),len(census_names))=={}[prefix],'all actual partial-session raw Owners and censuses')
  cores={};covered=set();last_frame=-1;ambiguous=0
  for name in raw_names:
   item,key=decode_unindexed(name);cores.setdefault(item['core_pin']['sha256'],[]).append((name,item,key))
  for ordinal,cname in enumerate(census_names):
   need(cname==owner_prefix+'census-%04d.json'%ordinal,'every actual partial census ordinal')
   craw=read(cname);census=json.loads(craw)
   need(type(census['frame'])is int and last_frame<=census['frame']<=native[prefix]['events'],'all actual partial capture frame bounds')
   last_frame=census['frame'];core=dict(census,frame=0,label='');matches=cores.get(pin(enc(core))['sha256'],[])
   need(matches,'each whole actual census has retained complete raw Owner content')
   candidates=[]
   for name,item,key in matches:
    need(enc(dict(item['core'],frame=census['frame'],label=census['label']))==craw,'all partial original census fields reconstructed exactly')
    covered.add(name);candidates.append(dict(raw_member=name,complete_decoded_content_key=key,decoded=item['decoded']))
   if len(candidates)>1:ambiguous+=1
   partial_links.append(dict(census_member=cname,census=pin(craw),frame=census['frame'],label=census['label'],
                             complete_raw_content_candidates=candidates,complete_census_equal=True,
                             original_index_record_present=False,original_pointer_inferred=False))
   actual_census.add(cname)
  partial_sessions.append(dict(prefix=prefix,compressed_Owner_members=len(raw_names),complete_censuses=len(census_names),
                               last_capture_frame=last_frame,complete_native_events=native[prefix]['events'],
                               census_records_with_multiple_content_candidates=ambiguous,
                               retained_raw_members_without_a_completed_census=sorted(set(raw_names)-covered),
                               original_index_present=False,final_descriptor_only_contract_claimed=False,
                               partial_replay_owner_read_count_inferred=False))
  print(json.dumps(dict(partial_owner_session=prefix,raw_members=len(raw_names),complete_censuses=len(census_names),
                        multiple_content_matches=ambiguous,elapsed_seconds=time.monotonic()-start)),flush=True)
 need(set(physical)=={n for n in by if n.endswith('.owner.xz')}and len(physical)==4104,'every actual original compressed Owner member decoded')
 need(actual_census=={n for n in by if '/owners/census-'in n and n.endswith('.json')}and len(actual_census)==len(links)+len(partial_links)==5128 and len(links)==5128,'every original physical census reconstructed with indexed and unindexed evidence distinct')
 for name,v in versions.items():need(version(retained/name)==v,'all physical original inputs unchanged')
 full=dict(schema='heptatorch.capacity-physical-cursor.complete-original-owner-physical-linkage.v1',archive=report['archive'],original_decoder=pin(original),decoder_derivation=dp,physical_members=sorted(physical.values(),key=lambda x:x['name']),unique_decoded_contents={k:{n:v[n]for n in('compressed','decoded','core_pin')}for k,v in cache.items()},all_index_records=links,sessions=sessions,partial_census_content_links=partial_links,partial_native_sessions=partial_sessions,native_executed=False,original3043_pass=False)
 fp=put(AUDIT/'COMPLETE_OWNER_PHYSICAL_LINKAGE.json',enc(full))
 result=dict(schema='heptatorch.capacity-physical-cursor.complete-original-owner-audit.v1',status='PASS_ALL_ORIGINAL_OWNER_BYTES_CENSUSES_AND_INDEX_LINKS',complete_archive_audit=pin(report_raw),complete_linkage=fp,original_decoder=pin(original),decoder_derivation=dp,physical_compressed_Owner_members=len(physical),unique_complete_decoded_contents=len(cache),complete_census_records=len(links)+len(partial_links),complete_original_index_records=len(links),native_owner_sessions=len(sessions),partial_native_owner_sessions=partial_sessions,fully_completed_replay_owner_reports=sum(s['complete_replay_report']is not None for s in sessions),all_completed_native_final_descriptor_only_contracts=True,sessions=sessions,all_input_versions_unchanged=True,exact_physical_population_context=pin(context_raw),native_processes_executed=0,whole_run_speedup_claimed=False,original3043_pass=False,elapsed_seconds=time.monotonic()-start)
 put(AUDIT/'COMPLETE_OWNER_PHYSICAL_AUDIT_REPORT.json',enc(result));rp=put(ROOT/'ACTUAL_COMPLETE_OWNER_AUDIT_REPORT.json',enc(result));print(json.dumps(dict(status=result['status'],report=rp,linkage=fp,elapsed_seconds=result['elapsed_seconds']),sort_keys=True))
if __name__=='__main__':main()
