#!/usr/bin/env python3
"""Execute actual HIA clone/view chains against independent exact integer VJPs.

The reference only computes finite index maps and exact integer sums. It never
executes a native command, imports torch, or edits an observed native Owner.
Every native protocol frame and complete observed Owner is preserved.
"""
import argparse
from fractions import Fraction
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
import os
from pathlib import Path
import struct
import sys
import traceback

HERE=Path(__file__).resolve().parent
SOURCE='54c4d79e8935aa9f1a5651445bf9029f44bf52649d8ebb65f18ecb1d835cd273'
PROTOCOL='7a30d7bca140e3a4cc9d63a3e6930b92d2ffd60ad4503895419d8a63e67c8bd9'
CLIENT='dee3e4cb25ee1e5e06513e2f33478fbe274d9510ce2aaab9525815c72312946b'
MASK=(1<<64)-1

def need(v,m):
    if not v:raise AssertionError(m)

def pin(raw):return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())

def dump(path,obj):path.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')

def dense(shape):
    stride=1;out=[]
    for size in reversed(shape):
        out.append(stride);stride*=max(size,1)
    return list(reversed(out))

def packed(dtype,values):
    if dtype==5:return b''.join(struct.pack('<e',float(x)) for x in values)
    need(dtype==6,'literal BFloat16 dtype')
    result=bytearray()
    for value in values:
        raw=struct.unpack('<I',struct.pack('<f',float(value)))[0]
        need((raw&65535)==0,'every independent finite test value is exactly representable in BFloat16')
        result.extend(struct.pack('<H',raw>>16))
    return bytes(result)

def geometry(dtype,shape,strides,offset,storage):
    return struct.pack('<'+'Q'*(4+2*len(shape)),dtype,len(shape),offset,storage,*shape,*strides)

def logical_offsets(shape,strides,offset=0):
    need(len(shape)==len(strides) and all(x>=0 for x in shape+strides),
         'literal finite nonnegative geometry')
    return [offset+sum(i*s for i,s in zip(index,strides))
            for index in itertools.product(*(range(size) for size in shape))]

def nonoverlapping_dense(shape,strides):
    # Finite exhaustive address bijection, independent of the native predicate.
    addresses=logical_offsets(shape,strides)
    return sorted(addresses)==list(range(math.prod(shape)))

def clone_preserve_strides(shape,strides):
    if nonoverlapping_dense(shape,strides):return list(strides)
    # The exact fixed ATen empty_like -> infer_dense_strides ordering:
    # reversed-axis stable insertion; a zero stride is an ambiguous comparison.
    order=list(reversed(range(len(shape))))
    def comparison(left,right):
        a,b=strides[left],strides[right]
        if a==0 or b==0:return 0
        if a<b:return -1
        if a>b:return 1
        return 1 if shape[left]>shape[right] else 0
    for i in range(1,len(order)):
        right=i
        for j in range(1,i+1):
            left=i-j
            relation=comparison(order[left],order[right])
            if relation>0:order[left],order[right]=order[right],order[left];right=left
            elif relation<0:break
    result=[0]*len(shape);step=1
    for axis in order:
        result[axis]=step
        if shape[axis]>1:step*=shape[axis]
    need(nonoverlapping_dense(shape,result),'inferred clone layout is a dense address bijection')
    return result

def recipe(dtype,rank,chain,kind):
    leaf_shape=[1]*(rank-2)+[2,3]
    shapes=[leaf_shape];edges=[]
    layouts=[dict(shape=leaf_shape,strides=dense(leaf_shape),storage_offset=0,
                  storage_elements=math.prod(leaf_shape))]
    for operation in chain:
        old=shapes[-1];n=math.prod(old);parent=layouts[-1]
        parent_addresses=logical_offsets(old,parent['strides'],parent['storage_offset'])
        if operation=='C':
            new=list(old);strides=clone_preserve_strides(old,parent['strides']);mapping=list(range(n))
            output=dict(shape=new,strides=strides,storage_offset=0,storage_elements=n)
            output_addresses=logical_offsets(new,strides)
        else:
            rows,cols=old[-2:]
            if kind=='slice':
                new=[1]*(rank-2)+[rows,max(cols-1,1)]
                strides=dense(old)
            elif kind=='transpose':
                new=[1]*(rank-2)+[cols,rows]
                strides=[n]*(rank-2)+[1,cols]
            elif kind=='overlap':
                new=[1]*(rank-2)+[2,2]
                strides=[n]*(rank-2)+[1,1]
            elif kind=='zero_stride':
                new=[1]*(rank-2)+[2,2]
                strides=[n]*(rank-2)+[0,0]
            elif kind=='empty':
                new=[1]*(rank-2)+[0,3]
                strides=dense(new)
            else:raise AssertionError('unknown literal geometry')
            # Preserve every original wire geometry, including the second
            # nominal transpose [1,2]. It is a literal as_strided request.
            need(parent['storage_offset']==0 and parent['storage_elements']==n,
                 'original view wire extent exactly equals its actual leaf or clone storage')
            need(len(set(parent_addresses))==n,
                 'this fixed chain population has an injective leaf or clone at every view edge')
            address_to_logical={address:i for i,address in enumerate(parent_addresses)}
            output_addresses=logical_offsets(new,strides,0)
            need(all(0<=i<n and i in address_to_logical for i in output_addresses),
                 'entire independent view map is in the actual parent storage and logical population')
            mapping=[address_to_logical[address] for address in output_addresses]
            output=dict(shape=new,strides=strides,storage_offset=0,storage_elements=n)
        edges.append(dict(operation=operation,input_shape=old,output_shape=new,
                          strides=strides,parent_index_map=mapping,
                          parent_layout=parent,output_layout=output,
                          parent_logical_storage_offsets=parent_addresses,
                          output_logical_storage_offsets=output_addresses))
        shapes.append(new);layouts.append(output)
    seed=[Fraction((1,-2,3,-1)[i%4]) for i in range(math.prod(shapes[-1]))]
    derivatives=[None]*len(shapes);derivatives[-1]=seed
    for i in range(len(edges)-1,-1,-1):
        result=[Fraction(0)]*math.prod(shapes[i])
        for value,at in zip(derivatives[i+1],edges[i]['parent_index_map']):result[at]+=value
        derivatives[i]=result
    for values in derivatives:
        need(all(value.denominator==1 and abs(value)<=256 for value in values),
             'exact bounded integer reference independent of floating-point kernels')
        packed(dtype,values)
    return dict(dtype=dtype,rank=rank,chain=chain,kind=kind,shapes=shapes,edges=edges,
                layouts=layouts,original_requested_view_geometries_preserved=True,
                seed=[int(x) for x in seed],derivatives=[[int(x) for x in v] for v in derivatives])

class Run:
    def __init__(self,binary,directory,wire):
        self.directory=directory;directory.mkdir()
        self.owner_root=directory/'owners';self.owner_root.mkdir()
        self.session=wire.Session(binary,directory=directory/'transport')
        self.wire=wire;self.frames=[];self.owners=[];self.labels=set()
    def owner(self,label):
        observed=self.session.owner();identity=pin(observed['bytes'])
        path=self.owner_root/(identity['sha256']+'.bin.gz')
        if not path.exists():path.write_bytes(gzip.compress(observed['bytes'],mtime=0))
        need(gzip.decompress(path.read_bytes())==observed['bytes'],'entire Owner bytes preserved')
        self.owners.append(dict(label=label,frame=len(self.frames),pid=self.session.pid,
            pointer=observed['pointer'],length=observed['length'],live=observed['live'],**identity))
        return observed
    def call(self,commands,label):
        need(label not in self.labels,'unique original protocol label');self.labels.add(label)
        request=self.wire.packet(commands);response=self.session.exchange(request)
        status,replies=self.wire.parse(response)
        self.frames.append(dict(label=label,status=status,request=pin(request),response=pin(response),
            replies=[dict(opcode=r['opcode'],value=r['value'],payload_hex=r['payload'].hex()) for r in replies]))
        self.owner(label)
        need(status==0,(label,status))
        need(len(replies)==len(commands) and [r['opcode'] for r in replies]==[c[0] for c in commands],
             'every ordered complete native response')
        return replies
    def create(self,dtype,shape,values,label):
        raw=packed(dtype,values);g=geometry(dtype,shape,dense(shape),0,len(values))
        return self.call([(147,1,1,self.wire.Payload(g),len(g),self.wire.Payload(raw),len(raw),0)],label)[0]['value']
    def inspect(self,dtype,shape,token,values,label):
        q,v=self.call([(147,1,2,token),(147,1,3,token)],label)
        words=struct.unpack('<'+'Q'*(len(q['payload'])//8),q['payload'])
        need(len(words)==14+2*len(shape) and words[1]==dtype and words[2]==len(shape)
             and list(words[14:14+len(shape)])==shape and words[3]==math.prod(shape),
             'complete original gradient geometry matches its independently expected shape')
        expected=packed(dtype,values)
        need(v['payload']==expected,dict(label=label,actual=v['payload'].hex(),expected=expected.hex()))
        return dict(token=token,shape=shape,logical_hex=v['payload'].hex(),query_words=list(words))
    def finish(self,result,error):
        try:self.session.finish()
        finally:
            dump(self.directory/'frames.json',self.frames);dump(self.directory/'owners.json',self.owners)
            dump(self.directory/'result.json',dict(result=result,error=error,actual_pid=self.session.pid,
                 actual_exit_code=self.session.exit_code,frames=len(self.frames),owner_snapshots=len(self.owners)))

def no_live_descriptors(raw):
    def raw_word(offset):
        need(0<=offset<=len(raw)-8,'complete independent Owner word extent')
        return struct.unpack_from('<Q',raw,offset)[0]
    capacity=raw_word(139264+16)
    data_base=139264+144+552*capacity
    def word(address):return raw_word(data_base+(address&((1<<63)-1)) if address>>63 else address)
    end=word(8);need(1<=end<=131072,'bounded entire descriptor population')
    rows=[]
    for node in range(1,end):
        pointer=(word(4096+8*(node>>8))+672*(node&255))&MASK
        state={offset:word((pointer+offset)&MASK) for offset in (200,208,240,304,384,400,600)}
        need(not state[240] and not state[304],('all actual tensor and graph descriptors reclaimed',node,state))
        rows.append(dict(node=node,fields=state))
    return dict(descriptors_scanned=end-1,live_tensor_descriptors=0,live_graph_descriptors=0,
                complete_owner=pin(raw),rows=rows)

def execute(binary,output,wire,index,spec):
    directory=output/('%03d-dtype%d-rank%d-%s-%s'%(index,spec['dtype'],spec['rank'],spec['chain'],spec['kind']))
    run=Run(binary,directory,wire);result=error=None
    dump(directory/'independent-recipe.json',spec)
    try:
        run.call([],'initialize')
        dtype,shape=spec['dtype'],spec['shapes'][0]
        leaf=run.create(dtype,shape,[0,1,-1,Fraction(1,2),Fraction(-1,2),2],'leaf')
        run.call([(202,1,1,leaf)],'requires-grad')
        nodes=[leaf]
        for step,edge in enumerate(spec['edges']):
            if edge['operation']=='C':
                value=run.call([(60020,1,1,nodes[-1])],'clone-%d'%step)[0]['value']
            else:
                g=geometry(dtype,edge['output_shape'],edge['strides'],0,math.prod(edge['input_shape']))
                value=run.call([(211,1,1,nodes[-1],wire.Payload(g),len(g))],'view-%d'%step)[0]['value']
            need(value and value not in nodes,'every native graph node has a fresh public handle')
            nodes.append(value)
            run.call([(60025,1,8,value)],'retain-%d'%step)
            flag=run.call([(60025,1,9,value)],'retains-%d'%step)[0]
            need(flag['value']==1 and not flag['payload'],'actual nonleaf retain_grad enabled')
        seed=run.create(dtype,spec['shapes'][-1],spec['seed'],'seed')
        held=[];gradients=[]
        for cycle in range(2):
            if spec['chain'][-1]=='V':
                command=(217,1,1,nodes[-1],seed)
            else:command=(60025,1,2,nodes[-1],seed,1)
            answer=run.call([command],'backward-%d'%cycle)[0]
            need(answer['value']==1 and not answer['payload'],'actual native backward completed')
            group=[]
            for i,node in enumerate(nodes):
                family=60020 if i==0 else 60025
                token=run.call([(family,1,3,node)],'gradient-%d-%d'%(cycle,i))[0]['value']
                need(token and token not in nodes and token!=seed,'new actual bound gradient is public')
                if cycle:need(token!=held[i][0],'new binding after clear does not reuse a held old gradient')
                observed=run.inspect(dtype,spec['shapes'][i],token,spec['derivatives'][i],
                                     'gradient-values-%d-%d'%(cycle,i))
                group.append(observed);held.append((token,i))
            gradients.append(group)
            if cycle==0:
                for i,node in enumerate(nodes):
                    family=60020 if i==0 else 60025
                    clear=run.call([(family,1,4,node)],'clear-%d'%i)[0]
                    need(clear['value']==1 and not clear['payload'],'ordinary gradient binding clear')
                    absent=run.call([(family,1,3,node)],'cleared-get-%d'%i)[0]
                    need(absent['value']==0 and not absent['payload'],'cleared gradient getter is null')
                for token,i in held:
                    run.inspect(dtype,spec['shapes'][i],token,spec['derivatives'][i],'held-after-clear-%d'%i)
        for j,(token,i) in enumerate(held):
            run.inspect(dtype,spec['shapes'][i],token,spec['derivatives'][i],'held-final-%d'%j)
            run.call([(147,1,5,token)],'drop-held-%d'%j)
        order=list(range(len(nodes))) if index%2 else list(reversed(range(len(nodes))))
        for i in order:
            command=(60025,1,7,nodes[i]) if i and spec['chain'][i-1]=='C' else (211,1,4,nodes[i])
            run.call([command],'drop-graph-%d'%i)
        run.call([(147,1,5,seed)],'drop-seed')
        reclaimed=no_live_descriptors(run.owner('complete-reclaimed-state')['bytes'])
        result=dict(status='PASS_ACTUAL_NATIVE_EXACT_INTEGER_CHAIN',case=spec,gradients=gradients,
                    native_backward_calls=2,retained_nonleaf_gradients=len(nodes)-1,
                    clear_then_new_binding=True,held_gradient_values_preserved=True,
                    graph_release_order=order,reclaimed=reclaimed,
                    actual_PyTorch_reference_executed=False,full_PyTorch_qualified=False)
        return result
    except BaseException as caught:
        error=dict(type=type(caught).__name__,message=str(caught),traceback=traceback.format_exc())
        raise
    finally:run.finish(result,error)

def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,'actual -I -S -B')
    parser=argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument('--build',type=Path,required=True)
    parser.add_argument('--output',type=Path,required=True)
    parser.add_argument('--limit',type=int,default=100)
    args=parser.parse_args()
    build_raw=(args.build/'report.json').read_bytes();build=json.loads(build_raw)
    need(build['status']=='PASS_TYPED_CLONE_VIEW_CHAIN2774_PAIRED_COLD_BUILD_ONLY'
         and build['functions']==2774 and build['source']['sha256']==SOURCE
         and build['complete_products_identical'] and build['all_inputs_unchanged'],
         'whole independent paired native build is fixed before new execution')
    binary=(args.build/'native-first/heptatorch').resolve(strict=True)
    native=pin(binary.read_bytes())
    need(native==build['builds']['native-first']['artifacts']['heptatorch'],'complete exact new ELF')
    need(pin((HERE/'protocol.py').read_bytes())['sha256']==PROTOCOL
         and pin((HERE/'owner_client.py').read_bytes())['sha256']==CLIENT,'entire original protocol inputs')
    spec=importlib.util.spec_from_file_location('clone_view_exact_original_protocol',HERE/'protocol.py')
    wire=importlib.util.module_from_spec(spec);spec.loader.exec_module(wire)
    args.output.mkdir(parents=True,exist_ok=False)
    recipes=[recipe(d,r,c,k) for d in (5,6) for r in (5,64)
             for c in ('CV','CCV','CVC','CVCV','VCVC')
             for k in ('slice','transpose','overlap','zero_stride','empty')]
    need(len(recipes)==100 and 1<=args.limit<=100,'literal complete100 matrix or explicit diagnostic prefix')
    results=[];failures=[]
    for i,entry in enumerate(recipes[:args.limit]):
        try:
            value=execute(binary,args.output,wire,i,entry);results.append(value)
            status=value['status'];error=None
        except Exception as caught:
            status='FAIL_ACTUAL_NATIVE_CASE'
            error=dict(type=type(caught).__name__,message=str(caught))
            failures.append(dict(case=i,recipe=entry,error=error))
        print(json.dumps(dict(case=i,dtype=entry['dtype'],rank=entry['rank'],chain=entry['chain'],
              kind=entry['kind'],status=status,error=error),sort_keys=True),flush=True)
    need(pin(binary.read_bytes())==native and (args.build/'report.json').read_bytes()==build_raw,'bound native inputs unchanged')
    report=dict(status='FAIL_NATIVE2774_EXACT_INTEGER_CHAIN_MATRIX' if failures else 'PASS_NATIVE2774_EXACT_INTEGER_CHAIN_MATRIX',cases=len(results),failures=failures,
                complete_matrix_cases=100,explicit_diagnostic_prefix=args.limit<100,
                original_paired_build=pin(build_raw),source_sha256=SOURCE,native=native,
                actual_argv=sys.orig_argv,actual_pid=os.getpid(),results=results,
                actual_PyTorch_reference_executed=False,prior_qualification_transferred=False,
                full_PyTorch_rewrite_complete=False)
    dump(args.output/'report.json',report)
    print(json.dumps({k:report[k] for k in ('status','cases','explicit_diagnostic_prefix')},sort_keys=True))
    need(not failures, ('original cases failed; all actual records preserved', len(failures)))

if __name__=='__main__':main()
