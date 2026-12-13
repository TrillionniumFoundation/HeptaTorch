#!/usr/bin/env python3
"""Independently restore existing 1420e metadata, never execute product code."""
import base64,hashlib,json,os,stat,zlib
from pathlib import Path
ROOT=Path('/dev/shm/heptatorch-nativeops-96be4b2d/native14159-14167-v1')
INDEX_SHA='4d5fb299c3011afdb244fd208b371fe03e9a09949daa1b0fae61b60a8fb285ee'
OUT=Path('/dev/shm/ht-root-native-detach-full-report-review-v1')
def need(value,message):
 if not value:raise AssertionError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def git(raw):return hashlib.sha1(('blob '+str(len(raw))+'\0').encode()+raw).hexdigest()
def regular(path):
 s=path.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,'ordinary single-link '+str(path));return s
def write(path,raw):
 fd=os.open(path,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
 with os.fdopen(fd,'wb')as f:f.write(raw);f.flush();os.fsync(f.fileno())
 need(path.read_bytes()==raw,'whole new artifact');return dict(path=str(path),bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw))
def info(path):
 s=regular(path);h=hashlib.sha256();n=0
 with path.open('rb')as f:
  for block in iter(lambda:f.read(1<<20),b''):h.update(block);n+=len(block)
 need(n==s.st_size,'whole file size')
 return dict(path=str(path),bytes=n,sha256=h.hexdigest(),mode=stat.S_IMODE(s.st_mode))
def main():
 indexraw=(ROOT/'index.original.json').read_bytes();need(len(indexraw)==51399 and sha(indexraw)==INDEX_SHA,'whole original index')
 index=json.loads(indexraw);need(index['original_files']==2 and index['original_bytes']==33873999,'exact two report domain')
 expected=json.loads("[{\"batch_start\":0,\"parts\":4,\"bytes\":245135,\"sha256\":\"7c479c40da530a6f592fc0172434a82097948506caba12bb4c591f5553cd9ee8\",\"git_blob_sha1\":\"d629c60b2d6d6c689c91aaab902c6284e1b0f99e\",\"actual_created_and_whole_fetched\":true},{\"batch_start\":4,\"parts\":4,\"bytes\":245135,\"sha256\":\"fea4b87ce95d599ecf3182fee348b468faba6d8dde038672efdea9c15aa086a2\",\"git_blob_sha1\":\"d78c4b605bcfb00d29e7905ab6184cd9ef7897a8\",\"actual_created_and_whole_fetched\":true},{\"batch_start\":8,\"parts\":4,\"bytes\":245137,\"sha256\":\"885be9aaad405575be96c31e93b4b078973786e86013eedd7b78d3542d6abd1b\",\"git_blob_sha1\":\"2404f90ced3ce8ca33343b48c1df69996f033528\",\"actual_created_and_whole_fetched\":true},{\"batch_start\":12,\"parts\":4,\"bytes\":245140,\"sha256\":\"eac494426a7ae692a060da52ed9f02619f433a2cb65f0fcb2f993b64d7824519\",\"git_blob_sha1\":\"ed7fa5751839b2da078a843cb659001665bd7848\",\"actual_created_and_whole_fetched\":true},{\"batch_start\":16,\"parts\":4,\"bytes\":245140,\"sha256\":\"87411e28280c01530bde184d99413f4e2d1a1d1a3c444b49f71e842c58580d0c\",\"git_blob_sha1\":\"6314f02f9ab46f4c00c14499de6e13218789aa36\",\"actual_created_and_whole_fetched\":true},{\"batch_start\":20,\"parts\":4,\"bytes\":245140,\"sha256\":\"a1d8a8e2580153ab33efb686a49cd6805d4def021ad5086607c4bd322d5335c2\",\"git_blob_sha1\":\"ecfcdd893ef24e6851e3abc4813ccb89ac46b481\",\"actual_created_and_whole_fetched\":true},{\"batch_start\":24,\"parts\":4,\"bytes\":245140,\"sha256\":\"954a5e4d4b1b4c5094c342dd8396fd5106a2b9baa0f8592ec18d685c382c6176\",\"git_blob_sha1\":\"3c3492148bcfa186293a684cc47176a24656ab46\",\"actual_created_and_whole_fetched\":true},{\"batch_start\":28,\"parts\":4,\"bytes\":245140,\"sha256\":\"d2777ce57abbe03672e681db1b16adf33a89d8393e91c49d19bb9ceee8e3c7be\",\"git_blob_sha1\":\"9978a7e608adcdc15c3f1dfec1b33a782b95727a\",\"actual_created_and_whole_fetched\":true},{\"batch_start\":32,\"parts\":4,\"bytes\":245140,\"sha256\":\"85b5542e29ae37a7812086c37a27524bb3a083e5484c0eb3cf7dc571dbc51a4e\",\"git_blob_sha1\":\"778b3bb3d98e1c7bcf01bd840c852c3f7dc05769\",\"actual_created_and_whole_fetched\":true},{\"batch_start\":36,\"parts\":4,\"bytes\":245140,\"sha256\":\"9ba147cf73f58eb8066c68272e9960f643c4cb1a413ddc3ef265e5652d2bfd0a\",\"git_blob_sha1\":\"2650e720dacbbf2d5b67216672b2c87a67f01c4b\",\"actual_created_and_whole_fetched\":true},{\"batch_start\":40,\"parts\":4,\"bytes\":245140,\"sha256\":\"93f37b999ba9483e1075862b5d5c31362141fcf11c1388946971dafdd23fe0fb\",\"git_blob_sha1\":\"9734cf7eef374750dda0ec48d6a993f0d01ba11c\",\"actual_created_and_whole_fetched\":true},{\"batch_start\":44,\"parts\":4,\"bytes\":245140,\"sha256\":\"70eb7e259b69f6690599ad5aca75e9d5e964217251ebb73e08d96b104c31bfad\",\"git_blob_sha1\":\"389ab60ca2f3e034d4c61af50604bc4df13a977f\",\"actual_created_and_whole_fetched\":true},{\"batch_start\":48,\"parts\":4,\"bytes\":196383,\"sha256\":\"3cb6764e83ce88d834b8eac98189b5c8ac191afe2f705b291bbced7dc926621c\",\"git_blob_sha1\":\"113ee302453864dc00fe13d3754854802c833929\",\"actual_created_and_whole_fetched\":true},{\"batch_start\":52,\"parts\":4,\"bytes\":245136,\"sha256\":\"21c6d6f49670885005b10658bd1867b1be615c5cc90b016839210f59c9b672ec\",\"git_blob_sha1\":\"4b144cfc7a50e95042404efea65abc65d438f708\",\"actual_created_and_whole_fetched\":true},{\"batch_start\":56,\"parts\":4,\"bytes\":245136,\"sha256\":\"688df7332934bcf1675098996276da4fd8f20a8a523c77cfa3596911fb0a45b9\",\"git_blob_sha1\":\"93e549807d6dcdf2c1beff05ae390992179cd4c1\",\"actual_created_and_whole_fetched\":true},{\"batch_start\":60,\"parts\":4,\"bytes\":245138,\"sha256\":\"1d80e89e03a222780d84e49dddfdf80cd5caad0013f6315e685d492cda019d21\",\"git_blob_sha1\":\"c3037a977bc55c7912554206eefe6981558e10fc\",\"actual_created_and_whole_fetched\":true},{\"batch_start\":64,\"parts\":4,\"bytes\":245140,\"sha256\":\"35742e309488a79b84ab4fe1ad7a0a86b0a18e0813dccfcea074972af24a0314\",\"git_blob_sha1\":\"d2a74823a0f1cfa07e18cd845a6262937d4b30e0\",\"actual_created_and_whole_fetched\":true},{\"batch_start\":68,\"parts\":4,\"bytes\":245140,\"sha256\":\"55ca596cd75a3b7602e5cebbecdf2e82de60cdeacc7df0aeacf29662cfce0855\",\"git_blob_sha1\":\"15264232f391bf2ecbb1fe0ebe619f8621557f69\",\"actual_created_and_whole_fetched\":true},{\"batch_start\":72,\"parts\":4,\"bytes\":245140,\"sha256\":\"0e18a9a2a2862b9459253a716e994f006f2f71b8312c8153398c4b8a4ce32c2b\",\"git_blob_sha1\":\"fe340e683560de1225c43b94fb522a59acd94574\",\"actual_created_and_whole_fetched\":true},{\"batch_start\":76,\"parts\":4,\"bytes\":245140,\"sha256\":\"23d237c117848106f77f54728aa1872566430b503d23f31088fa6d23033389e8\",\"git_blob_sha1\":\"19d0af523482804f8456016598f3f44c54227ac2\",\"actual_created_and_whole_fetched\":true},{\"batch_start\":80,\"parts\":4,\"bytes\":245140,\"sha256\":\"70fba9655341e74babcb752cf05040e9c205bc833f41a09a633f6a7533356b27\",\"git_blob_sha1\":\"0068fd0ff4d5d19392774dab88fcfea70a7283f9\",\"actual_created_and_whole_fetched\":true},{\"batch_start\":84,\"parts\":4,\"bytes\":245140,\"sha256\":\"e7312f170ffb6f61062c6e2093f922d5763706b9a153b4061766ab2a77862cca\",\"git_blob_sha1\":\"331f4f76d2658f2663646d13f11503a6f14f0713\",\"actual_created_and_whole_fetched\":true},{\"batch_start\":88,\"parts\":4,\"bytes\":245140,\"sha256\":\"1f5baec07dd72ddd94ac547b9283f0b0edfe10fc56fd1ff898bfa89cebf85466\",\"git_blob_sha1\":\"1caf9f1e86259bd4bf2da233eb7b40b825c79bfd\",\"actual_created_and_whole_fetched\":true},{\"batch_start\":92,\"parts\":4,\"bytes\":245140,\"sha256\":\"73cbde3f704a669f27ef2910fa4b09c0b2fbbc859500bd19ad5e7bedec494727\",\"git_blob_sha1\":\"fd6ceda0b197429410299ed887f734283c3bd576\",\"actual_created_and_whole_fetched\":true},{\"batch_start\":96,\"parts\":4,\"bytes\":245140,\"sha256\":\"a184afe604f631d3cced0160bd59921472872e07c472e9be93e1f46b8744615f\",\"git_blob_sha1\":\"99591ea2bda2403ce67186faa60ca8af80103ee8\",\"actual_created_and_whole_fetched\":true},{\"batch_start\":100,\"parts\":1,\"bytes\":31245,\"sha256\":\"34d6832708ba75d554b088e6f5b3d8688616835973d94734c329c2d2a409ba47\",\"git_blob_sha1\":\"4ded61d874c6039888e0c82d0811a5ea91ea894b\",\"actual_created_and_whole_fetched\":true}]");need(len(expected)==26,'26 original SDK batches')
 need(not OUT.exists(),'one fresh local restore directory');OUT.mkdir(mode=0o700)
 partlist=[(i,p)for i,row in enumerate(index['files'])for p in row['parts']]
 need(len(partlist)==101,'all101 parts')
 packed_paths=[OUT/('report-%04d.zlib'%i)for i in range(2)]
 streams=[os.fdopen(os.open(p,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600),'wb')for p in packed_paths]
 digests=[hashlib.sha256(),hashlib.sha256()];totals=[0,0];batch_inputs=[];parts=0
 try:
  for item in expected:
   start=item['batch_start'];path=ROOT/'transport1420e-batches'/('part-batch-%04d.json'%start)
   raw=path.read_bytes();regular(path)
   need(len(raw)==item['bytes']and sha(raw)==item['sha256']and git(raw)==item['git_blob_sha1'],'whole original batch capsule')
   cap=json.loads(raw);need(cap['batch_start']==start,'exact original batch number')
   sdk=cap['original_SDK'];need(not sdk.get('isError',False),'positive original SDK')
   payload=json.loads(''.join(c['text']for c in sdk['content']if c['type']=='text'))
   rows=payload['files'];wanted=partlist[start:start+4]
   need(not payload['truncated']and len(rows)==len(wanted),'complete original four-file response')
   found={r['path']:r for r in rows};need(len(found)==len(rows)and set(found)=={p['path']for _,p in wanted},'exact original path set')
   need(cap['request']['paths']==[p['path']for _,p in wanted],'whole exact original read request')
   for obj,p in wanted:
    r=found[p['path']];text=r['text'].encode()
    need(r['eof']and r['size']==p['bytes']==len(text)and r['sha256']==p['sha256']==sha(text),'whole original part text')
    decoded=base64.b64decode(text,validate=True)
    need(base64.b64encode(decoded)==text and len(decoded)==p['raw_bytes']and sha(decoded)==p['raw_sha256'],'whole exact compressed part bytes')
    need(totals[obj]==p['offset'],'complete contiguous original compressed offsets')
    streams[obj].write(decoded);digests[obj].update(decoded);totals[obj]+=len(decoded);parts+=1
   batch_inputs.append(dict(path=str(path),bytes=len(raw),sha256=sha(raw),git_blob_sha1=git(raw)))
  for f in streams:f.flush();os.fsync(f.fileno())
 finally:
  for f in streams:f.close()
 need(parts==101,'all original part bytes restored')
 results=[]
 for i,row in enumerate(index['files']):
  need(totals[i]==row['compressed_bytes']and digests[i].hexdigest()==row['compressed_sha256'],'whole compressed bytes and hash')
  original=row['original'];target=OUT/('report-%04d.original.json'%i)
  decoder=zlib.decompressobj();h=hashlib.sha256();n=0;packed_hash=hashlib.sha256();packed_n=0
  fd=os.open(target,os.O_WRONLY|os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW,0o600)
  with packed_paths[i].open('rb')as source,os.fdopen(fd,'wb')as output:
   for compressed in iter(lambda:source.read(1<<20),b''):
    packed_hash.update(compressed);packed_n+=len(compressed);pending=compressed
    while True:
     decoded=decoder.decompress(pending,1<<20);n+=len(decoded);need(n<=original['bytes'],'bounded full original extent')
     output.write(decoded);h.update(decoded);pending=decoder.unconsumed_tail
     need(not decoder.unused_data,'one exact original zlib stream')
     if not pending and len(decoded)<1<<20:break
   need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail and decoder.flush()==b'','whole decompressed EOF')
   output.flush();os.fsync(output.fileno())
  need(n==original['bytes']and h.hexdigest()==original['sha256'],'whole exact original report')
  need(packed_n==row['compressed_bytes']and packed_hash.hexdigest()==row['compressed_sha256'],'physical compressed reread')
  with target.open('r',encoding='utf-8')as f:report=json.load(f)
  family='half'if i==0 else'f64'
  need(report['status']=='PASS_SELECTED_ENTRY_ONLY'and report['native_children']==1 and report['selected_continuation_only']is True,'actual selected-entry report')
  need(report['original_entry_requests']==(239 if i==0 else 87)and report['separate_detach_lifecycle_cases']==(2 if i==0 else 1),'exact original entry and separate lifetimes')
  need(report['predecessor_full_suite_status']=='FAIL'and report['full47_native_PASS_claimed'if i==0 else'full48_native_PASS_claimed']is False,'old full suite failure retained')
  need(report['all_inputs_unchanged']is True and report['native_executed']is True and report['Torch_executed']is False and report['compiler_executed']is False,'actual no-new-reference/build result')
  group=report['entry_groups'][0];need(len(report['entry_groups'])==1 and group['status']=='PASS'and group['error']is None,'one actual successful original entry')
  need(len(group['checks'])==(11539 if i==0 else 3468),'all original check rows')
  need(all(c['passed']is True and c['actual']==c['expected']for c in group['checks']),'all15007 actual expected checks exact')
  need(len(group['operations'])==(239 if i==0 else 87)and all(o['actual_status']==o['expected_status']for o in group['operations']),'all326 original statuses')
  successes=sum(o['actual_status']==0 for o in group['operations']);need(successes==(96 if i==0 else 28),'actual success partition')
  transport=group['transport'];need(transport['status']=='PASS'and transport['exit_code']==0 and transport['errors']==[]and not transport['forced_cleanup']and transport['stdout_EOF']and transport['stderr_EOF']and transport['extra_stdout_bytes']==transport['stderr_bytes']==0,'full native stream')
  need(transport['actual_proc_exe_sha256']==transport['selected_native_sha256']==report['native_sha256']and transport['selected_image_unchanged'],'same actual mapped image')
  need(report['numeric_groups']==report['boundary_cases']==report['allocation_controls']==[]and report['selected_expected_counts']==[0,0,1,0],'no unselected groups run')
  lifetimes=group['details']['dense_detach_lifecycle'];need(len(lifetimes)==(2 if i==0 else 1),'independent lifetimes')
  for case,dtype in zip(lifetimes,[5,6]if i==0 else[4]):
   d=case['details'];need(case['status']=='PASS'and case['spec']['dtype']==dtype and case['two_mutations']==case['public_releases']==2 and case['stale_source_refusals']==1,'lifecycle scope')
   need(case['numerical_expected_words_from_actual_reference']and not case['old_entry_census_changed'],'no invented numerical reference')
   need(all(d[k]is True for k in ['distinct_Tensor','shared_Storage_and_Version','source_all_fields_unchanged','fourteen_fields']),'original complete Tensor observations')
   need(all(d['physical'][k]is True for k in ['all84_output_words','all8_complete_tables','all_old84_nodes']),'original full Owner observations')
   need([m['phase']for m in d['mutations']]==['input_mutation','detached_mutation'],'two directions')
   for mutation in d['mutations']:
    v=mutation['physical'];need(v['after_version']==v['before_version']+1 and v['storage']==d['physical']['storage']and v['version']==d['physical']['version'],'shared increment')
    need(v['all84_nodes_unchanged']and v['all8_complete_tables']and bool(v['full_Owner_bytes']),'mutation full Owner observation')
   first=d['source_release']['physical'];last=d['final_release']['physical'];need(first['removed_Storage']==[]and last['removed_Storage']==[d['physical']['storage']],'Storage survives first and ends at last release')
   need(all(v[k]is True for v in [first,last]for k in ['all84_retired_words','all8_complete_tables','all_other_nodes_unchanged']),'both full release observations')
  need(group['cleanup_owner']['checks']['live_nodes']==0 and group['cleanup_owner']['checks']['unrooted_strong_cycles']==[],'final no live roots or cycles')
  need(report['full_project_status']=='HOLD'and report['full_dtype_gate_closed']is False and report['full_transition_recomputed']is False,'full qualification limits')
  report['root_complete_report_verification']={'all_original_checks_exact':len(group['checks']),'all_original_statuses_exact':len(group['operations']),'success':successes,'refusal':len(group['operations'])-successes,'lifecycle_cases':len(lifetimes),'cleanup_live_nodes':0,'actual_original_build_inputs_rechecked_field':report['cold_admission']['actual_original_build_inputs_rechecked'],'new_product_execution':False}
  summary={k:v for k,v in report.items()if isinstance(v,(int,float,bool))or v is None or isinstance(v,str)and len(v)<256}
  collections={k:dict(type=type(v).__name__,length=len(v))for k,v in report.items()if isinstance(v,(dict,list))}
  results.append(dict(family=family,original=original,local=info(target),compressed=info(packed_paths[i]),summary=summary,root_complete_report_verification=report['root_complete_report_verification'],top_level_collections=collections,top_level_keys=sorted(report)))
  del report
 result=dict(status='PASS_EXACT_EXISTING_NATIVE_REPORT_BYTES_RESTORED',index=dict(bytes=len(indexraw),sha256=sha(indexraw),path=str(ROOT/'index.original.json')),original_files=2,original_bytes=sum(x['local']['bytes']for x in results),original_SDK_batches=26,parts=parts,compressed_bytes=sum(totals),batch_inputs=batch_inputs,reports=results,Python_preserved_original_64_bit_integers=True,product_or_reference_reexecuted=False,H_dispatched=False,historical_full_suites_rewritten=False)
 pin=write(OUT/'local-byte-validation-report.json',(json.dumps(result,sort_keys=True,indent=2,allow_nan=False)+'\n').encode())
 print(json.dumps(dict(validation_report=pin,reports=[dict(family=r['family'],local=r['local'],summary=r['summary'],collections=r['top_level_collections'])for r in results]),sort_keys=True))
if __name__=='__main__':main()
