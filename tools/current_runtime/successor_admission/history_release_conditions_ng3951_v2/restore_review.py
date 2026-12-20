#!/usr/bin/env python3
"""Restore and check all 218 retained records from the first portable full test."""
import argparse,base64,hashlib,io,json,lzma,stat,sys,tarfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from recover import R,enc,pin,oid,ph,read,save,safe
import verify_records as V

def restore(output,core_originals):
 out=Path(output).absolute();out.mkdir(parents=True,exist_ok=False)
 index=json.loads(read(R/'portable-test-index.json'));mraw=read(R/'portable-test-manifest.json');m=json.loads(mraw)
 assert index['schema']=='heptatorch.history-release-v2.portable-test-transport.v1'
 assert m['schema']=='heptatorch.history-release-v2.portable-test-records.v1'and pin(mraw)==index['manifest']
 rows={r['path']:r for r in m['rows']};assert len(rows)==len(m['rows'])==m['files']==index['files']==218
 assert sum(r['bytes']for r in rows.values())==m['bytes']==index['bytes']
 for name,row in rows.items():safe(name);assert type(row['mode'])is int and 0<=row['mode']<=0o777
 data=bytearray()
 assert{r['path']for r in index['parts']}=={str(p.relative_to(R))for p in(R/'portable-test-transport').glob('*.b64')}
 for i,row in enumerate(index['parts']):
  assert row['path']=='portable-test-transport/part-%04d.b64'%i and row['offset']==len(data)
  text=read(R/row['path']);assert pin(text)==row['encoded']and oid(text)==row['git_blob']and text.endswith(b'\n')and b'\n'not in text[:-1]
  part=base64.b64decode(text[:-1],validate=True);assert pin(part)==row['decoded']and base64.b64encode(part)+b'\n'==text;data.extend(part)
 assert pin(bytes(data))==index['archive'];raw=lzma.decompress(data);assert pin(raw)==index['raw_tar']
 seen=set();mapping=[]
 with tarfile.open(fileobj=io.BytesIO(raw),mode='r:')as tar:
  for member in tar:
   assert member.isfile()and member.mode==0o644 and not member.linkname and member.name not in seen;seen.add(member.name)
   body=tar.extractfile(member).read()
   if member.name=='manifest.json':assert body==mraw
   else:
    assert member.name.startswith('files/')and member.name[6:]in rows;name=member.name[6:];row=rows[name]
    assert pin(body)=={k:row[k]for k in('bytes','sha256')}
    q=out/'records'/safe(name);save(q,body,row['mode'])
    mapping.append(dict(path=name,bytes=row['bytes'],sha256=row['sha256'],mode=row['mode'],new_physical=ph(q.lstat())))
 assert seen=={'manifest.json'}|{'files/'+name for name in rows}
 record=out/'records';actual=record/'fresh-execution';control=record/'fresh-control'
 assert read(record/'publication-inputs-before.json')==read(record/'publication-inputs-after.json')
 for row in json.loads(read(record/'publication-inputs-before.json')):
  rel=Path(row['path']).relative_to(m['captured_publication_root']);safe(rel.as_posix());q=R/rel
  assert pin(read(q))=={k:row[k]for k in('bytes','sha256')}and stat.S_IMODE(q.stat().st_mode)==row['mode']
 assert read(actual/'inputs-before.json')==read(actual/'inputs-after.json')
 for name,want in V.GOLD.items():assert pin(read(actual/name))==want
 for p in sorted((actual/'executed-sources').rglob('*')):
  if p.is_dir():continue
  assert read(p)==read(Path(core_originals)/'history-v2'/p.relative_to(actual/'executed-sources'))
 term=json.loads(read(control/'terminal.json'));request=json.loads(read(control/'request.json'));report=json.loads(read(actual/'report.json'));overall=json.loads(read(record/'report.json'))
 assert term['exit_code']==0 and term['timeout']is False and term['exception']is None and term['stdout_EOF']and term['stderr_EOF']and term['stderr']['bytes']==0
 for stream in('stdout','stderr'):assert pin(read(control/stream))==term[stream]
 assert json.loads(read(control/'stdout'))==report and report['actual_control_count']==60
 V.assertion_flags(report);assert report['status']=='PASS_CONDITIONAL_HISTORY_RELEASE_V2_WITH_EXPLICIT_LAYOUT'
 assert request['timeout_seconds']==300 and request['argv'][1:4]==['-I','-S','-B']
 assert request['source']==pin(read(actual/'executed-sources/run_proof.py'))
 assert request['recover']==pin(read(record/'executed-publication-source/recover.py'))and request['verifier']==pin(read(record/'executed-publication-source/verify_records.py'))
 assert read(record/'executed-publication-source/recover.py')==read(R/'recover.py')
 assert read(record/'executed-publication-source/verify_records.py')==read(R/'verify_records.py')
 assert overall['status']=='PASS_COMPLETE_RESTORE_AND_FRESH_CONDITIONAL_PROOF'and overall['restored_files']==771 and overall['restored_logical_bytes']==82277357
 assert overall['new_actual']==term and overall['whole_four_report_golds_equal']is True
 V.assertion_flags(overall);counts=V.controls(actual)
 restored=json.loads(read(record/'restored-files.json'));assert restored['logical_files']==771
 for row in restored['rows']:
  q=Path(core_originals)/safe(row['path'])
  assert pin(read(q))=={k:row[k]for k in('bytes','sha256')}and stat.S_IMODE(q.stat().st_mode)==row['mode']
 for row in mapping:
  q=record/row['path'];assert pin(read(q))=={k:row[k]for k in('bytes','sha256')}and ph(q.lstat())==row['new_physical']
 result=dict(schema='heptatorch.history-release-v2.portable-test-restoration.v1',status='PASS_ALL_218_COMPLETE_PORTABLE_TEST_RECORDS',restored_files=len(mapping),restored_bytes=m['bytes'],gold_reports=V.GOLD,controls=counts,actual_terminal=term,all_complete_byte_mode_and_cross_input_checks=True,new_physical_identity=True,old_v1_raw_custody_incomplete=True,source33_admitted=False,whole_original35_qualified=False,global_memory_induction_complete=False,native_executed=False,Torch_executed=False)
 save(out/'restored-files.json',enc(mapping));save(out/'report.json',enc(result));return result

def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);p.add_argument('--core-originals',type=Path,required=True);a=p.parse_args()
 result=restore(a.output,a.core_originals);print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()

