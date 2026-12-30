"""Verify exact archived transport facts and the complete original-byte inverse."""
import base64
import hashlib
from pathlib import Path
import zlib

C=Path(__file__).parent
ROOT=Path('/tmp/heptatorch-unified-alias-recovery-actual-v1')

def main():
 n={'__name__':'transport-actual-verification-only'};source=(C/'BIND_ORIGINAL_INSTALLER_AFTER_RECOVERY.py').read_bytes();exec(compile(source,'<unchanged-pure-recovery-binder>','exec'),n)
 pin,parse,encoded=n['pin'],n['parse'],n['encoded']
 assert pin(source)==dict(bytes=22094,sha256='c9c5b6c22559f1ec954bb6e7c2982c0a98ade06377e8629bea5f7171e79f9933')
 request=(C/'transport/REQUEST.json').read_bytes();q=parse(request);r=parse((ROOT/'TRANSPORT_REPORT.original.json').read_bytes());hraw=(ROOT/'TRANSPORT_HANDOFF.original.json').read_bytes();h=parse(hraw);launch=parse((ROOT/'TRANSPORT_LAUNCH.json').read_bytes())
 assert pin(request)==dict(bytes=90448,sha256='062ae103160899ac9cf7b4e5f74691bc360b51a9bb1cec21bf58035b82bde43f')
 assert launch['stdin'].encode()==request
 e=parse((ROOT/'REPORT.original.json.zlib-base64.json').read_bytes());packed=base64.b64decode(e['data_base64'],validate=True);assert pin(packed)==n['ident'](e['compressed'])
 d=zlib.decompressobj();original=d.decompress(packed,e['decoded']['bytes']+1);assert d.eof and not d.unused_data and not d.unconsumed_tail and pin(original)==e['decoded']
 assert original==(ROOT/'inputs/report.json').read_bytes()
 page=parse((ROOT/'REPORT.first_page.raw.json').read_bytes());assert original[:65536]==base64.b64decode(page['data_base64'],validate=True)
 assert r['status']==h['status']=='PASS_THREE_COMPLETE_ORIGINAL_FILES_LOSSLESS_TRANSPORT_ONLY'and r['request']==pin(request)and r['resource']==q['resource']==h['resource']
 assert r['original_helpers']==q['original_helpers']and r['original_recovery_job']=='1a2c8676b43-49c7-26a4d'
 rows=[x['input']for x in q['originals']];versions=n['read_sequence'](r['original_source_reads'],rows+sorted(rows,key=lambda x:x['path']))
 for x in q['originals']:assert versions[x['input']['path']]==n['token_version'](x['version'])
 originals={'REPORT':original,'HANDOFF':(ROOT/'inputs/handoff.json').read_bytes(),'JOURNAL':(ROOT/'inputs/journal.json').read_bytes()}
 for x in q['originals']:assert pin(originals[x['role']])==n['ident'](x['input'])
 payloads={'REPORT.original.json.zlib':packed,'HANDOFF.original.json':originals['HANDOFF'],'RECOVERY_JOURNAL.original.jsonl':originals['JOURNAL'],'REQUEST.original.json':request}
 expected=[dict(path=q['staging']+'/'+name,**pin(payloads[name]))for name in sorted(payloads)];n['read_sequence'](r['staging_readback'],expected)
 outputs={name:dict(path=q['output']+'/'+name,**pin(b))for name,b in payloads.items()};assert r['outputs']==outputs
 assert r['report_compression']==dict(codec='zlib',original=rows[0],original_version=q['originals'][0]['version'],compressed=outputs['REPORT.original.json.zlib'],complete_byte_for_byte_inverse_checked=True)
 assert r['all_original_bytes_and_versions_unchanged']is True and r['all_outputs_create_only']is True and r['SOURCE_executed']is False and r['native_executed']is False and r['full_SOURCE_admission']is None
 assert h['transport_report']==dict(path=q['output']+'/TRANSPORT_REPORT.json',**pin((ROOT/'TRANSPORT_REPORT.original.json').read_bytes()))and h['compressed_report']==outputs['REPORT.original.json.zlib']
 assert[h['original_report'],h['original_handoff'],h['original_journal']]==rows
 terminal=n['verify_terminal'](*[parse((ROOT/(k+'.raw.json')).read_bytes())for k in('TRANSPORT_H_START','TRANSPORT_H_STATUS','TRANSPORT_H_STREAMS')],launch,'1a2c87659ba-49c7-26c75',hraw)
 proof=dict(schema='r54.unified.original-recovery-transport.full-actual-review.v1',status='PASS_COMPLETE_ORIGINAL_BYTES_AND_ALL_TRANSPORT_RELATIONS',whole_original=pin(original),compressed=pin(packed),whole_original_MCP_page0_equal=True,original_source_read_count=6,all_original_versions=versions,complete_staging_readback_count=4,all_six_output_final_reads_enforced_by_exact_executed_controller=True,original_helpers=r['original_helpers'],actual_terminal=terminal,SOURCE_executed=False,native_executed=False,full_SOURCE_admission=None)
 raw=encoded(proof);p=ROOT/'TRANSPORT_ACTUAL_REVIEW.json'
 with p.open('xb')as f:f.write(raw)
 print(encoded(dict(name='alias-recovery-v1/actual/TRANSPORT_ACTUAL_REVIEW.json',local_path=str(p),**pin(raw),git_sha=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest(),status=proof['status'])).decode(),end='')

if __name__=='__main__':main()
