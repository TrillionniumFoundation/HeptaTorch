"""Explicit conditional physical-layout admission for history rebind.

This predicate does not establish allocation ownership or initialization.
It checks the stated geometry on resolved physical intervals and can bind
the records to an immutable owner-byte snapshot using the original word rules.
"""
import hashlib
from ssa_paths import need

MOD=1<<64
MAX=MOD-1
TAG=1<<63
MASK=TAG-1
RUNTIME_PREFIX=139264
BUDGET=16777216
DESCRIPTOR_BYTES=672
WORD_BYTES=8
ARRAY_HEADER=8
ARRAY_STRIDE=16
SLOT_STRIDE=552
DATA_BASE_BIAS=144
PAGE_TABLE=4096
PAGE_SHIFT=8
PAGE_MASK=255

def u64(value,label):
    need(type(value)is int and 0<=value<=MAX,label+' is an exact u64')
    return value

def overlap(a,b):return a[0]<b[1] and b[0]<a[1]

def geometry(owner_bytes,slots):
    u64(owner_bytes,'owner length');u64(slots,'storage slot count')
    need(1<=slots<=65536,'admitted storage slot-count domain')
    data_base=SLOT_STRIDE*slots+DATA_BASE_BIAS
    physical_data=RUNTIME_PREFIX+data_base
    need(physical_data<=owner_bytes<=MAX,'complete nonwrapping owner metadata prefix')
    return physical_data

def resolve_span(raw,length,owner_bytes,slots):
    u64(raw,'raw object address')
    need(type(length)is int and 0<length<=MOD,'positive complete integer extent')
    prefix=geometry(owner_bytes,slots)
    end=raw+length
    need(end<=MOD,'raw extent does not wrap u64')
    if raw<TAG:
        need(end<=TAG,'raw extent does not cross the address tag boundary')
        physical=raw;tagged=False
    else:
        physical=prefix+(raw-TAG);tagged=True
    physical_end=physical+length
    need(0<=physical<physical_end<=owner_bytes<=MAX,'resolved physical extent is within the actual owner')
    return dict(raw=raw,raw_end=end,bytes=length,tagged=tagged,
                physical=physical,physical_end=physical_end)

def disjoint_sorted(rows,label):
    ordered=sorted(rows,key=lambda x:(x['physical'],x['physical_end']))
    for left,right in zip(ordered,ordered[1:]):
        need(left['physical_end']<=right['physical'],label)
    return ordered

def admit_layout(owner_bytes,slots,descriptors,arrays):
    prefix=geometry(owner_bytes,slots)
    need(type(descriptors)is list and type(arrays)is list,'complete descriptor and array record lists')
    need(len(descriptors)<=65536,'finite admitted descriptor-id population')
    nodes={};ds=[]
    for row in descriptors:
        need(type(row)is dict and set(row)=={'node','raw','kind'},'exact descriptor record fields')
        node=u64(row['node'],'descriptor id');kind=u64(row['kind'],'descriptor kind')
        need(node<65536 and node not in nodes,'unique admitted descriptor id')
        span=resolve_span(row['raw'],DESCRIPTOR_BYTES,owner_bytes,slots)
        need(span['physical']>=prefix,'complete descriptor disjoint from all owner metadata')
        item=dict(node=node,kind=kind,**span);nodes[node]=item;ds.append(item)
    ordered_descriptors=disjoint_sorted(ds,'distinct complete descriptor objects do not overlap')
    ar=[];by_node={};groups={}
    for row in arrays:
        need(type(row)is dict and set(row)=={'node','raw','count'},'exact dynamic-array record fields')
        node=u64(row['node'],'array node id');count=u64(row['count'],'dynamic parent count')
        need(node in nodes and nodes[node]['kind'] in (37,38),'array belongs to an admitted dynamic descriptor')
        need(node not in by_node,'one dynamic array record per descriptor')
        length=ARRAY_HEADER+ARRAY_STRIDE*count
        span=resolve_span(row['raw'],length,owner_bytes,slots)
        need(span['physical']>=prefix,'complete dynamic array disjoint from all owner metadata')
        item=dict(node=node,count=count,**span);ar.append(item);by_node[node]=item
        physical=span['physical']
        if physical in groups:
            previous=groups[physical]
            need(previous['count']==count and previous['physical_end']==span['physical_end'],
                 'identical resolved bases share the same count and complete extent')
            previous['nodes'].append(node)
        else:groups[physical]=dict(count=count,nodes=[node],physical=physical,physical_end=span['physical_end'])
    need(set(by_node)=={node for node,row in nodes.items() if row['kind'] in (37,38)},
         'every supplied dynamic descriptor has its complete array record')
    ordered_arrays=disjoint_sorted(list(groups.values()),
         'distinct resolved dynamic-array extents do not overlap')
    j=0
    for array in ordered_arrays:
        while j<len(ordered_descriptors) and ordered_descriptors[j]['physical_end']<=array['physical']:
            j+=1
        need(j==len(ordered_descriptors) or ordered_descriptors[j]['physical']>=array['physical_end'],
             'every complete dynamic array is disjoint from every complete descriptor')
    for row in ordered_arrays:row['nodes'].sort()
    return dict(status='PASS_CONDITIONAL_RESOLVED_PHYSICAL_LAYOUT',owner_bytes=owner_bytes,
        storage_slots=slots,physical_data_prefix=prefix,owner_metadata_interval=[0,prefix],
        descriptors=sorted(ds,key=lambda x:x['node']),arrays=sorted(ar,key=lambda x:x['node']),
        distinct_resolved_arrays=ordered_arrays,
        identical_base_sharing_allowed=True,raw_tag_and_u64_crossing_rejected=True,
        all_declared_counts_and_pointers_must_equal_actual_memory=True,
        allocation_ownership_and_initialized_objects_proved=False,
        global_kind_invariant_proved=False,source33_admitted=False)

def bind_owner(owner,old,new):
    need(type(owner)in(bytes,bytearray),'complete owner byte snapshot')
    data=bytes(owner);length=len(data)
    def physical_word(address):
        need(type(address)is int and 0<=address<=length-8,'complete physical word in owner')
        return int.from_bytes(data[address:address+8],'little')
    slots=physical_word(RUNTIME_PREFIX+16)
    geometry(length,slots)
    def word(raw):
        span=resolve_span(raw,8,length,slots)
        return physical_word(span['physical'])
    next_node=word(8)
    need(next_node<=65536,'visited next-node header within admitted descriptor-id domain')
    supplied=[u64(old,'captured node'),u64(new,'replacement node')]
    tail=word(3976)
    ids=set(range(1,next_node))|set(supplied)|({tail}if tail else set())
    need(all(node<65536 for node in ids),'all supplied/visited/queue-tail descriptor ids admitted')
    descriptors=[];arrays=[];page_words={}
    for node in sorted(ids):
        page_address=PAGE_TABLE+WORD_BYTES*(node>>PAGE_SHIFT)
        page=word(page_address);page_words[page_address]=page
        raw=page+DESCRIPTOR_BYTES*(node&PAGE_MASK)
        need(raw<=MAX,'dptr page plus descriptor offset does not wrap')
        resolve_span(raw,DESCRIPTOR_BYTES,length,slots)
        kind=word(raw+40)
        descriptors.append(dict(node=node,raw=raw,kind=kind))
        if kind in (37,38):
            array=word(raw+184);count=word(array)
            arrays.append(dict(node=node,raw=array,count=count))
    result=admit_layout(length,slots,descriptors,arrays)
    result['memory_binding']=dict(owner_bytes=length,owner_sha256=hashlib.sha256(data).hexdigest(),
        old=old,new=new,next_node=next_node,initial_queue_tail=tail,
        exact_page_words=[dict(address=k,value=v)for k,v in sorted(page_words.items())],
        complete_visited_supplied_and_queue_tail_population=sorted(ids),
        initialized_descriptor_semantics_remain_a_premise=True)
    return result

def affine_add(*rows):
    result={}
    for row in rows:
        for key,value in row.items():result[key]=result.get(key,0)+value
    return {k:v for k,v in sorted(result.items()) if v}

def integer_frame_derivation():
    """Exact coefficient identities plus the stated integer-domain rules."""
    identities=[
      ('parent-size',{'const':8},{'const':8}),
      ('parent-count-disjointness',{'const':8,'i':16},{'const':8,'i':16}),
      ('parent-end-slack',{'n':16,'i':-16,'const':-8},
       affine_add({'const':8},{'n':16,'i':-16,'const':-16})),
      ('enabled-end-slack',{'n':16,'i':-16,'const':-16},
       {'n':16,'i':-16,'const':-16}),
      ('budget-complement',{'const':BUDGET,'seen':-1,'n':-1},
       affine_add({'const':BUDGET},{'seen':-1,'n':-1})),
      ('outer-successor-slack',{'next':1,'node':-1,'const':-1},
       affine_add({'next':1,'node':-1},{'const':-1}))]
    rows=[]
    for name,left,right in identities:
        need(affine_add(left)==affine_add(right),'exact unbounded-integer identity '+name)
        rows.append(dict(identity=name,left=affine_add(left),right=affine_add(right)))
    fields=[]
    for offset in (48,56,88,208,424,432):
        need(0<=offset and offset+8<=672,'complete descriptor metadata word')
        need(not overlap((offset,offset+8),(40,48)),'metadata excludes complete kind')
        need(not overlap((offset,offset+8),(184,192)),'metadata excludes complete array pointer')
        fields.append(dict(offset=offset,bytes=8,kind_disjoint=True,array_pointer_disjoint=True))
    headers=[]
    protected=[(8,16),(4096,6144),(RUNTIME_PREFIX+16,RUNTIME_PREFIX+24)]
    for offset in (0,3968,3976):
        need(all(not overlap((offset,offset+8),x)for x in protected),
             'header effects preserve next-node, page-table and storage-slot words')
        headers.append(dict(offset=offset,bytes=8,protected_intervals=[list(x)for x in protected]))
    return dict(status='PASS_EXACT_INTEGER_FRAME_DERIVATION',
        exact_identities=rows,descriptor_word_frames=fields,fixed_header_frames=headers,
        universal_rules=[
          'For integers 0<=i<n, i<=n-1; parent start>=a+8, parent slack>=8, enabled slack>=0.',
          'Every array write lies inside its initially admitted complete extent and outside its own count word.',
          'Equal resolved bases share one physical count; distinct resolved bases have disjoint complete extents, so every other array count word is excluded.',
          'The complete descriptor/metadata exclusions preserve every array pointer word and keep metadata writes outside all array count words.',
          'Within one admitted raw tag domain, object_address(base+k)=object_address(base)+k; all addresses and physical extents are nonwrapping.',
          'Under 0<=seen<=B and 0<=n<=B-seen, 0<=seen+n<=B; the source guard is checked separately on every admitted outer path.',
          'Under 0<=i<=n<=B and the strict continuing guard i<n, i+1<=n and the successor does not wrap.',
          'Under the strict current node<stable next u64 guard, node+1<=next; the valid-pointee premise applies only when the guard admits a visit.',
          'Induction is simultaneous over all admitted counts, descriptor kinds, array pointers, page-table words and storage translation, not just the current array.'
        ],
        valid_initialized_descriptor_and_queue_tail_premise_retained=True,
        allocation_ownership_proved=False,global_kind_invariant_proved=False,source33_admitted=False)
