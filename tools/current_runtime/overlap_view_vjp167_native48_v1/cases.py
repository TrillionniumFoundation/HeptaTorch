#!/usr/bin/env python3
"""Lossless fixed48 reference binding and geometric projection; never compute a gradient."""
from pathlib import Path
import hashlib
import itertools
import json
import math
import recipes

INDICES=tuple(range(48))
ROLES=('base','view','seed','export_grad')
SNAPSHOT_FIELDS=frozenset(('shape','strides','numel','storage_offset','storage_bytes','version',
 'requires_grad','is_leaf','grad_fn','physical_hex','logical_hex','contiguous','channels_last',
 'dtype','element_width','is_view','base_is_none'))
DTYPES={0:('torch.float32',4),4:('torch.float64',8),5:('torch.float16',2),6:('torch.bfloat16',2)}

def need(value,message):
    if not value:raise AssertionError(message)

def sha(raw):return hashlib.sha256(raw).hexdigest()

def snapshot(value):
    need(type(value) is dict and set(value)==SNAPSHOT_FIELDS,'all seventeen original snapshot fields')
    for name in ('numel','storage_offset','storage_bytes','version','requires_grad','element_width'):
        need(type(value[name]) is int and value[name]>=0,('lossless integer field',name))
    for name in ('is_leaf','contiguous','channels_last','is_view','base_is_none'):
        need(type(value[name]) is bool,('exact boolean field',name))
    need(value['dtype'] in {name for name,width in DTYPES.values()} and
         type(value['shape']) is list and type(value['strides']) is list and
         5<=len(value['shape'])<=64 and len(value['shape'])==len(value['strides']),
         'complete supported floating rank5..64 snapshot')
    need(all(type(x) is int and x>=0 for x in value['shape']+value['strides']) and
         math.prod(value['shape'])==value['numel'],'whole exact geometry')
    width={name:width for name,width in DTYPES.values()}[value['dtype']]
    need(value['element_width']==width and value['storage_offset']%width==0 and
         value['storage_bytes']%width==0 and value['requires_grad'] in (0,1),
         'element width, complete storage and aligned byte offset')
    need(value['grad_fn'] is None or type(value['grad_fn']) is str,'observed graph type, not inferred')
    physical=bytes.fromhex(value['physical_hex']);logical=bytes.fromhex(value['logical_hex'])
    need(len(physical)==value['storage_bytes'] and len(logical)==width*value['numel'],
         'whole physical and logical byte streams')
    observed=bytearray()
    for coordinate in itertools.product(*(range(n) for n in value['shape'])):
        at=value['storage_offset']+width*sum(i*s for i,s in zip(coordinate,value['strides']))
        need(0<=at<=len(physical)-width,'all original logical addresses stay inside storage')
        observed.extend(physical[at:at+width])
    need(bytes(observed)==logical,'whole independent integer-address snapshot reconstruction')
    return value

def relation_projection(original,names):
    need(type(original) is dict,'complete reference relation map')
    pairs={left+'--'+right for left,right in itertools.combinations(ROLES,2) if left in names and right in names}
    need(pairs<=set(original),'every original relation between projected roles exists')
    return {name:original[name] for name in sorted(pairs)}

def geometry(spec):
    shape=spec['view']['shape'];strides=spec['view']['strides']
    delta=spec['view']['storage_offset_elements']-spec['base']['storage_offset_elements']
    addresses=[delta+sum(i*s for i,s in zip(c,strides))
               for c in itertools.product(*(range(n) for n in shape))]
    axes=sorted(((s,n,a) for a,(n,s) in enumerate(zip(shape,strides)) if n>1))
    extent=0;upstream_maybe_overlapping=False
    for stride,size,axis in axes:
        if stride<=extent:upstream_maybe_overlapping=True
        extent+=(size-1)*stride
    hia_nonoverlap=all(stride>sum((other_size-1)*other_stride
        for other_stride,other_size,other_axis in axes if other_stride<stride)
        and sum(other_stride==stride for other_stride,other_size,other_axis in axes)==1
        for stride,size,axis in axes)
    need(hia_nonoverlap is (not upstream_maybe_overlapping),'both conservative classifications coincide')
    need(min(addresses)>=0 and max(addresses)<math.prod(spec['base']['shape']),
         'all exact view addresses map relative to base storage offset')
    kind=spec['kind']
    if kind.startswith('conservative_no_duplicate'):
        need(upstream_maybe_overlapping and len(set(addresses))==len(addresses),
             'both classify overlap although no two actual addresses repeat')
    if kind=='nonoverlap_copy_raw_specials':
        need(not upstream_maybe_overlapping,'raw-specials case uses the old nonoverlap copy path')
    return dict(relative_element_addresses=addresses,distinct_addresses=len(set(addresses)),
        repeated_logical_elements=len(addresses)-len(set(addresses)),
        sorted_nonsingleton_axes=[dict(stride=s,size=n,axis=a) for s,n,a in axes],
        upstream_maybe_overlapping=upstream_maybe_overlapping,hia_nonoverlap=hia_nonoverlap,
        exact_classification_agreement=True,base_offset_elements=spec['base']['storage_offset_elements'],
        view_offset_elements=spec['view']['storage_offset_elements'],span=extent)

def groups(row):
    yield 'before',row['before'],row['relations_before']
    yield 'after',row['after'],row['relations_after']
    for index,event in enumerate(row['release']['steps']):
        yield 'release-'+str(index),event['survivors'],event['relations']

def positions(row,success):
    result=[]
    for phase,group,relations in groups(row):
        names={name for name in group if name in ROLES and (success or name!='export_grad')}
        relation_projection(relations,names)
        result.extend((phase,name,snapshot(group[name])) for name in ROLES if name in names)
    return result

def original_snapshot_count(row):
    found=[]
    def visit(value):
        if type(value) is dict:
            if set(value)==SNAPSHOT_FIELDS:found.append(snapshot(value))
            else:
                for child in value.values():visit(child)
        elif type(value) is list:
            for child in value:visit(child)
    visit(row)
    return len(found)

def source(reference_directory,reference_manifest):
    root=Path(reference_directory)
    need(type(reference_manifest) is dict and set(reference_manifest)==
         {'observations.jsonl','report.json','reference-root-review.json','custody-root-review.json'},
         'complete separately approved observation and custody binding')
    texts={}
    for name,pin in reference_manifest.items():
        raw=(root/name).read_bytes()
        need(len(raw)==pin['bytes'] and sha(raw)==pin['sha256'],'whole actual reference file '+name)
        texts[name]=raw
    lines=texts['observations.jsonl'].splitlines(keepends=True)
    need(len(lines)==48 and all(line.endswith(b'\n') for line in lines),'whole48 original record stream')
    observed=[json.loads(line) for line in lines];fixed=recipes.rows()
    need([row['spec'] for row in observed]==fixed,'every independent original recipe, without filtering')
    report=json.loads(texts['report.json'])
    need(report['cases']==48 and report['observations']['bytes']==len(texts['observations.jsonl'])
         and report['observations']['sha256']==sha(texts['observations.jsonl']),
         'actual capture report binds the whole original stream')
    selected=[]
    for index,(spec,row,line) in enumerate(zip(fixed,observed,lines)):
        need(row['status']=='ok' and row['stage']=='complete',
             'this native plan requires an actual complete backward record for every recipe; unexpected reference errors stop admission')
        need(row['forward_reference_credit'] is False and row['implementation_domain']==spec['implementation_domain'],
             'no forward credit or relabelled implementation domain')
        need(set(row['before'])=={'base','view','seed'} and
             set(row['after'])=={'base','view','seed','raw_grad','export_grad'},'complete original roles')
        need(row['base_grad_before_is_none'] is True and row['base_grad_after_is_none'] is True,
             'the independent VJP never assigns base.grad')
        for name in ('base','view','seed'):
            need(snapshot(row['before'][name])==snapshot(row['after'][name]),
                 (index,name,'every original input snapshot is exactly unchanged'))
        dtype,width=DTYPES[spec['base']['dtype']]
        for name in ('base','seed'):
            g=spec[name];value=row['before'][name]
            need(value['shape']==g['shape'] and value['strides']==g['strides'] and
                 value['storage_offset']==g['storage_offset_elements']*width and
                 value['storage_bytes']==g['storage_elements']*width and
                 value['physical_hex']==g['physical_hex'] and value['dtype']==dtype,
                 (index,name,'original recipe constructs exact input bytes and geometry'))
        need(row['before']['view']['shape']==spec['view']['shape'] and
             row['before']['view']['strides']==spec['view']['strides'] and
             row['before']['view']['storage_offset']==spec['view']['storage_offset_elements']*width,
             'whole original differentiable view geometry')
        raw_grad=snapshot(row['raw_gradient17']);export=snapshot(row['export_gradient17'])
        need(row['after']['raw_grad']==raw_grad and row['after']['export_grad']==export,
             'explicit raw and exported gradient observations equal their original group entries')
        need(raw_grad['shape']==export['shape']==spec['base']['shape'] and
             raw_grad['dtype']==export['dtype']==dtype and raw_grad['logical_hex']==export['logical_hex'],
             'raw gradient and normalized export retain the same complete mathematical gradient bytes')
        need(export['contiguous'] and export['storage_offset']==0 and
             export['storage_bytes']==export['numel']*width and export['requires_grad']==0
             and export['is_leaf'] and not export['is_view'] and export['base_is_none'] and
             export['grad_fn'] is None,'exact normalized output metadata domain')
        geom=geometry(spec);touched=set(geom['relative_element_addresses'])
        words=bytes.fromhex(export['logical_hex'])
        need(all(words[a*width:(a+1)*width]==b'\0'*width
                 for a in range(export['numel']) if a not in touched),
             'complete unselected base-gradient words are positive zero')
        order=['export_grad','raw_grad','seed']+(
            ['view','base'] if spec['release_order']=='view_then_base' else ['base','view'])
        need([event['released'] for event in row['release']['steps']]==order,'all original interleaved release events')
        alive={'base','view','seed','raw_grad','export_grad'}
        for event in row['release']['steps']:
            alive.remove(event['released'])
            need(set(event['survivors'])==alive and
                 set(event['weak_liveness'])=={'base','view','seed','raw_grad','export_grad'},
                 'full original survivor and weak-reference record at every release')
        success=spec['planned_native_status']==0
        projected=positions(row,success)
        selected.append(dict(index=index,spec=spec,original=row,original_line_sha256=sha(line),
            expected_native_status=spec['planned_native_status'],geometry=geom,
            native_snapshot_count=len(projected),original_snapshot_count=original_snapshot_count(row),
            planned_exchange_frames=16 if success else 14))
    need([row['index'] for row in selected]==list(INDICES),'all48 native entries retained')
    return selected

def plan(rows):
    need(len(rows)==48 and [row['index'] for row in rows]==list(INDICES),'complete plan')
    successes=sum(row['expected_native_status']==0 for row in rows)
    refusals=sum(row['expected_native_status']==2 for row in rows)
    need((successes,refusals)==(36,12),'frozen native numerical/domain counts')
    counters=dict(snapshots=0,AD_view_snapshots=0,AD_base_snapshots=0,noAD_snapshots=0,
        tensors_created=3*48+successes,tensors_released=3*48+successes,
        committed_views=48,late_create_rollbacks=48,late_vjp_rollbacks=successes,
        numerical_vjp_successes=successes,implementation_domain_refusals=refusals,
        base_first_orders=24,view_first_orders=24)
    for row in rows:
        for phase,name,value in positions(row['original'],row['expected_native_status']==0):
            counters['snapshots']+=1
            counters['AD_view_snapshots']+=int(name=='view')
            counters['AD_base_snapshots']+=int(name=='base')
            counters['noAD_snapshots']+=int(name in ('seed','export_grad'))
    return dict(schema='overlap-vjp167-fixed48-native-plan-v1',indices=list(INDICES),cases=48,
        actual_counts_expected=counters,children=48,
        planned_exchange_frames=sum(row['planned_exchange_frames'] for row in rows),
        original_reference_snapshot_count=sum(row['original_snapshot_count'] for row in rows),
        native_projected_snapshot_fields=17*counters['snapshots'],
        original_lines=[dict(index=row['index'],sha256=row['original_line_sha256']) for row in rows],
        raw_gradient_has_no_native_counterpart=True,
        finite_domain_refusal_is_not_Torch_semantic_refusal=True,
        actual_native=None,independent_pure_replay=None)
