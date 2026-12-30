"""Compare full unchanged layout machinery across I64 and each small integer.

The whole common function is interpreted through the original descriptor block.
Only allocation/private/storage handles are modeled; no native qualification.
"""
from pathlib import Path
import hashlib,json,time
import CHECK_LOGICAL_NOT as C
N=Path(__file__).resolve().parent

def layout_cut(texts,recipe):
    f=C.MemoryFixture(recipe);vm=C.H.VM(texts,f.externals(),cuts={(C.COMMON,'descriptor')})
    try:vm.run(C.COMMON,[f.s,1,1,1])
    except C.H.Cut as cut:
        C.need(cut.function==C.COMMON and cut.block=='descriptor','original precise descriptor boundary')
        s,left,right,action,rank,geo,hold,count=cut.args_at_cut
        C.need((left,right,action)==(1,1,1) and rank==len(recipe['shape']) and count==__import__('math').prod(recipe['shape']),'entire shape/count/arguments')
        shape=[C.get(s,geo+64+i*8) for i in range(rank)]
        strides=[C.get(s,geo+64+(rank+i)*8) for i in range(rank)]
        C.need(C.get(s,0)==0,'layout original success')
        return {'shape':shape,'strides':strides,'count':count,'steps':vm.steps,'byte_loads':len(vm.loads),'byte_stores':len(vm.stores)}
    raise ValueError('descriptor boundary not reached')

def main():
    begin=time.perf_counter();before,after,support,patch=C.source()
    cases=C.load_module(C.ORIGINAL_CASES,'original_integer_layout_relation')
    shapes=[('scalar',[],[],0)]+list(cases.GEOMETRIES)
    shapes += [('vector%d-step%d'%(n,s),[n],[s],2) for n in (1,17,33,257) for s in (1,2)]
    rows=[]
    for name,shape,strides,offset in shapes:
        old=layout_cut(before,cases.make(2,shape,strides,offset))
        for dtype in (9,10,11,12):
            new=layout_cut(after,C.make_small(dtype,shape,strides,offset))
            C.need({k:old[k] for k in ('shape','strides','count')}=={k:new[k] for k in ('shape','strides','count')},'whole original I64 and new smallint layout relation')
            rows.append({'name':name,'dtype':dtype,'original_i64':old,'current_smallint':new})
    C.need(len(rows)==80,'all original twenty geometries across four smallint types')
    report={'schema':'r54.logical-not.whole-layout-preservation.v1','status':'PASS_ALL80_LAYOUT_RELATIONS','rows':rows,
            'source_runtime':support['runtime'],'original_layout':support['functions']['rankn_minmax_layout']['pin'],
            'elapsed_seconds':time.perf_counter()-begin,'qualification':{'native':False,'Torch':False,'Owner':False},
            'boundary':'All common/geometry/layout bodies execute through descriptor creation boundary. Exact I64 output layout compared with each integer type for the same original geometry.'}
    p=N/'checks-layout-relation-v1/COMPLETE_RESULT.json';p.parent.mkdir()
    with p.open('xb') as f:f.write(C.enc(report))
    print(json.dumps({'status':report['status'],'relations':len(rows),'elapsed':report['elapsed_seconds']},sort_keys=True))

if __name__=='__main__':main()
