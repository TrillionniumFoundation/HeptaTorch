#!/usr/bin/env python3
"""Read complete common2764 GitHub ZIP parts and every original PAX member.

This is a transport-only reader. It never executes the runtime or Torch and
does not replace the original numerical, Owner, reference or cold-build gates.
"""
from pathlib import Path, PurePosixPath
import argparse, hashlib, importlib.util, json, zipfile

HERE=Path(__file__).resolve().parent
ORIGINAL=HERE/'original_transport.py'
ORIGINAL_SHA='dd6e4b3982b18f320779932bfd2219c1e0918786d4fa2ddffb1a78a6733c0454'
RUN=49987544063
HEAD='97ce2763621577645d5f558503f71bf3b2b37fea'
NAME=f'hia-common2764-f64-boundaries-full-gates-{RUN}-1-'
PREFIX='hia2764-f64-boundaries-artifact/evidence.tar.gz.'
RECEIPT_MEMBERS=(PREFIX+'manifest.jsonl.gz',PREFIX+'verification.json',
 'hia2764-f64-boundaries-parts/part-01/split-manifest.json',
 'hia2764-f64-boundaries-parts/report.json')
MAX_PART=96*1024*1024
def need(value,message):
    if not value:raise ValueError(message)
def sha(raw):return hashlib.sha256(raw).hexdigest()
def load_transport():
    raw=ORIGINAL.read_bytes();need(sha(raw)==ORIGINAL_SHA,'whole fixed original transport reader')
    old=b'SMALL_OUTPUT_CAP = 8 * 1024 * 1024'
    new=b'SMALL_OUTPUT_CAP = 64 * 1024 * 1024'
    need(raw.count(old)==1 and new not in raw,'one explicit transport-only index/output budget')
    body=raw.replace(old,new)
    need(body.replace(new,old)==raw,'whole original reader source inverse')
    spec=importlib.util.spec_from_file_location('common2764_complete_original_transport',ORIGINAL)
    mod=importlib.util.module_from_spec(spec)
    exec(compile(body,str(ORIGINAL)+':explicit-index-budget','exec',dont_inherit=True),mod.__dict__)
    return mod,dict(original=dict(bytes=len(raw),sha256=sha(raw)),
        effective=dict(bytes=len(body),sha256=sha(body)),whole_original_byte_inverse=True,
        only_change='metadata output cap 8 MiB -> 64 MiB',
        all_ZIP_CRC_part_hash_PAX_member_mode_link_EOF_and_input_predicates_unchanged=True,
        numerical_predicates_modified=False)
def payload(value,key):
    seen=0
    while key not in value and 'structuredContent' in value:
        value=value['structuredContent'];seen+=1;need(seen<=4,'bounded actual tool envelope')
    need(key in value,'actual complete official '+key+' response')
    return value[key]
def inspect_inputs(metadata,receipt,data_directory,transport):
    rows=payload(json.loads(metadata.read_bytes()),'artifacts')
    need(rows and len(rows)==len({x['id'] for x in rows}),'unique complete original official artifacts')
    need(all(x['workflow_run']['id']==RUN and x['workflow_run']['head_sha']==HEAD
             and x['expired'] is False and x['name'].startswith(NAME) for x in rows),
             'every artifact belongs to the fixed actual run, attempt and commit')
    official={x['name'][len(NAME):]:x for x in rows}
    need(len(official)==len(rows) and 'receipt' in official,'one actual receipt and unique names')
    record=transport.identity(receipt);declared=official['receipt']
    need(record['bytes']==declared['size_in_bytes']
         and 'sha256:'+record['sha256']==declared['digest'],'complete official receipt bytes')
    with zipfile.ZipFile(receipt) as z:
        infos=z.infolist()
        need(len(infos)==len({x.filename for x in infos})==4
             and {x.filename for x in infos}==set(RECEIPT_MEMBERS),
             'four complete successful original receipt members, no omitted failure record')
        for info in infos:
            transport.safe_name(info.filename)
            need(not info.is_dir() and not info.flag_bits&1
                 and info.external_attr>>16==0o100644,'original ordinary receipt member mode')
        blobs=[z.read(name) for name in RECEIPT_MEMBERS]
        need(z.testzip() is None,'all complete receipt member CRCs')
    raw_index,raw_verify,raw_split,raw_report=blobs
    verify,split,split_report=map(json.loads,(raw_verify,raw_split,raw_report))
    need(verify['status']=='PASS_COMPLETE_EVIDENCE_TAR_READBACK'
         and verify['exclusions']==['HeptaTorch']
         and all(verify[k] is True for k in ('all_original_paths_bytes_modes_and_links_retained',
             'full_gzip_crc_read','original_inputs_unchanged')),
         'complete original package verification and exact excluded checkout')
    original=transport.manifest_rows(raw_index)
    need(len(original)==verify['entries']
         and sum(v['type']=='file' for v in original.values())==verify['files']
         and sum(v.get('bytes',0) for v in original.values())==verify['original_bytes'],
         'every original manifest entry, file and byte accounted for')
    count=split['part_count'];need(1<=count<=16 and len(split['parts'])==count
         and split['maximum_part_count']==16,'complete actual split under the fixed sixteen-part ceiling')
    need(set(official)=={'receipt',*(f'part-{i:02d}' for i in range(1,count+1))},
         'complete official part and receipt census with no unknown artifact ignored')
    archive={k:verify['archive'][k] for k in ('bytes','sha256')}
    need(split_report['status']=='PASS_COMPLETE_EVIDENCE_SPLIT_AND_REASSEMBLY'
         and split_report['parts']==split['parts'] and split_report['original_verification']==verify,
         'whole original split report joins the original package report')
    for key,raw in [('manifest',raw_index),('verification',raw_verify)]:
        need({k:split['source_files'][key][k] for k in ('bytes','sha256')}
             ==dict(bytes=len(raw),sha256=sha(raw)),'entire original metadata '+key)
    need(split_report['split_manifest']==dict(bytes=len(raw_split),sha256=sha(raw_split))
         and split_report['complete_reassembly']==split['complete_reassembly']
         and {k:split['complete_reassembly'][k] for k in archive}==archive
         and split['complete_reassembly']['complete_ordered_stream_rehashed'] is True
         and split['complete_reassembly']['every_part_completely_rehashed'] is True,
         'full ordered original archive and split metadata identities')
    expected=[];offset=0;paths=[]
    for i,part in enumerate(split['parts'],1):
        need(part['index']==i and part['offset']==offset and 0<part['bytes']<=MAX_PART
             and part['filename']==f'archive.part-{i:02d}.bin',
             'one complete contiguous raw interval with the exact original name and bound')
        row=official[f'part-{i:02d}']
        need(isinstance(row['size_in_bytes'],int) and row['size_in_bytes']>part['bytes']
             and row['digest'].startswith('sha256:'),'complete official original ZIP identity')
        expected.append(dict(index=i,raw=part,official=row))
        paths.append(data_directory/f'artifact-{row["id"]}.zip')
        offset+=part['bytes']
    need(offset==archive['bytes'],'all compressed original bytes appear exactly once')
    need(transport.identity(receipt)==record,'receipt bytes and incarnation unchanged')
    return dict(receipt=record,metadata=dict(zip(transport.META_NAMES,(raw_index,raw_verify,raw_split))),
        original_manifest=original,expected=expected,paths=paths,archive=archive,
        verification=verify,split=split,receipt_members=[dict(path=name,bytes=len(raw),sha256=sha(raw))
            for name,raw in zip(RECEIPT_MEMBERS,blobs)])
def main():
    parser=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    parser.add_argument('--metadata',type=Path,required=True)
    parser.add_argument('--receipt',type=Path,required=True)
    parser.add_argument('--data-directory',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    args=parser.parse_args()
    transport,derivation=load_transport()
    need(not args.output.exists(),'fresh complete transport-only output')
    inputs=inspect_inputs(args.metadata,args.receipt,args.data_directory,transport)
    pins=tuple(transport.identity(p) for p in (ORIGINAL,Path(__file__),args.metadata,args.receipt))
    transport.guard(args.output.parent,transport.SMALL_OUTPUT_CAP)
    result=transport.read_all(inputs['paths'],inputs['expected'],inputs['metadata'],
        inputs['original_manifest'],inputs['archive'],args.output,input_pins=pins)
    need(result['entries']==inputs['verification']['entries']
         and result['files']==inputs['verification']['files']
         and result['original_bytes']==inputs['verification']['original_bytes'],
         'all independently read PAX counts equal the complete frozen original inventory')
    receipt=dict(status='PASS_COMPLETE_COMMON2764_RECEIPT_AND_ALL_MANIFEST_ENTRIES',
        receipt=inputs['receipt'],members=inputs['receipt_members'],archive=inputs['archive'],
        entries=len(inputs['original_manifest']),part_count=len(inputs['expected']))
    transport.write_json(args.output/'receipt-readback.json',receipt)
    transport.write_json(args.output/'reader-source-inverse.json',derivation)
    final=dict(schema='heptatorch.common2764.full-hosted-transport-readback.v1',
        status='PASS_ALL_ORIGINAL_ZIP_BYTES_PARTS_CRC_AND_EVERY_PAX_MEMBER',
        run_id=RUN,head_sha=HEAD,parts=len(inputs['expected']),entries=result['entries'],
        files=result['files'],original_bytes=result['original_bytes'],archive=result['archive'],
        complete_original_transport_report=transport.identity(args.output/'report.json'),
        complete_receipt_readback=transport.identity(args.output/'receipt-readback.json'),
        full_reader_inverse=transport.identity(args.output/'reader-source-inverse.json'),
        all_original_data_parts_retained=True,all_original_PAX_paths_modes_bytes_and_links_read=True,
        local_native_executed=False,local_Torch_executed=False,
        local_numeric_or_Owner_predicates_reexecuted=False,
        complete37_stage_report_join_performed=False,numerical_qualification_added_by_transport=False)
    transport.write_json(args.output/'final.json',final)
    print(json.dumps({k:final[k] for k in ('status','parts','entries','files','original_bytes')}))
if __name__=='__main__':main()
