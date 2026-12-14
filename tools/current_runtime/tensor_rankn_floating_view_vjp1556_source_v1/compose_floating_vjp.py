#!/usr/bin/env python3
"""Extend the frozen1555 direct-view VJP to F32/F64, with full source inverses.

This generates HIA only. It does not execute Torch, the native compiler or H.
The original Half/BF16 candidate and fixed24 qualification inputs are immutable.
"""
from pathlib import Path
import argparse,hashlib,json,re,sys,types

HERE=Path(__file__).resolve().parent
P='rankn_typed_view_vjp_'

def need(x,message):
    if not x:raise AssertionError(message)
def pin(value):
    b=value.encode()if isinstance(value,str)else value
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def js(value):return(json.dumps(value,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def replace_once(text,before,after):
    need(text.count(before)==1,'one complete before expression '+before)
    return text.replace(before,after,1)
def functions(text):
    matches=list(re.finditer(r'^fn ([A-Za-z0-9_]+)\([^\n]*\n[\s\S]*?^end\n',text,re.M))
    result={m[1]:m[0]for m in matches}
    need(len(matches)==len(result),'unique whole functions')
    return result

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--parent',type=Path,default=HERE.parent/'tensor_rankn_typed_view_vjp1555_source_v1/source-v3/aggregate.hepta')
    parser.add_argument('--original-generator',type=Path,default=HERE/'original_generator.py')
    parser.add_argument('--emitter',type=Path,default=HERE/'emitter.py')
    parser.add_argument('--output',type=Path,default=HERE/'source-v4')
    args=parser.parse_args()
    parent=args.parent.read_bytes()
    need(pin(parent)==dict(bytes=5095294,sha256='44145f8cca9d538aaa0c6772f94e184d564df6d45a0370a8ba3dbcd2b69b2a82',git_blob_sha1='2266f170119869ce4e92df3c1c64c57b06e6a74f'),'exact frozen1555')
    old=parent.decode();before=functions(old);need(len(before)==1555,'parent census')
    emitter=args.emitter.read_bytes();module=types.ModuleType('floating_vjp_exact_emitter')
    exec(compile(emitter,str(args.emitter),'exec',dont_inherit=True),module.__dict__)
    Fn,added=module.Fn,module.added
    # The complete emitter is frozen as a source input, not a numerical runtime.
    composer=args.original_generator.read_text()
    def block(name,next_name):
        first="f=Fn(P+'"+name+"',"
        last="f=Fn(P+'"+next_name+"',"
        need(composer.count(first)==composer.count(last)==1,'complete generator block '+name)
        return composer[composer.index(first):composer.index(last)]
    f=Fn(P+'dtype_width',['u64']);dtype,=f.args
    floating=f.any(f.any(f.cmp('eq',dtype,f.c(0)),f.cmp('eq',dtype,f.c(4))),f.any(f.cmp('eq',dtype,f.c(5)),f.cmp('eq',dtype,f.c(6))))
    width=f.call('dtype_width',dtype);zero=f.c(0)
    f.ret(f.val('u64','select('+floating+','+width+','+zero+')'));f.end()
    transforms={}

    src=block('available','base_contiguous');out=src
    out=replace_once(out,"s,p,row=f.guard(f.cmp('ne',row,f.c(0)),[s,p,row]);length=", "s,p,row=f.guard(f.cmp('ne',row,f.c(0)),[s,p,row]);width=f.call(P+'dtype_width',f.word(s,p,576));s,p,row,width=f.guard(f.cmp('gt',width,f.c(0)),[s,p,row,width]);length=")
    out=replace_once(out,"f.cmp('le',length,f.c(524288))","f.cmp('le',length,f.op('int.mul.wrap',width,f.c(262144)))")
    need(out.count('f.c(2)')==3,'three available element widths');out=out.replace('f.c(2)','width')
    out=replace_once(out,'s,length,off=f.guard(ok,[s,length,off])','s,length,off,width=f.guard(ok,[s,length,off,width])')
    transforms['available']=(src,out)

    src=block('view_span','nonoverlap');out=src
    out=replace_once(out,'count=f.word(s,bp,8)\n','count=f.word(s,bp,8);width=f.call(P+\'dtype_width\',f.word(s,bp,576));s,view,count,boff,voff,width=f.guard(f.cmp(\'gt\',width,f.c(0)),[s,view,count,boff,voff,width])\n')
    need(out.count('f.c(2)')==3,'three span element widths');out=out.replace('f.c(2)','width')
    out=replace_once(out,'s,view,count,boff,voff=f.guard(ok,[s,view,count,boff,voff])','s,view,count,boff,voff,width=f.guard(ok,[s,view,count,boff,voff,width])')
    transforms['view_span']=(src,out)

    src=block('admit','output');out=replace_once(src,"f.any(f.cmp('eq',dtype,f.c(5)),f.cmp('eq',dtype,f.c(6)))","f.cmp('gt',f.call(P+'dtype_width',dtype),f.c(0))")
    transforms['admit']=(src,out)

    src=block('output','fill');out=replace_once(src,"f.op('int.mul.wrap',count,f.c(2))","f.op('int.mul.wrap',count,f.call(P+'dtype_width',f.word(s,p,576)))")
    transforms['output']=(src,out)

    src=block('fill','tensor');out=src
    out=replace_once(out,"boff=f.word(s,bp,232);delta=","boff=f.word(s,bp,232);width=f.call(P+'dtype_width',f.word(s,bp,576));s,view,base,seed,out,bp,vp,sp,op,count,rank,bc,voff,boff,width=f.guard(f.cmp('gt',width,f.c(0)),[s,view,base,seed,out,bp,vp,sp,op,count,rank,bc,voff,boff,width]);delta=")
    need(out.count('f.c(2)')==5,'five scatter element widths');out=out.replace('f.c(2)','width')
    need(out.count('s,count,rank,delta')==11,'complete loop/edge width threading')
    out=out.replace('s,count,rank,delta','s,count,rank,width,delta')
    transforms['fill']=(src,out)
    context=dict(Fn=Fn,added=added,P=P)
    for name,(a,b)in transforms.items():exec(compile(b,'floating_vjp_generator_'+name,'exec',dont_inherit=True),context)

    changed={n:b for n,b in added.items()if n in before}
    header=before['rankn_adview_header_valid']
    old_guard='  av14:u64 = const() {"value":5}\n  av15:bool = compare.eq(av11,av14)\n  av16:u64 = const() {"value":6}\n  av17:bool = compare.eq(av11,av16)\n  av18:bool = bool.or(av15,av17)\n'
    new_guard='  floating_width:u64 = call(av11) {"function":"rankn_typed_view_vjp_dtype_width"}\n  floating_zero:u64 = const() {"value":0}\n  av18:bool = compare.gt(floating_width,floating_zero)\n'
    changed['rankn_adview_header_valid']=replace_once(header,old_guard,new_guard)
    f64=before['f64_dtype_audit']
    changed['f64_dtype_audit']=replace_once(f64,'{"function":"rankn_leaf_descriptor_valid"}','{"function":"rankn_adview_admit"}')
    need(len(changed)==7,'five VJP plus header and F64 audit')
    new={n:b for n,b in added.items()if n not in before};need(list(new)==[P+'dtype_width'],'one new dtype helper')
    candidate=old
    for n,b in changed.items():candidate=replace_once(candidate,before[n],b)
    candidate+=''.join(new.values());after=functions(candidate)
    need(len(after)==1556 and all(after[n]==b for n,b in before.items()if n not in changed),'all1548 unaffected functions unchanged')
    inverse=candidate
    for b in reversed(list(new.values())):need(inverse.endswith(b),'complete appended inverse');inverse=inverse[:-len(b)]
    for n,b in reversed(list(changed.items())):inverse=replace_once(inverse,b,before[n])
    need(inverse.encode()==parent,'whole exact source inverse, including separators')
    dest=args.output;dest.mkdir(exist_ok=False)
    files={'aggregate.hepta':candidate,'dtype_width.hepta':before['dtype_width']}
    for n,b in changed.items():files[n+'.before.hepta']=before[n];files[n+'.hepta']=b
    for n,b in new.items():files[n+'.hepta']=b
    for name,text in files.items():(dest/name).write_text(text)
    derivation=dict(schema='heptatorch.floating-view-vjp1556.whole-inverse.v1',parent=pin(parent),candidate=pin(candidate),functions=1556,added_functions=list(new),changed_originals=list(changed),unchanged_original_functions=1548,complete_inverse=True,changed_bodies={n:dict(before=dict(pin(before[n]),text=before[n]),after=dict(pin(b),text=b))for n,b in changed.items()},added_bodies={n:dict(pin(b),text=b)for n,b in new.items()},generator_transforms={n:dict(before=a,after=b)for n,(a,b)in transforms.items()},frozen_emitter=pin(emitter),frozen_original_generator=pin(composer),scope=dict(dtypes=[0,4,5,6],widths=[4,8,2,2],rank_min=5,rank_max=64,maximum_storage_elements=262144,base_contiguous=True,view_nonempty=True,view_nonoverlap_sufficient_condition=True,seed_independent_noAD=True,general_backward=False,overlap_accumulation=False,higher_order_AD=False),H_Torch_compiler_native_executed=False)
    (dest/'whole-derivation.json').write_bytes(js(derivation))
    (dest/'source-manifest.json').write_bytes(js(dict(files={n:pin(t)for n,t in files.items()},candidate=pin(candidate))))
    print(json.dumps(dict(status='GENERATED_INACTIVE_HIA_SOURCE_ONLY',candidate=pin(candidate),functions=1556,changed=7,added=1,unchanged=1548,directory=str(dest)),sort_keys=True),flush=True)

if __name__=='__main__':main()
