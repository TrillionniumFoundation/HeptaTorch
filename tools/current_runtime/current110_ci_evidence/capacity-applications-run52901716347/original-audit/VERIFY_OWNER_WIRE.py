#!/usr/bin/env python3
"""Read every remaining API/copy/fixed wire and decode all complete Owner captures."""
import argparse,ast,hashlib,json,lzma,struct,sys,time,types,zipfile
from pathlib import Path,PurePosixPath
HERE=Path(__file__).resolve().parent
def need(ok,message):
    if not ok:raise AssertionError(message)
def enc(v):return(json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
def pin(b):return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def parse(b):return json.loads(b)
def put(root,name,b):
    p=root/name;p.parent.mkdir(parents=True,exist_ok=True)
    with p.open('xb')as f:f.write(b)
    need(p.read_bytes()==b,'whole result readback');return dict(path=str(p),**pin(b))
class ZipPath:
    def __init__(self,reader,name):self.reader=reader;self.name=name
    def __truediv__(self,name):return ZipPath(self.reader,self.name+'/'+str(name))
    def read_bytes(self):return self.reader(self.name)
    def __str__(self):return self.name
def original_memory(raw):
    need(pin(raw)==dict(bytes=14175,sha256='663d83cf9c11ff50c51da6dd9e193427188d017203e56a3ee4b68b9f8bdba318'),'entire original Owner decoder')
    tree=ast.parse(raw);nodes=[]
    for name in('BASE','MASK'):
        found=[n for n in tree.body if isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id==name for t in n.targets)]
        need(len(found)==1,'one original memory constant');nodes+=found
    for name in('require','sha','pin','Memory','indexed_node','live_rows','descriptor_only_contract'):
        found=[n for n in tree.body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name==name]
        need(len(found)==1,'one original complete decoder');nodes+=found
    m=types.ModuleType('_original_owner_memory');m.__dict__.update(hashlib=hashlib,struct=struct)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),'<unchanged-original-owner-decoder>','exec',dont_inherit=True,optimize=0),m.__dict__)
    return m
def census(M,raw,row):
    memory=M.Memory(raw)
    tables={str(kind):{str(token):list(r)for token,r in M.live_rows(memory,kind).items()}for kind in range(1,9)}
    nodes={}
    for index in range(1,memory.q(8)):
        node=M.indexed_node(memory,index);need(node[38]in(0,1),'complete descriptor live flag')
        if node[38]:nodes[str(index)]=list(node)
    for token,r in tables['1'].items():
        node=M.indexed_node(memory,r[6])
        need(node[24]==int(token)and node[38]==node[30]==1,'all live Tensors bind descriptors')
        need(list(r[2:5])==list(node[27:30]),'whole Storage/Version/offset binding')
        memory.row(2,node[27]);memory.row(3,node[28])
    return memory,dict(frame=row['frame'],label=row['label'],slots=memory.slots,next_node=memory.q(8),live_counts=memory.live_counts(),all_eight_live_tables=tables,all_live_descriptors84=nodes)
def main():
    ap=argparse.ArgumentParser(allow_abbrev=False);ap.add_argument('--zip',type=Path,required=True);ap.add_argument('--manifest',type=Path,required=True);ap.add_argument('--output',type=Path,required=True)
    a=ap.parse_args();need(sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize,'isolated full-byte audit')
    need(not a.output.exists(),'fresh Owner/wire output');a.output.mkdir();start=time.monotonic()
    index=parse(a.manifest.read_bytes())['members'];M=original_memory((HERE/'inputs/owner_observer.py').read_bytes())
    pageraw=(HERE/'originals/tests/page_cursor_native_r53_v1/run.py').read_bytes()
    need(pin(pageraw)==dict(bytes=18870,sha256='a42abb0ead7f798b184256648e7d25f405ea5c2166143b533d1af58188a26f3d'),'whole original wire parser')
    page=types.ModuleType('_original_complete_wire');page.__file__=str(HERE/'originals/tests/page_cursor_native_r53_v1/run.py')
    exec(compile(pageraw,page.__file__,'exec',dont_inherit=True,optimize=0),page.__dict__)
    owner_rows=[];wire_rows=[];all_packed=set();census_count=0;raw_bytes=0;wire_frames=0
    with zipfile.ZipFile(a.zip)as z:
        def raw(n):
            need(n in index,'actual archive member');b=z.read(n);need(pin(b)=={k:index[n][k]for k in('bytes','sha256')},'whole recorded member');return b
        def doc(n):return parse(raw(n))
        coll=doc('_capacity-collection/REPORT.json');need(coll['head']=='b6bbc25ef118ae630be1dc510a77444eba1cb8a6'and int(coll['run_id'])==52901716347,'one exact repaired application artifact')
        native={k:doc('capacity-native/result/REPORT.json')['native'][k]for k in('bytes','sha256')}
        api=doc('capacity-api112/result/probe/REPORT.json')
        api_dirs=sorted(n[:-len('/transport.json')]for n in index if n.startswith('capacity-api112/result/probe/')and n.endswith('/transport.json'))
        need(len(api_dirs)==112,'all original API transports')
        unmatched={enc(c['transport']):c['case']['id']for c in api['cases']};need(len(unmatched)==112,'distinct complete API process records')
        for d in api_dirs:
            terminal=doc(d+'/transport.json');token=enc(terminal);need(token in unmatched,'one original API case process');case=unmatched.pop(token)
            need(case in PurePosixPath(d).parts,'exact API case directory')
            r=page.frames(ZipPath(raw,d),native);wire_frames+=r['frame_count'];wire_rows.append(dict(family='api112',case=case,directory=d,frames=r['frame_count'],request=r['request']['pin'],response=r['response']['pin']))
        need(not unmatched,'every original API case wire read')
        for family,count in(('copy112',112),('fixed208',208)):
            base='capacity-'+family+'/result/actual';actual=doc(base+'/REPORT.json');need(len(actual['cases'])==count,'complete original worker cases')
            for case in actual['cases']:
                casebase=base+'/'+case['id'];owners=casebase+'/native/owners';indexraw=raw(owners+'/index.json');records=parse(indexraw);summary=doc(owners+'/SUMMARY.json')
                need(records and records[0]['label']=='root-created'and records[-1]['label']=='all-public-handles-released','complete original Owner lifetime observations')
                need(summary==case['ownership']and summary['index']==pin(indexraw)and summary['full_owner_reads']==len(records)
                     and summary['all_eight_tables_checked']is summary['only_descriptor_pages_remain']is True,'all original Owner checkpoints and summary')
                need(all(type(r['pointer'])is int and type(r['length'])is int and r['length']>0 and r['live']==1 for r in records),'exact original Owner pointer/extent fields')
                need([r['frame']for r in records]==sorted(r['frame']for r in records),'ordered original Owner frames')
                decoded={};root=None;last=None;case_details=[]
                for ordinal,row in enumerate(records):
                    name=row['raw'];need(name==row['sha256']+'.owner.xz'and PurePosixPath(name).name==name,'full content-addressed Owner snapshot')
                    packedname=owners+'/'+name
                    if name not in decoded:
                        packed=raw(packedname);d=lzma.LZMADecompressor(memlimit=268435456);b=d.decompress(packed,max_length=row['length']+1)
                        need(d.eof and not d.unused_data and len(b)==row['length']and pin(b)['sha256']==row['sha256'],'strict one-stream complete Owner decode')
                        decoded[name]=b;all_packed.add(packedname);raw_bytes+=len(b)
                    b=decoded[name];need(len(b)==row['length']and pin(b)['sha256']==row['sha256'],'every original Owner read exact whole bytes')
                    memory,c=census(M,b,row);cr=raw(owners+'/'+row['census']['path'])
                    need(pin(cr)=={k:row['census'][k]for k in('bytes','sha256')}and enc(c)==cr,'all eight live tables and every84-word descriptor byte-identical')
                    if ordinal==0:
                        tensors=list(c['all_eight_live_tables']['1'].items());need(len(tensors)==1,'recorded bind_root has one original Tensor')
                        token,tensor=tensors[0];node=M.indexed_node(memory,tensor[6]);need(node[24]==int(token),'exact original root handle')
                        root=dict(index=tensor[6],storage=node[27],version=node[28])
                    last=b;census_count+=1;case_details.append(dict(frame=row['frame'],label=row['label'],raw_sha256=row['sha256'],census=pin(cr)))
                need(set(owners+'/'+n for n in decoded)=={n for n in index if n.startswith(owners+'/')and n.endswith('.owner.xz')},'every original Owner packed member consumed')
                need(M.descriptor_only_contract(last,root['index'],root['storage'],root['version'])is True,'complete original root, Storage, Version and edge release')
                replay=doc(casebase+'/replay/full-owner-replay.json')
                need(replay['status']=='PASS'and replay['reads']==replay['expected_reads']==len(records)
                     and replay['records']==[dict(bytes=r['length'],equal=True,frame=r['frame'],sha256=r['sha256'])for r in records],'every original fresh Owner replay record')
                if family=='copy112':
                    need(len(case['raw_version_refusals'])==4,'four original refusals')
                    for r in case['raw_version_refusals']:
                        need(r['owner_before']in records and r['owner_after']in records,'actual full refusal checkpoints in original capture')
                        left,right=r['owner_before'],r['owner_after']
                        need(decoded[left['raw']]==decoded[right['raw']]and left['pointer']==right['pointer'],'every complete rejected Owner is byte-identical')
                traces=[]
                for kind in('native','replay'):
                    d=casebase+'/'+kind;r=page.frames(ZipPath(raw,d),native);traces.append(r)
                    wire_frames+=r['frame_count'];wire_rows.append(dict(family=family,case=case['id'],mode=kind,directory=d,frames=r['frame_count'],request=r['request']['pin'],response=r['response']['pin']))
                need(traces[0]['frame_count']==traces[1]['frame_count']and traces[0]['request']==traces[1]['request']and traces[0]['response']==traces[1]['response'],'entire original capture/replay wire bodies equal')
                need(all(r['frame']<=traces[0]['frame_count']for r in records),'all Owner captures belong to actual completed frames')
                owner_rows.append(dict(family=family,case=case['id'],reads=len(records),packed_snapshots=len(decoded),root=root,complete_census_records=case_details,all8_tables_recomputed=True,all84_words_recomputed=True,descriptor_only_contract_reexecuted=True,full_owner_replay_equal=True))
        actual_transports={n[:-len('/transport.json')]for n in index if n.endswith('/transport.json')and any(n.startswith('capacity-'+f+'/result/')for f in('api112','copy112','fixed208'))}
        need({r['directory']for r in wire_rows}==actual_transports and len(wire_rows)==752,'complete remaining752 native and replay transports')
        need(len(owner_rows)==320 and all_packed=={n for n in index if n.endswith('.owner.xz')}and len(all_packed)==1364,'all320 original Owner cases and1364 packed snapshots')
    details=put(a.output,'COMPLETE_OWNER_WIRE_REPLAY.json',enc(dict(owners=owner_rows,wire_transports=wire_rows,unique_packed_members=sorted(all_packed))))
    report=dict(schema='r56.capacity.repaired.complete-owner-wire-replay.v1',status='PASS_ALL320_OWNERS_AND752_REMAINING_WIRES',owner_cases=len(owner_rows),unique_owner_streams=len(all_packed),complete_owner_reads=census_count,decoded_unique_owner_bytes=raw_bytes,wire_transports=len(wire_rows),wire_frames=wire_frames,raw_refusals_rechecked=448,details=details,original_memory_and_wire_functions_unchanged=True,sgd164_replayed_separately=True,new_native_processes_started=False,elapsed_seconds=time.monotonic()-start)
    row=put(a.output,'REPORT.json',enc(report));print(json.dumps(dict(status=report['status'],report=row,owner_cases=len(owner_rows),unique_owner_streams=len(all_packed),complete_owner_reads=census_count,wire_transports=len(wire_rows),wire_frames=wire_frames),sort_keys=True))
if __name__=='__main__':main()
