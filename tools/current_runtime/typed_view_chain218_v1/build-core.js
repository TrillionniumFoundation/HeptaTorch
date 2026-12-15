"use strict";
module.exports = function buildTypedChain218(parentBodies) {
  const bodies={}, edits=[];
  const U=(n,t="u64")=>[n,t];
  class H {
    constructor(name,args){this.name=name;this.args=args;this.lines=[`fn ${name}(${args.map(([n,t])=>n+":"+t).join(",")}) -> (u64) effects(read,write,trap) entry(start)`];this.next=0;this.bn=0;this.block("start",args);}
    block(name,args){this.lines.push(`block ${name}(${args.map(([n,t])=>`${name==="start"?n:name+"_"+n}:${t}`).join(",")})`);this.env=Object.fromEntries(args.map(([n,t])=>[n,name==="start"?n:name+"_"+n]));this.types=Object.fromEntries(args);return this.env;}
    v(op,args=[],type="u64",attrs){const n="v"+this.next++;this.lines.push(`  ${n}:${type} = ${op}(${args.join(",")})${attrs?" "+JSON.stringify(attrs):""}`);return n;}
    c(x){return this.v("const",[],"u64",{value:x});}
    call(n,...a){return this.v("call",a,"u64",{function:n});}
    cmp(op,a,b){return this.v("compare."+op,[a,b],"bool");}
    bin(op,a,b){return this.v(op,[a,b],op.startsWith("bool.")?"bool":"u64");}
    and(...v){return v.reduce((a,b)=>this.bin("bool.and",a,b));}
    or(...v){return v.reduce((a,b)=>this.bin("bool.or",a,b));}
    word(n,f){return this.call("tad218_word",this.env.s,n,this.c(f));}
    put(n,f,v){return this.call("tad218_put",this.env.s,n,this.c(f),v);}
    jump(n,args){this.lines.push(`  jump ${n}(${args.join(",")})`);}
    branch(c,yes,ya,no,na){this.lines.push(`  branch ${c} ${yes}(${ya.join(",")}) ${no}(${na.join(",")})`);}
    guard(c,carry=Object.keys(this.env),bad="bad",badargs=[]){const n="g"+this.bn++;const args=carry.map(k=>[k,this.types[k]||"u64"]);this.branch(c,n,carry.map(k=>this.env[k]),bad,badargs);this.block(n,args);return this.env;}
    bind(k,v,t="u64"){this.env[k]=v;this.types[k]=t;return v;}
    ret(v){this.lines.push(`  ret(${v})`);}
    finish(bad="zero"){if(bad==="zero"){this.block("bad",[]);this.ret(this.c(0));}else if(bad==="terror"){this.block("bad",[U("s","mutbuf")]);this.ret(this.call("terror",this.env.s,this.c(9)));}this.lines.push("end");const body=this.lines.join("\n")+"\n";bodies[this.name]=body;return body;}
  }
  function checked(name,args,fn,bad="zero"){const h=new H(name,args);fn(h);h.finish(bad);}
  const SN=[U("s","mutbuf"),U("node")];
  checked("tad218_word",[...SN,U("field")],h=>{let p=h.call("dptr",h.env.s,h.env.node);h.ret(h.call("getw",h.env.s,h.bin("int.add.wrap",p,h.env.field)));},"none");
  checked("tad218_put",[...SN,U("field"),U("value")],h=>{let p=h.call("dptr",h.env.s,h.env.node);h.ret(h.call("putw",h.env.s,h.bin("int.add.wrap",p,h.env.field),h.env.value));},"none");
  checked("tad218_common",SN,h=>{
    h.guard(h.cmp("eq",h.call("u1542_rankn_adview_header_valid",h.env.s,h.env.node),h.c(1)));
    h.guard(h.cmp("le",h.word(h.env.node,8),h.c(262144)));
    h.guard(h.cmp("eq",h.call("tad218_shape_budget",h.env.s,h.env.node),h.c(1)));
    h.guard(h.cmp("lt",h.word(h.env.node,424),h.call("getw",h.env.s,h.c(8))));
    h.guard(h.cmp("le",h.word(h.env.node,432),h.c(1)));
    h.guard(h.or(h.cmp("ne",h.word(h.env.node,432),h.c(0)),h.cmp("eq",h.word(h.env.node,424),h.c(0))));
    h.ret(h.c(1));
  });
  checked("tad218_leaf_valid",SN,h=>{
    h.guard(h.cmp("eq",h.call("tad218_common",h.env.s,h.env.node),h.c(1)));
    h.guard(h.cmp("eq",h.call("u1542_rankn_adview_base_valid",h.env.s,h.env.node),h.c(1)));
    h.guard(h.cmp("eq",h.call("u1555_rankn_typed_view_vjp_base_contiguous",h.env.s,h.env.node),h.c(1)));
    h.ret(h.c(1));
  });
  checked("tad218_view_local",SN,h=>{
    h.guard(h.cmp("eq",h.call("tad218_common",h.env.s,h.env.node),h.c(1)));
    for(const f of [24,56,80,88,160,168,176,184,248,256,264,272,280,288,296,312,328,344,352,360,368,376,384,392,400,416,440,448,456,464,472,480,488,496,504,512,520,528,536,544,552,560,568,584,592,600,608,616,624,632])
      h.guard(h.cmp("eq",h.word(h.env.node,f),h.c(0)));
    for(const [f,v] of [[40,44],[72,1],[408,1],[664,1]])
      h.guard(h.cmp("eq",h.word(h.env.node,f),h.c(v)));
    h.guard(h.cmp("le",h.word(h.env.node,208),h.c(4294967295)));
    h.bind("parent",h.word(h.env.node,48));h.guard(h.cmp("eq",h.call("tad218_common",h.env.s,h.env.parent),h.c(1)));
    h.guard(h.cmp("lt",h.word(h.env.parent,320),h.word(h.env.node,320)));
    h.guard(h.cmp("eq",h.call("u1555_rankn_typed_view_vjp_base_contiguous",h.env.s,h.env.parent),h.c(1)));
    for(const f of [576,216,224])h.guard(h.cmp("eq",h.word(h.env.node,f),h.word(h.env.parent,f)));
    h.guard(h.cmp("ge",h.word(h.env.node,232),h.word(h.env.parent,232)));
    h.bind("delta",h.bin("int.div.checked",h.bin("int.sub.wrap",h.word(h.env.node,232),h.word(h.env.parent,232)),h.c(2)));
    h.guard(h.cmp("le",h.env.delta,h.word(h.env.parent,8)));
    h.bind("available",h.bin("int.sub.wrap",h.word(h.env.parent,8),h.env.delta));
    h.guard(h.cmp("eq",h.call("rankn_geometry_count",h.env.s,h.word(h.env.node,0),h.call("rankn_shape_base",h.env.s,h.env.node),h.call("rankn_stride_base",h.env.s,h.env.node),h.word(h.env.parent,8),h.env.delta),h.bin("int.add.wrap",h.word(h.env.node,8),h.c(1))));
    h.guard(h.or(h.cmp("eq",h.word(h.env.node,8),h.c(0)),h.cmp("eq",h.call("u1555_rankn_typed_view_vjp_nonoverlap",h.env.s,h.env.node),h.c(1))));
    h.bind("leaf",h.word(h.env.node,640));
    h.guard(h.cmp("eq",h.call("tad218_leaf_valid",h.env.s,h.env.leaf),h.c(1)));
    h.guard(h.cmp("eq",h.word(h.env.leaf,320),h.word(h.env.node,648)));
    h.guard(h.cmp("lt",h.word(h.env.leaf,320),h.word(h.env.node,320)));
    h.guard(h.cmp("gt",h.word(h.env.leaf,600),h.c(0)));
    for(const f of [216,224,576])h.guard(h.cmp("eq",h.word(h.env.node,f),h.word(h.env.leaf,f)));
    h.guard(h.cmp("le",h.word(h.env.node,656),h.call("tversion",h.env.s,h.env.node)));
    h.ret(h.c(1));
  });
  checked("tad218_chain_leaf",SN,h=>{
    h.jump("loop",[h.env.s,h.env.node,h.c(0),h.c(0)]);
    h.block("loop",[U("s","mutbuf"),U("node"),U("depth"),U("leaf")]);
    h.guard(h.cmp("eq",h.call("tad218_common",h.env.s,h.env.node),h.c(1)));
    h.branch(h.cmp("eq",h.word(h.env.node,40),h.c(0)),"leaf",[h.env.s,h.env.node,h.env.leaf],"view",[h.env.s,h.env.node,h.env.depth,h.env.leaf]);
    h.block("leaf",[U("s","mutbuf"),U("node"),U("leaf")]);
    h.guard(h.cmp("eq",h.call("tad218_leaf_valid",h.env.s,h.env.node),h.c(1)));
    h.guard(h.or(h.cmp("eq",h.env.leaf,h.c(0)),h.cmp("eq",h.env.leaf,h.env.node)));
    h.ret(h.env.node);
    h.block("view",[U("s","mutbuf"),U("node"),U("depth"),U("leaf")]);
    h.guard(h.cmp("lt",h.env.depth,h.c(8)));
    h.guard(h.cmp("eq",h.call("tad218_view_local",h.env.s,h.env.node),h.c(1)));
    h.bind("root",h.word(h.env.node,640));
    h.guard(h.or(h.cmp("eq",h.env.leaf,h.c(0)),h.cmp("eq",h.env.leaf,h.env.root)));
    h.jump("loop",[h.env.s,h.word(h.env.node,48),h.bin("int.add.wrap",h.env.depth,h.c(1)),h.env.root]);
  });
  checked("tad218_chain_valid",SN,h=>h.ret(h.v("select",[h.cmp("ne",h.call("tad218_chain_leaf",h.env.s,h.env.node),h.c(0)),h.c(1),h.c(0)])),"none");
  checked("tad218_add_leaf",SN,h=>{
    h.guard(h.cmp("eq",h.call("tad218_common",h.env.s,h.env.node),h.c(1)));
    for(const f of [24,88,160,168,176,184,208,248,256,264,272,280,288,296,312,328,344,352,360,368,376,384,392,400,408,416,440,448,456,464,472,480,488,496,504,512,520,528,536,544,552,560,568,584,592,600,608,616,624,632,640,648,656,664])
      h.guard(h.cmp("eq",h.word(h.env.node,f),h.c(0)));
    for(const [f,v] of [[40,1],[72,1],[80,1],[232,0]])h.guard(h.cmp("eq",h.word(h.env.node,f),h.c(v)));
    h.bind("left",h.word(h.env.node,48));h.bind("right",h.word(h.env.node,56));
    for(const k of ["left","right"]) {
      h.bind(k+"Leaf",h.call("tad218_chain_leaf",h.env.s,h.env[k]));
      h.guard(h.cmp("ne",h.env[k+"Leaf"],h.c(0)));
      h.guard(h.cmp("eq",h.word(h.env[k],40),h.c(44)));
      h.guard(h.cmp("lt",h.word(h.env[k],320),h.word(h.env.node,320)));
      h.guard(h.cmp("eq",h.word(h.env[k],576),h.word(h.env.node,576)));
      h.guard(h.cmp("eq",h.call("typed_autograd217_shape_equal",h.env.s,h.env.node,h.env[k]),h.c(1)));
      for(const f of [216,224])h.guard(h.cmp("ne",h.word(h.env[k],f),h.word(h.env.node,f)));
    }
    h.guard(h.cmp("eq",h.env.leftLeaf,h.env.rightLeaf));
    h.ret(h.env.leftLeaf);
  });
  checked("tad218_node_valid",SN,h=>{
    h.bind("leaf",h.call("tad218_chain_leaf",h.env.s,h.env.node));
    h.branch(h.cmp("ne",h.env.leaf,h.c(0)),"yes",[],"add",[h.env.s,h.env.node]);
    h.block("yes",[]);h.ret(h.c(1));
    h.block("add",SN);h.ret(h.v("select",[h.cmp("ne",h.call("tad218_add_leaf",h.env.s,h.env.node),h.c(0)),h.c(1),h.c(0)]));
  },"none");
  return {bodies,edits,H};
};
