"""Exact complete Storage bytes via ordinary public Tensor handles."""
import struct
import abi_engine,common,wire

def packet(handle,query=3,magic=b'HTSTOR01',version=1,reserved=(0,0,0,0,0),count=1,total=96,opcode=96):
    raw=bytearray(wire.packet([(opcode,handle,query,*reserved)]));raw[:8]=magic
    struct.pack_into('<3Q',raw,8,count,total,version);return bytes(raw)

class Observer(abi_engine.Observer):
    def storage(self,handle,expected):
        status,rows=self.request(packet(handle));self.check('Storage public status',status,0)
        self.check('whole Storage record selector',[r['opcode']for r in rows],[96]);row=rows[0]
        self.check('all requested Storage bytes returned',row['payload'],expected)
        self.check('Storage bytecount in result and payload',[row['value'],len(row['payload'])],[len(expected)]*2)
        return dict(bytes=len(row['payload']),sha256=common.sha(row['payload']))

    def layout(self,c):
        source=self.create(c);before=self.snapshot(source);expected=bytes.fromhex(c['storage_hex'])
        first=self.storage(source,expected);self.check('repeat Storage bytes identical',self.storage(source,expected),first)
        self.check('read does not change ordinary Tensor state',self.snapshot(source),before)
        for magic,version in ((b'HTORCH03',0),(b'HTOPT064',1),(b'HTINSP01',1)):
            self.refused(packet(source,magic=magic,version=version),7)
        for pos in range(5):
            for value in (1,(1<<64)-1):
                reserved=[0]*5;reserved[pos]=value;self.refused(packet(source,reserved=tuple(reserved)),7)
        for version in (0,2,(1<<64)-1):self.refused(packet(source,version=version),100)
        for count in (0,2):self.refused(packet(source,count=count),100)
        for total in (32,95,97,104):self.refused(packet(source,total=total),100)
        for query in (0,1,2,4):self.refused(packet(source,query=query),7)
        for opcode in (0,97,147):self.refused(packet(source,opcode=opcode),7)
        self.check('all refusal paths leave ordinary Tensor state unchanged',self.snapshot(source),before)
        view=self.one(159,1,1,source,0,max(0,c['rank']-1),0,0)['value']
        common.need(view>0 and view!=source,'distinct public transpose view')
        viewed=self.snapshot(view);self.check('view shares actual Storage and Version',viewed['query'][6:9],before['query'][6:9])
        self.check('view Storage includes offset and strided holes',self.storage(view,expected),first)
        self.release(source);self.check('view survives base public release',self.snapshot(view),viewed)
        self.check('full Storage remains after base release',self.storage(view,expected),first)
        old,_=self.request(wire.packet([(96,source,0)]));common.need(old!=0,'old public handle is stale')
        self.refused(packet(source),old);self.release(view)
        old,_=self.request(wire.packet([(96,view,0)]));common.need(old!=0,'last public view is stale');self.refused(packet(view),old)
        return dict(name=c['name'],dtype=c['dtype'],rank=c['rank'],layout=c['layout'],storage=first,
                    logical_numel=before['query'][3],storage_offset=c['offset'],offsets_and_holes_compared=True,
                    storage_version_and_public_lifetime_preserved=True)

    def capacity(self,p):
        handles=[]
        for shape in (p['shape_x'],p['shape_y']):
            count=shape[0]*shape[1]
            c=dict(dtype=0,rank=2,shape=shape,strides=[shape[1],1],offset=0,storage_elements=count,storage_hex=(b'\0'*(4*count)).hex())
            handles.append(self.create(c))
        tensor=self.one(2,1,*handles)['value'];common.need(tensor>0,'ordinary broadcast add allocation')
        def metadata():
            q=self.one(147,1,2,tensor);t=self.one(96,tensor,0)
            return dict(query=q['payload'].hex(),typed=t['payload'].hex())
        before=metadata();status,rows=self.request(packet(tensor));self.check('original bounded response status',status,p['status'])
        if p['status']:
            self.check('capacity failure returns no partial Storage',rows,[]);result=dict(bytes=4*p['elements'],refusal=status)
        else:
            self.check('whole boundary response selector',[r['opcode']for r in rows],[96]);expected=b'\0'*(4*p['elements'])
            self.check('every initialized boundary Storage byte',rows[0]['payload'],expected)
            self.check('whole boundary bytecount',rows[0]['value'],len(expected));result=common.pin(expected)
        self.check('capacity/read leaves Tensor metadata unchanged',metadata(),before)
        for token in (tensor,*reversed(handles)):self.release(token)
        return dict(name=p['name'],storage=result,public_response_limit_preserved=True)
