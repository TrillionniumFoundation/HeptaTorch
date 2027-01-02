#!/usr/bin/env python3
"""Preserve one completed D7 optimizer cohort and exact fixed inputs; no execution."""
import argparse,base64,hashlib,json,os,stat,zipfile
from pathlib import Path
D=Path(__file__).resolve().parent
T=Path('/tmp/heptatorch-precision-d7-optimizer-regressions-v1')
O=Path('/tmp/heptatorch-precision-d7-optimizer-custody-v1')
COHORTS=('layout12','lowp12','rmsprop20','adagrad20','sgd20')
def need(v,m):
 if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def physical(p):
 s=p.lstat();need(stat.S_ISREG(s.st_mode),'regular original');return [str(getattr(s,k))for k in('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')]
def put(p,b):
 p.parent.mkdir(parents=True,exist_ok=True)
 with p.open('xb')as f:need(f.write(b)==len(b),'whole new write');f.flush();os.fsync(f.fileno())
 need(p.read_bytes()==b,'whole readback')
def main():
 ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--cohort',choices=COHORTS,required=True);a=ap.parse_args();dest=O/a.cohort
 need(not dest.exists(),'new capsule identity')
 request=D/'prepared-v1'/(a.cohort+'.REQUEST.json');q=json.loads(request.read_bytes());args=dict(zip(q['arguments'][::2],q['arguments'][1::2]));output=Path(args['--output']);need(output==T/a.cohort/'result','declared unique raw output')
 process=D/('actual-'+a.cohort+'-v1')/'process';terminal=json.loads((process/'TERMINAL.json').read_bytes());report_path=output/'REPORT.json';report=json.loads(report_path.read_bytes())if report_path.is_file()else{}
 need((process/'REQUEST.json').read_bytes()==request.read_bytes(),'exact actual request')
 if report_path.is_file():
  need(terminal.get('worker_report')==pin(report_path.read_bytes()),'terminal joined to complete original report')
  pp=process.parent/'REPORT.json'
  if not pp.exists():put(pp,report_path.read_bytes())
  need(pp.read_bytes()==report_path.read_bytes(),'persistent report exact')
 selected={}
 def add(name,path):
  path=Path(path);need(name not in selected and path.is_file()and not path.is_symlink(),'unique regular original '+name);selected[name]=path
 add('execution/original-request.json',request)
 if report_path.is_file():add('execution/persistent-REPORT.json',process.parent/'REPORT.json')
 for root,label in((process,'process'),(output,'result')):
  for path in sorted(root.rglob('*')):
   if path.is_file():add('execution/'+label+'/'+path.relative_to(root).as_posix(),path)
 for path in sorted((D/'prepared-v1'/a.cohort).iterdir()):
  if path.is_file():add('controls/'+path.name,path)
 for name in('COMPLETE_CLIENT_RELATIONS.json','COMPLETE_CONTROL_RELATIONS.json','NATIVE_MACHINE_IMAGE_BINDING.json'):
  add('common-controls/'+name,D/'prepared-v1'/name)
 for name in('PREPARE_D7_OPTIMIZER_CONTROLS.py','PREPARATION_REPORT.json','CAPTURE_OPTIMIZER_COHORT.py'):
  add('common-controls/'+name,D/name)
 for i,row in enumerate(q.get('control_inputs',[])+[q['worker']]):
  path=Path(row['path']);need(pin(path.read_bytes())==row['content'],'exact request role');add('inputs/request-role-%02d-'%i+path.name,path)
 for key in('--plan','--cases','--reference','--scenarios'):
  if key in args:add('inputs/fixed-'+key[2:]+'/'+Path(args[key]).name,Path(args[key]))
 manifest_path=Path(q['current_client_manifest']['path']);need(pin(manifest_path.read_bytes())==q['current_client_manifest']['content'],'same unified client manifest');add('inputs/client/MANIFEST.json',manifest_path)
 manifest=json.loads(manifest_path.read_bytes());client=Path(args['--client'])/'heptatorch';need(len(manifest)==16 and set(manifest)=={p.relative_to(client).as_posix()for p in client.rglob('*.py')},'all exact client16')
 for name,want in sorted(manifest.items()):
  p=client/name;need(pin(p.read_bytes())==want,'same complete current client');add('inputs/client/heptatorch/'+name,p)
 rows=[]
 for name,p in sorted(selected.items()):
  ph=physical(p);raw=p.read_bytes();need(physical(p)==ph,'stable original');rows.append(dict(member=name,path=str(p),physical_decimal_strings=ph,**pin(raw)))
 total=sum(r['bytes']for r in rows);need(total<=134217728,'original decoded census cap')
 census=dict(schema='heptatorch.D7.optimizer.one-cohort.complete-original-census.v1',cohort=a.cohort,rows=rows,original_count=len(rows),original_bytes=total,observed_worker_status=report.get('status'),observed_terminal_status=terminal.get('status'),completed_cases=report.get('completed_cases'),passed_cases=report.get('passed_cases'),completed_stages=report.get('completed_stages'),completed_states=report.get('completed_states'),frames=report.get('frames'),public53_successes=report.get('public53_successes'),complete_raw_native_and_worker_streams_included=True,whole_fixed_reference_and_client16_included=True,source_image_and_machine_closure='Root separately archives the exact complete113/native65/MACHINE; this capsule includes the complete actual whole-source/native/machine binding.',no_native_Torch_VM_compiler_execution=True)
 cr=enc(census);dest.mkdir(parents=True);put(dest/'MEMBERS.json',cr);archive=dest/'COMPLETE_ORIGINALS.zip'
 with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6)as z:
  for r in rows:
   p=Path(r['path']);need(physical(p)==r['physical_decimal_strings'],'stable at archive');raw=p.read_bytes();need(pin(raw)=={k:r[k]for k in('bytes','sha256','git_blob_sha')},'whole at archive');z.writestr(r['member'],raw)
  z.writestr('MEMBERS.json',cr)
 with zipfile.ZipFile(archive)as z:
  need(z.testzip()is None and len(z.infolist())==len(rows)+1 and set(z.namelist())==set(selected)|{'MEMBERS.json'},'whole ZIP CRC and population');need(z.read('MEMBERS.json')==cr,'exact census')
  for r in rows:
   p=Path(r['path']);raw=p.read_bytes();need(physical(p)==r['physical_decimal_strings']and pin(raw)=={k:r[k]for k in('bytes','sha256','git_blob_sha')},'unchanged complete original');need(z.read(r['member'])==raw,'complete archive inverse')
 raw=archive.read_bytes();need(len(raw)<=16777216,'encoded archive cap');parts=[]
 for i,offset in enumerate(range(0,len(raw),131072)):
  data=raw[offset:offset+131072];part=enc(dict(schema='heptatorch.complete-originals.lossless-transport.v1',offset=offset,base64=base64.b64encode(data).decode(),**pin(data)));name='parts/part-%04d.json'%i;put(dest/name,part);parts.append(dict(path=name,offset=offset,decoded_bytes=len(data),decoded_sha256=pin(data)['sha256'],**pin(part)))
 rebuilt=bytearray()
 for row in parts:
  part=(dest/row['path']).read_bytes();need(pin(part)=={k:row[k]for k in('bytes','sha256','git_blob_sha')},'whole carrier');v=json.loads(part);data=base64.b64decode(v['base64'],validate=True);need(v['offset']==len(rebuilt)and pin(data)=={k:v[k]for k in('bytes','sha256','git_blob_sha')},'decoded carrier contiguous');rebuilt.extend(data)
 need(bytes(rebuilt)==raw,'all carrier inverse')
 index=dict(schema='heptatorch.D7.optimizer.one-cohort.complete-custody-index.v1',cohort=a.cohort,members=pin(cr),zip=pin(raw),original_count=len(rows),original_bytes=total,ZIP_members=len(rows)+1,parts=parts,all_originals_CRC_byte_exact=True,all_carriers_reconstructed_equal=True);put(dest/'INDEX.json',enc(index))
 summary=dict(schema='heptatorch.D7.optimizer.one-cohort.actual-custody.v1',status='PASS_COMPLETE_ORIGINALS_AND_ALL_BYTE_INVERSES',cohort=a.cohort,INDEX=pin(enc(index)),members=pin(cr),zip=pin(raw),original_count=len(rows),original_bytes=total,ZIP_members=len(rows)+1,parts=len(parts),observed_worker_status=report.get('status'),observed_terminal_status=terminal.get('status'),all_original_physical_entities_stable=True,no_native_Torch_VM_compiler_execution=True);put(dest/'REPORT.json',enc(summary));print(json.dumps(summary),flush=True)
if __name__=='__main__':main()
