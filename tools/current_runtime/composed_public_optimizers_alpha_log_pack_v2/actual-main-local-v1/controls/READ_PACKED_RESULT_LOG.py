#!/usr/bin/env python3
"""Independently restore a bounded V2 pack and every exact V1 result original.

This reader certifies transport bytes only. Missing roles and failed application
reports remain missing/failed; no compilation or application is executed.
"""
import argparse,base64,hashlib,json,math,os,re,resource,signal,stat,time,zlib
from pathlib import Path

V1=b'HEPTATORCH_COMPOSED_ALPHA_FULL65_TRANSPORT_V1 '
V2=b'HEPTATORCH_COMPOSED_ALPHA_FULL65_PACK_V2 '
CAP=8388608
ENCODED_CAP=16777216
COMPRESSED_CAP=ENCODED_CAP+65536
LOG_CAP=25165824
CHUNK=24576
CENSUS='log-transport/CENSUS.json'
ALLOWLIST=(
 'control-preflight/REPORT.json',
 'control-preflight/COMPLETE_TRANSFORM_TEMPLATE_REVIEW.json',
 'preflight-process/REQUEST.json','preflight-process/TERMINAL.json','preflight-process/stdout','preflight-process/stderr',
 'parent-restore-process/REQUEST.json','parent-restore-process/TERMINAL.json','parent-restore-process/stdout','parent-restore-process/stderr',
 'alpha-restore-process/REQUEST.json','alpha-restore-process/TERMINAL.json','alpha-restore-process/stdout','alpha-restore-process/stderr',
 'v6-restore-process/REQUEST.json','v6-restore-process/TERMINAL.json','v6-restore-process/stdout','v6-restore-process/stderr',
 'source-process/REQUEST.json','source-process/TERMINAL.json','source-process/stdout','source-process/stderr',
 'prepare-native-process/REQUEST.json','prepare-native-process/TERMINAL.json','prepare-native-process/stdout','prepare-native-process/stderr',
 'prepare-machine-process/REQUEST.json','prepare-machine-process/TERMINAL.json','prepare-machine-process/stdout','prepare-machine-process/stderr',
 'final-process/REQUEST.json','final-process/TERMINAL.json','final-process/stdout','final-process/stderr',
 'parent-source/RESTORE_REPORT.json','alpha-source/RESTORE_REPORT.json','v6-restore/REPORT.json',
 'native/REQUEST.json','native/EXECUTION_STARTED.json','native/CGROUP_BEFORE.json','native/CGROUP_AFTER.json','native/CI_STAGE_REPORT.json',
 'launch-log/native.stdout','launch-log/native.stderr','launch-log/native.exit-code','native-controls/PREPARE_REPORT.json',
 'machine/REQUEST.json','machine/EXECUTION_STARTED.json','machine/CGROUP_BEFORE.json','machine/CGROUP_AFTER.json','machine/CI_STAGE_REPORT.json',
 'launch-log/machine.stdout','launch-log/machine.stderr','launch-log/machine.exit-code','machine-controls/PREPARE_REPORT.json',
 'native/result/REPORT.json','native/result/builder.stdout','native/result/builder.stderr','native/result/cold/build.json',
 'machine-controls/COMPLETE_IMPORTED_CALL_CENSUS.json','machine-controls/result/REPORT.json','machine-controls/result/HANDOFF.json',
 'machine-controls/result/ACTUAL_LOCAL65_ROLE_ADAPTER.json','machine-controls/result/COMPLETE_CURRENT_IMAGE_STARTUP_STACK.json',
 'machine-controls/result/COMPLETE64_MACHINE_STACK_PROOF.json.zlib','final/REPORT.json',
)

def need(value,message):
    if not value:raise ValueError(message)

def enc(value):return (json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode('utf-8')

def pin(raw):
    return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest(),
            'git_blob_sha':hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()}

def parse(raw):
    def pairs(items):
        result={}
        for key,value in items:
            need(key not in result,'duplicate JSON key');result[key]=value
        return result
    def bad(value):raise ValueError('nonfinite JSON token')
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=bad)

def keys(value,expected):
    need(type(value)is dict and set(value)==set(expected),'exact record field set')

def integer(value,low,high,name):
    need(type(value)is int and low<=value<=high,'bounded integer '+name)
    return value

def duration(value,limit,name):
    need(type(value)in(int,float) and math.isfinite(value) and 0<=value<=limit,'observed bounded '+name)

def expected_pin(value,cap):
    keys(value,('bytes','sha256','git_blob_sha'))
    integer(value['bytes'],0,cap,'payload bytes')
    need(type(value['sha256'])is str and re.fullmatch('[0-9a-f]{64}',value['sha256']),'whole SHA256')
    need(type(value['git_blob_sha'])is str and re.fullmatch('[0-9a-f]{40}',value['git_blob_sha']),'whole Git blob SHA')
    return value

def selected_pin(record,cap):
    return expected_pin({name:record[name]for name in('bytes','sha256','git_blob_sha')},cap)

def same_pin(raw,value,cap):
    expected_pin(value,cap);need(pin(raw)==value,'whole exact bytes/SHA256/Git identity')

def physical(s):
    return [str(getattr(s,n))for n in('st_dev','st_ino','st_mode','st_nlink','st_size','st_mtime_ns','st_ctime_ns')]

def whole(path,cap):
    before=path.lstat()
    need(stat.S_ISREG(before.st_mode) and not path.is_symlink(),'ordinary input file')
    need(0<=before.st_size<=cap,'input cap before allocation')
    fd=os.open(path,os.O_RDONLY|os.O_CLOEXEC|os.O_NOFOLLOW)
    with os.fdopen(fd,'rb')as stream:
        need(physical(os.fstat(stream.fileno()))==physical(before),'same opened input')
        raw=stream.read(before.st_size+1)
        need(len(raw)==before.st_size and stream.read(1)==b'','whole input and exact EOF')
        need(physical(os.fstat(stream.fileno()))==physical(before),'stable open input through EOF')
    need(physical(path.lstat())==physical(before),'stable named input through EOF')
    return raw,physical(before)

def create(path,raw):
    path.parent.mkdir(parents=True,exist_ok=True)
    with path.open('xb')as stream:
        need(stream.write(raw)==len(raw),'whole create-only output');stream.flush();os.fsync(stream.fileno())
    need(whole(path,len(raw))[0]==raw,'whole new output readback')

def record_lines(raw,prefix,github_log=False):
    need(raw.endswith(b'\n'),'complete final newline')
    offset=0;records=[]
    for line_number,line in enumerate(raw.splitlines(keepends=True),1):
        end=offset+len(line);start=offset;content=line
        if github_log and content.startswith(b'\xef\xbb\xbf'):
            content=content[3:];start+=3
            need(re.match(rb'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:.]+Z ',content),'line BOM only before a complete GitHub timestamp')
        if github_log and not content.startswith(prefix):
            timestamp=re.match(rb'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:.]+Z ',content)
            if timestamp:content=content[timestamp.end():];start+=timestamp.end()
        if not content.startswith(prefix):
            need(github_log,'exact standalone transport prefix on every line');offset=end;continue
        need(len(content)<=65536 and content.endswith(b'\n'),'bounded complete transport line')
        payload=content[len(prefix):-1]
        need(not payload.endswith(b'\r'),'canonical transport LF')
        value=parse(payload);need(type(value)is dict,'record is object')
        records.append((value,{'line':line_number,'line_begin':offset,'line_end':end,
                               'record_begin':start,'json_begin':start+len(prefix),'json_end':end-1}))
        offset=end
    need(offset==len(raw),'every source log byte accounted')
    return records

def decoded_chunk(record,cap,raw,location):
    value=record['base64'];need(type(value)is str and len(value)<=4*((cap+2)//3),'bounded encoded chunk')
    block=base64.b64decode(value,validate=True)
    same_pin(block,selected_pin(record,cap),cap)
    need(base64.b64encode(block).decode('ascii')==value,'canonical exact base64')
    payload=raw[location['json_begin']:location['json_end']]
    token=b'"base64":"'+value.encode('ascii')+b'"'
    need(payload.count(token)==1,'unique exact base64 JSON field')
    begin=location['json_begin']+payload.index(token)+len(b'"base64":"')
    return block,{**location,'base64_begin':begin,'base64_end':begin+len(value)}

def unpack(raw,github_log=False):
    need(0<len(raw)<=LOG_CAP,'bounded complete input log')
    rows=record_lines(raw,V2,github_log)
    need(3<=len(rows)<=((COMPRESSED_CAP+CHUNK-1)//CHUNK)+2,'bounded complete packed record sequence')
    first=rows[0][0];last=rows[-1][0]
    common_keys=('schema','encoding','raw_stdout','compressed','chunk_bytes','chunk_count','encoded_stdout_cap','decoded_original_cap')
    keys(first,('record',)+common_keys)
    keys(last,('record',)+common_keys+('whole_inner_stdout_roundtrip','CPU_seconds','wall_seconds','transport_complete'))
    need(first['record']=='PACK_BEGIN' and last['record']=='PACK_END','complete single pack endpoints')
    need(enc({k:first[k]for k in common_keys})==enc({k:last[k]for k in common_keys}),'type-sensitive pack endpoint identity')
    need(first['schema']=='heptatorch.composed-alpha.exact-stdout-zlib-pack.v2' and first['encoding']=='zlib+base64','fixed pack schema/encoding')
    for key,value in(('chunk_bytes',CHUNK),('encoded_stdout_cap',ENCODED_CAP),('decoded_original_cap',CAP)):
        integer(first[key],value,value,key)
    expected_pin(first['raw_stdout'],ENCODED_CAP);expected_pin(first['compressed'],COMPRESSED_CAP)
    need(first['raw_stdout']['bytes']>0 and first['compressed']['bytes']>0,'nonempty exact transcript and zlib stream')
    count=(first['compressed']['bytes']+CHUNK-1)//CHUNK
    integer(first['chunk_count'],count,count,'pack chunks');need(len(rows)==count+2,'all pack chunks exactly once')
    blocks=[];locators=[];total=0
    for sequence,(record,location)in enumerate(rows[1:-1]):
        keys(record,('record','sequence','offset','bytes','sha256','git_blob_sha','base64'))
        need(record['record']=='PACK_CHUNK','ordered pack chunk')
        integer(record['sequence'],sequence,sequence,'pack sequence');integer(record['offset'],total,total,'pack offset')
        expected=min(CHUNK,first['compressed']['bytes']-total)
        integer(record['bytes'],expected,expected,'exact packed chunk size')
        block,loc=decoded_chunk(record,CHUNK,raw,location);blocks.append(block)
        locators.append({**loc,'sequence':sequence,'compressed_begin':total,'compressed_end':total+len(block),**pin(block)})
        total+=len(block)
    packed=b''.join(blocks);same_pin(packed,first['compressed'],COMPRESSED_CAP)
    decoder=zlib.decompressobj();inner=decoder.decompress(packed,first['raw_stdout']['bytes']+1)
    need(decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail,'one complete zlib stream, no tail or over-expansion')
    same_pin(inner,first['raw_stdout'],ENCODED_CAP)
    need(last['transport_complete']is True and last['whole_inner_stdout_roundtrip']is True,'complete pack and producer reverse')
    duration(last['CPU_seconds'],30,'pack CPU');duration(last['wall_seconds'],45,'pack wall')
    return inner,{'input_log':pin(raw),'compressed':pin(packed),'inner_stdout':pin(inner),
                 'pack_records':len(rows),'pack_chunks':locators,'pack_begin':rows[0][1],
                 'pack_end':rows[-1][1],'github_timestamp_mode':github_log,'producer_terminal':last}

def restore_inner(raw,head,run_id,attempt=1):
    need(type(head)is str and re.fullmatch('[0-9a-f]{40}',head),'caller expected source head')
    need(type(run_id)is str and re.fullmatch('[0-9]+',run_id),'caller expected run identity')
    integer(attempt,1,1,'first attempt');need(0<len(raw)<=ENCODED_CAP,'bounded exact inner stdout')
    rows=record_lines(raw,V1)
    need(4<=len(rows)<=((CAP+CHUNK-1)//CHUNK)+3*(len(ALLOWLIST)+1)+2,'bounded old record population')
    begin=rows[0][0];end=rows[-1][0]
    shared=('head','run_id','attempt','census','original_file_count','decoded_original_bytes','decoded_total_with_census','decoded_transport_cap')
    keys(begin,('record',)+shared+('decoded_original_cap',))
    keys(end,('record',)+shared+('all_final_whole_rereads','CPU_seconds','wall_seconds','transport_complete'))
    need(begin['record']=='TRANSPORT_BEGIN' and end['record']=='TRANSPORT_END','complete inner endpoints')
    need(enc({k:begin[k]for k in shared})==enc({k:end[k]for k in shared}),'type-sensitive full inner endpoint identity')
    need(begin['head']==head and begin['run_id']==run_id,'caller-bound original source/run')
    integer(begin['attempt'],attempt,attempt,'inner attempt')
    for field in('decoded_original_cap','decoded_transport_cap'):integer(begin[field],CAP,CAP,field)
    expected_pin(begin['census'],65536)
    integer(begin['original_file_count'],0,len(ALLOWLIST),'present original count')
    integer(begin['decoded_original_bytes'],0,CAP,'original total')
    integer(begin['decoded_total_with_census'],1,CAP,'total including census')
    need(begin['decoded_total_with_census']==begin['decoded_original_bytes']+begin['census']['bytes'],'full census within same original cap')
    need(end['transport_complete']is True and end['all_final_whole_rereads']is True,'original full transport completion')
    duration(end['CPU_seconds'],30,'original transport CPU');duration(end['wall_seconds'],45,'original transport wall')
    cursor=1;files={};file_rows=[];total=0
    while cursor<len(rows)-1:
        record,location=rows[cursor];start_index=cursor;cursor+=1
        keys(record,('record','path','bytes','sha256','git_blob_sha','chunk_count','chunk_bytes'))
        name=record['path'];need(type(name)is str and name in ALLOWLIST+(CENSUS,) and name not in files,'literal unique file role')
        need(record['record']=='FILE_BEGIN','complete file begin')
        h=selected_pin(record,CAP-total);integer(record['chunk_bytes'],CHUNK,CHUNK,'original chunk size')
        count=(h['bytes']+CHUNK-1)//CHUNK;integer(record['chunk_count'],count,count,'original chunks')
        need(cursor+count<len(rows)-1,'all chunks and file end precede transport end')
        blocks=[];chunks=[];offset=0
        for sequence in range(count):
            chunk,chunk_loc=rows[cursor];cursor+=1
            keys(chunk,('record','path','sequence','offset','bytes','sha256','git_blob_sha','base64'))
            need(chunk['record']=='FILE_CHUNK' and chunk['path']==name,'chunk bound to current role')
            integer(chunk['sequence'],sequence,sequence,'original chunk sequence');integer(chunk['offset'],offset,offset,'original chunk offset')
            expected=min(CHUNK,h['bytes']-offset);integer(chunk['bytes'],expected,expected,'exact original chunk extent')
            block,loc=decoded_chunk(chunk,CHUNK,raw,chunk_loc);blocks.append(block)
            chunks.append({**loc,'sequence':sequence,'file_begin':offset,'file_end':offset+len(block),**pin(block)})
            offset+=len(block)
        final,final_loc=rows[cursor];cursor+=1
        keys(final,('record','path','bytes','sha256','git_blob_sha','chunk_count','EOF'))
        need(final['record']=='FILE_END' and final['path']==name and final['EOF']is True,'complete same-role file EOF')
        integer(final['chunk_count'],count,count,'file final chunk count');need(selected_pin(final,CAP-total)==h,'same exact file endpoints')
        body=b''.join(blocks);same_pin(body,h,CAP-total);files[name]=body;total+=len(body)
        file_rows.append({'path':name,**h,'begin':location,'chunks':chunks,'end':final_loc,
                          'inner_record_begin':start_index,'inner_record_end':cursor,'complete_contiguous_file_range':[0,len(body)]})
        if name==CENSUS:need(cursor==len(rows)-1,'census is last complete file')
    need(cursor==len(rows)-1 and len(files)==begin['original_file_count']+1 and CENSUS in files,'complete declared file population')
    need(total==begin['decoded_total_with_census'],'exact original plus census decoded total')
    same_pin(files[CENSUS],begin['census'],65536)
    census=parse(files[CENSUS]);need(type(census)is dict,'whole original census object')
    need(census['schema']=='heptatorch.composed-alpha.full65-ci.allowlisted-original-log-transport.v1','fixed original census schema')
    need(census['status']=='PASS_EXACT_PRESENT_ORIGINAL_BYTES','census transport status only')
    need(census['head']==head and census['run_id']==run_id,'census exact original source/run');integer(census['attempt'],attempt,attempt,'census attempt')
    need(type(census['allowlist'])is list and census['allowlist']==list(ALLOWLIST),'entire literal66 allowlist')
    present=[n for n in ALLOWLIST if n in files];missing=[n for n in ALLOWLIST if n not in files]
    need(type(census['missing'])is list and census['missing']==missing,'all actual missing roles explicit')
    need(list(files)==present+[CENSUS],'complete original allowlist order')
    integer(census['present_count'],len(present),len(present),'census present count')
    integer(census['decoded_original_bytes'],total-len(files[CENSUS]),total-len(files[CENSUS]),'census decoded total')
    integer(census['decoded_original_cap'],CAP,CAP,'census original cap');integer(census['chunk_bytes'],CHUNK,CHUNK,'census chunk size')
    need(enc(census['limits'])==enc({'CPU_seconds':30,'wall_seconds':45,'RLIMIT_AS_bytes':268435456,'nice':19}),'unchanged original transport limits')
    need(census['all_source_capsule_and_environment_reads_excluded_from_output']is True and census['missing_roles_are_not_success']is True,'complete old transport scope')
    need(census['native_reexecuted']is False and census['stage_qualification_inherited']is False,'transport carries no execution/qualification inheritance')
    expected_pin(census['controller'],65536);expected_pin(census['checkout_manifest'],262144)
    need(type(census['files'])is list and len(census['files'])==len(present),'complete original census file population')
    for name,row in zip(present,census['files']):
        keys(row,('path','bytes','sha256','git_blob_sha','physical_decimal_strings'))
        need(row['path']==name,'exact census role order');same_pin(files[name],selected_pin(row,CAP),CAP)
        p=row['physical_decimal_strings']
        need(type(p)is list and len(p)==7 and all(type(x)is str and re.fullmatch('-?(0|[1-9][0-9]*)',x)for x in p),'original physical decimal strings remain strings')
    return files,{'head':head,'run_id':run_id,'attempt':attempt,'inner_stdout':pin(raw),'inner_records':len(rows),
                  'original_file_count':len(present),'census_file_count':1,'decoded_original_bytes':total-len(files[CENSUS]),
                  'decoded_total_with_census':total,'decoded_transport_cap':CAP,'missing':missing,
                  'census':pin(files[CENSUS]),'files':file_rows,'original_begin':rows[0][1],'original_end':rows[-1][1],
                  'original_census_rewritten':False,'original_terminal':end,'application_qualification':False}

def restore_packed(raw,head,run_id,attempt=1,github_log=False):
    inner,pack=unpack(raw,github_log)
    files,index=restore_inner(inner,head,run_id,attempt)
    return inner,files,{'schema':'heptatorch.full65.compressed-log.complete-reverse-index.v2',
                        'pack':pack,'original_transport':index,
                        'reverse_rule':'Decode every ordered outer zlib chunk to exact inner stdout, then the specified inner line/base64 ranges to each contiguous original file range.',
                        'no_native_or_Torch_or_CI_execution':True}

def main():
    ap=argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument('--log',type=Path,required=True);ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--head',required=True);ap.add_argument('--run-id',required=True);ap.add_argument('--attempt',type=int,default=1)
    ap.add_argument('--github-log',action='store_true')
    ap.add_argument('--expected-inner-bytes',type=int);ap.add_argument('--expected-inner-sha256')
    a=ap.parse_args();start=time.monotonic();c0=resource.getrusage(resource.RUSAGE_SELF)
    need(resource.getrlimit(resource.RLIMIT_CPU)==(30,30) and resource.getrlimit(resource.RLIMIT_AS)==(268435456,268435456) and os.getpriority(os.PRIO_PROCESS,0)==19,'bounded reader30CPU45wall256MiB nice19')
    signal.signal(signal.SIGALRM,lambda *_:(_ for _ in()).throw(TimeoutError('reader45wall')));signal.alarm(45)
    raw,identity=whole(a.log,LOG_CAP)
    inner,files,index=restore_packed(raw,a.head,a.run_id,a.attempt,a.github_log)
    need((a.expected_inner_bytes is None)==(a.expected_inner_sha256 is None),'paired external expected inner identity')
    if a.expected_inner_bytes is not None:
        need(len(inner)==a.expected_inner_bytes and pin(inner)['sha256']==a.expected_inner_sha256,'external full original stdout identity')
    a.output.mkdir(parents=True,exist_ok=False)
    create(a.output/'INNER_STDOUT.bin',inner)
    for name,body in files.items():create(a.output/'originals'/name,body)
    create(a.output/'COMPLETE_REVERSE_INDEX.json',enc(index))
    need(whole(a.log,LOG_CAP)==(raw,identity),'final complete source log reread')
    c1=resource.getrusage(resource.RUSAGE_SELF);cpu=(c1.ru_utime-c0.ru_utime)+(c1.ru_stime-c0.ru_stime);wall=time.monotonic()-start
    need(cpu<=30 and wall<=45,'observed whole offline reader budget')
    report={'schema':'heptatorch.full65.compressed-log.readback.v2','status':'PASS_COMPLETE_TRANSPORT_BYTES_ONLY',
            'input':pin(raw),'inner_stdout':pin(inner),'reverse_index':pin((a.output/'COMPLETE_REVERSE_INDEX.json').read_bytes()),
            'files':len(files),'decoded_bytes':sum(map(len,files.values())),'CPU_seconds':cpu,'wall_seconds':wall,
            'original_census_rewritten':False,'native_or_CI_executed':False,'application_qualification':False}
    create(a.output/'REPORT.json',enc(report));signal.alarm(0);print(json.dumps(report,sort_keys=True));return 0

if __name__=='__main__':raise SystemExit(main())
