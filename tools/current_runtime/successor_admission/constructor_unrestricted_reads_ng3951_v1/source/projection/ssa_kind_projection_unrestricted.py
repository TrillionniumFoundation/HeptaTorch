"""Conservative SSA call-argument projection; unresolved branches take both paths.

This proves designated kind arguments without narrowing descriptor-field reads.
Every such read retains all unsigned64 values. Memory separation and full owner
induction remain separate obligations for the command lookup theorem.
All states must terminate in the fixed-point worklist before a result is valid.
"""
import collections,json,re
from _heptatorch_original_command_v1_common import need,sha
MAX=(1<<64)-1;MOD=1<<64
U=('u',);Q=('q',);TRUE=('t',True);FALSE=('t',False)
def norm(rows):
 out=[]
 for lo,hi in sorted(rows):
  if lo>hi:continue
  need(0<=lo<=hi<=MAX,'unsigned interval')
  if out and lo<=out[-1][1]+1:out[-1]=(out[-1][0],max(out[-1][1],hi))
  else:out.append((lo,hi))
 return tuple(out)
ALL=((0,MAX),);NONSCAN=((0,63319),(63322,MAX))
def intersect(a,b):return norm((max(x,u),min(y,v))for x,y in a for u,v in b if max(x,u)<=min(y,v))
def contains(rows,n):return any(lo<=n<=hi for lo,hi in rows)
def union_value(values):
 vals=[]
 for v in values:vals.extend(v[1]if v[0]=='union'else(v,))
 vals=tuple(sorted(set(vals),key=repr))
 return vals[0]if len(vals)==1 else U if len(vals)>8 or U in vals else('union',vals)
def modulo_interval(lo,hi):
 if hi-lo>=MAX:return ALL
 low,high=lo%MOD,hi%MOD
 return ((low,high),)if lo//MOD==hi//MOD else norm(((0,high),(low,MAX)))
def values(v,domain):
 if v[0]=='n':return ((v[1],v[1]),)
 if v[0]=='range':return v[1]
 if v[0]=='k':
  _,a,b=v
  return norm(pair for lo,hi in domain for pair in modulo_interval(min(a*lo+b,a*hi+b),max(a*lo+b,a*hi+b)))
 if v[0]=='union':return norm(pair for x in v[1]for pair in values(x,domain))
 return ALL
def arithmetic(op,left,right,literals):
 if left[0]=='n'and right[0]=='n':
  x,y=left[1],right[1]
  if op=='int.add.wrap':n=(x+y)&MAX
  elif op=='int.sub.wrap':n=(x-y)&MAX
  elif op=='int.mul.wrap':n=(x*y)&MAX
  elif op=='bit.and':n=x&y
  elif op=='bit.or':n=x|y
  elif op=='int.shl.checked':
   if y>=64 or x<<y>MAX:return U
   n=x<<y
  elif op=='int.shr.checked':
   if y>=64:return U
   n=x>>y
  elif op=='int.div.checked':
   if y==0:return U
   n=x//y
  elif op=='int.rem.checked':
   if y==0:return U
   n=x%y
  else:return U
  return ('n',n)if n in literals else U
 if op=='int.add.wrap':
  if left[0]=='n':left,right=right,left
  if right[0]=='n'and left[0]=='addr':return ('addr',(left[1]+right[1])&MAX)
  if right[0]=='n'and left[0]=='k':return ('k',left[1],left[2]+right[1])
 if left[0]=='k'and right[0]=='n':
  if op=='int.sub.wrap':return ('k',left[1],left[2]-right[1])
  if op=='int.mul.wrap':return ('k',left[1]*right[1],left[2]*right[1])
 if op=='int.mul.wrap'and left[0]=='n'and right[0]=='k':return arithmetic(op,right,left,literals)
 return U

def negate(op):return {'eq':'ne','ne':'eq','lt':'ge','ge':'lt','le':'gt','gt':'le'}[op]
def swap(op):return {'eq':'eq','ne':'ne','lt':'gt','gt':'lt','le':'ge','ge':'le'}[op]
def keep(op,n):
 if op=='eq':return ((n,n),)
 if op=='ne':return norm(((0,n-1),(n+1,MAX)))
 if op=='lt':return ()if n==0 else((0,n-1),)
 if op=='le':return ((0,n),)
 if op=='gt':return ()if n==MAX else((n+1,MAX),)
 if op=='ge':return ((n,MAX),)
 raise ValueError('comparison operation')
def compare_known(op,a,b):
 if not a or not b:return None
 lo,hi=a[0][0],a[-1][1];rlo,rhi=b[0][0],b[-1][1]
 if op=='eq':return False if not intersect(a,b)else True if lo==hi==rlo==rhi else None
 if op=='ne':
  x=compare_known('eq',a,b);return None if x is None else not x
 if op=='lt':return True if hi<rlo else False if lo>=rhi else None
 if op=='le':return True if hi<=rlo else False if lo>rhi else None
 if op=='gt':return compare_known('lt',b,a)
 if op=='ge':return compare_known('le',b,a)
 raise ValueError('unsigned comparison')
def split(condition,domain):
 if condition==TRUE:return domain,()
 if condition==FALSE:return (),domain
 if condition[0]=='and':
  yes,no=split(condition[1],domain);yy,yn=split(condition[2],yes);return yy,norm(no+yn)
 if condition[0]=='or':
  yes,no=split(condition[1],domain);ny,nn=split(condition[2],no);return norm(yes+ny),nn
 if condition[0]=='not':
  yes,no=split(condition[1],domain);return no,yes
 if condition[0]=='p':
  _,op,left,right=condition
  if left[0]=='error_after_integer_gate'and right==('n',0):
   good=intersect(domain,left[1])
   if op=='eq':return good,domain
   if op=='ne':return domain,good
  if right[0]=='error_after_integer_gate'and left==('n',0):return split(('p',swap(op),right,left),domain)
  known=compare_known(op,values(left,domain),values(right,domain))
  if known is not None:return (domain,())if known else((),domain)
  if left==('k',1,0)and right[0]=='n':return intersect(domain,keep(op,right[1])),intersect(domain,keep(negate(op),right[1]))
  if right==('k',1,0)and left[0]=='n':return split(('p',swap(op),right,left),domain)
 return domain,domain

def prove_calls(bodies,G,root,parameter,contracts,*,domain=ALL,state_limit=12000,integer_error=None):
 name,entry,blocks=G.parse(bodies[root]);need(name==root,'complete actual constructor function')
 types={}
 for variable,declared in re.findall(rb'([A-Za-z_][A-Za-z0-9_]*):([A-Za-z0-9_]+)',bodies[root]):
  variable,declared=variable.decode(),declared.decode()
  need(variable not in types or types[variable]==declared,'consistent complete SSA variable types');types[variable]=declared
 need(parameter==-1 or 0<=parameter<len(blocks[entry][0])and types[blocks[entry][0][parameter]]=='u64','only an actual unsigned entry word may be projected')
 if integer_error is not None:
  need(integer_error['status']=='PASS_INTEGER_BAD_OPERATION_FORCES_NONZERO_ERROR'and integer_error['cases']==64 and integer_error['actual_integer_result_dtype_sha256']==sha(bodies['integer_result_dtype'])and integer_error['actual_terror_sha256']==sha(bodies['terror']),'complete separately executed integer-error postcondition')
 literals={int(x)for x in re.findall(rb'\{"value":([0-9]+)\}',bodies[root])}
 literals.update((0,1));need(all(0<=x<=MAX for x in literals),'unsigned source literals')
 args=tuple(('k',1,0)if i==parameter else U for i in range(len(blocks[entry][0])))
 queue=collections.deque([(entry,args,norm(domain))]);seen={};states=[];sinks=[];failures=[];induction=[];unrestricted=[];omitted=[];steps=0
 while queue:
  block,incoming,current=queue.popleft()
  if not current:continue
  key=(block,incoming);old=seen.get(key,());combined=norm(old+current)
  if combined==old:continue
  seen[key]=combined;current=combined;need(len(states)<state_limit,'projection state bound reached; no proof')
  params,lines=blocks[block];need(len(params)==len(incoming),'complete block arity');env=dict(zip(params,incoming));state_row=dict(block=block,parameters=repr(incoming),input_domain=list(current));states.append(state_row);pending_error=None
  for position,line in enumerate(lines):
   steps+=1;need(steps<=4000000,'projection instruction bound reached; no proof')
   ret=re.fullmatch(r'  ret\(([A-Za-z_][A-Za-z0-9_]*)\)\n',line)
   if ret:need(position==len(lines)-1,'complete return');break
   edge=G.EDGE.fullmatch(line)
   if edge:
    need(position==len(lines)-1,'complete edge')
    if edge[1]:branches=((edge[1],edge[2],current),)
    else:
     yes,no=split(env[edge[3]],current);branches=((edge[4],edge[5],yes),(edge[6],edge[7],no))
    for target,spelling,part in branches:
     if part:queue.append((target,tuple(env[x]for x in spelling.split(',')if x),part))
    break
   m=G.ASSIGN.fullmatch(line)
   if m is None:
    need(re.fullmatch(r'  _ = buffer.store\([^\n]+\)\n',line)is not None,'every actual SSA instruction parsed')
    pending_error=None;omitted.append(dict(block=block,instruction=line,scope='memory-write behavior outside call-argument theorem'));continue
   target,kind,op=m[1],m[2],m[3];spelling=tuple(x for x in m[4].split(',')if x);av=tuple(env[x]for x in spelling);extra=json.loads(m[5])if m[5]else{}
   value=Q if kind=='bool'else U
   if op=='const':
    literal=extra['value'];value=('t',literal)if type(literal)is bool else('n',literal)if type(literal)is int and 0<=literal<=MAX else U
   elif op=='call':
    callee=extra['function'];prior_error=pending_error;pending_error=None
    contract=contracts.get(callee)
    selected=contract is not None
    if isinstance(contract,dict)and'descriptor_offset'in contract:selected=selected and len(av)>1 and av[1]==('addr',contract['descriptor_offset'])
    if selected:
     index=contract['argument']if isinstance(contract,dict)else contract;need(index<len(av),'kind argument arity');extent=values(av[index],current)
     row=dict(block=block,instruction=line,callee=callee,argument=index,projected_value=repr(av[index]),input_domain=list(current),argument_domain=list(extent));sinks.append(row)
     allowed=norm(contract.get('allowed',NONSCAN))if isinstance(contract,dict)else NONSCAN
     row['required_domain']=list(allowed)
     if intersect(extent,allowed)!=extent:failures.append(row)
    if callee=='dptr':value=('addr',0)
    elif callee=='getw'and len(av)==2 and av[1]==('addr',40):
     value=('range',ALL);unrestricted.append(dict(block=block,instruction=line,domain=list(ALL),premise='None: this read retains the complete unsigned64 value domain.'))
    if integer_error is not None and callee=='integer_result_dtype':
     need(len(av)==4,'whole integer dtype gate arguments');pending_error=(spelling[0],av[1],line)
    elif integer_error is not None and callee=='getw'and prior_error is not None and spelling[0]==prior_error[0]and av[1]==('n',0):
     operation=prior_error[1];good=((1,7),)
     if operation==('k',1,0):value=('error_after_integer_gate',good)
     elif not intersect(values(operation,current),good):value=('range',((1,MAX),))
     state_row.setdefault('integer_error_postconditions',[]).append(dict(gate=prior_error[2],read=line,nonzero_error_outside=[1,7],source_sha256=integer_error['actual_integer_result_dtype_sha256']))
   elif op.startswith('compare.')and op[8:]in('eq','ne','lt','le','gt','ge'):
    if not all(types[x]in('u8','u16','u32','u64','bool')for x in spelling):value=Q
    elif spelling[0]==spelling[1]:value=TRUE if op[8:]in('eq','le','ge')else FALSE
    else:value=('p',op[8:],*av)
   elif op in('bool.and','bool.or'):value=(op[5:],*av)
   elif op=='bool.not':value=('not',av[0])
   elif op=='select':
    yes,no=split(av[0],current);value=union_value(([av[1]]if yes else[])+([av[2]]if no else[]))
   elif op=='int.cast':
    if kind=='u64'and types[spelling[0]]in('u8','u16','u32','u64'):value=av[0]
    elif re.fullmatch(r'u(8|16|32)',kind):value=('range',((0,(1<<int(kind[1:]))-1),))
   elif len(av)==2 and kind=='u64'and all(types[x]=='u64'for x in spelling)and op in('int.add.wrap','int.sub.wrap','int.mul.wrap','bit.and','bit.or','int.shl.checked','int.shr.checked','int.div.checked','int.rem.checked'):value=arithmetic(op,*av,literals)
   # Other numeric results remain completely arbitrary. This cannot remove a
   # possible call or make an unsafe kind safe. Their memory effects are not
   # claimed by this projection theorem.
   # The relational error fact survives only explicit pure operations and
   # reads. Unrecognized operations are arbitrary for value projection and
   # invalidate the effect fact; they cannot be presumed to preserve memory.
   pure={'const','select','int.cast','buffer.load','bool.and','bool.or','bool.not','compare.eq','compare.ne','compare.lt','compare.le','compare.gt','compare.ge','int.add.wrap','int.sub.wrap','int.mul.wrap','bit.and','bit.or','int.shl.checked','int.shr.checked','int.div.checked','int.rem.checked'}
   if op!='call'and op not in pure:pending_error=None
   env[target]=value
  else:raise ValueError('missing block terminator')
 return dict(status='PASS_ALL_PROJECTED_CALL_ARGUMENTS_EXCLUDE_SCAN'if not failures else'HOLD_UNBOUNDED_OR_SCAN_KIND_ARGUMENT',root=root,actual_sha256=sha(bodies[root]),parameter=parameter,input_domain=list(domain),contracts=contracts,states=len(states),instructions=steps,sink_observations=sinks,failures=failures,state_evidence=states,descriptor_kind_induction_reads=induction,unrestricted_descriptor_reads=unrestricted,unproved_memory_writes=omitted,queue_exhausted=True,native_executed=False)
