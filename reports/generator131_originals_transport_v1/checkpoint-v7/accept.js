
function strictJson(text){
  let at=0,depth=0;
  function ws(){while(at<text.length&&/[\t\n\r ]/.test(text[at]))at++;}
  function str(){const start=at++;need(text[start]==='"',"JSON string start");while(at<text.length){let c=text.charCodeAt(at++);need(c>=32,"JSON string control");if(c===34)return JSON.parse(text.slice(start,at));if(c===92){need(at<text.length,"JSON escape complete");const e=text[at++];if(e==="u"){need(/^[0-9a-fA-F]{4}$/.test(text.slice(at,at+4)),"JSON Unicode escape");at+=4;}else need('"\\/bfnrt'.includes(e),"JSON escape");}}throw new Error("JSON unterminated string");}
  function value(){ws();need(++depth<=128,"bounded JSON nesting");const ch=text[at];let out;if(ch==="{"){at++;out=Object.create(null);const keys=new Set();ws();if(text[at]==="}")at++;else while(true){ws();need(text[at]==='"',"JSON object key");const key=str();need(!keys.has(key),"duplicate JSON key");keys.add(key);ws();need(text[at++]===":","JSON colon");out[key]=value();ws();const tail=text[at++];if(tail==="}")break;need(tail===",","JSON object delimiter");}}else if(ch==="["){at++;out=[];ws();if(text[at]==="]")at++;else while(true){out.push(value());ws();const tail=text[at++];if(tail==="]")break;need(tail===",","JSON array delimiter");}}else if(ch==='"')out=str();else{const m=/^(?:-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?|true|false|null)/.exec(text.slice(at));need(m,"JSON primitive");at+=m[0].length;out=JSON.parse(m[0]);need(typeof out!=="number"||(Number.isSafeInteger(out)&&!/[.eE]/.test(m[0])),"exact finite JSON integer token");}depth--;return out;}
  const out=value();ws();need(at===text.length,"complete JSON EOF");return out;
}
function acceptShards(response, manifest, prefix, hashContext, maxFiles=4) {
  need(response && response.truncated===false && response.encoding==="utf-8","complete UTF-8 H response");
  need(Array.isArray(response.files)&&response.files.length>=1&&response.files.length<=maxFiles,"complete bounded file population");
  const expected=new Map(manifest.shards.map(row=>[row.path,row]));
  const rows=response.files,seen=new Set(),accepted=[];
  let context=JSON.parse(JSON.stringify(hashContext)),index=prefix.next_text_shard,offset=prefix.durable_prefix_bytes;
  need(context.bytes===offset && sha256Final(context)===prefix.durable_prefix_sha256,"entire previous committed prefix");
  for(const row of rows){
    need(typeof row.path==="string"&&!seen.has(row.path)&&expected.has(row.path),"one known shard occurrence");seen.add(row.path);
    const want=expected.get(row.path);
    need(want.tag===prefix.archive.tag&&Number.isSafeInteger(row.size)&&row.eof===true,"same archive complete file");
    need(typeof row.text==="string"&&/^[\x00-\x7f]*$/.test(row.text),"ASCII transport payload");
    const textBytes=utf8(row.text);
    need(textBytes.length===row.size&&row.size===want.text_bytes&&sha256(textBytes)===row.sha256&&row.sha256===want.text_sha256,"whole original text size and SHA");
    need(row.version===want.text_version,"original immutable file version");
    const raw=unb64(row.text);
    need(raw.length===want.raw_bytes&&sha256(raw)===want.raw_sha256,"complete original raw shard");
    need(want.index===index&&want.offset===offset,"next exact index and raw offset");
    sha256Update(context,raw);index++;offset+=raw.length;accepted.push({...want});
  }
  const result={...prefix,durable_prefix_bytes:offset,durable_prefix_sha256:sha256Final(context),next_text_shard:index};
  need(offset<=prefix.archive.bytes,"bounded complete original archive");
  if(offset===prefix.archive.bytes){need(result.durable_prefix_sha256===prefix.archive.sha256,"entire original archive SHA");result.complete=true;}
  return {prefix:result,hashContext:context,accepted};
}
return {strictJson,acceptShards};
