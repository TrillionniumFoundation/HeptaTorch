#!/usr/bin/env python3
"""No execution: independently check every new/changed HIA block's SSA, call and branch types."""
from pathlib import Path
import ast,hashlib,json,re
P=Path(__file__).parent
raw=(P/'fixed-builder.py').read_bytes()
assert hashlib.sha256(raw).hexdigest()=='6515caba66bbe7fd7c69573f25a0161603ceb8bb4209c829118e07c85645fead'
nodes=[]
for n in ast.parse(raw).body:
 if isinstance(n,ast.FunctionDef)and n.name in {'require','signature','parse_source'}:nodes.append(n)
 elif isinstance(n,ast.Assign)and any(isinstance(t,ast.Name)and t.id in {'LIMITS','NAME','HEADER','CALL'}for t in n.targets):nodes.append(n)
env={'re':re};exec(compile(ast.Module(body=nodes,type_ignores=[]),'unchanged-parser','exec'),env)
candidate=(P/'inactive-v1/aggregate.hepta').read_bytes();parsed=env['parse_source'](candidate)
parsed['signatures']={n:tuple(tuple(t.decode('ascii')for t in group)for group in groups)for n,groups in parsed['signatures'].items()}
inverse=json.loads((P/'inactive-v1/whole-source-inverse.json').read_text())
chosen=inverse['added_functions']+list(inverse['modified_functions']);assert len(chosen)==21
params=lambda s:[] if not s else [tuple(x.split(':'))for x in s.split(',')]
def args(s):return [] if not s else s.split(',')
count=dict(functions=0,blocks=0,instructions=0,calls=0,edges=0)
for name in chosen:
 body=parsed['definitions'][name].decode();lines=body.splitlines()
 header=re.fullmatch(r'fn (\w+)\(([^\n]*)\) -> \(([^\n]*)\) effects\(([^\n]*)\) entry\((\w+)\)',lines[0]);assert header and header[1]==name
 blocks={};current=None
 for line in lines[1:-1]:
  m=re.fullmatch(r'block (\w+)\(([^\n]*)\)',line)
  if m:
   assert m[1] not in blocks;current=m[1];blocks[current]=[params(m[2]),[]]
  else:assert current is not None;blocks[current][1].append(line)
 assert tuple(t for _,t in blocks[header[5]][0])==parsed['signatures'][name][0]
 variables=set();terminators=0
 for block,(pp,ins) in blocks.items():
  types=dict(pp);assert len(types)==len(pp);assert not variables.intersection(types);variables.update(types)
  assert ins
  def operand(n):assert n in types,(name,block,n);return types[n]
  def edge(label,aa):
   assert label in blocks,(name,label)
   assert tuple(operand(x)for x in aa)==tuple(t for _,t in blocks[label][0]),(name,block,label)
   count['edges']+=1
  for line in ins[:-1]:
   m=re.fullmatch(r'  (\w+):(\w+) = ([A-Za-z_][A-Za-z_0-9.]*)\(([^\n]*)\)(?: (\{[^\n]*\}))?',line)
   assert m,(name,block,line)
   dest,typ,op,argstr,attrs=m.groups();aa=args(argstr);at=tuple(operand(x)for x in aa)
   assert dest not in variables,(name,dest);variables.add(dest)
   if op=='const':assert not aa and typ=='u64' and set(json.loads(attrs))=={'value'} and type(json.loads(attrs)['value'])is int and 0<=json.loads(attrs)['value']<2**64
   elif op=='call':
    attr=json.loads(attrs);assert set(attr)=={'function'} and attr['function']in parsed['signatures']
    ps,rs,_=parsed['signatures'][attr['function']];assert at==ps and rs==(typ,),(name,block,attr,at,ps,typ,rs);count['calls']+=1
   elif op.startswith('compare.'):
    assert op in {'compare.eq','compare.ne','compare.lt','compare.le','compare.gt','compare.ge'} and typ=='bool' and at==('u64','u64')
   elif op.startswith('int.')or op.startswith('bit.'):
    assert op in {'int.add.wrap','int.sub.wrap','int.mul.wrap','int.div.checked','int.shl.checked','int.shr.checked','bit.and','bit.or','bit.xor'} and typ=='u64' and at==('u64','u64')
   elif op.startswith('bool.'):assert op in {'bool.or','bool.and'} and typ=='bool' and at==('bool','bool')
   elif op=='select':assert typ=='u64' and at==('bool','u64','u64')
   else:raise AssertionError((name,block,op))
   types[dest]=typ;count['instructions']+=1
  terminal=ins[-1]
  m=re.fullmatch(r'  branch (\w+) (\w+)\(([^\n]*)\) (\w+)\(([^\n]*)\)',terminal)
  if m:assert operand(m[1])=='bool';edge(m[2],args(m[3]));edge(m[4],args(m[5]))
  else:
   m=re.fullmatch(r'  jump (\w+)\(([^\n]*)\)',terminal)
   if m:edge(m[1],args(m[2]))
   else:
    m=re.fullmatch(r'  ret\(([^\n]*)\)',terminal);assert m,(name,block,terminal)
    assert tuple(operand(x)for x in args(m[1]))==parsed['signatures'][name][1]
  terminators+=1
 assert terminators==len(blocks);count['blocks']+=len(blocks);count['functions']+=1
report=dict(status='PASS_STATIC_SSA_CALL_BRANCH_TYPE_CHECKS_ONLY',candidate_bytes=len(candidate),candidate_sha256=hashlib.sha256(candidate).hexdigest(),checked=count,original_parser_unchanged=True,HIA_interpreted=False,compiler_executed=False,native_executed=False,Torch_executed=False)
out=P/'inactive-v1/local-static-type-report.json';assert not out.exists();out.write_text(json.dumps(report,sort_keys=True,indent=2)+'\n');print(json.dumps(report,sort_keys=True))
