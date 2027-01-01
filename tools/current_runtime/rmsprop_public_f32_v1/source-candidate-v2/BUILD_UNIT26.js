function BUILD_UNIT26(input) {
 const need=(x,m)=>{if(!x)throw Error(m);};
 const exact=(raw,a,b)=>{need(raw.split(a).length===2,"single full old body");return raw.replace(a,b);};
 let out=exact(input.before,input.route_before,input.route_after);
 const names=input.additions.map(x=>/^fn (\w+)\(/.exec(x)[1]);
 const em=/^exports\(([^)]*)\)\n/m.exec(out);need(em&&names.every(n=>!em[1].split(",").includes(n)),"new exports");
 const nex="exports("+em[1]+","+names.join(",")+")\n";out=out.replace(em[0],nex);
 const oldNames=new Set((input.before.match(/^fn \w+/gm)||[]).map(x=>x.slice(3)));
 const imports=input.imports.map(x=>{need(!oldNames.has(x.name),"new import absent");return x.header.replace(/ entry\(\w+\)$/," external()")+"\n";}).join("");
 const first=/^fn[^\n]* entry\(\w+\)\n/m.exec(out);need(first,"first original body");out=out.slice(0,first.index)+imports+out.slice(first.index);
 const tail=input.additions.join("");need(out.endsWith("end\n")&&tail.endsWith("end\n"),"canonical no extra LF");
 out+=tail;
 let inverse=out.slice(0,-tail.length);need(out.endsWith(tail),"whole appended tail");
 need(inverse.split(imports).length===2,"whole new imports");inverse=inverse.replace(imports,"").replace(nex,em[0]);inverse=exact(inverse,input.route_after,input.route_before);
 need(inverse===input.before,"whole unit inverse");
 return {after:out,inverse_equal:true,new_names:names,new_imports:input.imports.map(x=>x.name),counts:{declarations:(out.match(/^fn /gm)||[]).length,definitions:(out.match(/^fn[^\n]* entry\(/gm)||[]).length,imports:(out.match(/^fn[^\n]* external\(\)/gm)||[]).length,blocks:(out.match(/^block /gm)||[]).length,instructions:out.split(" = ").length-1}};
}
