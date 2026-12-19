"use strict";
/*
 * Exact dyadic reference for Adam floating step increment.
 * This file is a source-only reference, independent of the HIA implementation.
 * It does not establish native execution, PyTorch conformance, or outer admission.
 * NaN results are classified without prescribing a payload.
 */
function buildStepWordOracle() {
  const formats = Object.freeze({
    f32: Object.freeze({bits:32, fraction:23, exponent:8, bias:127}),
    f64: Object.freeze({bits:64, fraction:52, exponent:11, bias:1023})
  });
  function format(name) {
    const f = formats[name];
    if (!f) throw new Error("unsupported reference format");
    return f;
  }
  function wordValue(value, f) {
    if (typeof value === "string") {
      if (!new RegExp("^[0-9a-fA-F]{" + f.bits / 4 + "}$").test(value))
        throw new Error("canonical fixed-width hexadecimal word required");
      value = BigInt("0x" + value);
    }
    if (typeof value !== "bigint" || value < 0n || value >= (1n << BigInt(f.bits)))
      throw new Error("word outside format");
    return value;
  }
  function hex(value, f) { return value.toString(16).padStart(f.bits / 4, "0"); }
  function decode(value, name) {
    const f = format(name), word = wordValue(value, f);
    const sign = (word >> BigInt(f.bits - 1)) !== 0n;
    const fractionMask = (1n << BigInt(f.fraction)) - 1n;
    const fraction = word & fractionMask;
    const exponentBits = Number((word >> BigInt(f.fraction)) & ((1n << BigInt(f.exponent)) - 1n));
    const exponentMax = (1 << f.exponent) - 1;
    if (exponentBits === exponentMax)
      return {word,sign,category:fraction === 0n ? "infinity" : "nan",coefficient:null,exponent:null};
    const coefficient = exponentBits === 0 ? fraction : (1n << BigInt(f.fraction)) + fraction;
    const exponent = (exponentBits === 0 ? 1 : exponentBits) - f.bias - f.fraction;
    return {word,sign,category:coefficient === 0n ? "zero" : exponentBits === 0 ? "subnormal" : "normal",coefficient,exponent};
  }
  function roundedShift(magnitude, shift) {
    if (shift <= 0) return magnitude << BigInt(-shift);
    const divisor = 1n << BigInt(shift);
    const quotient = magnitude / divisor, remainder = magnitude % divisor;
    const twice = remainder * 2n;
    return quotient + (twice > divisor || (twice === divisor && quotient % 2n === 1n) ? 1n : 0n);
  }
  function packDyadic(sign, magnitude, exponent, name) {
    const f = format(name);
    if (typeof sign !== "boolean" || typeof magnitude !== "bigint" || magnitude < 0n ||
        !Number.isSafeInteger(exponent)) throw new Error("invalid exact dyadic");
    const signWord = sign ? 1n << BigInt(f.bits - 1) : 0n;
    if (magnitude === 0n) return hex(signWord, f);
    const highest = magnitude.toString(2).length - 1;
    let unbiased = highest + exponent;
    const minimum = 1 - f.bias, maximum = f.bias;
    const implicit = 1n << BigInt(f.fraction);
    if (unbiased < minimum) {
      const subnormal = roundedShift(magnitude, minimum - f.fraction - exponent);
      if (subnormal > implicit) throw new Error("subnormal rounding invariant");
      return hex(signWord | subnormal, f);
    }
    let significand = roundedShift(magnitude, highest - f.fraction);
    if (significand === implicit * 2n) { significand /= 2n; unbiased++; }
    if (unbiased > maximum)
      return hex(signWord | (((1n << BigInt(f.exponent)) - 1n) << BigInt(f.fraction)), f);
    if (significand < implicit || significand >= implicit * 2n)
      throw new Error("normal rounding invariant");
    return hex(signWord | (BigInt(unbiased + f.bias) << BigInt(f.fraction)) | (significand - implicit), f);
  }
  function addOne(value, name) {
    const f = format(name), decoded = decode(value, name);
    if (decoded.category === "nan") return {category:"nan",word:null};
    if (decoded.category === "infinity") return {category:"infinity",word:hex(decoded.word,f)};
    const commonExponent = Math.min(decoded.exponent, 0);
    const signed = decoded.sign ? -decoded.coefficient : decoded.coefficient;
    const total = (signed << BigInt(decoded.exponent - commonExponent)) + (1n << BigInt(-commonExponent));
    const result = packDyadic(total < 0n, total < 0n ? -total : total, commonExponent, name);
    return {category:decode(result,name).category,word:result};
  }
  function widen32(value) {
    const d = decode(value, "f32");
    if (d.category === "nan") return null;
    if (d.category === "infinity") return d.sign ? "fff0000000000000" : "7ff0000000000000";
    return packDyadic(d.sign,d.coefficient,d.exponent,"f64");
  }
  function exponentValid64(value) {
    const d = decode(value, "f64");
    if (d.sign || d.category === "nan" || d.category === "infinity") return false;
    if (d.coefficient === 0n) return true;
    return d.exponent >= 0 || d.coefficient % (1n << BigInt(-d.exponent)) === 0n;
  }
  function stepWord(original, name) {
    const before = decode(original,name), after = addOne(original,name);
    const updated64 = after.word === null ? null : name === "f32" ? widen32(after.word) : after.word;
    const valid = updated64 !== null && exponentValid64(updated64);
    const accepted = valid && updated64 !== "0000000000000000";
    return {
      format:name, original_word:hex(before.word,format(name)), original_class:before.category,
      updated_native_word:after.word, updated_class:after.category, updated64_word:updated64,
      validator_accepts_updated:valid, helper_status:accepted ? "accepted" : "error",
      error_code:accepted ? null : 7, stored_step_mutated:false, outer_entry_admission:"not_evaluated"
    };
  }
  function hostAddOne(value,name) {
    const f = format(name), word = wordValue(value,f), view = new DataView(new ArrayBuffer(8));
    let number;
    if (name === "f32") { view.setUint32(0,Number(word),false); number=view.getFloat32(0,false); view.setFloat32(0,number+1,false); }
    else { view.setBigUint64(0,word,false); number=view.getFloat64(0,false); view.setFloat64(0,number+1,false); }
    if (Number.isNaN(number)) return {category:"nan",word:null};
    const result = name === "f32" ? BigInt(view.getUint32(0,false)) : view.getBigUint64(0,false);
    const resultWord = hex(result,f);
    return {category:decode(resultWord,name).category,word:resultWord};
  }
  return Object.freeze({decode,packDyadic,addOne,widen32,exponentValid64,stepWord,hostAddOne});
}
if (typeof module !== "undefined" && module.exports) module.exports = {buildStepWordOracle};
