import ast, hashlib, json, re
from pathlib import Path
HERE=Path(__file__).resolve().parent
FUNCTION=re.compile(r'^fn (\w+)\([^\n]*\n[\s\S]*?^end\n',re.M)
def pin(text):
 b=text.encode();return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest(),git_blob_sha1=hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest())
def funcs(t):
 a=list(FUNCTION.finditer(t));d={m[1]:m[0]for m in a};assert len(a)==len(d);return d
def commands(fs):return{n:b for n,b in fs.items()if 'command' in n}
def rename(t,n):return t.replace('fn command(', 'fn '+n+'(',1)
def main():
 evidence=json.loads((HERE/'main-route-all-originals.json').read_bytes())
 assert evidence['main']=='d6c2eb25df7d05956ed127cee01b6a3c83f56da2'
 sources={}
 for p,r in evidence['original_sdks'].items():
  assert r['status']=='fulfilled'and not r['value'].get('isError')
  s=r['value']['structuredContent'];assert pin(s['content'])['git_blob_sha1']==s['sha'];sources[p]=s['content']
 prefix='tools/current_runtime/'
 def source(p):return sources[prefix+p]
 def literal(p,n):
  t=ast.parse(source(p));a=next(a for a in t.body if isinstance(a,ast.Assign)and isinstance(a.targets[0],ast.Name)and a.targets[0].id==n)
  v=ast.literal_eval(a.value);return v.decode()if isinstance(v,bytes)else v
 base=(HERE/'frozen2019.hepta').read_text()
 p2077=Path('/workspace/scratch/96be4b2d4f31/scope_audit_218_v300/add-layout2077-v1/generated/aggregate.hepta').read_text()
 assert pin(base)['sha256']=='0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6'
 assert pin(p2077)['sha256']=='faa0fb25d0625c6fd839c2a434516bc1d6817e942b6d0a8a3e6eb138340d98c8'
 f2019,f2077=funcs(base),funcs(p2077);assert len(f2019)==2019 and len(f2077)==2077
 basec=commands(f2019)
 c2077=commands(f2077)
 assert set(basec)<=set(c2077)
 assert [n for n in basec if basec[n]!=c2077[n]]==['command']
 leaf=literal('typed_backward_leaf_v1/compose.py','DISPATCH')
 chain=literal('typed_backward_chain_v1/compose.py','DISPATCH')
 c2071=dict(basec)
 for p in ('typed_backward_leaf_v1/kernels.hepta','typed_backward_chain_v1/kernels.hepta'):
  d=commands(funcs(source(p)));assert not(set(d)&set(c2071));c2071.update(d)
 c2071['tb220_previous_command']=rename(basec['command'],'tb220_previous_command')
 c2071['tb221_previous_command']=rename(leaf,'tb221_previous_command')
 c2071['command']=chain
 ieee=source('typed_backward_ieee_v1/compose.py')
 assert literal('typed_backward_ieee_v1/compose.py','CALLERS')==('tb220_backward','tb221_backward')
 assert 'changed[name] = calls(old, MAPPING)'in ieee and 'set(CALLERS)'in ieee
 main=dict(basec)
 for group in(c2071,c2077):
  for n,b in group.items():
   if n not in basec:
    assert n not in main;main[n]=b
 for label,group in(('2019',basec),('2071',c2071),('2077',c2077)):
  main['ua'+label+'_command']=rename(group['command'],'ua'+label+'_command')
 gateways=funcs(source('unified_autograd_v1/gateways.hepta'))
 main['command']=gateways['command']
 family={n:b for n,b in gateways.items()if n in('ua_family','ua_frame_family','entry')}
 assert 'set(generated) == replaced | {"ua_family", "ua_frame_family"}'in source('unified_autograd_v1/compose.py')
 expand=literal('rankn_expand_v1/compose.py','DISPATCH')
 main['rankn_expand225_previous_command']=rename(main['command'],'rankn_expand225_previous_command')
 main.update(commands(funcs(source('rankn_expand_v1/kernels.hepta'))))
 main['rankn_repeat226_previous_command']=rename(expand,'rankn_repeat226_previous_command')
 main.update(commands(funcs(source('rankn_repeat_v1/operation.hepta'))))
 main['command']=source('rankn_repeat_v1/command.hepta')
 assert 'additions[FALLBACK] = rename(parent["command"], "command", FALLBACK)'in source('layout_autograd_v1/compose.py')
 main['rankn_unfold227_previous_command']=rename(main['command'],'rankn_unfold227_previous_command')
 main.update(commands(funcs(source('rankn_unfold_v1/kernels.hepta'))))
 main['command']=literal('rankn_unfold_v1/compose.py','DISPATCH')
 assert 'run("unfold2191", CURRENT / "rankn_unfold_v1/compose.py"'in source('unified_autograd_v1/build.py')
 assert re.search(r'const\(\) \{"value":227\}',main['command'])
 assert 'rankn_unfold227_command'in main['command']
 assert not any(re.search(r'\{"value"\s*:\s*228\}',b)for b in [*main.values(),*family.values()])
 parent=json.loads((HERE/'parent_functions.json').read_bytes())
 occurrences=[n for n,b in parent.items()if '{"value":228}'in b]
 assert not any('command'in n for n in occurrences)
 report=dict(schema='heptatorch.saved-adleaf.current-main-route-census.v1',status='PASS_EXPLICIT_CURRENT_MAIN_ROUTE_RECONSTRUCTION_ONLY',
  main=evidence['main'],complete_fixed2019=pin(base),complete_fixed2077=pin(p2077),
  full_source_inputs={p:pin(t)for p,t in sources.items()},
  complete_command_routing_population={n:dict(**pin(b),text=b)for n,b in main.items()},
  family_classification_population={n:dict(**pin(b),text=b)for n,b in family.items()},
  rejected_old_wire=227,conflict='main outer command selects rankn_unfold227_command',selected_new_wire=228,
  complete_parent228_literal_occurrences=occurrences,main228_command_occurrences=[],
  source_construction_only=True,full_main_aggregate_not_compiled_or_executed=True,
  scope='complete command/family routing set reconstructed from exact full2019/full2077 and frozen current-main constructors; non-command2191 bodies are not regenerated by this census')
 out=HERE/'main-route-census.json';assert not out.exists();out.write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps(dict(status=report['status'],main=report['main'],commands=len(main),family=len(family),old_wire_conflicts=True,new_wire=228,parent_literal_occurrences=occurrences,report=pin(out.read_text()))))
if __name__=='__main__':main()
