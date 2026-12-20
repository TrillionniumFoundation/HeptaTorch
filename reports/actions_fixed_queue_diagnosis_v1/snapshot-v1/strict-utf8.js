function createStrictUtf8() {
  "use strict";
  function need(ok, message) { if (!ok) throw new Error(message); }
  function encode(text) {
    need(typeof text === "string", "exact Unicode string");
    let count = 0;
    for (let i = 0; i < text.length; i++) {
      const c = text.charCodeAt(i);
      if (c >= 0xd800 && c <= 0xdbff) {
        const d = text.charCodeAt(++i);
        need(d >= 0xdc00 && d <= 0xdfff, "unpaired high UTF-16 surrogate");
        count += 4;
      } else {
        need(c < 0xdc00 || c > 0xdfff, "unpaired low UTF-16 surrogate");
        count += c < 0x80 ? 1 : c < 0x800 ? 2 : 3;
      }
    }
    need(count <= 268435456, "bounded complete UTF-8 encoding");
    const bytes = new Uint8Array(count);
    let p = 0;
    for (let i = 0; i < text.length; i++) {
      let c = text.charCodeAt(i);
      if (c >= 0xd800 && c <= 0xdbff)
        c = 0x10000 + ((c - 0xd800) << 10) + (text.charCodeAt(++i) - 0xdc00);
      if (c < 0x80) bytes[p++] = c;
      else if (c < 0x800) {
        bytes[p++] = 0xc0 | (c >> 6); bytes[p++] = 0x80 | (c & 63);
      } else if (c < 0x10000) {
        bytes[p++] = 0xe0 | (c >> 12); bytes[p++] = 0x80 | ((c >> 6) & 63);
        bytes[p++] = 0x80 | (c & 63);
      } else {
        bytes[p++] = 0xf0 | (c >> 18); bytes[p++] = 0x80 | ((c >> 12) & 63);
        bytes[p++] = 0x80 | ((c >> 6) & 63); bytes[p++] = 0x80 | (c & 63);
      }
    }
    need(p === count, "entire UTF-8 encoding reached EOF");
    return bytes;
  }
  function decode(bytes) {
    need(bytes instanceof Uint8Array && bytes.length <= 268435456, "bounded complete UTF-8 byte array");
    let out = "", units = [];
    function put(c) {
      if (c < 0x10000) units.push(c);
      else { c -= 0x10000; units.push(0xd800 | (c >> 10), 0xdc00 | (c & 1023)); }
      if (units.length >= 16384) { out += String.fromCharCode(...units); units = []; }
    }
    for (let i = 0; i < bytes.length;) {
      const first = bytes[i++];
      if (first < 0x80) { put(first); continue; }
      let c, count, minimum;
      if (first >= 0xc2 && first <= 0xdf) { c = first & 31; count = 1; minimum = 0x80; }
      else if (first >= 0xe0 && first <= 0xef) { c = first & 15; count = 2; minimum = 0x800; }
      else if (first >= 0xf0 && first <= 0xf4) { c = first & 7; count = 3; minimum = 0x10000; }
      else throw new Error("invalid UTF-8 leading byte");
      need(i + count <= bytes.length, "truncated complete UTF-8 scalar");
      for (let j = 0; j < count; j++) {
        const next = bytes[i++];
        need(next >= 0x80 && next <= 0xbf, "invalid UTF-8 continuation byte");
        c = (c << 6) | (next & 63);
      }
      need(c >= minimum && c <= 0x10ffff && !(c >= 0xd800 && c <= 0xdfff),
        "overlong, surrogate or out-of-range UTF-8 scalar");
      put(c);
    }
    if (units.length) out += String.fromCharCode(...units);
    return out;
  }
  return Object.freeze({encode, decode});
}
