(function createPowerExactJSON(H) {
"use strict";
function need(ok,m){if(!ok)throw Error("Power exact JSON: "+m);}
function utf8(input){
 const chunks=[],points=[];let at=0;
 function flush(){if(points.length){chunks.push(String.fromCodePoint(...points));points.length=0;}}
 while(at<input.length){
  const first=input[at++];let value,continuations,minimum;
  if(first<0x80){value=first;continuations=0;minimum=0;}
  else if(first>=0xc2&&first<=0xdf){value=first&31;continuations=1;minimum=0x80;}
  else if(first>=0xe0&&first<=0xef){value=first&15;continuations=2;minimum=0x800;}
  else if(first>=0xf0&&first<=0xf4){value=first&7;continuations=3;minimum=0x10000;}
  else throw Error("invalid UTF8 lead in whole profile");
  for(let i=0;i<continuations;i++){need(at<input.length&&(input[at]&0xc0)===0x80,"complete canonical UTF8 continuation");value=(value<<6)|(input[at++]&63);}
  need(value>=minimum&&value<=0x10ffff&&!(value>=0xd800&&value<=0xdfff),"canonical UTF8 codepoint");
  points.push(value);if(points.length===4096)flush();
 }
 flush();return chunks.join("");
}
  function parseBody(raw){
    need(typeof raw==="string","JSON raw string");
    let p=0;const tokens=[];
    function ws(){while(p<raw.length&&/[ \t\r\n]/.test(raw[p]))p++;}
    function string(){
      need(raw[p]==='"',"JSON string start");const at=p++;
      while(p<raw.length){const c=raw[p++];if(c==="\\"){need(p<raw.length,"JSON escape EOF");p++;continue;}if(c==='"')return JSON.parse(raw.slice(at,p));}
      throw Error("stopped-source-decode: JSON string EOF");
    }
    function value(){
      ws();const c=raw[p];
      if(c==='"')return string();
      if(c==="{"){
        p++;ws();const out={},seen=new Set();if(raw[p]==="}"){p++;return out;}
        for(;;){
          ws();const key=string();need(!seen.has(key)&&key!=="__exact_decimal_integer__","unique nonreserved JSON object key");seen.add(key);ws();need(raw[p++]===":","JSON object colon");
          Object.defineProperty(out,key,{value:value(),enumerable:true,writable:true,configurable:true});
          ws();const separator=raw[p++];if(separator==="}")return out;need(separator===",","JSON object separator");
        }
      }
      if(c==="["){
        p++;ws();const out=[];if(raw[p]==="]"){p++;return out;}
        for(;;){out.push(value());ws();const separator=raw[p++];if(separator==="]")return out;need(separator===",","JSON array separator");}
      }
      for(const [literal,result]of [["true",true],["false",false],["null",null]]){if(raw.startsWith(literal,p)){p+=literal.length;return result;}}
      const at=p,m=/^-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?/.exec(raw.slice(p));need(m,"JSON value token");const literal=m[0];p+=literal.length;const number=Number(literal);need(Number.isFinite(number),"finite JSON number");
      if(!/[.eE]/.test(literal)){tokens.push({offset_utf16:at,lexeme:literal});return BigInt(literal);}
      return number;
    }
    const out=value();ws();need(p===raw.length,"complete JSON EOF");
    return {value:out,integer_lexemes:tokens,raw_preserved:true};
  }
return {parse:parseBody,utf8};
})
