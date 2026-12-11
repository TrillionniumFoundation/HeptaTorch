"""Real descriptor/storage fixtures for the exact forward kernels."""
import struct
BASE=139264
SLOTS=8
DATA_BASE=BASE+552*SLOTS+144
HIGH=1<<63
PAGE=8192
OUTPUT_OFFSET=4096
SENTINEL=0x3ea00000
def build(values,mode,group=1):
    assert mode in (0,1,2) and group==1 and 1<=len(values)<=129
    n=len(values);count=3*n
    state=bytearray(DATA_BASE+OUTPUT_OFFSET+count*4+64)
    def q(at,value):struct.pack_into("<Q",state,at,value)
    q(8,3);q(4096,PAGE);q(BASE+16,SLOTS);q(BASE+24,8192)
    matrix=[0x3fa00000]*n+list(values)+[0x40200000]*n
    for node,offset in ((1,0),(2,OUTPUT_OFFSET)):
        desc=PAGE+node*672;token=(1<<32)|(2<<24)|node
        fields={0:2,8:count,16:HIGH+offset,32:0 if mode==1 else 1,
                40:0 if node==1 else 21,48:1 if node==2 and mode!=1 else 0,
                96:3,104:n,128:n,136:1,176:1,216:token,304:1,576:0}
        for field,value in fields.items():q(desc+field,value)
        slot=BASE+128+(SLOTS+node-1)*64
        for field,value in {0:1,8:1,16:offset,24:count*4,40:1,48:1,56:0}.items():q(slot+field,value)
    for i,word in enumerate(matrix):struct.pack_into("<I",state,DATA_BASE+i*4,word)
    for i in range(count):struct.pack_into("<I",state,DATA_BASE+OUTPUT_OFFSET+i*4,SENTINEL)
    payload=struct.pack("<8I",mode,group,2,1,21,len(state),DATA_BASE+OUTPUT_OFFSET,count)+state
    frame=b"HTOWNR01"+struct.pack("<Q",len(payload))+payload
    return bytes(state),frame,matrix
