#!/usr/bin/env python3
"""Lossless reconstruction of the genuine failed native control and complete case log."""
from pathlib import Path
import base64
import hashlib
import importlib.util
import json
import struct
import zlib

HERE=Path(__file__).resolve().parent
OUT=HERE/'failure-evidence'
REPO=Path('/workspace/scratch/d5c0a953b5f8/r54-smallint-classify-v1/original-repo')
PREFIX='/home/qq/HeptaTorch-work/r47-highcomplex196-forward9-combined47-controls-v1/r54-smallint-classify-comparison-actual-v1/'
OWNER_KEYS=('4b08b4b4542b74efce4359f3d7585bb636f6ec12b2f916424f3173b010b08652',
 '5a9d0167718f153126f8b1a673fdc182fd8dd118a1cc24a7854b49b68021fd78',
 'ed421eeac20140a5d87aa70f8fe437f7d1c2b5dbecfc799b36d19f4a669686ca')
COMPRESSED_BLOCKS={
 '4a0fa09cb129a1292efc85421c0708821238bd662210d58c10782f29d23fb9c7':(147,'efaadcb174ee9a6cb9553e877a75a60048d0132fb976854010788b28cb5e8176'),
 '88f6c498b719ec3289e23defe1cb1a86015f9e4e4672a62ff181a6e909f72e11':(328,'d9cf47ce6e4475815327867f7d2119ab29ee175fad7047226db467f65576dd5f'),
 'dbb6e8a3641d2724f48206e922ce19cbba49abac6f483960fcf8e995bcaa9120':(77,'06bdf64e555c9f9ea4f8c3cc6988f426f7688e72ed93d7f40ca994dd827dd8d8'),
 'de2f256064a0af797747c2b97505dc0b9f3df0de4f489eac731c23ae9ca9cc31':(96,'2dc0815ee7e008a75ec233d5d70ff359af273e2a0398ae95aba02110e53a762b'),
 'e757e3ba305012159e91f5c6033608f6ec3fd5f835b52f946373bb7b27cc80a7':(326,'853749e878b68d5b3d0b9dcb2c4dfc16ff72230da87c6fe3b272368138fe82ff'),
 'f319eff30ecc7d4e39d4b326993dd7f6c88fbb5b6876a3b19ea7f917083034f7':(367,'25328f21d6c6642f9bbdebabb3a0fb8f24fa341e38b6c4aac29cf4fb23298821'),
 'fa0ab9ba91d45de5070af7307faf7a832681e92f14896390d693c9e7665a5de9':(148,'374f7c0efab87e910b99b64b902c23ea77d9a4a814a907c89cc5245dc7054527')}

def need(ok,message):
    if not ok:raise ValueError(message)

def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}

def enc(obj):return (json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def put(relative,raw):
    path=OUT/relative;path.parent.mkdir(parents=True,exist_ok=True)
    if path.exists():need(path.read_bytes()==raw,'different recovered artifact '+relative)
    else:
        with path.open('xb') as stream:stream.write(raw)

MCP=[]
def mcp(path):
    raw=path.read_bytes();need(raw.endswith(b'\n'),'local explicit terminal LF wrapper')
    raw=raw[:-1];obj=json.loads(raw)
    put('raw-exact/'+path.name.replace('.plusLF.tmp','').replace('.json','.MCP.json'),raw)
    MCP.append({'source_local':str(path),'raw_original_tool_text':pin(raw)})
    return obj

def page(path,expected_path,expected_version=None,expected_offset=0):
    obj=mcp(path)
    need(obj['path']==expected_path and obj['offset']==expected_offset,'exact page path and offset')
    need(expected_version is None or obj['version']==expected_version,'immutable version')
    raw=base64.b64decode(obj['data_base64'],validate=True)
    need(base64.b64encode(raw).decode()==obj['data_base64'],'canonical entire base64')
    need(pin(raw)['sha256']==obj['chunk_sha256'] and obj['next_offset']==expected_offset+len(raw),'full page hash and extent')
    need(obj['eof'] is (obj['next_offset']==obj['size']),'accurate EOF')
    return raw,obj

def load_module(path,name):
    spec=importlib.util.spec_from_file_location(name,path);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod

def main():
    small=mcp(HERE/'numeric_failure_finalsmall_0.json')
    need(len(small['files'])==8 and not small['truncated'],'eight whole original small records')
    smallrows=[]
    for row in small['files']:
        raw=row['text'].encode();need(row['path'].startswith(PREFIX) and row['eof'],'whole exact path')
        need(pin(raw)=={'bytes':row['size'],'sha256':row['sha256']},'small file complete pin')
        rel=row['path'][len(PREFIX):];put(rel,raw);smallrows.append({k:row[k] for k in ('path','size','sha256','version','eof')})
    frames=[json.loads(line) for line in (OUT/'original731/controls/frames.jsonl').read_bytes().splitlines()]
    owners=[json.loads(line) for line in (OUT/'original731/controls/owners.jsonl').read_bytes().splitlines()]
    need(len(frames)==42 and [x['frame'] for x in frames]==list(range(1,43)),'complete ordered 42 control frames')
    req,rq=page(HERE/'numeric_failure_transport_0.json',PREFIX+'original731/controls/transport/requests.frames.bin')
    rsp,rs=page(HERE/'numeric_failure_extra_0.json',PREFIX+'original731/controls/transport/responses.frames.bin')
    need(rq['eof'] and rs['eof'],'both complete envelope streams')
    need(pin(req)=={'bytes':5644,'sha256':'797f1e1be078c3468ca18e1dd845645b06b89324a2942de0910c039bf5b7300b'},'whole request stream')
    need(pin(rsp)=={'bytes':2176,'sha256':'a8ec99cd2b6add6d7f60ee01e8bf87d1f6e8fed8973116c63feca840c2adefb7'},'whole response stream')
    put('original731/controls/transport/requests.frames.bin',req);put('original731/controls/transport/responses.frames.bin',rsp)
    def split(raw,magic,kind):
        offset=0;rows=[];bodies=[]
        for row in frames:
            need(offset+16<=len(raw),'full envelope header')
            tag,size=struct.unpack_from('<8sQ',raw,offset);need(tag==magic,'exact envelope magic')
            body=raw[offset+16:offset+16+size];need(len(body)==size,'full envelope extent')
            need(pin(body)=={'bytes':row[kind+'_bytes'],'sha256':row[kind+'_sha256']},'every whole frame hash')
            need(body[:8]==(b'HTORCH03' if kind=='request' else b'HTORSP03'),'exact body protocol')
            words=struct.unpack_from('<3Q',body,8)
            if kind=='request':need(words[0]==row['commands'] and words[1]==len(body) and words[2]==0,'request whole declared extent')
            else:need(words[0]==3 and words[2]==row['observed_status'],'actual response version/status')
            rows.append({'frame':row['frame'],'offset':offset,'body':pin(body),'header_words':list(words)})
            bodies.append(body);offset+=16+size
        need(offset==len(raw),'exact complete stream EOF, no extra frames')
        return rows,bodies
    reqrows,reqbodies=split(req,b'HTOWNR01','request');rsprows,rspbodies=split(rsp,b'HTOWNS01','response')
    errors=[x for x in frames if x['expected_status']!=x['observed_status']]
    need(len(errors)==1 and errors[0]['frame']==42 and errors[0]['label']=='controls/inherited-copy-grad-r0-d0','unique exact first failed control')
    wire=struct.unpack('<8Q',reqbodies[-1][32:]);reply=struct.unpack('<4Q',rspbodies[-1][32:])
    need(wire[:3]==(60018,1,1) and wire[4:]==(0,0,0,0),'actual original failing wire')
    need(reply[0]==60018 and reply[1]==reply[3]==0 and reply[2]!=0,'actual successful but forbidden output')
    blocks={};blockrows=[]
    for key,(size,digest) in COMPRESSED_BLOCKS.items():
        compressed,meta=page(OUT/'raw'/('BLOCK_'+key+'.MCP.plusLF.tmp'),PREFIX+'original731/owner-cas/blocks/'+key+'.gz')
        need(meta['eof'] and pin(compressed)=={'bytes':size,'sha256':digest},'whole exact original gzip')
        decoder=zlib.decompressobj(31);decoded=decoder.decompress(compressed)+decoder.flush()
        need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,'single whole gzip CRC/ISIZE/EOF')
        need(pin(decoded)['sha256']==key and len(decoded)<=65536,'complete decoded block identity')
        blocks[key]=decoded;put('original731/owner-cas/blocks/'+key+'.gz',compressed)
        blockrows.append({'key':key,'compressed':pin(compressed),'decoded':pin(decoded),'actual_version':meta['version']})
    snapshots={};manifests=[]
    for key in OWNER_KEYS:
        manifest=json.loads((OUT/('original731/owner-cas/owners/'+key+'.json')).read_bytes())
        raw=b''.join(blocks[b] for b in manifest['blocks'])
        need(pin(raw)=={'bytes':manifest['bytes'],'sha256':manifest['sha256']} and manifest['sha256']==key,'whole Owner exact extent/hash')
        need(manifest['schema']=='heptatorch.whole-owner-cas.v1' and manifest['block_bytes']==65536,'original CAS protocol')
        snapshots[key]=raw;manifests.append(manifest)
    observer=load_module(REPO/'tests/rankn_tensor/observer.py','whole_actual_owner_observer')
    pre,before,after=[observer.Memory(snapshots[k]) for k in OWNER_KEYS]
    source_handle=wire[3];output_handle=reply[2]
    source_row=before.row(1,source_handle);output_row=after.row(1,output_handle)
    source=before.node(source_row[6]);output=after.node(output_row[6]);prior=pre.node(pre.row(1,source_handle)[6])
    expected=list(prior);expected[4]=1
    need(tuple(expected)==source and source[0]==0 and source[1]==1 and source[3]==0 and source[4]==1 and source[5]==0 and source[72]==0,'actual full tracked F32 scalar leaf')
    need(output[0]==0 and output[1]==1 and output[3]==0 and output[4]==1 and output[5]==43 and output[72]==0,'actual full differentiable copy node')
    differences=[{'offset':i,'before':struct.unpack_from('<Q',snapshots[OWNER_KEYS[1]],i)[0],
                  'after':struct.unpack_from('<Q',snapshots[OWNER_KEYS[2]],i)[0]}
                 for i in range(0,len(snapshots[OWNER_KEYS[1]]),8)
                 if snapshots[OWNER_KEYS[1]][i:i+8]!=snapshots[OWNER_KEYS[2]][i:i+8]]
    need(len(differences)==39 and errors[0]['complete_owner_unchanged'] is False,'complete actual Owner changed')
    need(errors[0]['owner_before_sha256']==OWNER_KEYS[1] and errors[0]['owner_after_sha256']==OWNER_KEYS[2],'exact actual snapshots bound to failure')
    casepath=PREFIX+'original731/cases.jsonl';version='66306:106198323:371484:1798627625903705491:1798627625903705491'
    chunks=[];caserows=[]
    for i in range(6):
        source=OUT/'raw'/('CASES_'+str(i)+'.MCP.plusLF.tmp') if i<4 else HERE/('numeric_failure_cases_pending_'+str(i)+'.json')
        raw,row=page(source,casepath,version,i*65536);chunks.append(raw);caserows.append({k:row[k] for k in ('path','version','offset','size','next_offset','eof','chunk_sha256')})
    raw=b''.join(chunks);need(pin(raw)=={'bytes':371484,'sha256':'0843dac169f11a4e25cdeb7343c89572a404eff15480a4465e159e2aa43e990c'},'complete731 case log bytes')
    put('original731/cases.jsonl',raw);actualcases=[json.loads(line) for line in raw.splitlines()]
    casesmod=load_module(REPO/'tests/rankn_typed_classify_v1/cases.py','whole_original_case_population');expectedcases=casesmod.cases()
    need(len(actualcases)==len(expectedcases)==731,'entire original case population')
    for i,(a,b) in enumerate(zip(actualcases,expectedcases)):
        need(a['index']==i and a['id']==b['id'] and a['input_sha256']==casesmod.digest(b),'every original ordered case identity')
        need(a['status']=='PASS' and a['calls']==a['success_calls']==3 and a['error_calls']==0,'actual per-case completed comparison')
        need(a['all_owners_reclaimed'] and a['inputs_unchanged'] and a['no_temporary_owner_leak'] and a['outputs_survive_inputs'],'all recorded lifetime assertions')
    fail=json.loads((OUT/'original731/failure.json').read_bytes());need(fail['cases_completed']==731,'failure record complete case count')
    report={'schema':'heptatorch.r54.copy-entry.actual-failure-reconstruction.v1','status':'PASS_COMPLETE_FAILURE_EVIDENCE_RECONSTRUCTION_ONLY',
      'whole_source_records':smallrows,'full_control_frames':frames,'full_control_owner_observations':owners,
      'complete_requests':{'whole':pin(req),'frames':reqrows},'complete_responses':{'whole':pin(rsp),'frames':rsprows},
      'actual_failing_request_words':list(wire),'actual_response_words':list(reply),'source_handle':source_handle,'output_handle':output_handle,
      'source_public_row':list(source_row),'output_public_row':list(output_row),'source_node':list(before.node(source_row[6])),
      'output_node':list(output),'source_node_index':source_row[6],'output_node_index':output_row[6],
      'whole_owner_manifests':manifests,'whole_original_gzip_blocks':blockrows,'complete39_word_changes':differences,
      'complete_original731_case_file':pin(raw),'complete_case_page_custody':caserows,'all731_case_identity_and_recorded_assertions':True,
      'actual_case_population':731,'actual_case_calls':2193,'first_failed_original_control':errors[0],
      'failure_record':fail,'raw_tool_records':MCP,'scope':{'all42_transport_frames':True,'three_entire_owners':True,
        'all731_case_records':True,'all_batch_transport_or_all9081_owners':False},
      'qualification':{'full_original731_contract':False,'additional1068_executed':False,'new_candidate_native':None}}
    final=enc(report);put('COMPLETE_FAILURE_REVIEW.json',final)
    print(json.dumps({'status':report['status'],'report':pin(final),'frames':42,'owner_snapshots':3,'changed_words':39,
      'original_case_records':731,'full_original_contract':False,'additional_native_executed':False},sort_keys=True))

if __name__=='__main__':main()
