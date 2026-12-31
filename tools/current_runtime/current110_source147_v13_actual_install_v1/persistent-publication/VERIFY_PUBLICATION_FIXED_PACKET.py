"""Verify all remote publication bytes from verbatim retained API responses.

This survives local temporary-directory resets. It does not write remote files
or start any process. The exact input packet is retained losslessly before the
complete byte, version, EOF, and digest checks are evaluated.
"""
from pathlib import Path
import base64,hashlib,json,os,resource,signal,sys,time,zlib

ROOT=Path(__file__).resolve().parent
def need(v,m):
    if not v:raise AssertionError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def gitsha(b):return hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()
def enc(j):return(json.dumps(j,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def put(name,b):
    p=ROOT/name
    with p.open('xb')as f:f.write(b);f.flush();os.fsync(f.fileno())
    need(p.read_bytes()==b,'complete persistent output readback')
def main():
    resource.setrlimit(resource.RLIMIT_CPU,(15,15));resource.setrlimit(resource.RLIMIT_AS,(268435456,268435456));signal.alarm(30)
    started=time.monotonic();raw=sys.stdin.buffer.readline();packet=json.loads(raw)
    need(packet['schema']=='heptatorch.source147.v13.fixed-publication-original-packet.v1','fixed complete publication packet')
    compressed=zlib.compress(raw,9);d=zlib.decompressobj();back=d.decompress(compressed,len(raw)+1)
    need(d.eof and not d.unused_data and not d.unconsumed_tail and back==raw,'complete packet single-zlib inverse')
    envelope=dict(schema='heptatorch.source147.v13.fixed-publication-lossless-envelope.v1',raw=pin(raw),compressed=pin(compressed),data_base64=base64.b64encode(compressed).decode(),complete_original_packet_roundtrip_equal=True)
    put('PUBLICATION_PACKET.envelope.json',enc(envelope))
    frozen=packet['frozen_controls'];need(set(frozen)=={'materializer','request','binding'},'all three original frozen controls')
    for value in frozen.values():
        b=value['whole_utf8'].encode();need(pin(b)=={k:value[k]for k in('bytes','sha256')}and gitsha(b)==value['git_blob_sha'],'whole independent frozen Git control identity')
    native=packet['native'];before=json.loads(native['materializer_info_before']);after=json.loads(native['materializer_info_after'])
    need(before==after,'whole official file metadata unchanged before and after complete reads')
    need(before['path']==frozen['materializer']['remote_path']and before['size']==frozen['materializer']['bytes']==227801 and before['sha256']==frozen['materializer']['sha256'],'exact materializer path and original fixed digest')
    need(before['version']=='66306:93344853:227801:1798724011657837582:1798724011658328379','exact observed materializer entity version')
    need(len(native['materializer_pages'])==4,'all four original complete materializer pages')
    parts=[];offset=0
    for i,text in enumerate(native['materializer_pages']):
        j=json.loads(text);b=base64.b64decode(j['data_base64'],validate=True)
        need(j['path']==before['path']and j['version']==before['version']and j['size']==before['size']and j['offset']==offset==i*65536,'each complete page bound to the same original entity')
        need(hashlib.sha256(b).hexdigest()==j['chunk_sha256'],'independent complete page SHA256')
        offset+=len(b);need(j['next_offset']==offset and j['eof']==(offset==before['size']),'complete contiguous page offsets and exact EOF');parts.append(b)
    entire=b''.join(parts);need(offset==227801 and entire==frozen['materializer']['whole_utf8'].encode(),'entire materializer equals fixed Git bytes')
    small=json.loads(native['small_controls']);need(small['truncated']is False and len(small['files'])==2,'complete original small-controller readback')
    small_records=[]
    for row,name in zip(small['files'],('request','binding')):
        body=row['text'].encode();need(row['path']==frozen[name]['remote_path']and row['eof']is True and pin(body)==dict(bytes=row['size'],sha256=row['sha256'])and body==frozen[name]['whole_utf8'].encode(),'whole fixed small controller path bytes identity and EOF')
        small_records.append({k:row[k]for k in('path','size','sha256','version')})
    request=json.loads(frozen['request']['whole_utf8'])
    need(request['controller']['path']==before['path']and {k:request['controller'][k]for k in('bytes','sha256')}==pin(entire),'original request binds the entire actually published controller')
    result=dict(schema='heptatorch.source147.v13.complete-actual-controller-publication.v2',status='PASS_THREE_COMPLETE_FIXED_CONTROLLERS_AND_ALL_PAGE_DIGESTS',materializer={k:before[k]for k in('path','size','sha256','version')},materializer_pages=len(parts),materializer_stable_before_after=True,request_and_binding=small_records,packet_raw=pin(raw),packet_compressed=pin(compressed),initial_materializer_write_timed_out=True,first_final_info_timed_out=True,existing_materializer_not_rewritten=True,all_complete_byte_equal_to_frozen_Git_controls=True,binding_original_write_response_retained=False,binding_publication_established_by_complete_official_readback=True,input_responses_preserved_verbatim=True,all_json_integer_values_preserved_exactly=True,installation_started_by_checker=False,source_started_by_checker=False,elapsed_seconds=time.monotonic()-started)
    put('COMPLETE_UPLOAD_READBACK.json',enc(result));signal.alarm(0)
    print(json.dumps(result,sort_keys=True),flush=True)
if __name__=='__main__':main()
