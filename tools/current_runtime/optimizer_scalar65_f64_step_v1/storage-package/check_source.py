#!/usr/bin/env python3
"""Whole inverse and ordinary packet-header checks, without a runtime or Owner capture."""
import argparse,importlib.util,json,struct
from pathlib import Path
HERE=Path(__file__).resolve().parent
def module(name):
    q=importlib.util.spec_from_file_location('public_storage_'+name,HERE/(name+'.py'));m=importlib.util.module_from_spec(q);q.loader.exec_module(m);return m
G=module('graft');I=module('packet_interpreter')
MAX=(1<<64)-1
def frame(magic,version=0,code=96,query=0,count=1,total=96,reserved=0):
    return magic+struct.pack('<3Q',count,total,version)+struct.pack('<8Q',code,1,query,reserved,0,0,0,0)
def check(inputs=None):
    inputs=G.package(HERE)if inputs is None else inputs
    old,changed,added,contract,inverses=G.targets(inputs)
    context={n:b.encode()for n,b in json.loads(inputs['legacy-frame-context.json']).items()}
    G.need(context['frame_valid']==old['frame_valid'],'entire actual parent frame root')
    bodies={**context,**old,**changed,**added}
    packets=[]
    for magic in (b'HTORCH03',b'HTOPT064',b'HTINSP01',b'UNKNOWN!'):
        for version in (0,1,2,MAX):
            for code in (0,96,98,60224,MAX):
                for query in (0,1,2,3,MAX):packets.append(frame(magic,version,code,query))
        packets += [frame(magic,1,96,2,count=n,total=t)for n in (0,2,MAX)for t in (0,32,95,96,97,MAX)]
    packets += [b'HTSTOR01'[:n]for n in range(8)]
    rows=[]
    for index,packet in enumerate(packets):
        expected=I.interpret('publicstorage_previous_frame_valid',(packet,),bodies)
        actual=I.interpret('frame_valid',(packet,),bodies)
        G.need(actual==expected,'entire old protocol header preserved '+str(index))
        opaque=(object(),object(),object());trace=[]
        result=I.interpret('entry',(packet,*opaque),bodies,trace)
        G.need(result==173 and len(trace)==1 and trace[0][0]=='publicstorage_previous_entry'and
               all(a is b for a,b in zip(trace[0][1],(packet,*opaque))),'entire original entry and identical arguments')
        rows.append({'name':'old_'+str(index),'header_result':actual,'old_entry_delegated':True})
    versioned=[('valid',frame(G.MAGIC,1,96,3),0)]
    versioned += [('query_'+str(q),frame(G.MAGIC,1,96,q),7)for q in (0,1,2,4,MAX)]
    versioned += [('opcode_'+str(c),frame(G.MAGIC,1,c,3),7)for c in (0,1,18,97,98,147,60121,60224,MAX)]
    versioned += [('version_'+str(v),frame(G.MAGIC,v,96,3),100)for v in (0,2,MAX)]
    versioned += [('count_'+str(c),frame(G.MAGIC,1,96,3,count=c),100)for c in (0,2,MAX)]
    versioned += [('short',frame(G.MAGIC,1,96,3)[:-1],100),('trailing',frame(G.MAGIC,1,96,3,total=97)+b'x',100)]
    for name,packet,expected in versioned:
        actual=I.interpret('frame_valid',(packet,),bodies);G.need(actual==expected,'versioned Storage header '+name)
        rows.append({'name':name,'header_result':actual,'expected':expected})
    packet=frame(G.MAGIC,1,96,3);trace=[];opaque=(object(),object(),object())
    I.interpret('entry',(packet,*opaque),bodies,trace)
    G.need(len(trace)==1 and trace[0][0]=='publicstorage_entry_v1' and
           all(a is b for a,b in zip(trace[0][1],(packet,*opaque))),'only explicitly versioned Storage entry selected')
    controls=[]
    for name in ('publicstorage_frame_v1','publicstorage_copy_v1','publicstorage_typed_body_v1','publicstorage_view_v1','publicstorage_lookup_v1'):
        bad=dict(inputs);obj=json.loads(bad['added-functions.json']);obj[name]=obj[name].replace('end\n','end\n\n',1);bad['added-functions.json']=G.encode(obj)
        try:G.targets(bad)
        except ValueError:controls.append({'name':'whole_mutation_'+name,'status':'REJECTED'})
        else:raise ValueError('modified complete body admitted '+name)
    for name in G.REPLACED:
        bad=dict(inputs);obj=json.loads(bad['changed-functions.json']);obj[name]=old[name].decode();bad['changed-functions.json']=G.encode(obj)
        try:G.targets(bad)
        except ValueError:controls.append({'name':'removed_selector_'+name,'status':'REJECTED'})
        else:raise ValueError('removed selector admitted')
    return {'status':'PASS_PUBLIC_STORAGE_SOURCE_ONLY','source_inputs':{n:G.pin(b)for n,b in inputs.items()},
            'complete_function_inverses':inverses,'old_header_cases':len(packets),'new_header_cases':len(versioned),
            'rows':rows,'negative_controls':controls,'whole_old_entry_delegation':True,
            'no_runtime_memory_interpretation':True,'native_executed':False,'Torch_executed':False,
            'Owner_capture_executed':False,'original14_qualified':False}
def main():
    p=argparse.ArgumentParser(allow_abbrev=False);p.add_argument('--output',type=Path,required=True);a=p.parse_args();v=check()
    a.output.parent.mkdir(parents=True,exist_ok=True)
    with a.output.open('xb')as f:f.write(G.encode(v))
    print(json.dumps({k:v[k]for k in ('status','old_header_cases','new_header_cases')}|{'inverses':len(v['complete_function_inverses']),'controls':len(v['negative_controls'])},sort_keys=True))
if __name__=='__main__':main()
