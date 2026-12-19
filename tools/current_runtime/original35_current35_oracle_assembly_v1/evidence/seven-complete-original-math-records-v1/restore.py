"""Restore seven complete current35 originals without transferring source physical identities."""
import argparse,base64,hashlib,json,stat,zlib
from pathlib import Path
def need(v,m):
 if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def main():
 p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--package',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
 raw=(a.package/'manifest.json').read_bytes();need(pin(raw)==dict(bytes=3292,sha256='ae1670e0d42f83c42cdd9184a3859b6ab00a9955f6dc8a02cd4e8fd77cca9eae'),'whole original manifest')
 m=json.loads(raw);parts=[]
 for row in m['parts']:
  b=(a.package/row['path']).read_bytes();need(pin(b)==row['encoded']and b.endswith(b'\n'),'whole encoded part')
  r=base64.b64decode(b[:-1],validate=True);need(pin(r)==row['raw'],'whole raw part');parts.append(r)
 archive=b''.join(parts);need(pin(archive)==m['archive'],'whole original archive')
 d=zlib.decompressobj(31);body=d.decompress(archive)+d.flush();need(d.eof and not d.unused_data and not d.unconsumed_tail and pin(body)==m['payload'],'one complete gzip CRC/EOF and original body')
 value=json.loads(body);need(set(value['files'])==set(m['files'])and len(m['files'])==7 and value['physical_identity_transfer']is False,'seven whole original records')
 a.output.mkdir(parents=True,exist_ok=False);decoded={};files={}
 for name,row in value['files'].items():
  metadata={k:v for k,v in row.items()if k!='base64'};need(metadata==m['files'][name],'complete original source physical tuple and mode')
  rel=Path(name);need(not rel.is_absolute()and'..'not in rel.parts,'explicit safe restoration path')
  b=base64.b64decode(row['base64'],validate=True);need(pin(b)==dict(bytes=row['bytes'],sha256=row['sha256']),'entire original file')
  out=a.output/rel;out.parent.mkdir(parents=True,exist_ok=True)
  with out.open('xb')as f:f.write(b)
  out.chmod(row['mode']);need(out.read_bytes()==b and stat.S_IMODE(out.stat().st_mode)==row['mode']and out.stat().st_nlink==1,'new independent whole file and original mode')
  files[name]=dict(**pin(b),mode=row['mode']);decoded[name]=json.loads(b)
 n=decoded['native/report.json'];o=decoded['native/original-report.json'];v=decoded['native/observer-report.json'];c=decoded['native/controls.json'];s=decoded['native/strict.json'];outer=decoded['coordinator/report.json']
 need(n['status']==o['status']==v['status']=='PASS'and n['cases']==o['cases']==len(o['rows'])==35 and n['frames']==o['frames']==6344 and n['compared_values']==o['compared_values']==2590274,'all original finite numeric census')
 need(n['native_executed']is True and n['Torch_executed']is True and n['all_inputs_unchanged']is True and n['failures']==[],'actual producer and complete reader')
 need(all(r['status']=='PASS'and r['private_node_observer']['status']=='PASS'and r['private_node_observer']['eof_exit_assertions_executed']is True and r['private_node_observer']['post_close_parameter_version_assertions_executed']is True for r in o['rows']),'all35 original owner/EOF/Version cases')
 need(len(v['observer_cases'])==35 and v['all_original_EOF_and_post_close_Version_gates_executed']is True,'full unchanged observer denominator')
 need(n['positive_controls']==c['positive_cases']==len(c['positive_rows'])==4 and n['negative_controls']==c['negative_cases']==len(c['negative_rows'])==18 and c['failures']==0,'all22 original controls')
 need(all(r['status']=='PASS'for r in c['positive_rows'])and all(r['status']=='PASS_EXPECTED_REJECTION'and r['actual_rule']==r['expected_rule']for r in c['negative_rows']),'every original expected rejection')
 need(s['status']=='PASS_EXACT_ORIGINAL_AND_ADDITIVE_REPORT_BINDING'and s['cases']==35 and s['oracle_provenance_checks']==11 and n['preserved_explicit_state_version_differences']==283,'full original strict contract')
 need(s['original_report_sha256']==m['files']['native/original-report.json']['sha256']and s['observer_report_sha256']==m['files']['native/observer-report.json']['sha256'],'full raw original strict hashes')
 need(outer['status']=='PASS_ACTUAL_CURRENT35_COMPLETE_ORACLE_ASSEMBLY'and outer['qualification_sha256']==m['files']['native/report.json']['sha256'],'complete original coordinator binds full report')
 for name,limit in [('native_and_live_reference',730),('strict_report',60),('copied_controls',90)]:
  r=n['executions'][name];need(r['exit_code']==0 and r['timeout_seconds']==limit and r['started']and r['stdout_EOF']and r['stderr_EOF']and not any(r.get(k)for k in('timed_out','execution_error','forced_cleanup','cleanup_errors','running_descendants_after_cleanup')),'original actual process controls')
 report=dict(status='PASS_INDEPENDENT_SEVEN_WHOLE_ORIGINAL_RECOVERY_AND_FINITE_CENSUS',files=files,source_total_bytes=sum(x['bytes']for x in files.values()),archive=m['archive'],gzip_CRC_EOF_verified=True,all_original_source_physical_tuples_preserved=True,local_physical_identity_transfer=False,native_executed=False,Torch_executed=False,current35_cases=35,frames=6344,compared_values=2590274,positive_controls=4,negative_controls=18,original_phase_seconds=[730,60,90],full_project_qualification=False)
 result=(json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+'\n').encode();(a.output/'recovery-report.json').write_bytes(result);(a.output/'recovery-report.json').chmod(0o644);print(json.dumps(dict(status=report['status'],report=pin(result),files=7),sort_keys=True))
if __name__=='__main__':main()
