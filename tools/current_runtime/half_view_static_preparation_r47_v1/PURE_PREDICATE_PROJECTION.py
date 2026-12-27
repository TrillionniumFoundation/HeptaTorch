"""Pure whole-function projection with a complete u64 comparison partition."""
import hashlib,itertools,json,re

def pin(raw):
    return {"bytes":len(raw),"sha256":hashlib.sha256(raw).hexdigest()}

def cse(before):
 lines=before.splitlines(keepends=True);kept={};mapping={};after=[];removed=[];block=None
 pat=re.compile(r'^  ([A-Za-z_][A-Za-z0-9_]*):u64 = const\(\) \{"value":([0-9]+)\}\n$')
 for number,line in enumerate(lines):
  if line.startswith("block "):block=line.split("(",1)[0][6:];kept={};mapping={};after.append(line);continue
  m=pat.fullmatch(line)
  if m:
   var,value=m.groups();value=int(value);assert 0<=value<2**64
   if value in kept:
    mapping[var]=kept[value];removed.append(dict(block=block,line=number,variable=var,retained_variable=kept[value],value=value,whole_line=line));continue
   kept[value]=var
  left,sep,right=line.partition(" {")
  for a,b in mapping.items():left=re.sub(r'(?<![A-Za-z0-9_])'+re.escape(a)+r'(?![A-Za-z0-9_])',b,left)
  after.append(left+sep+right)
 candidate="".join(after)
 # Independent token-level validation: every deletion is a same-block equal
 # literal; all other lines have only the explicitly proved SSA substitutions.
 byline={x["line"]:x for x in removed};rules={};consts={};cursor=0;post=candidate.splitlines(keepends=True)
 for i,line in enumerate(lines):
  if line.startswith("block "):rules={};consts={}
  m=pat.fullmatch(line)
  if i in byline:
   row=byline[i];assert m and row["whole_line"]==line
   assert consts[row["retained_variable"]]==row["value"]==int(m.group(2))
   assert row["variable"]==m.group(1)and row["retained_variable"]!=row["variable"];rules[row["variable"]]=row["retained_variable"];continue
  if m:consts[m.group(1)]=int(m.group(2))
  assert cursor<len(post)
  a,suf,attr=line.partition(" {");b,bsuf,battr=post[cursor].partition(" {");assert(suf,attr)==(bsuf,battr)
  tokenize=lambda s:re.findall(r'[A-Za-z_][A-Za-z0-9_]*|[^A-Za-z_]+',s)
  expected=[rules.get(t,t)for t in tokenize(a)];assert expected==tokenize(b);cursor+=1
 assert cursor==len(post)and before.splitlines()[0]==candidate.splitlines()[0]
 assert [x for x in lines if x.startswith("block ")]==[x for x in post if x.startswith("block ")]
 removed_count=len(removed);assert before.count(" = ")-candidate.count(" = ")==removed_count
 return candidate,removed

def parse_assignment(line):
 m=re.fullmatch(r"  ([A-Za-z_][A-Za-z0-9_]*):([A-Za-z0-9_]+) = ([A-Za-z0-9_.]+)[(]([^)]*)[)](?: (.*))?\n",line)
 assert m,line
 name,typ,op,args,attrs=m.groups()
 return name,typ,op,([]if not args else args.split(",")),(json.loads(attrs)if attrs else{})
def block_body(body,label):
 rows=body.splitlines(keepends=True);hits=[i for i,x in enumerate(rows)if x.startswith("block "+label+"(")];assert len(hits)==1
 a=hits[0];b=next((i for i in range(a+1,len(rows))if rows[i].startswith("block ")or rows[i]=="end\n"),len(rows))
 return rows,a,b

def symbolic(lines,initial,skip):
 env=dict(initial)
 for line in lines:
  name,typ,op,args,attrs=parse_assignment(line)
  if name in skip:continue
  if op=="const":
   assert typ=="u64"and set(attrs)=={"value"}and type(attrs["value"])is int and 0<=attrs["value"]<2**64
   env[name]=("const",attrs["value"]);continue
  assert not attrs and op in("compare.eq","compare.le","compare.ge","bool.and","bool.or"),line
  values=[env[a]for a in args];assert len(values)==2
  if op.startswith("compare."):
   assert typ=="bool"
   assert (values[0][0]=="input"and values[1][0]=="const")or(values[1][0]=="input"and values[0][0]=="const")
  else:assert typ=="bool"and all(v[0]not in("input","const")for v in values)
  env[name]=(op,*values)
 return env
def eval_expr(e,inputs):
 if e[0]=="input":return inputs[e[1]]
 if e[0]=="const":return e[1]
 a,b=eval_expr(e[1],inputs),eval_expr(e[2],inputs)
 return {"compare.eq":lambda:a==b,"compare.le":lambda:a<=b,"compare.ge":lambda:a>=b,"bool.and":lambda:a and b,"bool.or":lambda:a or b}[e[0]]()

def boundaries(e,result):
 if e[0].startswith("compare."):
  a,b=e[1:];inp=a if a[0]=="input"else b;con=b if b[0]=="const"else a
  result[inp[1]].add(con[1])
 for x in e[1:]:
  if isinstance(x,tuple):boundaries(x,result)

def project(functions, helper, specs):
    helper_name="native_half_owned_graph_type_admit_r47_v1"
    assert helper.startswith("fn "+helper_name+"(")
    assert helper.splitlines()[-2]=="  ret(accepted)"
    henv=symbolic(helper.splitlines(keepends=True)[2:-2],{n:("input",n)for n in("rank","dtype","kind")},set())
    hexpr=henv["accepted"]
    originals=dict(functions);edited=dict(functions);edits=[];total_checks=0
    for spec in specs:
        name=spec["fn"];before=edited[name]
        rows,ba,bb=block_body(before,spec["block"])
        assignments={parse_assignment(x)[0]:i for i,x in enumerate(rows[ba+1:bb],ba+1)if " = "in x}
        a=assignments[spec["first"]];b=assignments[spec["last"]]+1
        fragment=rows[a:b]
        keep=[x for x in fragment if parse_assignment(x)[0]in spec["keep"]]
        assert [parse_assignment(x)[0]for x in keep]==spec["keep"]
        initial={spec[k]:("input",k)for k in("rank","dtype","kind")}
        for line in rows[ba+1:a]:
            if " = "in line:
                vn,vt,op,args,attrs=parse_assignment(line)
                if op=="const":initial[vn]=("const",attrs["value"])
        if keep:
            assert len(keep)==3
            ko,ka,kr=[parse_assignment(x)for x in keep]
            assert ko[2]=="const"and ko[4]=={"value":40}
            assert ka[2]=="int.add.wrap"and ka[3][1]==ko[0]
            assert kr[2]=="call"and kr[3][1]==ka[0]and kr[4]=={"function":"r43_local_getw_scan3920v1_27"}and kr[0]==spec["kind"]
        expr=symbolic(fragment,initial,set(spec["keep"]))[spec["last"]]
        limits={n:{0,2**64-1}for n in("rank","dtype","kind")}
        boundaries(expr,limits);boundaries(hexpr,limits)
        reps={n:sorted({v+d for v in values for d in(-1,0,1)if 0<=v+d<2**64})for n,values in limits.items()}
        checked=0
        for r,t,k in itertools.product(reps["rank"],reps["dtype"],reps["kind"]):
            values=dict(rank=r,dtype=t,kind=k)
            assert eval_expr(expr,values)==eval_expr(hexpr,values)
            checked+=1
        total_checks+=checked
        replacement=keep+["  "+spec["last"]+":bool = call("+",".join(spec[x]for x in("rank","dtype","kind"))+") "+json.dumps({"function":helper_name},separators=(",",":"))+"\n"]
        removed={parse_assignment(x)[0]for x in fragment}-{parse_assignment(x)[0]for x in keep}-{spec["last"]}
        remaining="".join(rows[:a]+rows[b:])
        for var in removed:assert not re.search(r"(?<![A-Za-z0-9_])"+re.escape(var)+r"(?![A-Za-z0-9_])",remaining)
        candidate="".join(rows[:a]+replacement+rows[b:])
        memory=lambda s:[x for x in s.splitlines()if " = call("in x and helper_name not in x]
        cfg=lambda s:[x for x in s.splitlines()if x.startswith(("block ","  jump ","  branch ","  ret("))]
        assert memory(before)==memory(candidate)
        assert cfg(before)==cfg(candidate)
        edits.append(dict(function=name,block=spec["block"],whole_before="".join(fragment),whole_after="".join(replacement),partition_representatives=reps,checks=checked))
        edited[name]=candidate
    output={};proof={}
    for name,before in originals.items():
        after,removed=cse(edited[name]);output[name]=after
        proof[name]=dict(before=pin(before.encode()),after=pin(after.encode()),whole_before_utf8=before,whole_shared_utf8=edited[name],whole_after_utf8=after,removed_equal_u64_literals=removed)
    return output,dict(functions=proof,edits=edits,helper=helper,total_u64_partition_checks=total_checks)
