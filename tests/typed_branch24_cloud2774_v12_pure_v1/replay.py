"""Byte-exact recorded-frame adapter. It never creates or probes a process."""
import gzip
import hashlib
import json
from pathlib import Path
import struct
from types import SimpleNamespace

LIMIT=1<<20
def need(value,message):
    if not value:raise AssertionError(message)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def frames(raw,magic):
    result=[];at=0
    while at<len(raw):
        need(len(raw)-at>=16,'complete recorded frame header')
        found,size=struct.unpack_from('<8sQ',raw,at)
        need(found==magic and 32<=size<=LIMIT and size<=len(raw)-at-16,'complete bounded original frame')
        result.append((raw[at:at+16+size],raw[at+16:at+16+size]))
        at+=16+size
    need(at==len(raw),'entire original transport EOF')
    return result

def adapter(C,wire,original_case,expected_elf):
    original_case=Path(original_case).resolve(strict=True)
    class ReplaySession:
        def __init__(self,binary,*,directory):
            self.executable=Path(binary).resolve(strict=True)
            need(C.identity(self.executable)['sha256']==expected_elf,'complete historical image identity only; no execution')
            self.directory=Path(directory);self.directory.mkdir(parents=True,exist_ok=False)
            self.requests=(self.directory/'requests.frames.bin').open('xb')
            self.responses=(self.directory/'responses.frames.bin').open('xb')
            self.request_raw=C.read(original_case/'transport/requests.frames.bin')
            self.response_raw=C.read(original_case/'transport/responses.frames.bin')
            self.request_frames=frames(self.request_raw,b'HTOWNR01')
            self.response_frames=frames(self.response_raw,b'HTOWNS01')
            self.original_frames=json.loads(C.read(original_case/'frames.json'))
            self.original_owners=json.loads(C.read(original_case/'owners.json'))
            self.transport_raw=C.read(original_case/'transport/transport.json')
            self.transport=json.loads(self.transport_raw)
            self.pid=self.transport['pid']  # Explicitly historical native PID, never a replay child.
            self.exit_code=None;self.frames=0;self.owner_index=0;self.rows=[]
            need(type(self.pid) is int and self.pid>0 and self.transport['exit_code']==0
                 and self.transport['executable_sha256']==expected_elf
                 and self.transport['responses_before_stdin_eof'] is True,'complete original native transport terminal')
            n=self.transport['frames']
            need(n==len(self.request_frames)==len(self.response_frames)==len(self.original_frames)==len(self.transport['rows']),
                 'all complete original wire and metadata populations')
            for i,(request,response,row,record) in enumerate(zip(self.request_frames,self.response_frames,self.original_frames,self.transport['rows'])):
                need(pin(request[1])==row['request'] and pin(response[1])==row['response'],'entire actual request and response bodies')
                status,replies=wire.parse(response[1])
                observed=[dict(opcode=r['opcode'],value=r['value'],payload_hex=r['payload'].hex()) for r in replies]
                need(status==row['status']==0 and observed==row['replies'],'full original parsed response census')
                need(record==dict(frame=i+1,pid=self.pid,response_bytes=len(response[1]),stdin_open=True),
                     'every original frame identity and open-input observation')
        def exchange(self,request):
            need(self.frames<len(self.request_frames),'replay cannot generate a new native request')
            request_chunk,original_request=self.request_frames[self.frames]
            response_chunk,original_response=self.response_frames[self.frames]
            need(request==original_request,'recomputed complete original normal API packet is byte-identical')
            self.requests.write(request_chunk);self.requests.flush()
            self.responses.write(response_chunk);self.responses.flush()
            self.frames+=1
            self.rows.append(dict(frame=self.frames,pid=self.pid,response_bytes=len(original_response),stdin_open=True))
            return original_response
        def owner(self):
            need(self.owner_index<len(self.original_owners),'every complete original Owner is consumed exactly once')
            row=self.original_owners[self.owner_index];self.owner_index+=1
            need(row['frame']==self.frames and row['pid']==self.pid and row['live']==1
                 and row['length']==row['bytes'] and 0<=row['length']<=64*(1<<20),'complete recorded Owner frame/PID/extent')
            compressed=C.read(original_case/'owners'/(row['sha256']+'.bin.gz'))
            raw=gzip.decompress(compressed)
            need(pin(raw)=={k:row[k] for k in ('bytes','sha256')},'entire original uncompressed Owner SHA256 and EOF')
            need((row['pointer']==0)==(row['length']==0),'original canonical buffer pointer/extent relation')
            return dict(pointer=row['pointer'],length=row['length'],bytes=raw,live=row['live'])
        def finish(self):
            self.requests.close();self.responses.close()
            need(self.frames==len(self.request_frames) and self.owner_index==len(self.original_owners),
                 'all original normal API frames and complete Owner snapshots were replayed')
            need((self.directory/'requests.frames.bin').read_bytes()==self.request_raw
                 and (self.directory/'responses.frames.bin').read_bytes()==self.response_raw,'both complete original transport streams reproduced')
            self.exit_code=self.transport['exit_code']
            result=dict(pid=self.pid,frames=self.frames,executable_sha256=expected_elf,rows=self.rows,
                        exit_code=self.exit_code,responses_before_stdin_eof=True)
            need(result==self.transport,'complete historical native transport metadata reconstructed')
            (self.directory/'transport.json').write_text(json.dumps(result,indent=2)+'\n')
    return SimpleNamespace(Payload=wire.Payload,packet=wire.packet,parse=wire.parse,Session=ReplaySession)
