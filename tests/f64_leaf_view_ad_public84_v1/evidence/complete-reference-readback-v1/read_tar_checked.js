function read_tar_checked(raw){
 const need=(v,m)=>{if(!v)throw Error(m)},out=new Map;need(raw.length%512===0,"tar length");
 const ascii=(p,n)=>{let t="";for(let i=p;i<p+n&&raw[i];i++){need(raw[i]<128,"ASCII tar header");t+=String.fromCharCode(raw[i]);}return t;};
 const oct=(p,n)=>{const s=ascii(p,n).trim();need(/^[0-7]*$/.test(s),"octal tar number");const v=s?parseInt(s,8):0;need(Number.isSafeInteger(v),"safe tar integer");return v;};
 let p=0;
 while(p+512<=raw.length){
  let zero=true;for(let i=p;i<p+512;i++)if(raw[i]){zero=false;break;}
  if(zero){need(raw.length-p>=1024,"two terminal tar blocks");for(let i=p;i<raw.length;i++)need(raw[i]===0,"exact tar trailing zeros");return out;}
  let sum=0;for(let i=0;i<512;i++)sum+=(i>=148&&i<156)?32:raw[p+i];need(sum===oct(p+148,8),"tar header checksum");
  let name=ascii(p,100),prefix=ascii(p+345,155);if(prefix)name=prefix+"/"+name;
  need(name&&!name.startsWith("/")&&!name.includes("\\")&&name.split("/").every(x=>x&&x!=="."&&x!==".."),"relative safe tar name");
  need(!out.has(name),"unique tar member");need(raw[p+156]===0||raw[p+156]===48,"regular tar file only");need(ascii(p+157,100)==="","no tar links");
  const size=oct(p+124,12),mode=oct(p+100,8);need(mode<=511,"ordinary tar mode");need(p+512+size<=raw.length,"bounded tar member");
  const body=raw.slice(p+512,p+512+size);out.set(name,{bytes:body,mode});
  const end=p+512+Math.ceil(size/512)*512;for(let i=p+512+size;i<end;i++)need(raw[i]===0,"tar zero padding");p=end;
 }
 throw Error("missing tar EOF");
}
