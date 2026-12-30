"""Bounded, create-only transport of fixed original semantic construction inputs.

This program reads bytes and metadata only.  It does not import a model, parse
HIA, compile source, execute a native image, or grant any SOURCE qualification.
"""
import base64,hashlib,json,os,resource,signal,stat,sys,time,zlib
from pathlib import PurePosixPath,Path

ROOT='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1'
OUTPUT=ROOT+'/r54-smallint-semantic-input-recovery-v2'
ALIAS_ROOT=ROOT+'/ai-current-source-inputs-v1'
ALIAS_ROW=dict(path=ROOT+'/ai-current-source-inputs-v2/READ_ALIASES.json',bytes=871023,sha256='1d995af43b0759dbb6076d3fad60298de203acee5670d8e4d71439508ee61442')
OLD_REQUEST=dict(path='/home/qian-qi/HeptaTorch-work/r47-page-cursor-current47-source-v1.CURRENT_STATIC_REQUEST.v4.json',bytes=154443,sha256='e4b4a3ba75f7119c67f9202d3186925b61fb43ffe56278f2e413d1dc9d3ac6d4')
RP='tools/current_runtime/source/runtime.hepta'
PRIOR_PHYSICAL=dict(bytes=15692695,sha256='25e2b5b38bb224baa356889c1b62d4b913039f251f3bec31cffb4e510a07962e')
FIXED={
 'baseline':dict(path='/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/semantic-union-factory-v1/OWNER_BASELINE.original.hepta',bytes=15614669,sha256='b519dc44011f46cf2e56893835eabc5ccc9d35619be43bc5bcd95fd32a546e8a'),
 'prior_semantic':dict(path='/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/semantic-union-factory-v1/CURRENT_SEMANTIC_VIEW.hepta',bytes=15708918,sha256='d259a9809f0d54988447bddcc6201d174a8b9d59226eda97e713bcf59051557c'),
 'prior_union':dict(path='/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/semantic-union-factory-v1/OWNER_CURRENT_UNION_SPEC.json',bytes=2868798,sha256='aefd490a7ece665a32a89d56ad0771e4adf98ca902de5c8dcd44ae79c991a855'),
 'original19':dict(path='/home/qian-qi/HeptaTorch-work/r47-complex-real-export-copy-format-source-precision-v1/wait-overlap-preparation-v2/result/OWNER19_FACTORY_SPEC.json',bytes=574748,sha256='18a0690d40af9f1f5f548c773cdf1355508164c7d56e3b670ecfeab08f96ddad'),
 'projection':dict(path='/home/qian-qi/HeptaTorch-work/r47-current47-float8-source-v1/semantic-union-factory-v1/EXACT_CURRENT_QUERY_GETTER_PROJECTION.json',bytes=75067,sha256='31eca3aad42eab57fa1f98fcdcfe38659c6d9744e05850c810d7a8ef3ccb1103'),
 'query_after':dict(path='/home/qian-qi/HeptaTorch-work/r47-page-cursor-current47-source-v1/query-assets-v2/query-page-cursor-v1/inputs/FUNCTION.after.hepta',bytes=13750,sha256='ece5b2455037730992eb4599031d0ffb0fce0cb0d83ab2a205e0778cbe6022f6')}
RESOURCE=dict(cpu_seconds=15,wall_seconds=30,memory_bytes=536870912)

def need(value,message):
 if not value:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def ident(row):return {k:row[k]for k in('bytes','sha256')}
def enc(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pairs(items):
 result={}
 for k,v in items:
  need(k not in result,'duplicate JSON key');result[k]=v
 return result
def parse(raw):return json.loads(raw,object_pairs_hook=pairs)
def stamp(s):return [getattr(s,k)for k in('st_dev','st_ino','st_mode','st_nlink','st_uid','st_gid','st_size','st_mtime_ns','st_ctime_ns')]
def canonical(path):
 need(type(path)is str and path.startswith('/')and str(PurePosixPath(path))==path and all(x not in('.','..')for x in PurePosixPath(path).parts),'canonical absolute path')
 return PurePosixPath(path)

class Reader:
 def __init__(self):self.records={};self.calls=[]
 def __call__(self,row,final=False):
  need(type(row)is dict and set(row)=={'path','bytes','sha256'}and type(row['bytes'])is int and 0<=row['bytes']<=16000000,'exact bounded input row')
  p=canonical(row['path']);parent=os.open('/',os.O_RDONLY|os.O_DIRECTORY)
  try:
   for name in p.parts[1:-1]:
    nxt=os.open(name,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW,dir_fd=parent);os.close(parent);parent=nxt
   fd=os.open(p.name,os.O_RDONLY|os.O_NOFOLLOW,dir_fd=parent)
   try:
    first=os.fstat(fd);need(stat.S_ISREG(first.st_mode)and first.st_nlink==1 and first.st_size==row['bytes'],'regular exact-size independent input')
    pieces=[];remaining=row['bytes']+1
    while remaining:
     piece=os.read(fd,min(1048576,remaining))
     if not piece:break
     pieces.append(piece);remaining-=len(piece)
    raw=b''.join(pieces);last=os.fstat(fd);entry=os.stat(p.name,dir_fd=parent,follow_symlinks=False)
    need(stamp(first)==stamp(last)==stamp(entry)and pin(raw)==ident(row),'whole stable nine-field file and directory entry')
   finally:os.close(fd)
  finally:os.close(parent)
  record=dict(row=row,stat=stamp(first));old=self.records.get(row['path'])
  need(old is None or old==record,'single immutable input identity')
  if final:need(old==record,'complete final input existed at first read')
  else:self.records[row['path']]=record
  self.calls.append(dict(path=row['path'],final=final,identity=ident(row)))
  return raw
 def finish(self):
  for record in list(self.records.values()):self(record['row'],True)
  return dict(inputs=list(self.records.values()),reads=self.calls,all_complete_final_reads=True)

def put(path,raw):
 fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'wb')as stream:stream.write(raw);stream.flush();os.fsync(stream.fileno())
 need(Path(path).read_bytes()==raw,'full create-only output readback')
 return dict(path=str(path),**pin(raw))

def validated_aliases(raw):
 doc=parse(raw);need(doc['schema']=='r47.ai-source.complete-original300-input-aliases.v2','fixed original alias schema')
 items=doc['aliases'];need(type(items)is list and len(items)==1046,'all original1046 alias rows retained')
 result={};physical=set()
 for item in items:
  a=item['logical'];b=item['actual'];canonical(a['path']);canonical(b['path'])
  need(set(a)==set(b)=={'path','bytes','sha256'}and ident(a)==ident(b),'complete logical/physical identical byte pins')
  need(b['path']==ALIAS_ROOT+'/logical'+a['path']and item['complete_bytes_equal']is True,'original explicit relocation relation')
  need(a['path']not in result and b['path']not in physical,'one-to-one explicit aliases')
  result[a['path']]=item;physical.add(b['path'])
 return result

def main(q):
 wall=time.monotonic();cpu=time.process_time()
 need(set(q)=={'schema','controller','output','resource'}and q['schema']=='r54.smallint.complete-original-semantic-input-recovery-request.v1','exact finite recovery request')
 need(q['output']==OUTPUT and q['resource']==RESOURCE,'fixed output and original IO budget')
 resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(536870912,536870912));signal.alarm(30)
 reader=Reader();controller=reader(q['controller']);need(Path(__file__).read_bytes()==controller,'complete executing controller identity')
 alias_raw=reader(ALIAS_ROW);aliases=validated_aliases(alias_raw)
 def actual(logical):
  need(logical['path']in aliases and aliases[logical['path']]['logical']==logical,'one fully fixed requested logical row')
  return aliases[logical['path']]['actual']
 old_request_raw=reader(actual(OLD_REQUEST));old_request=parse(old_request_raw)
 prior_index_row=old_request['current_endpoint']['source_index']
 prior_index_raw=reader(actual(prior_index_row));prior_index=parse(prior_index_raw)
 need(prior_index['functions']==4461 and prior_index['unit_count']==64,'actual full prior4461 canonical index')
 prior_physical_row=prior_index['source82'][RP];need(ident(prior_physical_row)==PRIOR_PHYSICAL,'prior runtime selected by original request and index')
 need(prior_physical_row==dict(path=ROOT+'/page-cursor-110-prepared-v1/candidate/source82/tools/current_runtime/source/runtime.hepta',**PRIOR_PHYSICAL),'exact original index runtime origin')
 prior_alias_logical=dict(path='/home/qian-qi/HeptaTorch-work/r47-page-cursor-current47-source-v1/target110-materialized-v1/candidate/source82/tools/current_runtime/source/runtime.hepta',**PRIOR_PHYSICAL)
 need(prior_alias_logical['path']in aliases and aliases[prior_alias_logical['path']]['logical']==prior_alias_logical,'exact original1046 runtime alias relation')
 logical_rows=dict(FIXED,prior_physical=prior_alias_logical)
 for logical in logical_rows.values():actual(logical)
 out=Path(OUTPUT);need(not os.path.lexists(out),'fresh recovery output absent');out.mkdir(mode=0o700)
 metadata={}
 for name,raw in(('READ_ALIASES.json',alias_raw),('ORIGINAL_STATIC_REQUEST.json',old_request_raw),('PRIOR_SOURCE_INDEX.json',prior_index_raw)):
  metadata[name]=put(out/name,raw)
 del alias_raw,old_request_raw,prior_index_raw
 payloads={};all_pages=[]
 for name,logical in logical_rows.items():
  physical=actual(logical);raw=reader(physical);compressed=zlib.compress(raw,1)
  d=zlib.decompressobj();decoded=d.decompress(compressed,len(raw)+1)
  need(decoded==raw and d.eof and not d.unused_data and not d.unconsumed_tail and d.flush()==b'','complete bounded exact zlib inverse')
  row=put(out/(name+'.zlib'),compressed);pages=[]
  for number,offset in enumerate(range(0,len(compressed),46080)):
   part=compressed[offset:offset+46080];page=put(out/(name+'.page%05d.b64'%number),base64.b64encode(part))
   record=dict(page=page,offset=offset,raw=pin(part));pages.append(record);all_pages.append(dict(payload=name,**record))
  payloads[name]=dict(logical=logical,actual=physical,compressed=row,decoded=pin(raw),pages=pages,complete_original_bytes=True)
  del raw,compressed,decoded,d
 readback=put(out/'COMPLETE_INPUT_READBACK.json',enc(reader.finish()))
 transport=put(out/'TRANSPORT.json',enc(dict(schema='r54.smallint.original-semantic-inputs-exact-transport.v1',payloads=payloads,metadata=metadata,pages=all_pages)))
 report=dict(schema='r54.smallint.original-semantic-input-recovery-report.v1',status='PASS_COMPLETE_FIXED_ORIGINAL_INPUT_TRANSPORT_ONLY',controller=q['controller'],request=pin(enc(q)),metadata=metadata,payloads={k:{n:v for n,v in r.items()if n!='pages'}for k,r in payloads.items()},transport=transport,complete_input_readback=readback,original_alias_rows=1046,prior_physical_index_alias_relation=dict(index=prior_physical_row,logical=prior_alias_logical,actual=actual(prior_alias_logical),complete_identity=PRIOR_PHYSICAL),requested_source_payloads=len(payloads),only_requested_alias_targets_read=True,original_HIA_parser_executed=False,semantic_models_executed=False,compiler_linker_native_executed=False,full_SOURCE_admission=None,resource=RESOURCE,elapsed_seconds=time.monotonic()-wall,cpu_seconds=time.process_time()-cpu,maximum_rss_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss)
 report_row=put(out/'REPORT.json',enc(report));print(json.dumps(dict(status=report['status'],report=report_row,transport=transport,payloads=len(payloads),pages=len(all_pages)),sort_keys=True),flush=True)

if __name__=='__main__':main(parse(sys.stdin.buffer.read()))
