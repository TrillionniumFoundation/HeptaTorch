function createI64PowerSourceEvaluator(){
const MASK=(1n<<64n)-1n, SIGN=1n<<63n;
function need(ok,message){if(!ok)throw Error(message);}
function split(s){return s? s.split(","):[];}
function parse(raw){
 const lines=raw.trimEnd().split("\n"),head=/^fn (\w+)\(([^()]*)\) -> \(u64\) effects\(read,write,trap\) entry\((\w+)\)$/.exec(lines[0]);
 need(head&&lines.at(-1)==="end","complete pure HIA body");
 const blocks={},all=new Set();let active;
 for(const line of lines.slice(1,-1)){
  const b=/^block (\w+)\(([^()]*)\)$/.exec(line);
  if(b){need(!blocks[b[1]],"unique block");const params=split(b[2]).map(x=>x.split(":"));for(const [n]of params){need(!all.has(n),"unique parameter");all.add(n);}
   blocks[b[1]]=active={parameters:params,instructions:[],terminal:null};continue;}
  need(active&&!active.terminal,"instruction before terminal");
  const m=/^  (\w+):(\w+) = ([a-zA-Z0-9_.]+)\(([^()]*)\)(?: (\{.*\}))?$/.exec(line);
  if(m){need(!all.has(m[1]),"unique SSA");all.add(m[1]);let attrs={};
    if(m[5]){if(m[3]==="const"){const v=/^\{"value":([0-9]+)\}$/.exec(m[5]);need(v,"complete exact constant");attrs={value:BigInt(v[1])};}else attrs=JSON.parse(m[5]);}
    active.instructions.push({name:m[1],type:m[2],op:m[3],args:split(m[4]),attrs});continue;}
  need(/^  (ret\(|jump |branch )/.test(line),"known terminal");active.terminal=line.trim();
 }
 need(blocks[head[3]]&&JSON.stringify(blocks[head[3]].parameters)===JSON.stringify(split(head[2]).map(x=>x.split(":"))),"entry parameters");
 for(const b of Object.values(blocks)){need(b.terminal,"complete terminator");const local=new Map(b.parameters);
  for(const i of b.instructions){need(i.args.every(n=>local.has(n)),"local use");local.set(i.name,i.type);}
  const targets=[...b.terminal.matchAll(/(?:^jump |(?<= )|(?<=^))(\w+)\(([^()]*)\)/g)];
  for(const t of targets){if(t[1]==="ret")continue;need(blocks[t[1]],"known target");const args=split(t[2]),ps=blocks[t[1]].parameters;
    need(args.length===ps.length&&args.every((n,j)=>local.get(n)===ps[j][1]),"branch ABI");}
 }
 return {name:head[1],entry:head[3],blocks};
}
function execute(p,args){
 let name=p.entry,argv=args.map(BigInt),visited=0;
 while(visited++<256){
  const b=p.blocks[name],env={};need(argv.length===b.parameters.length,"block arity");b.parameters.forEach(([n],i)=>env[n]=argv[i]);
  for(const i of b.instructions){const v=i.args.map(n=>env[n]);let r;
   switch(i.op){
    case "const":r=i.attrs.value;break;
    case "compare.eq":r=v[0]===v[1];break;case "compare.ne":r=v[0]!==v[1];break;
    case "compare.ge":r=v[0]>=v[1];break;case "compare.le":r=v[0]<=v[1];break;
    case "compare.gt":r=v[0]>v[1];break;case "compare.lt":r=v[0]<v[1];break;
    case "select":need(typeof v[0]==="boolean","select condition");r=v[0]?v[1]:v[2];break;
    case "bool.and":r=v[0]&&v[1];break;case "bool.or":r=v[0]||v[1];break;
    case "bit.and":r=v[0]&v[1];break;case "bit.or":r=v[0]|v[1];break;
    case "int.add.wrap":r=(v[0]+v[1])&MASK;break;
    case "int.sub.wrap":r=(v[0]-v[1])&MASK;break;
    case "int.mul.wrap":r=(v[0]*v[1])&MASK;break;
    case "int.div.checked":need(v[1]!==0n,"nonzero divisor");r=v[0]/v[1];break;
    case "int.rem.checked":need(v[1]!==0n,"nonzero divisor");r=v[0]%v[1];break;
    default:throw Error("unmodeled pure operator "+i.op);
   }
   need(i.type==="bool"?typeof r==="boolean":typeof r==="bigint"&&r>=0n&&r<=MASK,"typed result");env[i.name]=r;
  }
  const ret=/^ret\((\w+)\)$/.exec(b.terminal);if(ret)return {word:env[ret[1]],blocks:visited};
  let target;
  const jump=/^jump (\w+)\(([^()]*)\)$/.exec(b.terminal);
  if(jump)target=[jump[1],jump[2]];
  else {const br=/^branch (\w+) (\w+)\(([^()]*)\) (\w+)\(([^()]*)\)$/.exec(b.terminal);need(br&&typeof env[br[1]]==="boolean","branch");target=env[br[1]]?[br[2],br[3]]:[br[4],br[5]];}
  name=target[0];argv=split(target[1]).map(n=>env[n]);
 }
 throw Error("fixed256 ordinary SOURCE transition bound");
}
function expected(action,a,b){
 if(action===1)return(a+b)&MASK;if(action===2)return(a-b)&MASK;if(action===3)return(a*b)&MASK;
 if(action>=4&&action<=6){if(b===0n)return 0n;let q=a/b,r=a%b;if(action===4){if(r!==0n&&((a<0n)!==(b<0n)))q--;return q&MASK;}if(action===5&&r!==0n&&((a<0n)!==(b<0n)))r+=b;return r&MASK;}
 if(action===7)return(a===0n?b:a>0n?1n:0n)&MASK;
 need(action===8,"power operation");
 if(b<0n)return(a===1n?1n:a===-1n?((b&1n)?-1n:1n):0n)&MASK;
 let base=a&MASK,result=1n,e=b;
 while(e>0n){if(e&1n)result=(result*base)&MASK;e/=2n;base=(base*base)&MASK;}
 return result;
}
return {MASK,SIGN,parse,execute,expected};
}
