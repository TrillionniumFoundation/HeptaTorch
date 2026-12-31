"""Correct v7 pre-entry bounds and complete failed-attempt transient recovery.

This is an isolated source derivation. It does not grant a native qualification.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re

OLD = {'bytes':33665,'sha256':'aef7886b217914c5da61fa27d50a5ab7414b198b3a103a51cd453c4f5b31585a'}
RUNTIME = {'bytes':15697409,'sha256':'38eeb5ad2ae2a38e942e52687a5caaee75e911f4b69321bc1a0e6baa2ca3a0e6'}

def need(v,m):
    if not v: raise AssertionError(m)

def pin(b):
    return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}

def enc(v):
    return (json.dumps(v,sort_keys=True,indent=2,allow_nan=False)+'\n').encode()

def functions(raw):
    return {m[1]:m[0] for m in re.finditer(r'^fn (\w+)\([^\n]*\nblock [\s\S]*?^end\n',raw.decode(),re.M)}

def unique_ssa(text,prefix):
    result=[]; names={}; block=''
    for line in text.splitlines(keepends=True):
        m=re.match(r'block (\w+)\(([^)]*)\)',line)
        if m:
            block=m[1]
            names={n:prefix+'_'+block+'__'+n for n in re.findall(r'(\w+):',m[2])}
            if block=='start':
                result[0]=re.sub(r'\b\w+\b(?!\()',lambda x:names.get(x[0],x[0]),result[0])
        if line.startswith('  ') and ' = ' in line:
            for n in re.findall(r'(\w+):',line.split(' = ',1)[0]):names[n]=prefix+'_'+block+'__'+n
        code,sep,meta=line.partition(' {')
        code=re.sub(r'\b\w+\b(?!\()',lambda x:names.get(x[0],x[0]),code)
        result.append(code+sep+meta)
    result=''.join(result)
    declared=re.findall(r'(\w+):\w+',result.split('\n',1)[1])
    need(len(declared)==len(set(declared)),'complete function SSA declarations unique')
    targets=set(re.findall(r'^block (\w+)\(',result,re.M))
    for line in result.splitlines():
        if line.strip().startswith(('branch ','jump ')):
            need(all(t in targets for t in re.findall(r'(\w+)\(',line)),'complete CFG destinations')
    return result

JOURNAL = '''fn owner_inspect_journal_transfer(s:mutbuf,o:mutbuf,r:mutbuf,b:mutbuf,limit:u64,restore:bool) -> (u64) effects(read,write,trap) entry(start)
block start(s:mutbuf,o:mutbuf,r:mutbuf,b:mutbuf,limit:u64,restore:bool)
  zero:u64 = const() {"value":0}
  jump header_loop(s,o,r,b,limit,restore,zero)
block header_loop(s:mutbuf,o:mutbuf,r:mutbuf,b:mutbuf,limit:u64,restore:bool,i:u64)
  nine:u64 = const() {"value":9}
  more:bool = compare.lt(i,nine)
  branch more header_word(s,o,r,b,limit,restore,i) descriptor_start(s,o,r,b,limit,restore)
block header_word(s:mutbuf,o:mutbuf,r:mutbuf,b:mutbuf,limit:u64,restore:bool,i:u64)
  zero:u64 = const() {"value":0}
  one:u64 = const() {"value":1}
  two:u64 = const() {"value":2}
  three:u64 = const() {"value":3}
  four:u64 = const() {"value":4}
  five:u64 = const() {"value":5}
  six:u64 = const() {"value":6}
  seven:u64 = const() {"value":7}
  eight:u64 = const() {"value":8}
  at48:u64 = const() {"value":48}
  at56:u64 = const() {"value":56}
  at80:u64 = const() {"value":80}
  at96:u64 = const() {"value":96}
  at104:u64 = const() {"value":104}
  at4016:u64 = const() {"value":4016}
  at4088:u64 = const() {"value":4088}
  at8192:u64 = const() {"value":8192}
  is1:bool = compare.eq(i,one)
  is2:bool = compare.eq(i,two)
  is3:bool = compare.eq(i,three)
  is4:bool = compare.eq(i,four)
  is5:bool = compare.eq(i,five)
  is6:bool = compare.eq(i,six)
  is7:bool = compare.eq(i,seven)
  is8:bool = compare.eq(i,eight)
  a1:u64 = select(is1,at48,zero)
  a2:u64 = select(is2,at56,a1)
  a3:u64 = select(is3,at80,a2)
  a4:u64 = select(is4,at96,a3)
  a5:u64 = select(is5,at104,a4)
  a6:u64 = select(is6,at4016,a5)
  a7:u64 = select(is7,at4088,a6)
  at:u64 = select(is8,at8192,a7)
  offset:u64 = int.mul.wrap(i,eight)
  next:u64 = int.add.wrap(i,one)
  branch restore header_restore(s,o,r,b,limit,restore,next,at,offset) header_save(s,o,r,b,limit,restore,next,at,offset)
block header_restore(s:mutbuf,o:mutbuf,r:mutbuf,b:mutbuf,limit:u64,restore:bool,next:u64,at:u64,offset:u64)
  word:u64 = call(b,offset) {"function":"getw"}
  written:u64 = call(s,at,word) {"function":"putw"}
  jump header_loop(s,o,r,b,limit,restore,next)
block header_save(s:mutbuf,o:mutbuf,r:mutbuf,b:mutbuf,limit:u64,restore:bool,next:u64,at:u64,offset:u64)
  word:u64 = call(s,at) {"function":"getw"}
  written:u64 = call(b,offset,word) {"function":"putw"}
  jump header_loop(s,o,r,b,limit,restore,next)
block descriptor_start(s:mutbuf,o:mutbuf,r:mutbuf,b:mutbuf,limit:u64,restore:bool)
  one:u64 = const() {"value":1}
  jump descriptor_loop(s,o,r,b,limit,restore,one)
block descriptor_loop(s:mutbuf,o:mutbuf,r:mutbuf,b:mutbuf,limit:u64,restore:bool,i:u64)
  more:bool = compare.lt(i,limit)
  branch more descriptor_word(s,o,r,b,limit,restore,i) io_start(o,r,b,limit,restore)
block descriptor_word(s:mutbuf,o:mutbuf,r:mutbuf,b:mutbuf,limit:u64,restore:bool,i:u64)
  one:u64 = const() {"value":1}
  eight:u64 = const() {"value":8}
  head:u64 = const() {"value":72}
  requires:u64 = const() {"value":32}
  pointer:u64 = call(s,i) {"function":"dptr"}
  at:u64 = int.add.wrap(pointer,requires)
  index:u64 = int.sub.wrap(i,one)
  delta:u64 = int.mul.wrap(index,eight)
  offset:u64 = int.add.wrap(head,delta)
  next:u64 = int.add.wrap(i,one)
  branch restore descriptor_restore(s,o,r,b,limit,restore,next,at,offset) descriptor_save(s,o,r,b,limit,restore,next,at,offset)
block descriptor_restore(s:mutbuf,o:mutbuf,r:mutbuf,b:mutbuf,limit:u64,restore:bool,next:u64,at:u64,offset:u64)
  word:u64 = call(b,offset) {"function":"getw"}
  written:u64 = call(s,at,word) {"function":"putw"}
  jump descriptor_loop(s,o,r,b,limit,restore,next)
block descriptor_save(s:mutbuf,o:mutbuf,r:mutbuf,b:mutbuf,limit:u64,restore:bool,next:u64,at:u64,offset:u64)
  word:u64 = call(s,at) {"function":"getw"}
  written:u64 = call(b,offset,word) {"function":"putw"}
  jump descriptor_loop(s,o,r,b,limit,restore,next)
block io_start(o:mutbuf,r:mutbuf,b:mutbuf,limit:u64,restore:bool)
  one:u64 = const() {"value":1}
  eight:u64 = const() {"value":8}
  head:u64 = const() {"value":72}
  count:u64 = int.sub.wrap(limit,one)
  delta:u64 = int.mul.wrap(count,eight)
  base:u64 = int.add.wrap(head,delta)
  zero:u64 = const() {"value":0}
  jump io_loop(o,r,b,restore,base,zero)
block io_loop(o:mutbuf,r:mutbuf,b:mutbuf,restore:bool,base:u64,i:u64)
  words:u64 = const() {"value":640}
  more:bool = compare.lt(i,words)
  branch more io_word(o,r,b,restore,base,i) done()
block io_word(o:mutbuf,r:mutbuf,b:mutbuf,restore:bool,base:u64,i:u64)
  eight:u64 = const() {"value":8}
  one:u64 = const() {"value":1}
  delta:u64 = int.mul.wrap(i,eight)
  offset:u64 = int.add.wrap(base,delta)
  next:u64 = int.add.wrap(i,one)
  output:bool = compare.lt(i,eight)
  branch output io_output(o,r,b,restore,base,next,delta,offset) scratch_selected(o,r,b,restore,base,next,i,offset)
block scratch_selected(o:mutbuf,r:mutbuf,b:mutbuf,restore:bool,base:u64,next:u64,i:u64,offset:u64)
  eight:u64 = const() {"value":8}
  index:u64 = int.sub.wrap(i,eight)
  at:u64 = int.mul.wrap(index,eight)
  jump io_scratch(o,r,b,restore,base,next,at,offset)
block io_output(o:mutbuf,r:mutbuf,b:mutbuf,restore:bool,base:u64,next:u64,at:u64,offset:u64)
  branch restore io_output_restore(o,r,b,restore,base,next,at,offset) io_output_save(o,r,b,restore,base,next,at,offset)
block io_output_restore(o:mutbuf,r:mutbuf,b:mutbuf,restore:bool,base:u64,next:u64,at:u64,offset:u64)
  word:u64 = call(b,offset) {"function":"getw"}
  written:u64 = call(o,at,word) {"function":"putw"}
  jump io_loop(o,r,b,restore,base,next)
block io_output_save(o:mutbuf,r:mutbuf,b:mutbuf,restore:bool,base:u64,next:u64,at:u64,offset:u64)
  word:u64 = call(o,at) {"function":"getw"}
  written:u64 = call(b,offset,word) {"function":"putw"}
  jump io_loop(o,r,b,restore,base,next)
block io_scratch(o:mutbuf,r:mutbuf,b:mutbuf,restore:bool,base:u64,next:u64,at:u64,offset:u64)
  branch restore io_scratch_restore(o,r,b,restore,base,next,at,offset) io_scratch_save(o,r,b,restore,base,next,at,offset)
block io_scratch_restore(o:mutbuf,r:mutbuf,b:mutbuf,restore:bool,base:u64,next:u64,at:u64,offset:u64)
  word:u64 = call(b,offset) {"function":"getw"}
  written:u64 = call(r,at,word) {"function":"putw"}
  jump io_loop(o,r,b,restore,base,next)
block io_scratch_save(o:mutbuf,r:mutbuf,b:mutbuf,restore:bool,base:u64,next:u64,at:u64,offset:u64)
  word:u64 = call(r,at) {"function":"getw"}
  written:u64 = call(b,offset,word) {"function":"putw"}
  jump io_loop(o,r,b,restore,base,next)
block done()
  one:u64 = const() {"value":1}
  ret(one)
end
'''

def main():
    a=argparse.ArgumentParser();a.add_argument('--prior',required=True,type=Path);a.add_argument('--runtime',required=True,type=Path);a.add_argument('--output',required=True,type=Path);q=a.parse_args()
    need(not q.output.exists(),'fresh output')
    old=q.prior.read_bytes();runtime=q.runtime.read_bytes()
    need(pin(old)==OLD and pin(runtime)==RUNTIME,'complete original inputs')
    f=functions(old);rf=functions(runtime);need(len(rf)==4470,'complete runtime')
    # Work on the original, unrenamed function literal; emit unique SSA afterward.
    import ast
    generator=Path(__file__).with_name('PREPARE_READONLY_OWNER_QUERY.v7.py').read_text()
    fast=next(ast.literal_eval(n.value) for n in ast.parse(generator).body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=='FAST' for t in n.targets))
    edits=[]
    def change(before,after):
        nonlocal fast
        need(fast.count(before)==1,'unique exact helper edit')
        fast=fast.replace(before,after);edits.append({'before':before,'after':after})
    change('  branch enough identity(cs,co,cw,cr) fallback()\n', '''  branch enough owner_capacity(cs,co,cw,cr) fallback()
block owner_capacity(s:readbuf,o:mutbuf,w:mutbuf,r:mutbuf)
  size:usize = buffer.len(w)
  minimum:usize = const() {"value":272688}
  enough:bool = compare.ge(size,minimum)
  branch enough identity(s,o,w,r) fallback()
''')
    change('  branch valid allocate(ss,so,sw,sr,limit) fallback()\n', '''  branch valid work_capacity(ss,so,sw,sr,limit) fallback()
block work_capacity(s:readbuf,o:mutbuf,w:mutbuf,r:mutbuf,limit:u64)
  size:usize = buffer.len(r)
  exact:usize = const() {"value":5056}
  valid:bool = compare.eq(size,exact)
  branch valid pages_start(s,o,w,r,limit) fallback()
block pages_start(s:readbuf,o:mutbuf,w:mutbuf,r:mutbuf,limit:u64)
  one:u64 = const() {"value":1}
  eight:u64 = const() {"value":8}
  zero:u64 = const() {"value":0}
  last:u64 = int.sub.wrap(limit,one)
  last_page:u64 = int.shr.checked(last,eight)
  nonempty:u64 = int.add.wrap(last_page,one)
  any:bool = compare.gt(limit,one)
  pages:u64 = select(any,nonempty,zero)
  jump pages_loop(s,o,w,r,limit,pages,zero)
block pages_loop(s:readbuf,o:mutbuf,w:mutbuf,r:mutbuf,limit:u64,pages:u64,i:u64)
  more:bool = compare.lt(i,pages)
  branch more page_read(s,o,w,r,limit,pages,i) allocate(s,o,w,r,limit)
block page_read(s:readbuf,o:mutbuf,w:mutbuf,r:mutbuf,limit:u64,pages:u64,i:u64)
  table:u64 = const() {"value":4096}
  eight:u64 = const() {"value":8}
  delta:u64 = int.mul.wrap(i,eight)
  at:u64 = int.add.wrap(table,delta)
  pointer:u64 = call(w,at) {"function":"getw"}
  zero:u64 = const() {"value":0}
  present:bool = compare.ne(pointer,zero)
  branch present page_address(s,o,w,r,limit,pages,i,pointer) fallback()
block page_address(s:readbuf,o:mutbuf,w:mutbuf,r:mutbuf,limit:u64,pages:u64,i:u64,pointer:u64)
  base:u64 = call(w,pointer) {"function":"object_address"}
  length:usize = buffer.len(w)
  size:u64 = int.cast(length) {"mode":"wrap"}
  floor:u64 = const() {"value":139264}
  below:bool = compare.le(base,size)
  above:bool = compare.ge(base,floor)
  bounded:bool = bool.and(below,above)
  branch bounded page_extent(s,o,w,r,limit,pages,i,base,size) fallback()
block page_extent(s:readbuf,o:mutbuf,w:mutbuf,r:mutbuf,limit:u64,pages:u64,i:u64,base:u64,size:u64)
  remaining:u64 = int.sub.wrap(size,base)
  extent:u64 = const() {"value":172032}
  complete:bool = compare.le(extent,remaining)
  one:u64 = const() {"value":1}
  next:u64 = int.add.wrap(i,one)
  branch complete pages_loop(s,o,w,r,limit,pages,next) fallback()
''')
    change('  head:u64 = const() {"value":72}\n','  head:u64 = const() {"value":5192}\n')
    change('call(ew,journal,el,save) {"function":"owner_inspect_journal_transfer"}', 'call(ew,eo,er,journal,el,save) {"function":"owner_inspect_journal_transfer"}')
    change('restore(ew,el,ej)\nblock success', 'restore(ew,eo,er,el,ej)\nblock success')
    change('block restore(rw:mutbuf,rl:u64,rj:buffer)\n','block restore(rw:mutbuf,ro:mutbuf,rr:mutbuf,rl:u64,rj:buffer)\n')
    change('call(rw,rm,rl,restore) {"function":"owner_inspect_journal_transfer"}', 'call(rw,ro,rr,rm,rl,restore) {"function":"owner_inspect_journal_transfer"}')
    fast=unique_ssa(fast,'of8');journal=unique_ssa(JOURNAL,'oj8')
    text=old.decode();steps=[]
    def whole(before,after):
        nonlocal text
        need(text.count(before)==1,'unique full source change')
        steps.append({'before':before,'after':after});text=text.replace(before,after)
    whole(f['owner_inspect_journal_transfer'],journal)
    whole(f['owner_inspect_fast_query'],fast)
    declaration=re.sub(r'entry\([^)]*\)$','external()',rf['object_address'].splitlines()[0])+'\n'
    anchor='fn make_trial('
    whole(anchor,declaration+anchor)
    after=text.encode();af=functions(after)
    need(set(af)==set(f),'same original plus two helpers')
    need(all(af[n]==f[n] for n in f if n not in {'owner_inspect_journal_transfer','owner_inspect_fast_query'}),'step_impl and every original owner callable unchanged from v7')
    imports=set(re.findall(r'^fn (\w+)\([^\n]* external\(\)',text,re.M))
    calls=re.findall(r'"function":"(\w+)"',text)
    oldimports=set(re.findall(r'^fn (\w+)\([^\n]* external\(\)',old.decode(),re.M))
    oldcalls=re.findall(r'"function":"(\w+)"',old.decode())
    prior_external=sum(n in oldimports for n in oldcalls);external=sum(n in imports for n in calls)
    need(prior_external==56,'exact v7 imported calls')
    relation={'schema':'heptatorch.query-journal.v8.complete-source-relation.v1','before':{**pin(old),'whole_utf8':old.decode()},'after':{**pin(after),'whole_utf8':text},'whole_edits':steps,'unrenamed_fast_edits':edits,'original_entry':pin(rf['entry'].encode()),'unchanged_original_runtime':RUNTIME,'status':'SOURCE_PREPARED_NATIVE_UNBOUND'}
    reverse=text
    for x in reversed(steps):need(reverse.count(x['after'])==1,'unique full inverse');reverse=reverse.replace(x['after'],x['before'])
    need(reverse.encode()==old,'all full source inverses restore v7')
    q.output.mkdir();(q.output/'owners.hepta').write_bytes(after);(q.output/'COMPLETE_SOURCE_RELATION.json').write_bytes(enc(relation))
    report={'schema':'heptatorch.query-journal.v8.preparation.v1','status':'PREPARED','owners':pin(after),'runtime':RUNTIME,'original_step_impl_unchanged_from_v7':True,'private_helpers':2,'prior_owners_external_calls':prior_external,'owners_external_calls':external,'complete64_external_calls':26562+external-34,'original_main_functions':4470,'journal_bytes_at_limit65536':5192+8*65535,'work_bytes_exact':5056,'reply_write_domain_bytes':64,'empty_or_unbounded_page_fallback_before_entry':True,'full_native_or_original3043_qualification':None,'complete_source_relation':pin(enc(relation))}
    (q.output/'REPORT.json').write_bytes(enc(report));need(q.prior.read_bytes()==old and q.runtime.read_bytes()==runtime,'whole input final reads');print(json.dumps(report,sort_keys=True))

if __name__=='__main__':main()
