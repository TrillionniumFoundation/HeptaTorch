"""Pure public-response ABI controls; these are not native or numerical results."""
import struct
import engine
import common


def verify():
    def observe(dtype, rank, view, leaf, transform=None):
        width={0:4,2:8,4:8}[dtype]
        shape=[1]*rank
        q=[1,dtype,rank,1,0,1,1001,2001,0,int(not leaf),view,0,3001 if rank>4 else 0,rank*16 if rank>4 else 0,*shape,*shape]
        rows=[dict(opcode=147,value=71,payload=struct.pack('<'+'Q'*len(q),*q)),
              dict(opcode=96,value=dtype,payload=struct.pack('<4Q',dtype,width,41,leaf)),
              dict(opcode=147,value=71,payload=b'\0'*width)]
        if transform:
            transform(rows)
        seen=[]
        observer=engine.Observer(None)
        def one(*command):
            expected=[(147,1,2,71),(96,71,0),(147,1,3,71)][len(seen)]
            common.need(command==expected,'exact ordinary query/typed metadata/read ordering')
            seen.append(command)
            return rows[len(seen)-1]
        observer.one=one
        value,identity=observer.tensor(71)
        common.need(len(seen)==3 and value['is_leaf'] is bool(leaf) and identity['incarnation']==41,
                    'leaf comes from actual typed payload, independently of view flag')
        return value
    count=0
    for dtype in (0,2,4):
        for rank in (0,1,5,8):
            for view,leaf in ((0,0),(0,1),(1,0),(1,1)):
                observe(dtype,rank,view,leaf);count+=1
    controls=[]
    def payload(rows,words):
        rows[1]['payload']=struct.pack('<4Q',*words)
    bad=[('wrong_payload_extent',lambda rows:rows[1].update(payload=b'\0'*24)),
         ('wrong_dtype',lambda rows:payload(rows,[4,4,41,1])),
         ('wrong_width',lambda rows:payload(rows,[0,8,41,1])),
         ('zero_incarnation',lambda rows:payload(rows,[0,4,0,1])),
         ('invalid_leaf_flag',lambda rows:payload(rows,[0,4,41,2]))]
    for name,mutate in bad:
        try:
            observe(0,5,0,1,mutate)
        except (AssertionError,ValueError):
            controls.append(name)
        else:
            raise ValueError('incorrect metadata ABI accepted: '+name)
    common.need(count==48 and len(controls)==5,'complete planned public metadata ABI controls')
    return dict(status='PASS_PURE_RESPONSE_ABI_CONTROLS_ONLY',valid_responses=count,
                negative_controls=controls,Torch_executed=False,native_executed=False)
