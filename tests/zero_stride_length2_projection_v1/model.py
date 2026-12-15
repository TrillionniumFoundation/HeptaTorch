"""Independent integer IEEE projection for the proposed opcode 215 pair sum.

No Python floating-point arithmetic, Torch import, HIA helper, or native child is
used. Finite inputs are added as exact integer powers of two, rounded to binary32,
then rounded to the destination format, both using nearest-even.
"""

FORMATS={"Half":(10,5,15),"BFloat16":(7,8,127),"Float32":(23,8,127)}


def decode(word,format_name):
    fraction_bits,exponent_bits,bias=FORMATS[format_name]
    sign=-1 if word>>(fraction_bits+exponent_bits) else 1
    field=(word>>fraction_bits)&((1<<exponent_bits)-1)
    fraction=word&((1<<fraction_bits)-1)
    if field==(1<<exponent_bits)-1:
        return ("nan" if fraction else "infinity"),sign,0,0
    if field==0:
        return "finite",sign,fraction,1-bias-fraction_bits
    return "finite",sign,(1<<fraction_bits)|fraction,field-bias-fraction_bits


def round_even_shift(integer,shift):
    assert integer>=0
    if shift<=0:
        return integer<<(-shift)
    denominator=1<<shift
    quotient,remainder=divmod(integer,denominator)
    if remainder*2>denominator or remainder*2==denominator and quotient&1:
        quotient+=1
    return quotient


def round_format(integer,exponent,format_name):
    fraction_bits,exponent_bits,bias=FORMATS[format_name]
    if integer==0:
        return 0
    sign=(1<<(fraction_bits+exponent_bits)) if integer<0 else 0
    magnitude=abs(integer)
    top=magnitude.bit_length()-1+exponent
    quantum=max(top-fraction_bits,1-bias-fraction_bits)
    significand=round_even_shift(magnitude,quantum-exponent)
    if significand==0:
        return sign
    if significand>=(1<<(fraction_bits+1)):
        assert significand==(1<<(fraction_bits+1))
        significand>>=1
        quantum+=1
    if significand<(1<<fraction_bits):
        assert quantum==1-bias-fraction_bits
        return sign|significand
    field=quantum+fraction_bits+bias
    if field>=(1<<exponent_bits)-1:
        return sign|(((1<<exponent_bits)-1)<<fraction_bits)
    assert 1<=field<(1<<exponent_bits)-1
    return sign|(field<<fraction_bits)|(significand-(1<<fraction_bits))


def pair_sum(a,b,dtype):
    assert dtype in ("Half","BFloat16") and 0<=a<=0xffff and 0<=b<=0xffff
    ka,sa,ma,ea=decode(a,dtype)
    kb,sb,mb,eb=decode(b,dtype)
    if ka=="nan" or kb=="nan":
        return ((a if ka=="nan" else b)|0x0200) if dtype=="Half" else 0x7fc0
    if ka==kb=="infinity" and sa!=sb:
        return 0xfe00 if dtype=="Half" else 0x7fc0
    if ka=="infinity" or kb=="infinity":
        return a if ka=="infinity" else b
    common=min(ea,eb)
    exact=(sa*ma<<(ea-common))+(sb*mb<<(eb-common))
    float32=round_format(exact,common,"Float32")
    kind,sign,significand,exponent=decode(float32,"Float32")
    if kind=="infinity":
        return (0x8000 if sign<0 else 0)|(0x7c00 if dtype=="Half" else 0x7f80)
    assert kind=="finite"
    result=round_format(sign*significand,exponent,dtype)
    # The leading and final positive-zero additions make exact cancellation and
    # a pair of signed zeros positive zero under the fixed nearest-even mode.
    return 0 if result&0x7fff==0 else result
