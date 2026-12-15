#!/usr/bin/env python3
"""Fixed finite-domain refusals and real trial rollback, separate from Torch outcomes."""
from pathlib import Path
import json
from native_core import ChainRun,need,geometry_row

def geometry(count,word,offset=0,extent=None,strides=None):
    extent=count if extent is None else extent
    return dict(shape=[1,1,1,1,count],strides=strides or [max(count,1)]*4+[1],
                storage_offset=offset,storage_hex=word*extent)

def view(name,parent,g):
    return dict(name=name,kind='view',parent=parent,
                geometry={k:g[k]for k in ('shape','strides','storage_offset')})

def row(dtype,name,kind):
    one='003c'if dtype==5 else'803f';maximum='ff7b'if dtype==5 else'7f7f'
    base=geometry(1,'0000');seed=geometry(1,one);graph=[view('a','base',base)];root='a'
    if kind in ('prior-overflow','merge-overflow'):seed=geometry(1,maximum)
    if kind=='merge-overflow':graph.append(dict(name='sum',kind='add',left='a',right='a'));root='sum'
    if kind=='depth9':
        graph=[view('v'+str(i),'base'if i==1 else'v'+str(i-1),base)for i in range(1,9)];root='v8'
    if kind=='empty-parent':
        seed=geometry(0,one);graph=[view('a','base',geometry(0,'0000'))]
    if kind=='nonfinite-inf':seed=geometry(1,'007c'if dtype==5 else'807f')
    if kind=='nonfinite-nan':seed=geometry(1,'017e'if dtype==5 else'c17f')
    if kind=='shape':base=geometry(2,'0000');graph=[view('a','base',base)]
    return dict(case_id='typed-chain218-control-'+str(dtype)+'-'+name,dtype=dtype,
                name=name,control_kind=kind,domain='native-control-only',base=base,seed=seed,
                graph=graph,root=root,release_order='base-first')

def plans():
    kinds=('prior-overflow','merge-overflow','depth9','empty-parent','nonfinite-inf','nonfinite-nan','shape')
    return [row(dtype,kind,kind)for dtype in(5,6)for kind in kinds]

def view_command(c,parent,g):
    g=dict(g,storage_hex=c.row['base']['storage_hex'])
    raw=c.native.geometry(geometry_row(c.row['dtype'],g))
    return (218,1,1,c.handles[parent],c.wire.Payload(raw),len(raw),0,0)

def complete(c):
    for name in ['base',c.row['root']]+list(c.handles):
        if name in c.public:c.drop(name,'control-released-'+name,compare=False)
    need(not c.public and not c.live_names(),'all control graph and public references released')
    c.run.finish()
    return dict(schema='heptatorch.typed-chain218.native-control.v1',
        case_id=c.row['case_id'],status='PASS_COMPLETE_OWNER_ROLLBACK',
        frames=len(c.run.frames),owners=len(c.run.owners),child_exit=c.run.session.exit_code,
        snapshots=c.timeline,physical_snapshots=c.audit_snapshots,controls=c.native_controls,
        Torch_outcome_not_inferred=True)

def execute(c):
    kind=c.row['control_kind'];c.setup()
    command=(218,1,3,c.handles[c.row['root']],c.handles['seed'],0,0,0)
    if kind=='prior-overflow':
        c.backward('finite-first-gradient','prior')
        c.get_gradient('prior','public-prior-gradient')
        c.rollback_control('prior-gradient-used-as-seed-alias',[(
            218,1,3,c.handles[c.row['root']],c.handles['prior'],0,0,0)],9)
        c.rollback_control('late-prior-gradient-overflow',[command],9)
    elif kind=='merge-overflow':
        need(c.binding is None,'no prior gradient before intermediate merge overflow')
        c.rollback_control('late-common-ancestor-merge-overflow',[command],9)
    elif kind=='depth9':
        c.rollback_control('ninth-view-edge-refused-after-construction',[view_command(c,c.row['root'],c.row['base'])],7)
    elif kind=='empty-parent':
        c.rollback_control('empty-immediate-parent-refused',[view_command(c,c.row['root'],c.row['seed'])],7)
    else:
        c.rollback_control('seed-domain-'+kind,[command],9)
    return complete(c)

def execute_domain(c):
    row=c.row;need(row['domain']=='candidate-domain-refusal','separate domain observation identity')
    state=c.run.owner('initial-owner',True)
    need(state['pointer']==state['length']==0 and state['bytes']==b'','fresh domain Owner')
    c.create('base',row['base']);c.create('seed',row['seed']);c.observe('domain-created',compare=False)
    r,=c.call('domain-enable-base',[(202,1,1,c.handles['base'],0,0,0,0)])
    need(r['value']==c.handles['base'],'same enabled domain base');c.kind['base']='leaf'
    edge=row['graph'][0];g=dict(edge['geometry'],storage_hex=row['base']['storage_hex'])
    raw=c.native.geometry(geometry_row(row['dtype'],g))
    r,=c.call('old211-construct-domain-parent',[(211,1,1,c.handles['base'],c.wire.Payload(raw),len(raw),0,0)])
    c.register('parent',r['value'],'view',('base',),'base');c.observe('domain-parent',compare=False)
    child=dict(row['graph'][1]['geometry'],storage_hex=row['base']['storage_hex'])
    status=9 if row['name']=='overlap-parent-observation' else 7
    c.rollback_control('new218-local-domain-refusal',[view_command(c,'parent',child)],status)
    return complete(c)
