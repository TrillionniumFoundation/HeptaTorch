#!/usr/bin/env python3
"""Normal public wire transport: stdin/stdout only, no process-memory access."""
import hashlib
import json
import math
from pathlib import Path
import select
import struct
import subprocess
import time

MIB=1<<20
FIELDS=('dtype','element_size','shape','strides','numel','storage_bytes','storage_offset',
        'version','requires_grad','is_leaf','retains_grad','logical_hex')
def need(v,m):
    if not v:raise ValueError(m)
def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def save(path,obj):
    with path.open('x') as stream:stream.write(json.dumps(obj,indent=2,sort_keys=True,allow_nan=False)+'\n')
def Q(values):return struct.pack('<'+'Q'*len(values),*values)

class Payload:
    def __init__(self,data,alignment=8):self.data=bytes(data);self.alignment=alignment

def packet(commands):
    end=32+64*len(commands);data=bytearray();records=bytearray()
    for command in commands:
        need(1<=len(command)<=8,'complete normal public command')
        words=[]
        for word in command:
            if isinstance(word,Payload):
                while (end+len(data))%word.alignment:data.append(0)
                words.append(end+len(data));data.extend(word.data)
            else:words.append(int(word)&((1<<64)-1))
        records.extend(Q(words+[0]*(8-len(words))))
    body=b'HTORCH03'+Q([len(commands),end+len(data),0])+records+data
    need(len(body)<=MIB,'normal request extent')
    return bytes(body)

def parse(raw):
    need(len(raw)>=32,'whole public response header')
    magic,version,count,status=struct.unpack_from('<8s3Q',raw)
    need(magic==b'HTORSP03' and version==3,'public response envelope')
    need(status==0,'normal public request status '+str(status))
    rows=[];at=32
    for _ in range(count):
        need(at+32<=len(raw),'complete public response record')
        opcode,error,value,size=struct.unpack_from('<4Q',raw,at);at+=32
        need(error==0 and at+size<=len(raw),'successful complete public record')
        rows.append(dict(opcode=opcode,value=value,payload=raw[at:at+size]));at+=size
    need(at==len(raw),'every public response byte consumed')
    return rows

class Session:
    def __init__(self,binary,out):
        self.binary=Path(binary).resolve();self.identity=pin(self.binary.read_bytes())
        self.out=Path(out);self.out.mkdir(parents=True,exist_ok=False)
        self.requests=(self.out/'requests.frames.bin').open('xb')
        self.responses=(self.out/'responses.frames.bin').open('xb')
        self.p=subprocess.Popen([str(self.binary)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env={'PATH':''},bufsize=0)
        self.rows=[];self.identities={};self.snapshots=0;self.finished=False
    def read_exact(self,count):
        raw=bytearray();deadline=time.monotonic()+120
        while len(raw)<count:
            ready,_,_=select.select([self.p.stdout],[],[],max(0,deadline-time.monotonic()))
            need(bool(ready),'normal response deadline')
            part=self.p.stdout.read(count-len(raw))
            need(bool(part),'complete normal response before EOF')
            raw.extend(part)
        return bytes(raw)
    def issue(self,body,opcodes):
        need(self.p.poll() is None,'live normal public session')
        request=b'HTOWNR01'+struct.pack('<Q',len(body))+body
        self.requests.write(request);self.requests.flush()
        at=0;deadline=time.monotonic()+120
        while at<len(request):
            _,ready,_=select.select([],[self.p.stdin],[],max(0,deadline-time.monotonic()))
            need(bool(ready),'normal request deadline')
            amount=self.p.stdin.write(request[at:]);need(amount>0,'normal request write');at+=amount
        header=self.read_exact(16);magic,length=struct.unpack('<8sQ',header)
        need(magic==b'HTOWNS01' and 32<=length<=MIB,'complete native Owner response envelope')
        raw=self.read_exact(length);self.responses.write(header+raw);self.responses.flush()
        rows=parse(raw);need([x['opcode'] for x in rows]==opcodes,'all requested public responses')
        self.rows.append(dict(frame=len(self.rows)+1,pid=self.p.pid,opcodes=opcodes,request=pin(request),response=pin(header+raw)))
        return rows
    def run(self,commands):return self.issue(packet(commands),[c[0] for c in commands])
    def one(self,command):return self.run([command])[0]
    def tensor(self,token):
        rows=self.run([(13,token),(96,token,0),(94,token)])
        need(len(rows[0]['payload'])==128 and len(rows[1]['payload'])==32,'complete public Tensor metadata')
        words=list(struct.unpack('<16Q',rows[0]['payload']))
        dtype,width,generation,leaf=struct.unpack('<4Q',rows[1]['payload'])
        rank,count,requires=words[:3]
        need(rank<=4 and (dtype,width) in ((0,4),(2,8),(4,8)) and generation>0 and requires in (0,1) and leaf in (0,1),
             'declared CPU F32 parameters and F32/F64 scalar-state public profile')
        shape=words[3:3+rank];strides=words[7:7+rank]
        storage_id,version_id,version,offset,storage_bytes=words[11:]
        need(math.prod(shape)==count and offset%width==0,'public shape and offset')
        data=self.one((98,token,0,count))
        need(data['value']==count and len(data['payload'])==width*count,'all public logical tensor bytes')
        # This new L1 matrix declares finite, infinite and NaN bit patterns; preserve every observed bit.
        retained=rows[2]['value'];need(retained in (0,1) and not rows[2]['payload'],'public retains_grad flag')
        identity=dict(storage=storage_id,version=version_id,generation=generation)
        if token in self.identities:need(self.identities[token]==identity,'stable published Tensor storage/version/incarnation identity')
        else:self.identities[token]=identity
        self.snapshots+=1
        return dict(dtype=dtype,element_size=width,shape=shape,strides=strides,numel=count,storage_bytes=storage_bytes,
            storage_offset=offset//width,version=version,requires_grad=bool(requires),is_leaf=bool(leaf),
            retains_grad=bool(retained),logical_hex=data['payload'].hex())
    def create(self,description,requires=None):
        if 'storage_hex' in description:
            shape=description['shape'];strides=description['strides'];rank=len(shape)
            storage=description['storage_elements'];offset=description['storage_offset'];raw=bytes.fromhex(description['storage_hex'])
            flag=int(description.get('requires',False) if requires is None else requires)
            need(description['dtype']==0 and rank==len(strides)<=4 and len(raw)==storage*4 and flag in (0,1),
                 'complete declared F32 strided public factory')
            need(all(type(x) is int and x>=0 for x in shape+strides+[offset,storage]),'nonnegative literal geometry')
            geometry=Q([0,rank,offset,storage,*shape,*strides])
            row=self.one((147,1,1,Payload(geometry),len(geometry),Payload(raw),len(raw),0))
            need(row['value']>0 and not row['payload'],'actual ordinary rank-N factory handle')
            token=row['value']
            changed=self.one((90,token,flag))
            need(changed['value']==token and not changed['payload'],'actual public requires_grad flag preserves handle')
            return token
        shape=description['shape'];dtype=description['dtype'];raw=bytes.fromhex(description['raw_hex'])
        need(dtype in (0,2) and len(shape)<=4 and all(type(x) is int and x>=0 for x in shape),'literal CPU F32/I64 training inputs')
        width=4 if dtype==0 else 8;need(len(raw)==math.prod(shape)*width,'entire fixed literal bytes')
        # New L1 literals include explicit nonfinite bit patterns; the complete frozen plan binds them.
        flag=int(description.get('requires',False) if requires is None else requires)
        need(flag in (0,1) and (dtype!=2 or flag==0),'declared differentiable and integer input roles')
        cfg=Q([len(shape),flag,*shape,*([0]*(4-len(shape))),160,len(raw)])
        body=b'HTORCH03'+Q([1,160+len(raw),0])+Q([97,dtype,96,0,0,0,0,0])+cfg+raw
        row=self.issue(body,[97])[0];need(row['value']>0 and not row['payload'],'real public literal Tensor')
        return row['value']
    def finish(self):
        need(not self.finished,'one normal session completion')
        self.p.stdin.close();self.p.stdin=None
        extra,error=self.p.communicate(timeout=15)
        self.requests.close();self.responses.close();self.finished=True
        (self.out/'stderr.bin').write_bytes(error);(self.out/'stdout-after-eof.bin').write_bytes(extra)
        terminal=dict(pid=self.p.pid,exit_code=self.p.returncode,stdin_closed_normally=True,
            stdout_EOF=True,stderr_EOF=True,stderr=pin(error),stdout_after_final_response=pin(extra),
            frames=len(self.rows),native=self.identity,
            requests=pin((self.out/'requests.frames.bin').read_bytes()),responses=pin((self.out/'responses.frames.bin').read_bytes()),
            only_public_protocol_used=True,process_memory_accessed=False)
        save(self.out/'transport.json',terminal);save(self.out/'frames.json',self.rows)
        need(self.p.returncode==0 and not error and not extra,'complete normal native exit and both clean EOFs')
        need(pin(self.binary.read_bytes())==self.identity,'entire executed image unchanged')
        return terminal
