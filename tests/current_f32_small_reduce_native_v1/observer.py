"""Unchanged complete original legacy F32/AD Owner decoder; no Tensor evaluator."""
import struct

TAG = 1 << 63
BASE = 139264


class Memory:
    def __init__(self,raw):
        self.raw=raw;assert len(raw)>BASE+128
        assert raw[64:72] in (b'HTVAD001',) and raw[BASE:BASE+8] in (b'HTOVAD01',)
        self.slots=self.q(BASE+16);self.pool=self.q(BASE+24);self.start=BASE+144+552*self.slots
        assert self.start+self.pool==len(raw)

    def q(self,at):
        assert 0<=at<=len(self.raw)-8
        return struct.unpack_from('<Q',self.raw,at)[0]

    def row(self,kind,token):
        slot=token&0xffffff;assert token>>24&255==kind and 0<slot<=self.slots
        at=BASE+128+((kind-1)*self.slots+slot-1)*64;value=struct.unpack_from('<8Q',self.raw,at)
        assert value[0]==token>>32 and value[1]==1
        return value

    def public_node(self,token):
        row=self.row(1,token);node=row[6];d=self.node(node);assert d[24]==token and d[25]==1 and d[30]==1
        return node

    def node(self,index):
        assert 0<index<self.q(8)
        address=self.q(4096+(index>>8)*8);assert address&TAG
        at=self.start+(address&(TAG-1))+(index&255)*672
        assert at<=len(self.raw)-672
        return struct.unpack_from('<84Q',self.raw,at)

    def tensor(self,index):
        node=self.node(index);assert node[38]==1 and node[30]==1
        self.row(1,node[24]);storage=self.row(2,node[27]);version=self.row(3,node[28])
        assert storage[5]>0 and storage[7]==0
        rank,n=node[0],node[1];shape=list(node[12:12+rank]);strides=list(node[16:16+rank]);dtype=node[72];width={0:4,1:1,2:8}[dtype]
        assert node[29]%width==0;offset=node[29];physical_at=self.start+storage[2]
        assert physical_at<=len(self.raw) and storage[3]<=len(self.raw)-physical_at
        physical=self.raw[physical_at:physical_at+storage[3]];logical=bytearray()
        for i in range(n):
            remaining=i;address=offset
            for axis in range(rank-1,-1,-1):address+=(remaining%shape[axis])*strides[axis]*width;remaining//=shape[axis]
            assert address<=len(physical) and width<=len(physical)-address
            logical.extend(physical[address:address+width])
        root=None
        if node[83] != 0:
            rootnode=self.node(node[80]);assert rootnode[38] and rootnode[40]==node[81];root=rootnode[40]
        return {'dtype':{0:'torch.float32',1:'torch.bool',2:'torch.int64'}[dtype],'element_size':width,
                'shape':shape,'strides':strides,'numel':n,'storage_bytes':storage[3],
                'storage_offset_elements':offset//width,'version':version[2],
                'requires_grad':bool(node[4]),'is_leaf':node[5]==0,'is_view':bool(node[51]),
                'grad_fn':None if node[5]==0 else 'NATIVE_HISTORY_PRESENT',
                'logical_bytes':len(logical),'logical_bytes_hex':logical.hex(),'storage_bytes_hex':physical.hex(),
                'native_node':index,'native_incarnation':node[40],'native_storage_id':node[27],
                'native_version_id':node[28],'native_base_incarnation':root}
