"""Replay only frozen public request and response bytes; never start a process."""
import hashlib,json,struct
from pathlib import Path
from types import SimpleNamespace
def need(v,m):
    if not v:raise ValueError(m)
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())

def decode_saved_frames(requests,responses,ledger,pid):
    """Decode both complete saved streams; retain the bytes of every command."""
    at=bt=0;decoded=[]
    for index,record in enumerate(ledger):
        request_start,response_start=at,bt
        need(at+16<=len(requests) and bt+16<=len(responses),"complete saved outer envelopes")
        request_magic,request_size=struct.unpack_from("<8sQ",requests,at)
        response_magic,response_size=struct.unpack_from("<8sQ",responses,bt)
        at+=16;bt+=16
        need(request_magic==b"HTOWNR01" and response_magic==b"HTOWNS01" and
             32<=request_size<=1<<20 and 32<=response_size<=1<<20,"normal saved outer envelopes")
        body=requests[at:at+request_size];reply=responses[bt:bt+response_size]
        at+=request_size;bt+=response_size
        need(len(body)==request_size and len(reply)==response_size,"every saved frame byte present")
        magic,count,total,flags=struct.unpack_from("<8s3Q",body)
        magic2,version,response_count,status=struct.unpack_from("<8s3Q",reply)
        need(magic==b"HTORCH03" and total==len(body) and flags==0 and 0<count and
             32+64*count<=len(body) and magic2==b"HTORSP03" and version==3 and
             response_count==count and status==0,"complete successful saved public frame")
        commands=[struct.unpack_from("<8Q",body,32+64*i) for i in range(count)]
        values=[];pos=32
        for command in commands:
            need(pos+32<=len(reply),"complete saved response record")
            opcode,error,value,size=struct.unpack_from("<4Q",reply,pos);pos+=32
            payload=reply[pos:pos+size];pos+=size
            need(opcode==command[0] and error==0 and len(payload)==size,"matching successful whole response")
            values.append((value,payload))
        need(pos==len(reply),"every response record byte consumed")
        need(record["frame"]==index+1 and record["pid"]==pid and
             record["opcodes"]==[c[0] for c in commands] and
             record["request"]==pin(requests[request_start:at]) and
             record["response"]==pin(responses[response_start:bt]),"exact saved frame ledger")
        decoded.append(dict(commands=commands,responses=values,body=body))
    need(at==len(requests) and bt==len(responses),"both complete saved streams at EOF")
    return decoded

def replay(D,binary,case_directory,output,spec,fixture,bind,native_pin):
    case_directory=Path(case_directory);output=Path(output)
    report_raw=bind(case_directory/'report.json');observed=json.loads(report_raw)
    transport_raw=bind(case_directory/'transport.json');transport=json.loads(transport_raw)
    ledger_raw=bind(case_directory/'frames.json');ledger=json.loads(ledger_raw)
    requests=bind(case_directory/'requests.frames.bin',transport['requests'])
    responses=bind(case_directory/'responses.frames.bin',transport['responses'])
    need(bind(case_directory/'stderr.bin',transport['stderr'])==b'' and
         bind(case_directory/'stdout-after-eof.bin',transport['stdout_after_final_response'])==b'',
         'both complete normal saved EOF tails empty')
    need(transport['exit_code']==0 and transport['stdin_closed_normally'] is True and
         transport['stdout_EOF'] is True and transport['stderr_EOF'] is True and
         transport['native']==native_pin and transport['only_public_protocol_used'] is True and
         transport['process_memory_accessed'] is False and transport['pid']==observed['actual_pid'] and
         type(transport['pid']) is int and transport['pid']>0 and transport['frames']==observed['frames']==len(ledger),
         'all saved normal process, image, frame and EOF predicates')
    need(observed['transport']==transport and observed['native_exit_code']==0 and observed['native_executed'] is True and
         observed['Torch_executed'] is False and observed['only_public_protocol_used'] is True and
         observed['process_memory_accessed'] is False and observed['original_fourteen_field_Owner_qualification'] is False,
         'same actual ordinary public producer')
    decoded=decode_saved_frames(requests,responses,ledger,transport['pid'])
    class ReplaySession(D.NormalSession):
        def __init__(self,image,out):
            need(Path(image)==Path(binary) and Path(out)==output,'exact declared normal replay inputs')
            self.binary=Path(image);self.identity=native_pin;self.out=Path(out);self.out.mkdir(parents=True,exist_ok=False)
            self.p=SimpleNamespace(pid=transport['pid'],returncode=0)
            self.rows=[];self.identities={};self.snapshots=0;self.finished=False;self.cursor=0
        def issue(self,body,label_or_opcodes):
            need(self.cursor<len(decoded),'no extra replay command')
            saved=decoded[self.cursor];record=ledger[self.cursor]
            count=struct.unpack_from('<Q',body,8)[0]
            opcodes=[struct.unpack_from('<Q',body,32+64*i)[0] for i in range(count)]
            need(body==saved['body'] and opcodes==record['opcodes'],'every requested public frame byte exactly replayed')
            if not isinstance(label_or_opcodes,str):need(label_or_opcodes==opcodes,'same complete requested operation sequence')
            rows=[dict(opcode=command[0],value=value,payload=payload)
                  for command,(value,payload) in zip(saved['commands'],saved['responses'],strict=True)]
            self.rows.append(record);self.cursor+=1
            return (0,rows) if isinstance(label_or_opcodes,str) else rows
        def finish(self):
            need(not self.finished and self.cursor==len(decoded) and self.rows==ledger,'every original normal frame consumed exactly once')
            self.finished=True
            return transport
    value=D.observe(binary,output,spec,fixture,session_factory=ReplaySession)
    need(value['native_executed'] is False and value['Torch_executed'] is False,'pure replay did not claim execution')
    expected=dict(observed);expected['native_executed']=False
    need(value==expected,'entire normal trace exactly reconstructed; only actual-execution flag differs')
    return value,dict(status='PASS_COMPLETE_NORMAL_PUBLIC_TRAFFIC_REPLAY',frames=len(decoded),
        actual_report=pin(report_raw),transport=pin(transport_raw),frame_ledger=pin(ledger_raw),
        requests=pin(requests),responses=pin(responses),entire_normal_driver_reexecuted=True,
        every_request_byte_equal=True,every_response_byte_consumed=True,both_saved_EOFs_complete=True,
        original_normal_constructor_order_preserved=True,all_public_metadata_redecoded=True,
        process_started=False,Torch_imported=False,process_memory_accessed=False,
        original_fourteen_field_qualification=False)
