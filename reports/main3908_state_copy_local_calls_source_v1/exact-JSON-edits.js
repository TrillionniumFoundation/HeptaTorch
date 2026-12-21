function capacityJsonEdits(before,after) {
 const equal=(a,b)=>JSON.stringify(a)===JSON.stringify(b),changes=[];
 function visit(a,b,path){
  if(equal(a,b))return;
  if(a&&b&&typeof a==="object"&&typeof b==="object"&&!Array.isArray(a)&&!Array.isArray(b)){
   for(const k of Object.keys(a))if(Object.hasOwn(b,k))visit(a[k],b[k],path.concat(k));else changes.push({path:path.concat(k),before_present:true,before:a[k],after_present:false});
   for(const k of Object.keys(b))if(!Object.hasOwn(a,k))changes.push({path:path.concat(k),before_present:false,after_present:true,after:b[k]});
  }else changes.push({path,before_present:true,before:a,after_present:true,after:b});
 }
 visit(JSON.parse(before),JSON.parse(after),[]);
 function apply(raw,inverse){
  let value=JSON.parse(raw);
  for(const r of inverse?[...changes].reverse():changes){
   const from=inverse?"after":"before",to=inverse?"before":"after";let parent=value;
   if(!r.path.length){if(!equal(value,r[from]))throw Error("whole JSON current value mismatch");value=r[to];continue;}
   for(const k of r.path.slice(0,-1))parent=parent[k];
   const key=r.path.at(-1),has=Object.hasOwn(parent,key);
   if(has!==r[from+"_present"]||(has&&!equal(parent[key],r[from])))throw Error("complete JSON exact value "+r.path.join("/"));
   if(r[to+"_present"])parent[key]=r[to];else delete parent[key];
  }
  function order(value,template){
   if(Array.isArray(template)){if(!Array.isArray(value)||value.length!==template.length)throw Error("JSON array order");return template.map((x,i)=>order(value[i],x));}
   if(template&&typeof template==="object"){if(!value||Array.isArray(value)||typeof value!=="object"||Object.keys(value).length!==Object.keys(template).length)throw Error("JSON complete keys");const out={};for(const k of Object.keys(template)){if(!Object.hasOwn(value,k))throw Error("JSON key");out[k]=order(value[k],template[k]);}return out;}
   if(!Object.is(value,template))throw Error("JSON full scalar");return value;
  }
  return JSON.stringify(order(value,JSON.parse(inverse?before:after)),null,2)+"\n";
 }
 if(apply(before,false)!==after||apply(after,true)!==before)throw Error("whole JSON exact forward/reverse");
 return{before,after,complete_field_edits:changes,whole_forward:true,whole_inverse:true,explicit_complete_key_order_preserved:true};
}
