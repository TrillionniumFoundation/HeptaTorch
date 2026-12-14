(function encode(x){if(typeof x==="bigint")return String(x);if(Array.isArray(x))return"["+x.map(encode).join(",")+"]";if(x&&typeof x==="object")return"{"+Object.keys(x).sort().map(k=>JSON.stringify(k)+":"+encode(x[k])).join(",")+"}";return JSON.stringify(x);})

