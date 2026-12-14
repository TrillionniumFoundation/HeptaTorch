#!/usr/bin/env python3
"""Independent exact-integer length-two Float32 reduction for original6/18."""
SCOPE="zero_stride215"
OPCODE=215
NEW_INDICES=(6,18)
FUNCTIONS = 2019
SOURCE_SHA = "0fe1797f90f92ea68f64faf1b635b0972cf518cc8cb9cf1981cb370df2fb4eb6"
NATIVE_SHA = "babf7da52f792343832492dd0e0134bf879a04d29e268cc67dcc3d630268584c"
BUILD_READER = "tests/typed_view_vjp_combined_v1/build_binding.py"
BUILD_READER_SHA = "14a5f6d453f120ab366374f6b85bc3260b6b262e289767cf5e25c23dbd7150d5"
def need(ok,message):
    if not ok:raise ValueError(message)

def _parts(word, fraction, exponent):
    mask = (1 << fraction) - 1
    fraction_value = word & mask
    exp = (word >> fraction) & ((1 << exponent) - 1)
    sign = word >> (fraction + exponent)
    if exp == (1 << exponent) - 1:
        return ("nan" if fraction_value else "inf"), sign, 0
    magnitude = fraction_value if exp == 0 else ((1 << fraction) + fraction_value) << (exp - 1)
    return "finite", sign, -magnitude if sign else magnitude

def _round_units(value, fraction, exponent, negative_zero=False):
    """RNE using exact integers in units of the target's least subnormal."""
    sign = int(value < 0 or (value == 0 and negative_zero))
    sign_word = sign << (fraction + exponent)
    value = abs(value)
    if value < (1 << fraction):
        return sign_word | value
    shift = value.bit_length() - 1 - fraction
    significand = value >> shift
    if shift:
        remainder = value - (significand << shift)
        midpoint = 1 << (shift - 1)
        significand += int(remainder > midpoint or (remainder == midpoint and significand & 1))
    exp = shift + 1
    if significand == 1 << (fraction + 1):
        significand >>= 1
        exp += 1
    if exp >= (1 << exponent) - 1:
        return sign_word | (((1 << exponent) - 1) << fraction)
    return sign_word | (exp << fraction) | (significand - (1 << fraction))

def sum_pair32(left,right,dtype):
    """Float32 accumulation followed by one Half/BF16 RNE conversion.

    Decode to exact least-subnormal integers, round the exact sum to F32,
    then round its exact value to the destination. Positive-zero initialization
    removes negative zero. NaN ordering is explicitly represented and remains
    subject to the separate fixed-reference boundary observations.
    """
    need(dtype in (5,6) and 0<=left<=65535 and 0<=right<=65535,"two complete IEEE16 words")
    fraction,exponent=(10,5) if dtype==5 else (7,8)
    infinity=((1<<exponent)-1)<<fraction
    quiet=infinity|(1<<(fraction-1))
    ka,sa,va=_parts(left,fraction,exponent)
    kb,sb,vb=_parts(right,fraction,exponent)
    if ka=="nan" or kb=="nan":
        if dtype==6:return quiet
        return (left if ka=="nan" else right)|(1<<(fraction-1))
    if ka==kb=="inf" and sa!=sb:return (0x8000|quiet) if dtype==5 else quiet
    if ka=="inf":return (sa<<15)|infinity
    if kb=="inf":return (sb<<15)|infinity
    unit_shift=125 if dtype==5 else 16
    rounded32=_round_units((va+vb)<<unit_shift,23,8,False)
    kind,sign,units=_parts(rounded32,23,8)
    if kind=="inf":return (sign<<15)|infinity
    need(kind=="finite" and units%(1<<unit_shift)==0,"exact representable F32 intermediate")
    return _round_units(units//(1<<unit_shift),fraction,exponent,False)

def project(spec,reference):
    import math
    import integer_geometry_v2 as geometry
    need(spec["index"] in NEW_INDICES and spec["kind"]=="view_stride0"
         and spec["implementation_domain"]=="unsupported" and not spec["seed_alias"],
         "only original6/18 expansion recipes; original labels unchanged")
    base,view,seed=spec["base"],spec["view"],spec["seed"]
    base_raw,base_addresses=geometry.validate_descriptor(base,"215 complete base")
    seed_raw,seed_addresses=geometry.validate_descriptor(seed,"215 complete seed")
    view_addresses=geometry.checked_layout(view["shape"],view["strides"],
        2*view["storage_offset_elements"],2,len(base_raw),"215 complete view")
    need(base["dtype"]==seed["dtype"] and base["dtype"] in (5,6)
         and seed["shape"]==view["shape"] and len(seed_addresses)==len(view_addresses),
         "complete original dtype/shape")
    need(5<=len(base["shape"])<=64 and 5<=len(view["shape"])<=64
         and geometry.contiguous(base["shape"],base["strides"])
         and 0<len(view_addresses)<=len(base_addresses)<=262144
         and len(set(base_addresses))==len(base_addresses),"bounded contiguous base")
    axes=[i for i,(n,s) in enumerate(zip(view["shape"],view["strides"])) if n>1 and s==0]
    need(len(axes)==1 and view["shape"][axes[0]]==2,"one expanded axis of extent2")
    tail=math.prod(view["shape"][axes[0]+1:])
    positions={address:i for i,address in enumerate(base_addresses)}
    need(all(address in positions for address in view_addresses),"every original view address visible")
    result=[0]*len(base_addresses);selected=[];pairs=[]
    for reduced in range(len(view_addresses)//2):
        outer,inner=divmod(reduced,tail)
        first=outer*2*tail+inner
        second=first+tail
        address=view_addresses[first]
        need(address==view_addresses[second],"actual expansion pairs")
        position=positions[address]
        need(position not in selected,"all remaining dimensions injective")
        words=[int.from_bytes(seed_raw[a:a+2],"little") for a in (seed_addresses[first],seed_addresses[second])]
        value=sum_pair32(*words,base["dtype"])
        result[position]=value;selected.append(position)
        pairs.append(dict(first_index=first,second_index=second,input_words=words,
                          output_word=value,base_logical_index=position))
    selected_set=set(selected)
    return dict(base_logical_addresses_bytes=base_addresses,
        view_logical_addresses_bytes=view_addresses,seed_logical_addresses_bytes=seed_addresses,
        base_storage_offset_bytes=2*base["storage_offset_elements"],
        selected_base_logical_indices=selected,
        zero_base_logical_indices=[i for i in range(len(base_addresses)) if i not in selected_set],
        numerical_expected=b"".join(word.to_bytes(2,"little") for word in result).hex(),
        expected_dtype=geometry.DTYPE_NAMES[base["dtype"]],expected_shape=base["shape"],
        normalized_export_strides=geometry.canonical_strides(base["shape"]),
        exact_integer_pair_derivation=pairs,
        scope="opcode215 one length-two expanded axis with Float32 intermediate",
        host_floating_point_arithmetic_used=False,
        original_implementation_label=spec["implementation_domain"])
