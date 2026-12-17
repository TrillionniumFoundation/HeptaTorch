"""Bounded final006 HTTP ranges with explicit failed-process partial preservation."""
import concurrent.futures
from collections import deque
import hashlib
import json
from pathlib import Path
import re

OLD_RAW=dict(bytes=1524832,sha256='88555e003d3eca48631e6738bb6293c0814e500e20919c09499aec462d6b3ee7')
OLD_RECEIPT=dict(bytes=1105,sha256='54107300ee9323be845697dc015eb7d155eff86bbb88b164942d9c1623e33a43')
OLD_STDERR=dict(bytes=77,sha256='3466c616e629f96ba1ae31597d19e328056fa9402040abb71b8c6d321d143ecc')
CHUNK=524288
MAX_REQUESTS=160

def resume(c,process,gh,pins,partial,out,failed_stage,wanted):
    need=c.need
    failed_stage=Path(failed_stage).resolve(strict=True)
    old_dir=failed_stage/'processes/artifact-16998044129-range-tail'
    inputs={}
    def record(path,expected=None):
        path=Path(path).resolve(strict=True);row=c.identity(path)
        need(expected is None or c.simple(row)==c.simple(expected),'whole fixed earlier failed range bytes')
        need(str(path) not in inputs or inputs[str(path)]==row,'whole original input stays physically unchanged')
        inputs[str(path)]=row;return row
    failure=json.loads(c.read(failed_stage/'failure-report.json'))
    record(failed_stage/'failure-report.json')
    need(failure['status']=='FAIL_PRESERVED_EXPLICIT_FINAL006_RANGE_STAGE'
         and len(failure['actual_new_processes'])==1,'the complete actual earlier final006 stage remains failed')
    record(old_dir/'runner.json',OLD_RECEIPT)
    old=json.loads(c.read(old_dir/'runner.json'))
    command=[str(gh),'api','--include','--header','Range: bytes=99893248-125836065',
             '--method','GET','repos/'+pins['repository']+'/actions/artifacts/16998044129/zip']
    need(old==failure['actual_new_processes'][0] and old['argv']==command
         and old['pid']==2846792 and old['exit_code']==1 and old['started'] is True
         and old['stdout_EOF'] is True and old['stderr_EOF'] is True
         and old['forced_cleanup'] is False and not old.get('timed_out')
         and not old.get('error') and not old.get('cleanup_errors')
         and not old.get('terminated_process_groups') and not old.get('running_descendants_after_cleanup'),
         'whole actual previous failed range process and exact successful cleanup boundary')
    record(old_dir/'runner.stdout',OLD_RAW)
    record(old_dir/'runner.stderr',OLD_STDERR)
    need(c.read(old_dir/'runner.stderr').endswith(b'read: connection reset by peer\n'),
         'actual previous TCP reset remains an actual failure')
    record(old_dir/'request-intent.json')
    def header(path,start,end,total):
        identity=c.identity(path)
        with path.open('rb') as stream:prefix=stream.read(65536)
        ends=[(prefix.find(marker),marker) for marker in (b'\r\n\r\n',b'\n\n') if marker in prefix]
        need(ends,'actual range headers terminate within64KiB')
        at,marker=min(ends,key=lambda item:item[0]);offset=at+len(marker)
        lines=prefix[:at].decode('ascii').splitlines()
        need(re.fullmatch(r'HTTP/\d(?:\.\d)? 206(?: [^\r\n]*)?',lines[0]) is not None,
             'every actual partial or complete response must be a real206')
        fields={}
        for line in lines[1:]:
            name,colon,value=line.partition(':')
            need(colon and re.fullmatch(r'[!#$%&\x27*+.^_\x60|~0-9A-Za-z-]+',name),'actual valid response header')
            fields.setdefault(name.lower(),[]).append(value.strip())
        wanted_range='bytes %d-%d/%d'%(start,end,total)
        need(fields.get('content-range')==[wanted_range]
             and fields.get('content-length')==[str(end-start+1)]
             and 0<identity['bytes']-offset<=end-start+1,
             'actual response range/start/end/total and positive bounded received body')
        return offset,identity['bytes']-offset,dict(status=206,content_range=wanted_range,
            declared_content_length=end-start+1,actual_received_body_bytes=identity['bytes']-offset,
            response_header_bytes=offset,response_header_sha256=hashlib.sha256(prefix[:offset]).hexdigest())
    old_offset,old_body,old_headers=header(old_dir/'runner.stdout',99893248,125836065,125836066)
    need(old_offset==1120 and old_body==1523712,'entire exact observed failed-range prefix retained')
    pieces=[dict(path=str(partial/'processes/artifact-16998044129-complete-zip/runner.stdout'),
                 file_offset=0,start=0,bytes=99893248,scope='whole original failed full-download prefix'),
            dict(path=str(old_dir/'runner.stdout'),file_offset=old_offset,start=99893248,bytes=old_body,
                 scope='actual partial body from prior exit1 TCP-reset206; original request remains failed')]
    pending=deque((start,min(start+CHUNK-1,125836065))
                  for start in range(101416960,125836066,CHUNK))
    completed=[];receipts=[];serial=0
    completed_dir=out/'ranges-completed';completed_dir.mkdir()
    def one(index,start,end):
        directory=out/'processes'/('range006-%03d-%d-%d'%(index,start,end))
        directory.mkdir(parents=True,exist_ok=False)
        argv=[str(gh),'api','--include','--header','Range: bytes=%d-%d'%(start,end),
              '--method','GET','repos/'+pins['repository']+'/actions/artifacts/16998044129/zip']
        c.save(directory/'request-intent.json',dict(argv=argv,cwd=str(out),
            actual_environment_inherited=True,environment_values_not_enumerated=True,
            prior_failed_process_restarted=False,range_start=start,range_end=end,
            maximum_requested_body_bytes=CHUNK))
        receipt=process.execute(argv,directory,240,cwd=out,mirror_stdout=False,
            mirror_stderr=False,inherit_environment=True)
        identities={str(directory/name):c.identity(directory/name)
                    for name in ('request-intent.json','runner.json','runner.stdout','runner.stderr')}
        result=dict(index=index,start=start,end=end,process=receipt,complete_files=identities,
                    original_failed_process_reclassified=False)
        # Preserve the complete real terminal even if validation below fails.
        c.save(directory/'actual-terminal.json',result)
        need(receipt.get('started') is True and receipt.get('argv')==argv
             and receipt.get('stdout_EOF') is True and receipt.get('stderr_EOF') is True
             and receipt.get('forced_cleanup') is False and not receipt.get('timed_out')
             and not receipt.get('error') and not receipt.get('execution_error')
             and not receipt.get('cleanup_errors') and not receipt.get('terminated_process_groups')
             and not receipt.get('running_descendants_after_cleanup')
             and receipt.get('stdout_mirrored') is False
             and receipt.get('actual_environment_inherited') is True
             and json.loads(c.read(directory/'runner.json'))==receipt,
             'whole exact actual bounded range process is terminal with both complete streams')
        for channel in ('stdout','stderr'):
            need(c.simple(identities[str(directory/('runner.'+channel))])==
                 dict(bytes=receipt[channel+'_bytes'],sha256=receipt[channel+'_sha256']),
                 'every complete raw actual process stream')
        offset,received,headers=header(directory/'runner.stdout',start,end,125836066)
        if c.complete_receipt(receipt,argv):
            need(received==end-start+1,'a successful bounded range must contain its entire declared body')
            status='COMPLETE_ACTUAL_HTTP206_RANGE_PROCESS0'
        else:
            need(receipt['exit_code']==1 and received<end-start+1
                 and c.read(directory/'runner.stderr').endswith(b'read: connection reset by peer\n'),
                 'only an actual partial206 from the observed TCP-reset failure may advance the byte cursor')
            status='PRESERVED_ACTUAL_FAILED_TCP_RESET_WITH_VERIFIED_POSITIVE_PARTIAL206'
        digest=hashlib.sha256();count=0
        with (directory/'runner.stdout').open('rb') as stream:
            stream.seek(offset)
            while block:=stream.read(c.CHUNK):digest.update(block);count+=len(block)
        need(count==received,'every received body byte consumed through actual EOF')
        result.update(status=status,headers=headers,
            piece=dict(path=str(directory/'runner.stdout'),file_offset=offset,start=start,bytes=received,
                       sha256=digest.hexdigest(),scope=status))
        c.save(directory/'range-result.json',result)
        result['complete_files'][str(directory/'actual-terminal.json')]=c.identity(directory/'actual-terminal.json')
        result['complete_files'][str(directory/'range-result.json')]=c.identity(directory/'range-result.json')
        return result
    fatal=None
    with concurrent.futures.ThreadPoolExecutor(max_workers=2) as pool:
        active={}
        while pending or active:
            while fatal is None and pending and len(active)<2:
                need(serial<MAX_REQUESTS,'explicit finite maximum of160 actual bounded requests')
                start,end=pending.popleft()
                future=pool.submit(one,serial,start,end);active[future]=(serial,start,end);serial+=1
            if not active:break
            ready,_=concurrent.futures.wait(active,return_when=concurrent.futures.FIRST_COMPLETED)
            for future in ready:
                index,start,end=active.pop(future)
                try:value=future.result()
                except BaseException as error:
                    if fatal is None:fatal=error
                    continue
                completed.append(value);receipts.append(value['process']);pieces.append(value['piece'])
                inputs.update(value['complete_files'])
                c.save(completed_dir/('%03d.json'%index),value)
                inputs[str(completed_dir/('%03d.json'%index))]=c.identity(completed_dir/('%03d.json'%index))
                next_start=start+value['piece']['bytes']
                if next_start<=end and fatal is None:pending.appendleft((next_start,end))
                print(json.dumps(dict(event=value['status'],index=index,start=start,end=end,
                    actual_received_body_bytes=value['piece']['bytes'],pid=value['process']['pid'],
                    remaining_ranges=len(pending)+len(active))),flush=True)
            if fatal is not None and not active:raise fatal
    need(not pending and completed,'all declared remaining byte ranges have actual complete coverage')
    pieces.sort(key=lambda row:row['start'])
    cache=out/'artifact-16998044129-complete-reconstructed.zip'
    digest=hashlib.sha256();total=0
    with cache.open('xb') as target:
        for piece in pieces:
            need(piece['start']==total,'all original partials and new ranges cover the file without gaps or overlaps')
            path=Path(piece['path']);before=c.identity(path)
            if str(path) in inputs:need(before==inputs[str(path)],'complete source stream physically unchanged')
            else:inputs[str(path)]=before
            piece_hash=hashlib.sha256();count=0
            with path.open('rb') as source:
                source.seek(piece['file_offset'])
                while count<piece['bytes']:
                    block=source.read(min(c.CHUNK,piece['bytes']-count))
                    need(block,'all declared body bytes physically present')
                    target.write(block);digest.update(block);piece_hash.update(block);count+=len(block);total+=len(block)
                need(source.read(1)==b'','each actual source stream body consumed through complete EOF')
            need('sha256' not in piece or piece_hash.hexdigest()==piece['sha256'],
                 'all recorded actual bounded body bytes match during final reconstruction')
            need(c.identity(path)==before,'all partial and range original bytes remain unchanged')
    need(dict(bytes=total,sha256=digest.hexdigest())==c.simple(wanted)
         and c.simple(c.identity(cache))==c.simple(wanted),
         'all125836066 reconstructed bytes equal the exact one original official ZIP')
    c.unchanged(inputs)
    download=dict(method='exact_original_prefix_plus_preserved_failed206_prefix_plus_bounded_actual_ranges',
        complete_zip=c.identity(cache),prior_failed_range_process=old,prior_failed_range_headers=old_headers,
        prior_failed_range_originals={str(old_dir/name):inputs[str(old_dir/name)]
            for name in ('request-intent.json','runner.json','runner.stdout','runner.stderr')},
        actual_new_ranges=completed,exact_ordered_body_pieces=pieces,
        maximum_concurrent_requests=2,maximum_requested_body_bytes=CHUNK,
        failed_actual_requests=[r['index'] for r in completed if r['process']['exit_code']!=0],
        all_failed_process_terminals_retained_unchanged=True,
        raw_response_headers_retained_privately=True,whole_original_ZIP_bytes_verified=True)
    return cache,download,receipts,inputs
