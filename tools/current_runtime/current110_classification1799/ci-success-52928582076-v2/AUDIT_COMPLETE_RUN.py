"""Complete original CI archive readback after executor reset; no native rerun."""
from pathlib import Path, PurePosixPath
import argparse, gzip, hashlib, json, stat, time, types, zipfile

RUN = '52928582076'
HEAD = '315418f267529e5f82f6b57087161df5f2250b58'
ARCHIVES = {
 'complete.zip': (79777298, '0b50e1ad9e4395411bf3e54d5b9ac425d820050c47ad8ac2294019f4917f0529', 36325, 289893072),
 'references.zip': (41069369, '99b702caed2ac2317ec8989f2d22696bc7a7eb3fdc4f6cc683415304a42f9630', 405, 55924881),
}
FIELDS = ('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns','st_uid','st_gid')
def need(v,m):
 if not v: raise ValueError(m)
def pin(b): return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def ident(row): return {k:row[k] for k in ('bytes','sha256')}
def enc(j): return (json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(root,name,b):
 p=root/name;p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb') as f:f.write(b)
 need(p.read_bytes()==b,'whole output readback '+name)
 return dict(path=str(p),**pin(b))
def version(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode)and s.st_nlink==1,'ordinary single-link artifact')
 return [getattr(s,k)for k in FIELDS]
def digest(p):
 with p.open('rb')as f:return dict(bytes=p.stat().st_size,sha256=hashlib.file_digest(f,'sha256').hexdigest())
def census(p,out):
 size,sha,count,total=ARCHIVES[p.name];before=version(p)
 need(digest(p)==dict(bytes=size,sha256=sha),'whole original ZIP identity')
 rows={}
 with zipfile.ZipFile(p)as z:
  need(len(z.infolist())==count,'whole original ZIP member population')
  for info in z.infolist():
   name=info.filename;n=PurePosixPath(name)
   need(not n.is_absolute()and str(n)==name and all(x not in ('','.','..')for x in n.parts)and name not in rows and not info.is_dir()and stat.S_IFMT(info.external_attr>>16)in(0,stat.S_IFREG),'unique ordinary whole ZIP member')
   h=hashlib.sha256();g=hashlib.sha1(b'blob '+str(info.file_size).encode()+b'\0');length=0
   with z.open(info)as f:
    while True:
     b=f.read(65536)
     if not b:break
     h.update(b);g.update(b);length+=len(b)
   need(length==info.file_size,'whole original decoded bytes, CRC and EOF')
   rows[name]=dict(bytes=length,sha256=h.hexdigest(),git_blob_sha1=g.hexdigest(),crc32=info.CRC,compressed_bytes=info.compress_size)
 need(sum(r['bytes']for r in rows.values())==total and version(p)==before and digest(p)==dict(bytes=size,sha256=sha),'all original archive bytes unchanged')
 raw=enc(dict(schema='heptatorch.complete-original-zip-census.v2',archive=ident(digest(p)),members=rows));packed=gzip.compress(raw,compresslevel=6,mtime=0)
 need(gzip.decompress(packed)==raw,'whole census round trip')
 output=put(out,'censuses/'+p.name+'.json.gz',packed)
 return rows,dict(original=dict(bytes=size,sha256=sha),members=count,expanded_bytes=total,physical_version=before,census_compressed=pin(packed),census_decoded=pin(raw)),output

def main():
 p=argparse.ArgumentParser(allow_abbrev=False)
 for name in ('archives','helper','official-run','official-jobs','output'):p.add_argument('--'+name,type=Path,required=True)
 a=p.parse_args();need(not a.output.exists(),'fresh independent complete readback');a.output.mkdir(parents=True);started=time.monotonic()
 rr=a.official_run.read_bytes();jr=a.official_jobs.read_bytes();run=json.loads(rr);jobs=json.loads(jr)
 need(str(run['id'])==RUN and run['head_sha']==HEAD and run['status']=='completed'and run['conclusion']=='success','whole original official successful run')
 need(jobs['total_count']==len(jobs['jobs'])==1 and jobs['jobs'][0]['id']==163865565453 and jobs['jobs'][0]['status']=='completed'and jobs['jobs'][0]['conclusion']=='success','whole original successful job')
 helper=a.helper.read_bytes();need(pin(helper)==dict(bytes=13793,sha256='cc3ece535f95df61c245cc14f851ad0261681c322f7c9bd339b4224b5d1139da'),'exact committed complete shard reader')
 H=types.ModuleType('original_complete_inventory_reader');H.__file__=str(a.helper);exec(compile(helper,H.__file__,'exec'),H.__dict__)
 outputs=[put(a.output,'official/RUN.json',rr),put(a.output,'official/JOBS.json',jr),put(a.output,'controls/BOUNDED_CLASSIFICATION_INVENTORIES.py',helper)]
 inventories={};bindings={}
 for name in ARCHIVES:
  inventories[name],bindings[name],row=census(a.archives/name,a.output);outputs.append(row)
 with zipfile.ZipFile(a.archives/'complete.zip')as z,zipfile.ZipFile(a.archives/'references.zip')as ref:
  raw_capture=z.read('READBACK.json');capture=H.parse(raw_capture);copied=capture['complete_files']
  need(capture['status']=='COMPLETE_CAPTURE'and capture['run_id']==RUN and capture['head']==HEAD and capture['entire_inventory_unchanged']and not capture['invalid_reports']and not capture['missing_reports'],'whole successful capture')
  need(set(copied)=={n[len('native-root/'):]for n in inventories['complete.zip']if n.startswith('native-root/')}and len(copied)==36323,'closed original complete native file set')
  for name,row in copied.items():
   need(ident(row)==ident(inventories['complete.zip']['native-root/'+name])and row['complete_copy_readback'],'every complete captured native file')
   for key in ('original_version','artifact_version'):need(len(row[key])==9 and row[key][4]==row['bytes']and stat.S_ISREG(row[key][2]),'all nine original physical fields')
  need(sum(r['bytes']for r in copied.values())==capture['complete_bytes']==262319882,'whole original capture bytes')
  observed={}
  for name,row in capture['actual_report_observations'].items():
   raw=z.read('native-root/'+name);j=H.parse(raw)
   need(pin(raw)==row['file']and j['status']==row['status']==row['expected_status']and j['schema']==row['schema'],'entire successful report '+name)
   observed[name]=dict(file=pin(raw),status=j['status'],schema=j['schema']);outputs.append(put(a.output,'original/native-root/'+name,raw))
  need(len(observed)==10,'all ten original required reports')
  worker=H.parse(z.read('native-root/classification1799/REPORT.json'));pipeline=H.parse(z.read('native-root/classification1799-launch/REPORT.json'));numerical=H.parse(z.read('native-root/classification1799/actual-numerical/REPORT.json'))
  reference_raw=ref.read('references/REPORT.json');reference=H.parse(reference_raw)
  for j in (worker,pipeline,reference):need((j['cases'],j['calls'],j['error_calls'])==(1799,5397,0)and j['run_id']==RUN and j['head']==HEAD,'actual whole 1799/5397/0 populations')
  need(numerical['cases']==1799 and numerical['calls']==5397 and numerical['native_executed']and numerical['actual_torch_comparison'],'complete actual native comparison')
  need(reference['both_genuine_reference_populations_executed']and pin(reference_raw)==ident(pipeline['reference_pipeline']),'actual independent reference binding')
  need(pipeline['source_populations']==dict(original=731,additional=1068,total=1799),'both entire original populations')
  expected=dict(original_aggregate_runtime_seconds=1200,original_aggregate_memory_bytes=4<<30,original_allocation_test_bytes=24<<20,original_per_frame_seconds=120,nice=19,original_cases=731,original_calls=2193,additional_cases=1068,additional_calls=3204,total_cases=1799,total_calls=5397)
  need(all(worker['execution'][k]==v for k,v in expected.items()),'original limits and populations unchanged')
  limits=worker['limits'];need((limits['runtime_max_seconds'],limits['aggregate_memory_max_bytes'],limits['nice'])==(1200,4<<30,19)and limits['properties']['KillMode']=='control-group'and limits['systemctl_stderr']=='','actual original aggregate cgroup observations')
  child=H.parse(z.read('native-root/classification1799/CHILD.json'))
  need(child==worker['process']and child['exit_code']==0 and child['stdout_EOF']and child['stderr_EOF']and child['stderr']['bytes']==0 and child['child_reaped']and child['all_child_processes_terminated'],'complete successful actual child terminal')
  for key in ('stdin','stdout','stderr'):
   name=str(PurePosixPath(child[key]['path']).relative_to(PurePosixPath(capture['source_root'])))
   need(ident(child[key])==ident(copied[name])and child[key]['version']==copied[name]['original_version'][:7],'whole actual child stream and original physical version')
  image=ident(inventories['complete.zip']['native-root/native/result/cold/heptatorch'])
  need(image==dict(bytes=16756736,sha256='8f898d43946becbf2f8b0627621cc6d36c3e29645ff16cca84411cf52e0f263d')and numerical['cold']['native']==image,'entire actual native image')
  inventory=H.parse(z.read('native-root/classification1799/COMPLETE_NUMERICAL_OUTPUTS.json'));stage=a.output/'collections';stage.mkdir()
  names=[n for n in inventories['complete.zip']if n.startswith(('native-root/classification1799/complete-input-files/','native-root/classification1799/complete-numerical-files/'))]
  need(len(names)==62,'all sixty shards and both original indexes')
  for name in names:outputs.append(put(stage,name[len('native-root/classification1799/'):],z.read(name)))
  verified=H.verify_stage(stage,worker,inventory,copied=copied)
  need(verified==worker['complete_inventory_readback']==pipeline['complete_inventory_readback']==capture['complete_inventory_readback'],'exact original complete collection replay across all four records')
  reference_capture=H.parse(ref.read('READBACK.json'));ref_rows={r['name']:r for r in reference_capture['complete_files']}
  need(len(ref_rows)==404 and set(ref_rows)==set(inventories['references.zip'])-{'READBACK.json'},'closed complete reference capture')
  for name,row in ref_rows.items():need(row['copied_complete_bytes']and row['file']==ident(inventories['references.zip'][name]),'every whole captured reference file')
  need(reference_capture['complete_bytes_copied']==sum(r['file']['bytes']for r in ref_rows.values())==55652851,'all actual reference capture bytes')
  joined=dict(original_native_input_rows=0,original_reference_input_rows=0,external_original_records=0)
  def join_input(_,row):
   prefix=capture['source_root']+'/'
   if row['path'].startswith(prefix):
    name=row['path'][len(prefix):]
    if name in copied:
     need(ident(row)==ident(copied[name])and row['version']==copied[name]['original_version'][:7],'input whole native content and original version');joined['original_native_input_rows']+=1;return
   for marker,prefix in [('/heptatorch-classification1799-references-'+RUN+'-1/','references/'),('/heptatorch-reference-environment-'+RUN+'-1/','')]:
    if marker in row['path']:
     name=prefix+row['path'].split(marker,1)[1]
     if name in ref_rows:
      item=ref_rows[name];need(ident(row)==item['file']and row['version']==item['original_version'][:7],'input whole reference content and original version');joined['original_reference_input_rows']+=1;return
   joined['external_original_records']+=1
  H.read_collection(stage,worker['input_files'],'complete-input-files',visit=join_input)
  need(sum(joined.values())==36815,'every original input accounted for, including external records')
  outputs.append(put(a.output,'original/READBACK.json',raw_capture))
  for name in ['classification1799/CHILD.json','classification1799/COMPLETE_NUMERICAL_OUTPUTS.json','classification1799/child.stdout','classification1799/child.stderr','classification1799/EMPTY_STDIN']:outputs.append(put(a.output,'original/native-root/'+name,z.read('native-root/'+name)))
  for name in ['REPORT.json','READBACK.json','references/REPORT.json','references/reference-binding/REPORT.json','references/stage-original731/REPORT.json','references/stage-additional1068/REPORT.json']:outputs.append(put(a.output,'original/references/'+name,ref.read(name)))
 for name,(size,sha,_,_)in ARCHIVES.items():need(digest(a.archives/name)==dict(bytes=size,sha256=sha)and version(a.archives/name)==bindings[name]['physical_version'],'final whole input ZIP identity')
 need(a.helper.read_bytes()==helper and a.official_run.read_bytes()==rr and a.official_jobs.read_bytes()==jr,'reader and official observations unchanged')
 report=dict(schema='heptatorch.root.classification1799.complete-success-readback.v2',status='PASS_COMPLETE_ORIGINAL_CI_ARTIFACTS_AND_ALL_COLLECTIONS',run_id=RUN,head=HEAD,archives=bindings,whole_members=36730,whole_expanded_bytes=345817953,native_files=len(copied),native_capture_bytes=262319882,reference_captured_files=len(ref_rows),helper=pin(helper),official_run=pin(rr),official_jobs=pin(jr),actual_report_observations=observed,actual_cases=1799,actual_calls=5397,actual_error_calls=0,actual_native=image,original_execution_limits=expected,actual_child_elapsed_seconds=child['elapsed_seconds'],actual_worker_elapsed_seconds=worker['elapsed_seconds'],actual_pipeline_elapsed_seconds=pipeline['elapsed_seconds'],original_collection_validation=verified,original_input_joins=joined,original_physical_records_preserved=True,original_physical_host_reread=False,native_or_reference_execution_performed=False,whole_original_zip_streams_embedded=False,full_SOURCE_admission=None,original3043_qualification=None,full_pytorch_rewrite_complete=False,elapsed_seconds=time.monotonic()-started)
 outputs.append(put(a.output,'ROOT_COMPLETE_AUDIT.json',enc(report)));put(a.output,'COMPLETE_OUTPUTS.json',enc(dict(files=outputs)))
 print(json.dumps(dict(status=report['status'],report=pin(enc(report)),whole_members=36730,actual_cases=1799,actual_calls=5397,output_files=len(outputs),elapsed_seconds=report['elapsed_seconds']),sort_keys=True))

if __name__=='__main__':main()
