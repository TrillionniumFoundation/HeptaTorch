function replayOriginalFamilyGuard(source, request, owner, identity) {
  const expected={bytes:3256,sha256:"2f39a42029391c5c42a08083bdb0d12cf4f909dfa12a291d7755424340a344fc"};
  const need=(ok,m)=>{if(!ok)throw Error("original family guard: "+m);};
  const q=identity(source);need(q.bytes===expected.bytes&&q.sha256===expected.sha256,"complete original HIA function identity");
  const lines=source.trimEnd().split("\n"),head=lines.shift();
  need(head==="fn legacy2483_frame_family(v0:readbuf,v1:mutbuf) -> (u64) effects(read,write,trap) entry(start)","whole original function signature");
  need(lines.pop()==="end","whole original function EOF");
  const blocks=new Map();let block;
  for(const line of lines){const m=/^block ([A-Za-z_][\w]*)\((.*)\)$/.exec(line);if(m){need(!blocks.has(m[1]),"unique original block");block={name:m[1],params:m[2]?m[2].split(",").map(p=>p.split(":")[0]):[],lines:[]};blocks.set(m[1],block);}else{need(block&&line.startsWith("  "),"complete original instruction line");block.lines.push(line.trim());}}
  const word=(bytes,offset)=>{need(typeof offset==="bigint"&&offset>=0n&&offset+8n<=BigInt(bytes.length),"complete read within exact original buffer");let n=0n;for(let j=7;j>=0;j--)n=(n<<8n)|BigInt(bytes[Number(offset)+j]);return n;};
  const describe=x=>x===request?{buffer:"entire-original-request",identity:identity(request)}:x===owner?{buffer:"entire-original-Owner",identity:identity(owner)}:typeof x==="bigint"?x.toString():x;
  const target=(text,env)=>{const m=/^([A-Za-z_][\w]*)\((.*)\)$/.exec(text);need(m,"complete block invocation");const args=m[2]?m[2].split(",").map(n=>{need(env.has(n),"existing block operand "+n);return env.get(n);}):[];return {name:m[1],args};};
  let where={name:"start",args:[request,owner]},steps=0;const trace=[],mask=(1n<<64n)-1n;
  while(true){need(++steps<=4096,"finite original branch replay");const b=blocks.get(where.name);need(b&&b.params.length===where.args.length,"whole original block arguments");const env=new Map(b.params.map((p,i)=>[p,where.args[i]]));trace.push({block:b.name,arguments:b.params.map((p,i)=>({name:p,value:describe(where.args[i])}))});let transferred=false;
    for(const line of b.lines){need(++steps<=4096,"finite original instruction replay");let m=/^([A-Za-z_][\w]*):(u64|bool) = ([A-Za-z_.]+)\(([^)]*)\)(?: (\{.*\}))?$/.exec(line);
      if(m){const [,name,type,op,argText,attrs]=m,args=argText?argText.split(",").map(n=>{need(env.has(n),"existing instruction operand "+n);return env.get(n);}):[];need(!env.has(name),"unique original SSA name");let value;
        if(op==="const"){const a=/^\{"value":([0-9]+)\}$/.exec(attrs||"");need(a&&args.length===0,"exact integer constant");value=BigInt(a[1]);}
        else if(op==="call"){need(args.length===2&&(attrs==='{"function":"getw"}'||attrs==='{"function":"getr"}'),"only complete read helpers");value=word(args[0],args[1]);}
        else{need(attrs===undefined,"no unsupported original attributes");
          if(op==="compare.eq")value=args[0]===args[1];
          else if(op==="compare.ne")value=args[0]!==args[1];
          else if(op==="compare.lt")value=args[0]<args[1];
          else if(op==="bool.or")value=args[0]||args[1];
          else if(op==="bool.and")value=args[0]&&args[1];
          else if(op==="select"){need(typeof args[0]==="boolean","bool select condition");value=args[0]?args[1]:args[2];}
          else if(op==="int.mul.wrap")value=(args[0]*args[1])&mask;
          else if(op==="int.add.wrap")value=(args[0]+args[1])&mask;
          else if(op==="bit.or")value=args[0]|args[1];
          else throw Error("unsupported exact original operation "+op);
        }
        need((type==="bool"&&typeof value==="boolean")||(type==="u64"&&typeof value==="bigint"&&value>=0n&&value<=mask),"typed original SSA result");
        env.set(name,value);trace.push({instruction:line,result:describe(value)});continue;
      }
      m=/^branch ([A-Za-z_][\w]*) ([A-Za-z_][\w]*\([^)]*\)) ([A-Za-z_][\w]*\([^)]*\))$/.exec(line);
      if(m){need(typeof env.get(m[1])==="boolean","original branch condition");where=target(env.get(m[1])?m[2]:m[3],env);trace.push({terminator:line,target:where.name});transferred=true;break;}
      m=/^jump (.+)$/.exec(line);if(m){where=target(m[1],env);trace.push({terminator:line,target:where.name});transferred=true;break;}
      m=/^ret\(([A-Za-z_][\w]*)\)$/.exec(line);if(m){need(env.has(m[1])&&typeof env.get(m[1])==="bigint","whole original return");const result=env.get(m[1]);trace.push({terminator:line,return_u64:result.toString()});return {complete_original_source:expected,complete_request:identity(request),complete_Owner:identity(owner),instructions_and_blocks:steps,return_u64:result.toString(),trace,source_read_only_predicate_evaluation:true,compiler_executed:false,native_executed:false};}
      throw Error("unsupported exact original terminator "+line);
    }
    need(transferred,"every complete original block transfers");
  }
}
