"""Independent verifier for four local, typed HIA compression rules.
This module never imports the transformer and does not execute HIA or native code.
Literal attributes remain original text; json integer parsing uses Python integers.
"""
import re
import json
IDENT=r'[A-Za-z_][A-Za-z_0-9]*'
INTS=frozenset(('u8','u16','u32','u64','usize','i8','i16','i32','i64','isize'))
PLAIN=INTS|{'bool','f32','f64'}
ORDER=('integer_pure_cse','unused_scalar_constants','integer_constant_return_sharing','unused_nonentry_scalar_parameters')
def need(test,why):
 if not test:raise ValueError(why)
def named(raw):
 if not raw:return ()
 result=tuple(tuple(x.split(':')) for x in raw.split(','))
 need(all(len(x)==2 and re.fullmatch(IDENT,x[0]) and re.fullmatch(IDENT,x[1]) for x in result),'typed names')
 need(len({x[0] for x in result})==len(result),'duplicate name')
 return result
def values(raw):
 if not raw:return ()
 result=tuple(raw.split(','))
 need(all(re.fullmatch(IDENT,x) for x in result),'value names')
 return result
def decode(text):
 need(type(text) is str and text.endswith('end\n'),'function text')
 lines=text.splitlines(keepends=True)
 header=lines[0]
 m=re.fullmatch(r'fn ('+IDENT+r')\((.*)\) -> \((.*)\) effects\((.*)\) entry\(('+IDENT+r')\)\n',header)
 need(m is not None,'function header')
 obj={'header':header,'function':m[1],'entry':m[5],'parameters':named(m[2]),
      'results':values(m[3]),'blocks':[]}
 for raw in lines[1:-1]:
  if raw.startswith('block '):
   bm=re.fullmatch(r'block ('+IDENT+r')\((.*)\)\n',raw)
   need(bm is not None,'block declaration')
   obj['blocks'].append({'label':bm[1],'parameters':named(bm[2]),'operations':[]})
   continue
  need(obj['blocks'] and raw.startswith('  '),'operation outside block')
  op=None
  if ' = ' in raw:
   lhs,tail=raw[2:-1].split(' = ',1)
   im=re.fullmatch(r'('+IDENT+r'(?:\.'+IDENT+r')*)\(([^()]*)\)( \{.*\})?',tail)
   need(im is not None,'instruction syntax')
   outputs=() if lhs=='_' else named(lhs[1:-1] if lhs.startswith('(') and lhs.endswith(')') else lhs)
   op={'tag':'instruction','declarations':outputs,'opcode':im[1],'operands':values(im[2]),
       'attributes':im[3] or '', 'text':raw}
  elif raw.startswith('  ret('):
   rm=re.fullmatch(r'  ret\(([^()]*)\)\n',raw)
   need(rm is not None,'return syntax')
   op={'tag':'return','operands':values(rm[1]),'text':raw}
  elif raw.startswith('  jump '):
   jm=re.fullmatch(r'  jump ('+IDENT+r')\(([^()]*)\)\n',raw)
   need(jm is not None,'jump syntax')
   op={'tag':'jump','targets':((jm[1],values(jm[2])),),'text':raw}
  else:
   bm=re.fullmatch(r'  branch ('+IDENT+r') ('+IDENT+r')\(([^()]*)\) ('+IDENT+r')\(([^()]*)\)\n',raw)
   need(bm is not None,'branch syntax')
   op={'tag':'branch','predicate':bm[1],
       'targets':((bm[2],values(bm[3])),(bm[4],values(bm[5]))),'text':raw}
  obj['blocks'][-1]['operations'].append(op)
 need(lines[-1]=='end\n','final end')
 bylabel={b['label']:b for b in obj['blocks']}
 need(len(bylabel)==len(obj['blocks']) and obj['entry'] in bylabel,'unique blocks and declared entry')
 need(tuple(t for n,t in obj['parameters'])==tuple(t for n,t in bylabel[obj['entry']]['parameters']),'entry ABI')
 for b in obj['blocks']:
  environment=dict(b['parameters'])
  need(b['operations'] and b['operations'][-1]['tag']!='instruction','block terminator')
  for position,op in enumerate(b['operations']):
   need(all(x in environment for x in reads(op)),'unbound SSA in '+obj['function']+'/'+b['label'])
   if op['tag']=='instruction':
    need(position<len(b['operations'])-1,'instruction after terminator')
    for name,dtype in op['declarations']:
     need(name not in environment,'SSA redefinition')
     environment[name]=dtype
   else:
    need(position==len(b['operations'])-1,'multiple terminators')
    if op['tag']=='return':
     need(tuple(environment[x] for x in op['operands'])==obj['results'],'return ABI')
    else:
     if op['tag']=='branch':need(environment[op['predicate']]=='bool','branch predicate type')
     for label,args in op['targets']:
      need(label in bylabel,'unknown block target')
      need(tuple(environment[x] for x in args)==tuple(t for n,t in bylabel[label]['parameters']),'edge parameter ABI')
 return obj
def reads(op):
 if op['tag'] in ('instruction','return'):return op['operands']
 return ((op['predicate'],) if op['tag']=='branch' else ())+tuple(x for label,args in op['targets'] for x in args)
def const_integer(op,allow_bool=True):
 if op['tag']!='instruction' or op['opcode']!='const' or op['operands'] or len(op['declarations'])!=1:return False
 dtype=op['declarations'][0][1]
 if dtype not in (INTS|{'bool'} if allow_bool else INTS):return False
 try:attrs=json.loads(op['attributes'])
 except (ValueError,TypeError):return False
 return isinstance(attrs,dict) and set(attrs)=={'value'} and type(attrs['value']) is (bool if dtype=='bool' else int)
def harmless(op,environment):
 if op['tag']!='instruction' or len(op['declarations'])!=1:return False
 code=op['opcode'];dtype=op['declarations'][0][1];args=op['operands']
 actual=tuple(environment[x] for x in args);attrs=op['attributes']
 if code=='const':return const_integer(op)
 if code in ('int.add.wrap','int.sub.wrap','int.mul.wrap','bit.and','bit.or','bit.xor'):
  return not attrs and dtype in INTS and actual==(dtype,dtype)
 if code=='bit.not':return not attrs and dtype in INTS and actual==(dtype,)
 if code in ('bool.and','bool.or','bool.xor'):
  return not attrs and dtype=='bool' and actual==('bool','bool')
 if code=='bool.not':return not attrs and dtype=='bool' and actual==('bool',)
 if code in ('compare.eq','compare.ne','compare.lt','compare.le','compare.gt','compare.ge'):
  return not attrs and dtype=='bool' and len(actual)==2 and actual[0]==actual[1] and actual[0] in INTS|{'bool'}
 if code=='select':
  return not attrs and dtype in INTS|{'bool'} and actual==('bool',dtype,dtype)
 if code=='int.cast':
  return attrs in (' {"mode":"wrap"}',' {"mode": "wrap"}') and dtype in INTS and len(actual)==1 and actual[0] in INTS
 return False
def same_structure(a,b,blocks=True):
 need(a['header']==b['header'],'function ABI/header changed')
 if blocks:need([x['label'] for x in a['blocks']]==[x['label'] for x in b['blocks']],'block order changed')
def symbolic(block,intern):
 def identity(key):
  if key not in intern:intern[key]=len(intern)
  return intern[key]
 environment=dict(block['parameters'])
 value={n:identity(('parameter',i,t)) for i,(n,t) in enumerate(block['parameters'])}
 events=[];states=[];terminal=None
 for op in block['operations']:
  tag=op['tag']
  if tag=='instruction':
   ins=(op['opcode'],tuple(t for n,t in op['declarations']),tuple(value[x] for x in op['operands']),op['attributes'])
   pure=harmless(op,environment)
   if pure:
    output=(identity(('pure',ins)),)
   else:
    position=len(events);events.append(ins)
    output=tuple(identity(('observed-result',position,i,t)) for i,(n,t) in enumerate(op['declarations']))
   states.append({'op':op,'pure':pure,'input':ins,'output':output})
   for (n,t),v in zip(op['declarations'],output):environment[n]=t;value[n]=v
  elif tag=='return':terminal=('return',tuple(value[x] for x in op['operands']))
  else:terminal=(tag,value[op['predicate']] if tag=='branch' else None,tuple((label,tuple(value[x] for x in args)) for label,args in op['targets']))
 return events,terminal,states
def verify_cse(a,b):
 same_structure(a,b);removed=0;op_counts={}
 for x,y in zip(a['blocks'],b['blocks']):
  need(x['parameters']==y['parameters'],'CSE block parameters')
  intern={};events0,term0,states0=symbolic(x,intern);events1,term1,states1=symbolic(y,intern)
  need(events0==events1,'ordered non-pure operations/calls changed')
  need(term0==term1,'CSE branch/return/edge operands changed')
  j=0;earlier={}
  for state in states0:
   op=state['op']
   if j<len(states1):
    new=states1[j]['op']
    matched=(op['declarations'],op['opcode'],op['attributes'])==(new['declarations'],new['opcode'],new['attributes'])
   else:matched=False
   if matched:
    need(state['input']==states1[j]['input'] and state['output']==states1[j]['output'],'changed kept instruction value')
    if state['pure']:earlier.setdefault(state['input'],op['declarations'][0][0])
    j+=1
   else:
    need(state['pure'] and state['input'] in earlier,'removed operation is not an earlier exact pure duplicate')
    removed+=1;op_counts[op['opcode']]=op_counts.get(op['opcode'],0)+1
  need(j==len(states1),'added or reordered CSE instruction')
 return {'removed_instructions':removed,'operations':op_counts,'ordered_effects_and_terminal_values_equal':True}
def verify_dead_constants(a,b):
 same_structure(a,b);removed=0
 for x,y in zip(a['blocks'],b['blocks']):
  need(x['parameters']==y['parameters'],'constant deletion parameters')
  used=set(v for op in x['operations'] for v in reads(op));j=0
  for op in x['operations']:
   if j<len(y['operations']) and op['text']==y['operations'][j]['text']:j+=1;continue
   need(op['tag']=='instruction' and op['opcode']=='const' and not op['operands'] and len(op['declarations'])==1,'deleted nonconstant')
   n,t=op['declarations'][0];need(t in PLAIN and n not in used,'deleted used/non-scalar constant')
   removed+=1
  need(j==len(y['operations']),'changed remaining constant-stage operation')
 return {'removed_instructions':removed,'all_remaining_instructions_and_edges_exact':True}
def constant_block_signature(block):
 ops=block['operations']
 if len(ops)<2 or ops[-1]['tag']!='return':return None
 parameters={n for n,t in block['parameters']}
 if parameters & set(v for op in ops for v in reads(op)):return None
 local={};sequence=[]
 for op in ops[:-1]:
  if not const_integer(op,allow_bool=False):return None
  n,t=op['declarations'][0];local[n]=len(sequence)
  sequence.append((t,op['opcode'],op['attributes']))
 if any(n not in local for n in ops[-1]['operands']):return None
 return tuple(t for n,t in block['parameters']),tuple(sequence),tuple(local[n] for n in ops[-1]['operands'])
def verify_return_sharing(a,b):
 same_structure(a,b,False)
 first={};alias={};removed_instructions=0
 for x in a['blocks']:
  if x['label']==a['entry']:continue
  signature=constant_block_signature(x)
  if signature is None:continue
  if signature not in first:first[signature]=x['label']
  else:alias[x['label']]=first[signature];removed_instructions+=len(x['operations'])-1
 expected=[x for x in a['blocks'] if x['label'] not in alias]
 need([x['label'] for x in expected]==[x['label'] for x in b['blocks']],'first-representative exact block projection')
 for x,y in zip(expected,b['blocks']):
  need(x['parameters']==y['parameters'],'shared block parameter types/order/names')
  need(len(x['operations'])==len(y['operations']),'shared surviving instructions')
  for old,new in zip(x['operations'],y['operations']):
   need(old['tag']==new['tag'],'changed terminator category')
   if old['tag'] in ('instruction','return'):need(old['text']==new['text'],'changed surviving return-block content')
   else:
    if old['tag']=='branch':need(old['predicate']==new['predicate'],'changed incoming condition')
    target=tuple((alias.get(label,label),args) for label,args in old['targets'])
    need(target==new['targets'],'changed incoming arguments or non-equivalent destination')
 return {'removed_blocks':len(alias),'removed_instructions':removed_instructions,'representatives':alias,
         'all_incoming_arguments_and_conditions_exact':True,'integer_const_return_only':True}
def verify_parameters(a,b):
 same_structure(a,b);projections={};removed=0;edge_removed=0
 for x,y in zip(a['blocks'],b['blocks']):
  previous=x['parameters'];current=y['parameters'];positions=[];start=0
  for item in current:
   need(item in previous[start:],'parameter not ordered subsequence')
   p=previous.index(item,start);positions.append(p);start=p+1
  keep=set(positions);discard=[(n,t) for i,(n,t) in enumerate(previous) if i not in keep]
  if discard:
   need(x['label']!=a['entry'] and all(t in PLAIN for n,t in discard),'entry or non-scalar parameter deletion')
   new_reads=set(v for op in y['operations'] for v in reads(op))
   need(not ({n for n,t in discard}&new_reads),'removed parameter still read')
  projections[x['label']]=positions;removed+=len(discard)
 for x,y in zip(a['blocks'],b['blocks']):
  need(len(x['operations'])==len(y['operations']),'parameter stage removed instruction')
  for old,new in zip(x['operations'],y['operations']):
   need(old['tag']==new['tag'],'parameter stage changed operation kind')
   if old['tag'] in ('instruction','return'):need(old['text']==new['text'],'parameter stage changed instruction or return')
   else:
    if old['tag']=='branch':need(old['predicate']==new['predicate'],'parameter stage changed condition')
    need(len(old['targets'])==len(new['targets']),'edge count')
    for (label,actual),(newlabel,newactual) in zip(old['targets'],new['targets']):
     need(label==newlabel,'parameter stage changed edge target')
     expected=tuple(actual[i] for i in projections[label])
     need(expected==newactual,'incoming argument projection')
     edge_removed+=len(actual)-len(newactual)
 for b0 in b['blocks']:
  if b0['label']==b['entry']:continue
  read=set(v for op in b0['operations'] for v in reads(op))
  need(all(t not in PLAIN or n in read for n,t in b0['parameters']),'non-fixed-point scalar parameter projection')
 return {'removed_parameters':removed,'removed_incoming_arguments':edge_removed,
         'all_instructions_calls_conditions_exact':True}
CHECKS={'integer_pure_cse':verify_cse,'unused_scalar_constants':verify_dead_constants,
        'integer_constant_return_sharing':verify_return_sharing,
        'unused_nonentry_scalar_parameters':verify_parameters}
def verify(before,after,stages):
 need(len(stages)==4 and tuple(x['rule'] for x in stages)==ORDER,'four fixed rule stages')
 current=before;facts={}
 for row in stages:
  need(row['whole_before']==current,'broken whole-function stage chain')
  a=decode(row['whole_before']);b=decode(row['whole_after'])
  facts[row['rule']]=CHECKS[row['rule']](a,b)
  current=row['whole_after']
 need(current==after,'stage endpoint differs from product')
 return facts
