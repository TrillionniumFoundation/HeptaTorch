"""Pure header-byte interpreter; no runtime state or native execution."""
import json,re,struct
MASK=(1<<64)-1
class G:
    @staticmethod
    def need(ok,message):
        if not ok:raise ValueError(message)
def interpret(name,args,bodies,trace=None,depth=0):
    G.need(depth<16,"bounded pure source call depth")
    body=bodies[name].decode()
    head=body.splitlines()[0]
    entry=re.search(r" entry\((\w+)\)",head).group(1)
    matches=list(re.finditer(r"^block (\w+)\(([^)]*)\)\n",body,re.M))
    blocks={}
    for i,m in enumerate(matches):
        end=matches[i+1].start() if i+1<len(matches) else body.rfind("end\n")
        blocks[m[1]]=([x.split(":")[0] for x in m[2].split(",") if x],
                      [x.strip() for x in body[m.end():end].splitlines() if x.strip()])
    block=entry;arguments=args
    for step in range(512):
        parameters,lines=blocks[block];G.need(len(parameters)==len(arguments),"complete block arguments")
        env=dict(zip(parameters,arguments))
        def av(raw):
            return tuple(env[v.strip()] for v in raw.split(",") if v.strip())
        for line in lines:
            if line.startswith("ret("):return av(line[4:-1])[0]
            m=re.fullmatch(r"jump (\w+)\(([^)]*)\)",line)
            if m:block=m[1];arguments=av(m[2]);break
            m=re.fullmatch(r"branch (\w+) (\w+)\(([^)]*)\) (\w+)\(([^)]*)\)",line)
            if m:
                block=m[2] if env[m[1]] else m[4];arguments=av(m[3] if env[m[1]] else m[5]);break
            m=re.fullmatch(r"(\w+):\w+ = ([\w.]+)\(([^)]*)\)(?: (\{.*\}))?",line)
            G.need(m is not None,"complete supported pure instruction: "+line)
            target,op=m[1],m[2];values=av(m[3]);attrs=json.loads(m[4]) if m[4] else {}
            if op=="const":result=attrs["value"]
            elif op=="buffer.len":result=len(values[0])
            elif op=="int.cast":result=values[0]
            elif op.startswith("compare."):
                a,b=values;kind=op[8:]
                result={"eq":a==b,"ne":a!=b,"lt":a<b,"le":a<=b,"gt":a>b,"ge":a>=b}[kind]
            elif op=="bool.and":result=values[0] and values[1]
            elif op=="bool.or":result=values[0] or values[1]
            elif op=="int.sub.wrap":result=(values[0]-values[1])&MASK
            elif op=="int.add.wrap":result=(values[0]+values[1])&MASK
            elif op=="int.mul.wrap":result=(values[0]*values[1])&MASK
            elif op=="int.div.checked":
                G.need(values[1]!=0,"nonzero divisor");result=values[0]//values[1]
            elif op=="select":result=values[1] if values[0] else values[2]
            elif op=="call":
                called=attrs["function"]
                if called=="getr":
                    G.need(type(values[0]) is bytes and 0<=values[1]<=len(values[0])-8,"bounded pure packet read")
                    result=struct.unpack_from("<Q",values[0],values[1])[0]
                elif trace is not None and called in ("publicstorage_entry_v1","publicstorage_previous_entry"):
                    trace.append((called,values));result=173
                else:
                    G.need(called in bodies,"pure checked callee "+called)
                    result=interpret(called,values,bodies,trace,depth+1)
            else:raise ValueError("unsupported pure operation "+op)
            env[target]=result
        else:raise ValueError("no complete block terminator")
    raise ValueError("pure instruction bound")
