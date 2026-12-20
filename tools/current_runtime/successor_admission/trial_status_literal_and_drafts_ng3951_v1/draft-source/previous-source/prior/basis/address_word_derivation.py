"""Exact unsigned source equations; all physical owner premises stay explicit."""
import collections, dataclasses, json, re

U = 1 << 64
MAX = U - 1
H = 139264
T = 1 << 63
WIDTH = {"u8":8,"u16":16,"u32":32,"u64":64,"usize":64}
BUFFER = {"buffer","readbuf","mutbuf"}
ID = r"[A-Za-z_][A-Za-z0-9_]*"
HEADER = re.compile(r"fn ("+ID+r")\(([^\n]*)\) -> \(u64\) effects\(([^\n]*)\) entry\(("+ID+r")\)\n")
BLOCK = re.compile(r"block ("+ID+r")\(([^\n]*)\)\n")
ASSIGN = re.compile(r"  ("+ID+r":[A-Za-z0-9_]+|_) = ([A-Za-z0-9_.]+)\(([^\n]*)\)(?: (\{[^\n]*\}))?\n")
JUMP = re.compile(r"  jump ("+ID+r")\(([^\n]*)\)\n")
BRANCH = re.compile(r"  branch ("+ID+r") ("+ID+r")\(([^\n]*)\) ("+ID+r")\(([^\n]*)\)\n")
RET = re.compile(r"  ret\(("+ID+r")\)\n")

def need(ok,message):
    if not ok: raise ValueError(message)

def words(text): return text.split(",") if text else []

def parameters(text):
    result=[tuple(item.split(":")) for item in words(text)]
    need(all(len(item)==2 for item in result),"complete typed parameter")
    return result

@dataclasses.dataclass(frozen=True)
class V:
    tp:str
    term:tuple
    lo:int=0
    hi:int=MAX

def constant(value,tp="u64"):
    if tp=="bool": need(type(value)is bool,"Boolean literal type")
    else: need(tp in WIDTH and type(value)is int and 0<=value<1<<WIDTH[tp],"unsigned literal width")
    return V(tp,("const",value),int(value),int(value))

def variable(name,tp="u64"):
    return V(tp,("var",name),0,(1<<WIDTH[tp])-1 if tp in WIDTH else 0)

def is_constant(v): return v.term[0]=="const"

def associative(op,values,neutral,bound):
    terms=[];accumulator=neutral
    for value in values:
        need(value.tp=="u64","u64-only arithmetic")
        parts=value.term[1] if value.term[0]==op else (value.term,)
        for part in parts:
            if part[0]=="const": accumulator=((accumulator+part[1])&MAX) if op=="add64" else accumulator|part[1]
            else: terms.append(part)
    if accumulator!=neutral or not terms: terms.append(("const",accumulator))
    terms.sort(key=repr)
    return V("u64",terms[0] if len(terms)==1 else (op,tuple(terms)),*bound)

def add(a,b):
    lo,hi=a.lo+b.lo,a.hi+b.hi
    return associative("add64",(a,b),0,(lo,hi) if hi<=MAX else (0,MAX))

def multiply(a,b):
    need(a.tp==b.tp=="u64","u64 multiply")
    if is_constant(a)and is_constant(b): return constant((a.term[1]*b.term[1])&MAX)
    if is_constant(a)and a.term[1]==0 or is_constant(b)and b.term[1]==0: return constant(0)
    if is_constant(a)and a.term[1]==1: return b
    if is_constant(b)and b.term[1]==1: return a
    lo,hi=a.lo*b.lo,a.hi*b.hi
    return V("u64",("mul64",tuple(sorted((a.term,b.term),key=repr))),*((lo,hi) if hi<=MAX else (0,MAX)))

def subtract(a,b):
    need(a.tp==b.tp=="u64","u64 subtraction")
    return add(a,constant((-b.term[1])&MAX)) if is_constant(b) else add(a,multiply(b,constant(MAX)))

def bit_and(a,b):
    need(a.tp==b.tp=="u64","u64 bitwise and")
    if is_constant(a)and is_constant(b): return constant(a.term[1]&b.term[1])
    if is_constant(a)and a.term[1]==0 or is_constant(b)and b.term[1]==0: return constant(0)
    return V("u64",("and64",tuple(sorted((a.term,b.term),key=repr))),0,min(a.hi,b.hi))

def bit_or(a,b): return associative("or64",(a,b),0,(0,MAX))

def shift(a,count,left=False):
    need(a.tp==count.tp=="u64" and is_constant(count),"concrete u64 shift count")
    n=count.term[1];need(0<=n<64,"defined checked shift count")
    if left: need(a.hi<<n<=MAX,"no invented overflowing checked shift success")
    if n==0:return a
    if is_constant(a):return constant(a.term[1]<<n if left else a.term[1]>>n)
    return V("u64",("shl64" if left else "shr64",a.term,n),a.lo<<n if left else a.lo>>n,a.hi<<n if left else a.hi>>n)

def cast(a,tp):
    need(a.tp in WIDTH and tp in WIDTH,"unsigned cast only; usize64 is an explicit premise")
    mask=(1<<WIDTH[tp])-1
    if is_constant(a):return constant(a.term[1]&mask,tp)
    if a.hi<=mask:return V(tp,a.term,a.lo,a.hi)
    return V(tp,("low_bits",WIDTH[tp],a.term),0,mask)

def compare(op,a,b):
    need(a.tp==b.tp and a.tp in set(WIDTH)|{"bool"},"same unsigned/Boolean comparison type")
    predicates={"eq":lambda x,y:x==y,"ne":lambda x,y:x!=y,"lt":lambda x,y:x<y,"le":lambda x,y:x<=y,"gt":lambda x,y:x>y,"ge":lambda x,y:x>=y}
    need(op in predicates,"complete comparison operation")
    if is_constant(a)and is_constant(b):return constant(predicates[op](a.term[1],b.term[1]),"bool")
    return V("bool",("compare",op,a.term,b.term),0,1)

def bool_or(a,b):
    need(a.tp==b.tp=="bool","Boolean or")
    if is_constant(a):return a if a.term[1] else b
    if is_constant(b):return b if b.term[1] else a
    terms=[]
    for value in(a,b):terms.extend(value.term[1] if value.term[0]=="bool_or" else (value.term,))
    return V("bool",("bool_or",tuple(sorted(terms,key=repr))),0,1)

def select(condition,yes,no):
    need(condition.tp=="bool" and yes.tp==no.tp,"typed select")
    if is_constant(condition):return yes if condition.term[1] else no
    return V(yes.tp,("select",condition.term,yes.term,no.term),min(yes.lo,no.lo),max(yes.hi,no.hi))

def parse(raw):
    lines=raw.decode().splitlines(keepends=True);header=HEADER.fullmatch(lines[0])
    need(header is not None and lines[-1]=="end\n","complete scalar-returning source body")
    blocks={};active=None
    for line in lines[1:-1]:
        block=BLOCK.fullmatch(line)
        if block:
            active=block[1];need(active not in blocks,"unique block")
            blocks[active]=(parameters(block[2]),[])
        else:
            need(active is not None,"instruction belongs to a block")
            blocks[active][1].append(line)
    args=parameters(header[2]);need(blocks[header[4]][0]==args,"whole header/entry argument identity")
    return header[1],header[4],args,blocks

def execute(raw,arguments,delegates=None):
    name,entry,params,blocks=parse(raw)
    need(len(arguments)==len(params)and all(v.tp==tp for v,(_,tp)in zip(arguments,params)),"whole input signature")
    pending=collections.deque([(entry,tuple(arguments),[],[],[],0)]);finished=[];steps=0
    while pending:
        label,incoming,guards,events,trace,epoch=pending.popleft();ps,lines=blocks[label]
        need(len(incoming)==len(ps)and all(v.tp==tp for v,(_,tp)in zip(incoming,ps)),"whole CFG argument types")
        env={v:value for (v,_),value in zip(ps,incoming)}
        for position,line in enumerate(lines):
            steps+=1;need(steps<=4096,"unchanged bounded proof budget")
            trace=trace+[{"block":label,"position":position,"source":line}]
            j,b,r=JUMP.fullmatch(line),BRANCH.fullmatch(line),RET.fullmatch(line)
            if j or b or r:
                need(position==len(lines)-1,"complete terminator")
                if r:
                    need(env[r[1]].tp=="u64","exact return type")
                    finished.append({"value":env[r[1]],"guards":guards,"events":events,"trace":trace})
                else:
                    choices=[(j[1],j[2],None,None)]if j else[(b[2],b[3],env[b[1]],True),(b[4],b[5],env[b[1]],False)]
                    for target,spelling,condition,truth in choices:
                        if condition is not None:
                            need(condition.tp=="bool","Boolean control predicate")
                            if is_constant(condition)and condition.term[1]is not truth:continue
                        next_guards=guards+[(condition.term,truth)]if condition is not None and not is_constant(condition)else guards
                        need(len(next_guards)<=128,"unchanged control depth")
                        pending.append((target,tuple(env[x]for x in words(spelling)),next_guards,list(events),list(trace),epoch))
                break
            m=ASSIGN.fullmatch(line);need(m is not None,"every complete source instruction")
            out,op,spelling=m[1],m[2],m[3];av=tuple(env[x]for x in words(spelling));extra=json.loads(m[4])if m[4]else{}
            variable_name,tp=out.split(":")if out!="_"else(None,None);result=None
            if op=="const":
                need(not av and set(extra)=={"value"},"whole literal");result=constant(extra["value"],tp)
            elif op=="call":
                need(set(extra)=={"function"}and delegates is not None,"explicit complete callee summary")
                result=delegates(extra["function"],av)
                events.append({"op":"call","callee":extra["function"],"arguments":[v.term for v in av],"result":result.term})
            elif op in("int.add.wrap","int.sub.wrap","int.mul.wrap","bit.and","bit.or"):
                need(len(av)==2 and not extra,"whole binary operation")
                result={"int.add.wrap":add,"int.sub.wrap":subtract,"int.mul.wrap":multiply,"bit.and":bit_and,"bit.or":bit_or}[op](*av)
            elif op in("int.shl.checked","int.shr.checked"):
                need(len(av)==2 and not extra,"whole checked shift");result=shift(*av,left=op=="int.shl.checked")
            elif op=="int.cast":
                need(len(av)==1 and extra=={"mode":"wrap"},"exact wrapping cast");result=cast(av[0],tp)
            elif op.startswith("compare."):
                need(len(av)==2 and not extra,"whole comparison");result=compare(op[8:],*av)
            elif op=="bool.or":
                need(len(av)==2 and not extra,"whole Boolean or");result=bool_or(*av)
            elif op=="select":
                need(len(av)==3 and not extra,"whole select");result=select(*av)
            elif op=="buffer.load":
                need(len(av)==2 and av[0].tp in BUFFER and av[1].tp=="usize"and tp=="u8"and not extra,"actual byte read")
                result=V("u8",("load8",av[0].term,av[1].term,epoch),0,255)
                events.append({"op":op,"arguments":[v.term for v in av],"result":result.term})
            elif op in("buffer.store","buffer.fill_range","buffer.copy_range"):
                signature={"buffer.store":("mutbuf","usize","u8"),"buffer.fill_range":("mutbuf","usize","usize","u8"),"buffer.copy_range":("mutbuf","readbuf","usize","usize","usize")}[op]
                need(tuple(v.tp for v in av)==signature and out=="_"and not extra,"exact actual primitive write signature")
                events.append({"op":op,"arguments":[v.term for v in av]});epoch+=1
            else:raise ValueError("unmodeled primitive operation "+op)
            if out!="_":
                need(result is not None and result.tp==tp,"actual instruction result type");env[variable_name]=result
        else:raise ValueError("unterminated whole source block")
    need(finished,"all paths must terminate")
    return {"name":name,"paths":finished,"steps":steps,"pending_exhausted":True}

def serializable(value):
    if isinstance(value,V):return {"type":value.tp,"expression":value.term,"conservative_range":[value.lo,value.hi]}
    if isinstance(value,dict):return {key:serializable(item)for key,item in value.items()}
    if isinstance(value,(tuple,list)):return [serializable(item)for item in value]
    return value
