function checkPredicates(functions,helper,specs) {
  const MAX=(1n<<64n)-1n;
  const parse=line=>{
    const m=/^  ([A-Za-z_][A-Za-z0-9_]*):([A-Za-z0-9_]+) = ([A-Za-z0-9_.]+)\(([^)]*)\)(?: (.*))?$/.exec(line);
    if(!m)throw Error("assignment syntax "+line);
    return {name:m[1],type:m[2],op:m[3],args:m[4]?m[4].split(","):[],attrs:m[5]||""};
  };
  const symbolic=(lines,initial,skip)=>{
    const env=new Map(Object.entries(initial));
    for(const line of lines){
      const p=parse(line);if(skip.has(p.name))continue;
      if(p.op==="const"){
        const m=/^\{"value":([0-9]+)\}$/.exec(p.attrs);if(!m||p.type!=="u64")throw Error("constant");
        const value=BigInt(m[1]);if(value>MAX)throw Error("u64");env.set(p.name,["constant",value]);continue;
      }
      if(p.attrs||!["compare.eq","compare.le","compare.ge","bool.and","bool.or"].includes(p.op)||p.type!=="bool"||p.args.length!==2)throw Error("unsupported pure operation "+line);
      const children=p.args.map(x=>{if(!env.has(x))throw Error("unbound "+x);return env.get(x);});
      if(p.op.startsWith("compare.")){
        if(!((children[0][0]==="input"&&children[1][0]==="constant")||(children[1][0]==="input"&&children[0][0]==="constant")))throw Error("comparison not input-constant");
      }else if(children.some(x=>x[0]==="input"||x[0]==="constant"))throw Error("nonboolean");
      env.set(p.name,[p.op,...children]);
    }
    return env;
  };
  const evaluate=(e,values)=>{
    if(e[0]==="input")return values[e[1]];
    if(e[0]==="constant")return e[1];
    const a=evaluate(e[1],values),b=evaluate(e[2],values);
    if(e[0]==="compare.eq")return a===b;
    if(e[0]==="compare.le")return a<=b;
    if(e[0]==="compare.ge")return a>=b;
    if(e[0]==="bool.and")return a&&b;
    if(e[0]==="bool.or")return a||b;
    throw Error("invalid expression");
  };
  const helperLines=helper.trimEnd().split("\n");
  if(helperLines.at(-2)!=="  ret(accepted)")throw Error("helper return");
  const helperExpression=symbolic(helperLines.slice(2,-2),Object.fromEntries(["rank","dtype","kind"].map(x=>[x,["input",x]])),new Set()).get("accepted");
  const boundaries=(e,out)=>{
    if(e[0].startsWith("compare.")){const a=e[1][0]==="input"?e[1]:e[2],b=e[1][0]==="constant"?e[1]:e[2];out[a[1]].add(b[1]);}
    for(const x of e.slice(1))if(Array.isArray(x))boundaries(x,out);
  };
  const rows=[];
  for(const spec of specs){
    const text=functions[spec.fn],lines=text.trimEnd().split("\n");
    const begin=lines.findIndex(x=>x.startsWith("block "+spec.block+"("));
    if(begin<0)throw Error("missing block");
    let end=begin+1;while(end<lines.length&&!lines[end].startsWith("block ")&&lines[end]!=="end")end++;
    const positions=new Map();
    for(let i=begin+1;i<end;i++)if(lines[i].includes(" = "))positions.set(parse(lines[i]).name,i);
    const a=positions.get(spec.first),b=positions.get(spec.last);
    if(a===undefined||b===undefined||b<a)throw Error("predicate boundary");
    const initial=Object.fromEntries(["rank","dtype","kind"].map(k=>[spec[k],["input",k]]));
    for(let i=begin+1;i<a;i++)if(lines[i].includes(" = ")){
      const p=parse(lines[i]);
      if(p.op==="const"){const m=/^\{"value":([0-9]+)\}$/.exec(p.attrs);if(!m)throw Error("constant form");initial[p.name]=["constant",BigInt(m[1])];}
    }
    const expression=symbolic(lines.slice(a,b+1),initial,new Set(spec.keep)).get(spec.last);
    const points=Object.fromEntries(["rank","dtype","kind"].map(n=>[n,new Set([0n,MAX])]));
    boundaries(expression,points);boundaries(helperExpression,points);
    const reps={};for(const [name,values]of Object.entries(points)){
      const set=new Set();for(const v of values)for(const d of [-1n,0n,1n]){const n=v+d;if(n>=0n&&n<=MAX)set.add(n);}
      reps[name]=[...set].sort((x,y)=>x<y?-1:x>y?1:0);
    }
    let checks=0;
    for(const rank of reps.rank)for(const dtype of reps.dtype)for(const kind of reps.kind){
      const values={rank,dtype,kind};
      if(evaluate(expression,values)!==evaluate(helperExpression,values))throw Error("predicate differs "+spec.fn+" "+JSON.stringify(Object.fromEntries(Object.entries(values).map(([k,v])=>[k,v.toString()]))));
      checks++;
    }
    rows.push({function:spec.fn,block:spec.block,checks,representatives:Object.fromEntries(Object.entries(reps).map(([k,v])=>[k,v.map(x=>x.toString())]))});
  }
  return {status:"COMPLETE_U64_INPUT_CONSTANT_COMPARISON_PARTITION_EQUAL",integer_encoding:"exact BigInt; decimal strings in report",checks:rows.reduce((n,r)=>n+r.checks,0),rows};
}