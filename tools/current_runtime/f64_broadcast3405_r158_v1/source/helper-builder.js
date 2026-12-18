function buildBroadcast(){
 const H={};
 function fn(name,args){
  const lines=[`fn ${name}(${args.map(n=>`start_${n}:${n==="s"?"mutbuf":"u64"}`).join(",")}) -> (u64) effects(read,write,trap) entry(start)`];const blocks=[];
  function block(label,names){
   const e={label,ended:false};for(const n of names)e[n]=label+"_"+n;
   lines.push(`block ${label}(${names.map(n=>`${e[n]}:${n==="s"?"mutbuf":"u64"}`).join(",")})`);blocks.push(e);
   e.v=(n,t,expr)=>{if(e.ended||e[n])throw Error("SSA name "+name+"."+label+"."+n);const q=label+"_"+n;e[n]=q;lines.push(`  ${q}:${t} = ${expr}`);return q;};
   e.c=(n,x)=>e.v(n,"u64",`const() {"value":${x}}`);
   e.call=(n,f,...a)=>e.v(n,"u64",`call(${a.join(",")}) {"function":"${f}"}`);
   e.op=(n,op,a,b,t="u64")=>e.v(n,t,`${op}(${a},${b})`);
   e.select=(n,c,a,b)=>e.v(n,"u64",`select(${c},${a},${b})`);
   e.jump=(target,a)=>{if(e.ended)throw Error("two terminators");lines.push(`  jump ${target}(${a.join(",")})`);e.ended=true;};
   e.br=(c,t,a,f,b=[])=>{if(e.ended)throw Error("two terminators");lines.push(`  branch ${c} ${t}(${a.join(",")}) ${f}(${b.join(",")})`);e.ended=true;};
   e.ret=v=>{if(e.ended)throw Error("two terminators");lines.push(`  ret(${v})`);e.ended=true;};return e;
  }
  return {block,finish(){if(blocks.some(e=>!e.ended))throw Error("unterminated "+name);H[name]=lines.join("\n")+"\nend\n";}};
 }
 const a=(e,n)=>n.split(" ").filter(Boolean).map(k=>{if(!e[k])throw Error("undefined "+k);return e[k];});
 const yesno=f=>{let e=f.block("yes",[]);e.ret(e.c("value",1));e=f.block("no",[]);e.ret(e.c("value",0));};
 let f=fn("f64broadcastad_axis",["s","node","axis"]),e=f.block("start",["s","node","axis"]);
 e.call("p","dptr",e.s,e.node);e.call("rank","getw",e.s,e.p);e.op("present","compare.lt",e.axis,e.rank,"bool");e.br(e.present,"read",a(e,"s p rank axis"),"one");
 e=f.block("read",["s","p","rank","axis"]);e.c("one",1);e.op("last","int.sub.wrap",e.rank,e.one);e.op("index","int.sub.wrap",e.last,e.axis);e.c("width",8);e.op("delta","int.mul.wrap",e.index,e.width);e.c("shape",96);e.op("base","int.add.wrap",e.p,e.shape);e.op("at","int.add.wrap",e.base,e.delta);e.ret(e.call("value","getw",e.s,e.at));
 e=f.block("one",[]);e.ret(e.c("value",1));f.finish();
 f=fn("f64broadcastad_shape",["s","left","right","output"]);e=f.block("start",["s","left","right","output"]);
 e.call("lp","dptr",e.s,e.left);e.call("rp","dptr",e.s,e.right);e.call("lr","getw",e.s,e.lp);e.call("rr","getw",e.s,e.rp);e.c("four",4);e.op("lb","compare.le",e.lr,e.four,"bool");e.op("rb","compare.le",e.rr,e.four,"bool");e.op("bounded","bool.and",e.lb,e.rb,"bool");e.op("larger","compare.ge",e.lr,e.rr,"bool");e.select("rank",e.larger,e.lr,e.rr);e.br(e.bounded,"output",a(e,"s left right output rank"),"no");
 e=f.block("output",["s","left","right","node","rank"]);e.c("zero",0);e.op("absent","compare.eq",e.node,e.zero,"bool");e.br(e.absent,"begin",a(e,"s left right node rank"),"output_rank",a(e,"s left right node rank"));
 e=f.block("output_rank",["s","left","right","node","rank"]);e.call("p","dptr",e.s,e.node);e.call("actual","getw",e.s,e.p);e.op("equal","compare.eq",e.actual,e.rank,"bool");e.br(e.equal,"begin",a(e,"s left right node rank"),"no");
 e=f.block("begin",["s","left","right","node","rank"]);e.c("zero",0);e.c("one",1);e.jump("loop",a(e,"s left right node rank zero one"));
 const lp="s left right node rank axis count";
 e=f.block("loop",lp.split(" "));e.op("more","compare.lt",e.axis,e.rank,"bool");e.br(e.more,"axes",a(e,lp),"final",a(e,"s node count"));
 e=f.block("axes",lp.split(" "));e.call("l","f64broadcastad_axis",e.s,e.left,e.axis);e.call("r","f64broadcastad_axis",e.s,e.right,e.axis);e.c("one",1);e.c("zero",0);e.c("limit",256);
 e.op("lone","compare.eq",e.l,e.one,"bool");e.op("rone","compare.eq",e.r,e.one,"bool");e.op("equal","compare.eq",e.l,e.r,"bool");e.op("single","bool.or",e.lone,e.rone,"bool");e.op("compatible","bool.or",e.equal,e.single,"bool");
 e.op("lpositive","compare.gt",e.l,e.zero,"bool");e.op("rpositive","compare.gt",e.r,e.zero,"bool");e.op("lbounded","compare.le",e.l,e.limit,"bool");e.op("rbounded","compare.le",e.r,e.limit,"bool");e.op("positive","bool.and",e.lpositive,e.rpositive,"bool");e.op("bounded","bool.and",e.lbounded,e.rbounded,"bool");e.op("dimensions","bool.and",e.positive,e.bounded,"bool");e.select("expected",e.lone,e.r,e.l);e.op("next_count","int.mul.wrap",e.count,e.expected);e.op("count_ok","compare.le",e.next_count,e.limit,"bool");e.op("shape_ok","bool.and",e.compatible,e.dimensions,"bool");e.op("all","bool.and",e.shape_ok,e.count_ok,"bool");e.br(e.all,"output_axis",a(e,"s left right node rank axis next_count expected"),"no");
 const op="s left right node rank axis count expected";e=f.block("output_axis",op.split(" "));e.c("zero",0);e.op("absent","compare.eq",e.node,e.zero,"bool");e.br(e.absent,"next",a(e,lp),"observe",a(e,op));
 e=f.block("observe",op.split(" "));e.call("actual","f64broadcastad_axis",e.s,e.node,e.axis);e.op("matches","compare.eq",e.actual,e.expected,"bool");e.br(e.matches,"next",a(e,lp),"no");
 e=f.block("next",lp.split(" "));e.c("one",1);e.op("axis_value","int.add.wrap",e.axis,e.one);e.jump("loop",a(e,"s left right node rank axis_value count"));
 e=f.block("final",["s","node","count"]);e.c("zero",0);e.op("absent","compare.eq",e.node,e.zero,"bool");e.br(e.absent,"yes",[],"final_output",a(e,"s node count"));
 e=f.block("final_output",["s","node","count"]);e.call("p","dptr",e.s,e.node);e.c("eight",8);e.op("at","int.add.wrap",e.p,e.eight);e.call("actual","getw",e.s,e.at);e.op("equal","compare.eq",e.actual,e.count,"bool");e.br(e.equal,"yes",[],"no");yesno(f);f.finish();
 f=fn("f64broadcastad_sum_to",["s","target","gradient"]);e=f.block("start",["s","target","gradient"]);
 e.call("tv","f64ad_geometry",e.s,e.target);e.call("gv","f64ad_geometry",e.s,e.gradient);e.c("one",1);e.op("tok","compare.eq",e.tv,e.one,"bool");e.op("gok","compare.eq",e.gv,e.one,"bool");e.op("both","bool.and",e.tok,e.gok,"bool");e.br(e.both,"shape",a(e,"s target gradient"),"unsupported",a(e,"s"));
 e=f.block("shape",["s","target","gradient"]);e.call("valid","f64broadcastad_shape",e.s,e.target,e.gradient,e.gradient);e.c("one",1);e.op("ok","compare.eq",e.valid,e.one,"bool");e.br(e.ok,"allocate",a(e,"s target gradient"),"unsupported",a(e,"s"));
 e=f.block("allocate",["s","target","gradient"]);e.call("p","dptr",e.s,e.target);e.call("rank","getw",e.s,e.p);e.c("shape_offset",96);e.op("shape","int.add.wrap",e.p,e.shape_offset);e.c("zero",0);e.c("one",1);e.c("dtype",4);e.call("y","typed_descriptor",e.s,e.rank,e.shape,e.zero,e.one,e.dtype);e.op("ok","compare.ne",e.y,e.zero,"bool");e.br(e.ok,"counts",a(e,"s target gradient y"),"zero");
 e=f.block("counts",["s","target","gradient","y"]);e.call("tp","dptr",e.s,e.target);e.call("gp","dptr",e.s,e.gradient);e.c("eight",8);e.op("tat","int.add.wrap",e.tp,e.eight);e.op("gat","int.add.wrap",e.gp,e.eight);e.call("tn","getw",e.s,e.tat);e.call("gn","getw",e.s,e.gat);e.c("zero",0);e.jump("initialize",a(e,"s target gradient y tn gn zero"));
 const ip="s target gradient y tn gn index";e=f.block("initialize",ip.split(" "));e.op("more","compare.lt",e.index,e.tn,"bool");e.c("zero",0);e.br(e.more,"clear",a(e,ip),"reduce",a(e,"s target gradient y gn zero"));
 e=f.block("clear",ip.split(" "));e.call("at","taddr",e.s,e.y,e.index);e.c("width",8);e.c("zero",0);e.call("written","typed_store",e.s,e.at,e.width,e.zero);e.c("one",1);e.op("ok","compare.eq",e.written,e.one,"bool");e.op("next","int.add.wrap",e.index,e.one);e.br(e.ok,"initialize",a(e,"s target gradient y tn gn next"),"zero");
 const rp="s target gradient y gn index";e=f.block("reduce",rp.split(" "));e.op("more","compare.lt",e.index,e.gn,"bool");e.br(e.more,"element",a(e,rp),"done",a(e,"y"));
 e=f.block("element",rp.split(" "));e.call("to","bindex",e.s,e.gradient,e.target,e.index);e.call("old","tget",e.s,e.y,e.to);e.call("value","tget",e.s,e.gradient,e.index);e.c("add",1);e.call("sum","f64_scalar_binary",e.add,e.old,e.value);e.call("at","taddr",e.s,e.y,e.to);e.c("width",8);e.call("written","typed_store",e.s,e.at,e.width,e.sum);e.op("ok","compare.eq",e.written,e.add,"bool");e.op("next","int.add.wrap",e.index,e.add);e.br(e.ok,"reduce",a(e,"s target gradient y gn next"),"zero");
 e=f.block("done",["y"]);e.ret(e.y);e=f.block("zero",[]);e.ret(e.c("value",0));e=f.block("unsupported",["s"]);e.c("code",7);e.ret(e.call("result","terror",e.s,e.code));f.finish();
 for(const [name,original]of [["f64broadcastad_add_leaf","f64binaryad_add_leaf"],["f64broadcastad_computed_leaf","f64binaryad_computed_leaf"]]){
  f=fn(name,["s","leaf","gradient"]);e=f.block("start",["s","leaf","gradient"]);e.call("equal","gradient_shape_matches",e.s,e.leaf,e.gradient);e.c("one",1);e.op("same","compare.eq",e.equal,e.one,"bool");e.br(e.same,"original",a(e,"s leaf gradient"),"reduce",a(e,"s leaf gradient"));
  e=f.block("original",["s","leaf","gradient"]);e.ret(e.call("result",original,e.s,e.leaf,e.gradient));
  e=f.block("reduce",["s","leaf","gradient"]);e.call("sum","f64broadcastad_sum_to",e.s,e.leaf,e.gradient);e.c("zero",0);e.op("ok","compare.ne",e.sum,e.zero,"bool");e.br(e.ok,"computed",a(e,"s leaf sum"),"zero");
  e=f.block("computed",["s","leaf","sum"]);e.ret(e.call("result","f64binaryad_computed_leaf",e.s,e.leaf,e.sum));e=f.block("zero",[]);e.ret(e.c("value",0));f.finish();
 }
 return H;
}