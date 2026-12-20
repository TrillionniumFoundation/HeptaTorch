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
BASIS_FIELDS=('dtype','element_size','shape','strides','numel','storage_bytes','storage_offset',
        'version','requires_grad','is_leaf','retains_grad','logical_hex')
FIELDS=BASIS_FIELDS+('is_view','storage_hex')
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
    wide=any(c[0] in (71,72,79) for c in commands)
    inspect=any(c[0]==96 and len(c)>2 and c[2]==2 for c in commands)
    storage=any(c[0]==96 and len(c)>2 and c[2]==3 for c in commands)
    versioned=wide or inspect or storage
    need(not versioned or len(commands)==1,'one complete explicitly versioned public command')
    magic=b'HTOPT066' if wide else b'HTINSP01' if inspect else b'HTSTOR01' if storage else b'HTORCH03'
    body=magic+Q([len(commands),end+len(data),int(versioned)])+records+data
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
        need(rank<=4 and (dtype,width) in ((0,4),(4,8)) and generation>0 and requires in (0,1) and leaf in (0,1),
             'declared CPU F32/F64 parameter and state public profile')
        shape=words[3:3+rank];strides=words[7:7+rank]
        storage_id,version_id,version,offset,storage_bytes=words[11:]
        need(math.prod(shape)==count and offset%width==0,'public shape and offset')
        data=self.one((98,token,0,count))
        need(data['value']==count and len(data['payload'])==width*count,'all public logical tensor bytes')
        need(all(math.isfinite(x) for x in struct.unpack('<'+('f' if dtype==0 else 'd')*count,data['payload'])),'finite actual native tensor')
        retained=rows[2]['value'];need(retained in (0,1) and not rows[2]['payload'],'public retains_grad flag')
        identity=dict(storage=storage_id,version=version_id,generation=generation)
        if token in self.identities:need(self.identities[token]==identity,'stable published Tensor storage/version/incarnation identity')
        else:self.identities[token]=identity
        inspected=self.one((96,token,2))
        need(inspected['value']==dtype and len(inspected['payload'])==40,'complete direct version1 inspection response')
        dtype2,width2,generation2,leaf2,is_view=struct.unpack('<5Q',inspected['payload'])
        need((dtype2,width2,generation2,leaf2)==(dtype,width,generation,leaf) and is_view in (0,1),
             'independent new inspection preserves all four original typed fields and exposes actual view flag')
        storage=self.one((96,token,3))
        need(storage['value']==storage_bytes and len(storage['payload'])==storage_bytes,
             'all actual initialized tensor-owned Storage bytes through the versioned public getter')
        self.snapshots+=1
        return dict(dtype=dtype,element_size=width,shape=shape,strides=strides,numel=count,storage_bytes=storage_bytes,
            storage_offset=offset//width,version=version,requires_grad=bool(requires),is_leaf=bool(leaf),
            retains_grad=bool(retained),logical_hex=data['payload'].hex(),is_view=bool(is_view),storage_hex=storage['payload'].hex())
    def create(self,description,requires=None):
        shape=description['shape'];values=description['values'];dtype=description.get('dtype',0)
        need(dtype in (0,4) and len(shape)<=4 and math.prod(shape)==len(values),'finite explicit F32/F64 factory profile')
        raw=struct.pack('<'+('f' if dtype==0 else 'd')*len(values),*values)
        flag=int(description.get('requires',False) if requires is None else requires)
        need(flag in (0,1),'original ordinary requires_grad flag')
        # Match the observable factory contract using a real flat no-grad
        # literal, dense geometry alias, identity transpose view and leaf setter.
        cfg=Q([1,0,len(values),0,0,0,160,len(raw)])
        body=b'HTORCH03'+Q([1,160+len(raw),0])+Q([97,dtype,96,0,0,0,0,0])+cfg+raw
        row=self.issue(body,[97])[0];base=row['value']
        need(base>0 and not row['payload'],'real public flat literal base')
        reshaped=view=0
        try:
            stride=1;strides=[]
            for size in reversed(shape):strides.append(stride);stride*=max(1,size)
            strides.reverse();geometry=Q([dtype,len(shape),0,len(values),*shape,*strides])
            aliased=self.one((147,1,6,base,Payload(geometry),len(geometry)))
            reshaped=aliased['value'];need(reshaped>0 and reshaped!=base and not aliased['payload'],'distinct public dense geometry alias')
            viewed=self.one((159,1,1,reshaped,0,0))
            view=viewed['value'];need(view>0 and view not in (base,reshaped) and not viewed['payload'],'real public identity transpose view')
            enabled=self.one((90,view,flag))
            need(enabled['value']==view and not enabled['payload'],'public leaf requires_grad preserves the view handle')
        except BaseException:
            if view:self.one((41,view))
            raise
        finally:
            if reshaped:self.one((41,reshaped))
            self.one((41,base))
        return view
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

