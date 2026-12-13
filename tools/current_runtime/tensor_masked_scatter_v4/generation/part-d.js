function(Fn,parent) {
 const M="mutbuf",U="u64",R="readbuf",out={},f=new Fn("rankn_masked_scatter_command",[["r",R],["o",M],["s",M],["rec",U],["at",U],["floor",U]]);let a=f.a;
 const ver=f.call("getr",[a.r,f.at(a.rec,8)]),action=f.call("getr",[a.r,f.at(a.rec,16)]),one=f.c(1);
 f.branch(f.and(f.cmp("eq",ver,one),f.cmp("eq",action,one)),"reserved",[a.r,a.o,a.s,a.rec,a.at],"format",[a.s,a.o,a.at]);
 a=f.block("reserved",[["r",R],["o",M],["s",M],["rec",U],["at",U]]);
 const tail=f.bor(f.call("getr",[a.r,f.at(a.rec,48)]),f.call("getr",[a.r,f.at(a.rec,56)]));
 f.branch(f.cmp("eq",tail,f.c(0)),"self",[a.r,a.o,a.s,a.rec,a.at],"format",[a.s,a.o,a.at]);
 a=f.block("self",[["r",R],["o",M],["s",M],["rec",U],["at",U]]);
 const saved=f.get(a.s,f.c(8)),self=f.call("rankn_lookup",[a.s,f.call("getr",[a.r,f.at(a.rec,24)])]);
 f.branch(f.cmp("ne",self,f.c(0)),"mask",[a.r,a.o,a.s,a.rec,a.at,saved,self],"failed",[a.s,a.o,a.at]);
 a=f.block("mask",[["r",R],["o",M],["s",M],["rec",U],["at",U],["startnode",U],["self",U]]);
 const mask=f.call("rankn_lookup",[a.s,f.call("getr",[a.r,f.at(a.rec,32)])]);
 f.branch(f.cmp("ne",mask,f.c(0)),"source",[a.r,a.o,a.s,a.rec,a.at,a.startnode,a.self,mask],"failed",[a.s,a.o,a.at]);
 a=f.block("source",[["r",R],["o",M],["s",M],["rec",U],["at",U],["startnode",U],["self",U],["mask",U]]);
 const source=f.call("rankn_lookup",[a.s,f.call("getr",[a.r,f.at(a.rec,40)])]);
 f.branch(f.cmp("ne",source,f.c(0)),"compute",[a.o,a.s,a.at,a.startnode,a.self,a.mask,source],"failed",[a.s,a.o,a.at]);
 a=f.block("compute",[["o",M],["s",M],["at",U],["startnode",U],["self",U],["mask",U],["source",U]]);
 const node=f.call("rankn_masked_scatter_tensor",[a.s,a.self,a.mask,a.source]),handle=f.call("rankn_created_result",[a.s,node,a.startnode]);
 f.ret(f.call("rankn_masked_scatter_emit_response",[a.s,a.o,a.at,handle,f.c(0)]));
 a=f.block("format",[["s",M],["o",M],["at",U]]);f.call("terror",[a.s,f.c(7)]);f.jump("failed",[a.s,a.o,a.at]);
 a=f.block("failed",[["s",M],["o",M],["at",U]]);const zero=f.c(0);f.ret(f.call("rankn_masked_scatter_emit_response",[a.s,a.o,a.at,zero,zero]));out[f.name]=f.finish();
 out.rankn_masked_scatter_previous_command=parent.command.replace(/^fn command\(/,"fn rankn_masked_scatter_previous_command(");
 out.rankn_masked_scatter_emit_response=parent.rankn_masked_select_emit_response.replace(/^fn rankn_masked_select_emit_response\(/,"fn rankn_masked_scatter_emit_response(").replace('{"value":160}','{"value":161}');
 const command=parent.command.replace('{"value":160}','{"value":161}').replaceAll('"rankn_masked_select_command"','"rankn_masked_scatter_command"').replaceAll('"rankn_masked_select_previous_command"','"rankn_masked_scatter_previous_command"');
 return {added:out,command};
}
