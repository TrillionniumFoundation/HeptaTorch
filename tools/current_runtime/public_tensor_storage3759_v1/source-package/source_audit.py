#!/usr/bin/env python3
"""Read the full source's Storage allocation and row-update paths, without executing it."""
import hashlib,json,re

def need(ok,message):
    if not ok:raise ValueError(message)
def pin(raw):return {'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()}

def analyze(text):
    domains={};defs=[];edges=[];params={}
    def add(name,values):
        old=domains.setdefault(name,set());before=len(old);old.update(values);return len(old)!=before
    for m in re.finditer(r'^block (\w+)\(([^)]*)\)',text,re.M):
        params[m[1]]=[x.split(':')[0]for x in m[2].split(',')if x]
    for line in text.splitlines():
        m=re.fullmatch(r'  (\w+):\w+ = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?',line)
        if m:
            var,op=m[1],m[2];args=m[3].split(',')if m[3]else[];attrs=json.loads(m[4])if m[4]else{}
            defs.append((var,op,args,attrs,line))
            if op=='const':add(var,{('constant',attrs['value'])})
        if line.startswith('  jump '):
            m=re.fullmatch(r'  jump (\w+)\(([^)]*)\)',line);edges.append((m[1],m[2].split(',')if m[2]else[]))
        if line.startswith('  branch '):
            m=re.fullmatch(r'  branch \w+ (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)',line)
            edges.extend([(m[1],m[2].split(',')if m[2]else[]),(m[3],m[4].split(',')if m[4]else[])])
    for iteration in range(200):
        changed=False
        for label,args in edges:
            need(len(params[label])==len(args),'complete row-census block arguments')
            for a,b in zip(params[label],args):changed|=add(a,domains.get(b,set()))
        for var,op,args,attrs,line in defs:
            result=set()
            if op=='call'and attrs['function']=='so_storage_live':result={('storage_row',0)}
            elif op=='call'and attrs['function']in ('so_slot_lookup','so_slot_at'):
                values=domains.get(args[1],set())
                if not values or ('constant',2)in values:result={('storage_row',0)}
            elif op in ('int.add.wrap','int.sub.wrap'):
                for x in domains.get(args[0],set()):
                    if x[0]!='storage_row':continue
                    constants={y[1]for y in domains.get(args[1],set())if y[0]=='constant'}
                    if not constants:result.add(('storage_row','unknown_offset'))
                    for n in constants:
                        if x[1]=='unknown_offset':result.add(x)
                        else:
                            z=x[1]+n if op=='int.add.wrap'else x[1]-n
                            result.add(('storage_row',z if -64<=z<=128 else 'unknown_offset'))
            elif op=='select':result=domains.get(args[1],set())|domains.get(args[2],set())
            changed|=add(var,result)
        if not changed:break
    else:raise ValueError('source row-address analysis did not converge')
    writes=[];creators=[]
    for var,op,args,attrs,line in defs:
        if op=='call'and attrs['function']=='so_uput':
            possible=sorted({str(x[1])for x in domains.get(args[1],set())if x[0]=='storage_row'})
            if possible:writes.append({'possible_storage_offsets':possible,'instruction':line.strip()})
        if op=='call'and attrs['function']=='so_slot_new':
            values=domains.get(args[1],set())
            need(values and all(x[0]=='constant'for x in values),'every complete table-creation selector is resolved')
            creators.append({'table_ids':sorted(x[1]for x in values),'instruction':line.strip()})
    return writes,creators

def audit(parent,current,inputs):
    pattern=rb'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n'
    before={m[1].decode():m[0]for m in re.finditer(pattern,parent,re.M)}
    after={m[1].decode():m[0]for m in re.finditer(pattern,current,re.M)}
    context={n:b.encode()for n,b in json.loads(inputs['storage-context.json']).items()}
    need(len(context)==34 and all(before[n]==b==after[n]for n,b in context.items()),'all complete frozen allocation, live-binding and lifetime bodies')
    def scan(bodies):
        writes={};creators={}
        for n,b in bodies.items():
            if b'"function":"so_uput"'not in b and b'"function":"so_slot_new"'not in b:continue
            w,c=analyze(b.decode())
            if w:writes[n]=w
            if c:creators[n]=c
        return writes,creators
    old_writers,old_creators=scan(before);writers,creators=scan(after)
    need(writers==old_writers and creators==old_creators,'all allocation selectors and row updates remain identical')
    expected={'alloc':{16,24,32,40,48},'dtype_original_weak_create':{48},'dview_trim_preserve':{24,32},
              'so_slot_new':{0,8},'so_storage_release':{16,32,40,48,56},'so_storage_retain':{40},'so_weak_storage_release':{48}}
    actual={n:{int(x)for r in rows for x in r['possible_storage_offsets']}for n,rows in writers.items()}
    need(actual==expected,'complete ordinary Storage row-update census')
    storage_creators=[{'function':n,**r}for n,rows in creators.items()for r in rows if 2 in r['table_ids']]
    need(len(storage_creators)==1 and storage_creators[0]['function']=='alloc'and storage_creators[0]['table_ids']==[2],
         'all actual Storage allocation reaches the one initialized allocator')
    allocator=after['alloc']
    need(b'v83:u64 = call(v44,v81,v45,v82) {"function":"memory_fill"}'in allocator and
         b'v82:u64 = const() {"value":0}'in allocator,'original requested Storage bytes are zero-initialized')
    copier=after['publicstorage_copy_v1'];calls=re.findall(rb'"function":"(\w+)"',copier)
    allowed={b'so_state_header',b'dptr',b'getw',b'so_tensor_live',b'so_uget',b'so_storage_live',b'so_align16',
             b'rankn_response_space',b'typed_load',b'typed_store',b'terror'}
    need(set(calls)==allowed and calls.count(b'typed_load')==1 and calls.count(b'typed_store')==1,
         'only validated Tensor Storage reads and bounded response writes in the new copier')
    return {'status':'PASS_COMPLETE_STORAGE_SOURCE_AUDIT_ONLY','parent':pin(parent),'source':pin(current),
            'complete_function_count':len(after),'unchanged_context':{n:pin(b)for n,b in context.items()},
            'storage_row_writers':writers,'all_table_creators':creators,'storage_creators':storage_creators,
            'all_original_allocation_and_lifetime_bodies_unchanged':True,'allocation_requested_bytes_initialized':True,
            'allocator_padding_exported':False,'new_copy_callees':sorted(x.decode()for x in set(calls)),
            'scope':'Source census and complete frozen body checks; no runtime state or memory capture.',
            'native_executed':False,'Torch_executed':False,'original14_qualified':False,'Owner_capture_executed':False}
