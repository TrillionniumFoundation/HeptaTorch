#!/usr/bin/env python3
"""Wire218 execution and whole Owner capture. No Python HIA arithmetic substitute."""
from pathlib import Path
import hashlib,importlib.util,itertools,json,math,struct,sys,traceback
HERE=Path(__file__).resolve().parent

def need(ok,message):
    if not ok: raise AssertionError(message)

def sha(raw): return hashlib.sha256(raw).hexdigest()

def module(path,name):
    spec=importlib.util.spec_from_file_location(name,path)
    result=importlib.util.module_from_spec(spec)
    sys.modules[name]=result
    spec.loader.exec_module(result)
    return result

def framework():
    lineage=json.loads((HERE/'support-lineage.json').read_bytes())
    for row in lineage['files']:
        raw=(HERE/row['path']).read_bytes()
        need(len(raw)==row['bytes'] and sha(raw)==row['sha256'],'whole original support '+row['path'])
    native=module(HERE/'support/native.py','typed_chain218_original_native')
    arena=module(HERE/'support/arena.py','typed_chain218_original_arena')
    ns={'arena':arena,'need':need}
    exec(compile((HERE/'original-audit-memory.py').read_bytes(),str(HERE/'original-audit-memory.py'),'exec'),ns)
    wire,observer=native.framework()
    return native,arena,ns['audit_memory'],wire,observer

def geometry_row(dtype,g):
    raw=bytes.fromhex(g['storage_hex'])
    return dict(dtype=dtype,shape=g['shape'],strides=g['strides'],offset=g['storage_offset'],
                storage_elements=len(raw)//2,physical_hex=raw.hex())

def canonical(shape):
    strides=[];step=1
    for n in reversed(shape):
        strides.append(step);step*=max(n,1)
    return list(reversed(strides))

def snapshot17(p):
    n=p['descriptor'];shape=p['shape'];strides=p['strides'];contiguous=True;step=1
    if p['numel']:
        for size,stride in reversed(list(zip(shape,strides))):
            if size!=1 and stride!=step: contiguous=False
            step*=size
    requires=int(n[4]!=0);op=n[5]
    grad_fn=None if not requires or op==0 else {44:'AsStridedBackward0',1:'AddBackward0'}[op]
    return dict(shape=shape,strides=strides,numel=p['numel'],storage_offset=n[29],
        storage_bytes=p['storage_bytes'],version=p['version'],requires_grad=requires,
        is_leaf=not requires or op==0,grad_fn=grad_fn,physical_hex=p['physical_hex'],
        logical_hex=p['logical_hex'],contiguous=contiguous,channels_last=False,
        dtype={5:'torch.float16',6:'torch.bfloat16'}[p['dtype']],element_width=2,
        is_view=bool(n[51]),base_is_none=not bool(n[51]))

def layout(memory,index):
 n=memory.node(index);token=n[24];public=memory.row(1,token)
 need(public[6]==index and n[30]==n[38]==1,'real live descriptor and Tensor wrapper')
 rank,count,dtype=n[0],n[1],n[72];need(5<=rank<=64 and dtype in (5,6),'strict typed rank-N test domain')
 need(n[12]==5931051888428469041 and n[15:20]==(index,n[40],rank,0,0),'complete geometry union')
 hold,extent=n[13:15];need(extent==64+16*rank,'geometry extent')
 hr=memory.row(6,hold);need(hr[3:]==(1,4,index,n[40],extent),'complete actual geometry hold')
 gs,raw=memory.storage(hr[2]);need(gs[3]==extent and gs[5:]==(1,1,0),'exact private geometry Storage')
 q=struct.unpack('<'+'Q'*(len(raw)//8),raw);need(q[:8]==(5931051888428470065,1,rank,index,n[40],count,extent,0),'whole geometry header')
 shape=list(q[8:8+rank]);strides=list(q[8+rank:]);need(math.prod(shape)==count,'full integer count')
 sr,data=memory.storage(n[27]);vr=memory.row(3,n[28]);need(n[29]%2==0 and public[2:5]==(n[27],n[28],n[29]),'actual public data identities')
 need(n[2]==((1<<63)|(sr[2]+n[29])) and n[8]==index,'actual data pointer and descriptor root')
 logical=bytearray()
 for coord in itertools.product(*(range(s)for s in shape)):
  at=n[29]+2*sum(a*b for a,b in zip(coord,strides));need(0<=at<=len(data)-2,'logical data address');logical.extend(data[at:at+2])
 return dict(token=token,node=index,incarnation=n[40],dtype=dtype,rank=rank,shape=shape,strides=strides,numel=count,offset=n[29]//2,width=2,
  logical_hex=logical.hex(),physical_hex=data.hex(),storage=n[27],version_handle=n[28],version=vr[2],storage_bytes=len(data),
  geometry_hold=hold,geometry_bytes=extent,descriptor=list(n),public_row=list(public))


class ChainRun:
    def __init__(self,framework_parts,binary,directory,row,reference=None,session=None,persist=True):
        self.native,self.arena,self.audit,self.wire,self.observer=framework_parts
        self.run=self.native.CapturedRun(self.wire,self.observer,binary,directory,session=session,persist=persist)
        self.row=row;self.reference=reference;self.nodes={};self.handles={};self.public=set()
        self.kind={};self.edges={};self.views={};self.binding=None
        self.timeline=[];self.audit_snapshots=[];self.native_controls=[]
        self.ref_rows={} if reference is None else {r['label']:r for r in reference['timeline']}
        self.used_reference=[]
    def call(self,label,commands,error=0,readonly=False):
        return self.run.call(commands,label=label,error=error,readonly=readonly)
    def register(self,name,handle,kind='noAD',edges=(),view_base=None):
        memory=self.observer.Memory(self.run.owner('identify-'+name,True)['bytes'])
        node=memory.row(1,handle)[6]
        need(node not in self.nodes.values(),'distinct allocated node for '+name)
        self.nodes[name]=node;self.handles[name]=handle;self.public.add(name)
        self.kind[name]=kind;self.edges[name]=tuple(edges)
        if view_base is not None:self.views[name]=view_base
    def live_names(self):
        wanted=set(self.public)
        while True:
            before=set(wanted)
            for name in list(wanted):
                wanted.update(self.edges.get(name,()))
                if name in self.views:wanted.add(self.views[name])
                if name=='base' and self.binding is not None:wanted.add(self.binding)
            if wanted==before:return wanted
    def observe(self,label,compare=True):
        state=self.run.owner(label+'-whole-owner',True);memory=self.observer.Memory(state['bytes'])
        live=self.live_names();active={i for i in range(1,memory.q(8)) if memory.node(i)[38]==1}
        need(active=={self.nodes[n]for n in live},(label,'complete reachable descriptor set',active,live))
        physical={n:layout(memory,self.nodes[n])for n in sorted(live)}
        incoming={n:0 for n in live};view_refs=dict(incoming);grad_refs=dict(incoming)
        for name in live:
            for parent in self.edges.get(name,()):incoming[parent]+=1
            if name in self.views:view_refs[self.views[name]]+=1
            if name=='base' and self.binding is not None:grad_refs[self.binding]+=1
        for name,p in physical.items():
            n=p['descriptor'];kind=self.kind[name]
            need(p['dtype']==self.row['dtype'],'exact typed node')
            need(n[25]==int(name in self.public),(label,name,'exact public/private count'))
            need(all(n[i]==0 for i in range(52,72)),(label,name,'all steady-state scratch/queue clear'))
            need((n[11],n[75],n[50],n[26])==(incoming[name] if kind=='leaf' else 0,view_refs[name],grad_refs[name],incoming[name]+view_refs[name]+grad_refs[name]),(label,name,'graph,ViewInfo,gradient node refs'))
            if kind=='leaf':
                need(n[3]==n[5]==n[51]==n[83]==0 and n[4]==1,'real strict leaf')
                if self.binding is None:need(n[45]==n[48]==n[49]==0,'leaf gradient absent')
                else:
                    g=physical[self.binding];need(n[45]==1 and n[48]==g['node'] and n[49]==g['incarnation'],'actual gradient node and incarnation')
            elif kind=='view':
                parent=self.edges[name][0];base=self.views[name];bp=physical[base]
                need(n[4]==n[9]==n[51]==n[83]==1 and n[5]==44 and n[6]==self.nodes[parent] and n[7]==n[10]==0,'real immediate op44 parent edge')
                need(n[80]==self.nodes[base] and n[81]==bp['incarnation'],'distinct ultimate-leaf ViewInfo')
                need(p['storage']==bp['storage'] and p['version_handle']==bp['version_handle'] and n[82]<=p['version'],'shared view storage and Version')
            elif kind=='add':
                l,r=self.edges[name]
                need(n[4]==n[5]==n[9]==n[10]==1 and n[6]==self.nodes[l] and n[7]==self.nodes[r],'two actual Add edges including repeated operand')
                need(n[51]==n[80]==n[81]==n[82]==n[83]==0,'Add is a new nonview tensor')
                need(all(p['storage']!=physical[x]['storage'] and p['version_handle']!=physical[x]['version_handle']for x in (l,r)),'fresh forward result Storage/Version')
            else:need(n[3]==n[4]==n[5]==n[51]==n[83]==0,'real noAD seed/gradient')
        audit=self.audit(memory,{n:p['token']for n,p in physical.items()},physical)
        selected={n:physical[n]for n in sorted(self.public)}
        if 'base'in live and 'base'in self.public and self.binding is not None and self.binding not in self.public:
            selected['bound_gradient']=physical[self.binding]
        snapshots={n:snapshot17(p)for n,p in selected.items()}
        relations={a+'--'+b:dict(same_tensor=selected[a]['node']==selected[b]['node'],same_storage=selected[a]['storage']==selected[b]['storage'],left_version=selected[a]['version'],right_version=selected[b]['version'])for a,b in itertools.combinations(selected,2)}
        row=dict(label=label,snapshots=snapshots,relations=relations)
        self.timeline.append(row)
        self.audit_snapshots.append(dict(label=label,frame=self.run.session.frames,roles=physical,audit=audit,owner_sha256=sha(state['bytes']),owner_length=state['length']))
        if compare and self.reference is not None:
            need(label in self.ref_rows,'every native common checkpoint exists in independent reference')
            expected=self.ref_rows[label]
            need(snapshots==expected['snapshots'],(label,'complete strict seventeen fields',snapshots,expected['snapshots']))
            expected_pairs={}
            for key,value in expected['relations'].items():
                a,b=key.split('--');newkey=key if key in relations else b+'--'+a
                expected_pairs[newkey]=value if newkey==key else dict(value,left_version=value['right_version'],right_version=value['left_version'])
            need(relations==expected_pairs,(label,'complete pairwise identity and actual Versions'))
            self.used_reference.append(label)
        return physical
    def create(self,name,g):
        result,=self.call('create-'+name,[self.run.create(geometry_row(self.row['dtype'],g))])
        self.register(name,result['value'])
    def drop(self,name,label=None,compare=True):
        opcode=211 if self.kind[name] in ('leaf','view','add') else 147
        action=4 if opcode==211 else 5
        self.call('drop-'+name,[(opcode,1,action,self.handles[name],0,0,0,0)])
        self.public.remove(name);self.observe(label or 'released-'+name,compare=compare)


    def setup(self):
        initial=self.run.owner('initial-owner',True)
        need(initial['pointer']==initial['length']==0 and initial['bytes']==b'','fresh unmaterialized Owner')
        self.create('base',self.row['base']);self.create('seed',self.row['seed']);self.observe('created')
        r,=self.call('enable-leaf',[(202,1,1,self.handles['base'],0,0,0,0)])
        need(r['value']==self.handles['base'],'same enabled real leaf')
        self.kind['base']='leaf';self.observe('leaf')
        for edge in self.row['graph']:
            name=edge['name']
            if edge['kind']=='view':
                g=dict(edge['geometry'],storage_hex=self.row['base']['storage_hex'])
                raw=self.native.geometry(geometry_row(self.row['dtype'],g))
                r,=self.call('create-'+name,[(218,1,1,self.handles[edge['parent']],self.wire.Payload(raw),len(raw),0,0)])
                self.register(name,r['value'],'view',(edge['parent'],),'base')
            else:
                r,=self.call('create-'+name,[(218,1,2,self.handles[edge['left']],self.handles[edge['right']],0,0,0)])
                self.register(name,r['value'],'add',(edge['left'],edge['right']))
            self.observe('after-'+name)
        for edge in self.row['graph']:
            if edge['name']!=self.row['root']:
                self.drop(edge['name'],'private-'+edge['name'])
    def backward(self,label,new_name=None):
        r,=self.call(label,[(218,1,3,self.handles[self.row['root']],self.handles['seed'],0,0,0)])
        need(r['value']==1 and not r['payload'],'real backward acknowledgement')
        m=self.observer.Memory(self.run.owner(label+'-binding',True)['bytes'])
        base=m.node(self.nodes['base']);index=base[48];gradient=m.node(index)
        need(base[45]==1 and index>0 and base[49]==gradient[40],'actual gradient binding')
        if self.binding is None:
            need(new_name is not None and index not in self.nodes.values(),'new real gradient node')
            self.nodes[new_name]=index;self.handles[new_name]=gradient[24]
            self.kind[new_name]='noAD';self.edges[new_name]=();self.binding=new_name
        else:need(index==self.nodes[self.binding],'same accumulated real gradient node')
        self.observe(label)
    def get_gradient(self,name,label):
        r,=self.call(label,[(217,1,2,self.handles['base'],0,0,0,0)])
        m=self.observer.Memory(self.run.owner(label+'-public-binding',True)['bytes'])
        need(r['value'] and not r['payload'] and m.row(1,r['value'])[6]==self.nodes[name],'original gradient getter publishes the actual binding')
        self.handles[name]=r['value'];self.public.add(name);self.observe(label)
    def clear_gradient(self,label):
        r,=self.call(label,[(217,1,3,self.handles['base'],0,0,0,0)])
        need(r['value']==1 and not r['payload'],'original leaf clear acknowledgement')
        self.binding=None;self.observe(label)
    def rollback_control(self,label,commands,error):
        self.call(label,commands,error=error)
        self.observe(label,compare=False)
        self.native_controls.append(dict(label=label,expected_status=error,whole_owner_unchanged=True))
    def execute(self):
        need(self.row['domain']=='candidate-supported-finite','main lifetime is restricted to its declared domain')
        self.setup()
        self.backward('first-backward','oldgrad')
        self.get_gradient('oldgrad','get-first-gradient')
        self.backward('repeat-backward')
        self.rollback_control('late-successful-backward-then-invalid-header',[
            (218,1,3,self.handles[self.row['root']],self.handles['seed'],0,0,0),
            (218,1,3,self.handles[self.row['root']],self.handles['seed'],0,0,1)],7)
        self.clear_gradient('clear-gradient-old-public-survives')
        self.backward('recreate-backward','newgrad')
        self.get_gradient('newgrad','get-recreated-gradient')
        first=['base',self.row['root']] if self.row['release_order']=='base-first' else [self.row['root'],'base']
        for name in first+['seed','oldgrad','newgrad']:
            if name in self.public:self.drop(name)
        need(not self.public and not self.live_names(),'all reachable public,graph,view and gradient roles released')
        self.run.finish()
        if self.reference is not None:
            need(self.reference['status']=='ok' and self.used_reference==[r['label']for r in self.reference['timeline']],'all independent reference checkpoints compared once in original order')
        return dict(schema='heptatorch.typed-chain218.native-case.v1',case_id=self.row['case_id'],status='PASS_NATIVE_OBSERVATIONS_AND_OWNER' if self.reference is None else 'PASS_STRICT_ORACLE_AND_OWNER',
            frames=len(self.run.frames),owners=len(self.run.owners),snapshots=self.timeline,physical_snapshots=self.audit_snapshots,
            native_controls=self.native_controls,child_exit=self.run.session.exit_code,
            reference_checkpoint_comparisons=len(self.used_reference),Torch_executed=False)

    def failure(self):
        self.run.save()
        if self.run.persist_files:
            raw=(json.dumps(dict(case_id=self.row['case_id'],traceback=traceback.format_exc(),snapshots=self.timeline,physical_snapshots=self.audit_snapshots),sort_keys=True,indent=2,allow_nan=False)+'\n').encode()
            with (self.run.path/'failure.json').open('xb')as stream:stream.write(raw)
        return self.run.failure()
