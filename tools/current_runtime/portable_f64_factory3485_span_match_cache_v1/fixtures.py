"""Synthetic source envelopes for pure Python parser comparison only."""
HEADER=b"hia-asm.v1 hepta.hia.program.v8 heptatorch_runtime\n"
class BytesSubclass(bytes):pass
def function(index,body=b""):
    return (b"fn f"+str(index).encode()+b"() -> () effects() entry(b0)\n"
            b"block b0()\n"+body+b"  ret()\nend\n")
def program(count,body=b""):
    return HEADER+b"".join(function(i,body if i==0 else b"")for i in range(count))
def fixtures(kind):
    count=2 if kind=="factory"else 3485
    raw=program(count);one=function(0);last=function(count-1);first_end=len(HEADER)+len(one)
    rows=[
        ("valid",raw),("same-exact-bytes-copy",bytes(bytearray(raw))),
        ("header-only",HEADER),("empty",b""),("wrong-header",b"wrong\n"+raw[len(HEADER):]),
        ("header-crlf",HEADER[:-1]+b"\r\n"+raw[len(HEADER):]),
        ("no-header-newline",HEADER[:-1]+raw[len(HEADER):]),
        ("gap-before-first",HEADER+b"gap\n"+raw[len(HEADER):]),
        ("gap-after-first",raw[:first_end]+b"gap\n"+raw[first_end:]),
        ("trailing-gap",raw+b"gap\n"),("missing-final-newline",raw[:-1]),("missing-final-end",raw[:-4]),
        ("unterminated-first",raw[:len(HEADER)]+one.replace(b"end\n",b"",1)+raw[first_end:]),
        ("duplicate-first",HEADER+one+one+raw[first_end:]),("duplicate-last",raw+last),
        ("name-digit",raw.replace(b"fn f0(",b"fn 0bad(",1)),
        ("name-nonascii",raw.replace(b"fn f0(",b"fn \xff(",1)),
        ("name-space",raw.replace(b"fn f0(",b"fn bad name(",1)),
        ("name-underscore",raw.replace(b"fn f0(",b"fn _valid(",1)),
        ("header-other-parameters",raw.replace(b"f0()",b"f0(a:u64,b:mutbuf)",1)),
        ("reversed-function-order",HEADER+b"".join(function(i)for i in reversed(range(count)))),
        ("body-fn-like-line",program(count,b"fn nested() without terminal marker\n")),
        ("body-embedded-end",program(count,b"end\n")),("body-nonascii",program(count,b"; \xff\xfe\x80\n")),
        ("duplicate-early-large-tail",HEADER+one+one+b"".join(function(i)for i in range(2,5000))),
        ("type-none",None),("type-bool",False),("type-integer",7),("type-string",raw.decode()),
        ("type-bytearray",bytearray(raw)),("type-memoryview",memoryview(raw)),
        ("type-bytes-subclass",BytesSubclass(raw)),("type-list",[raw]),("type-dict",{"raw":raw}),
    ]
    for size in (0,1,2,3,16,64,3484,3485,3486):rows.append(("function-count-"+str(size),program(size)))
    byte_values=range(256)if kind=="factory"else (0,9,10,13,32,34,39,40,41,59,61,92,127,128,255)
    for value in byte_values:rows.append(("body-byte-"+str(value),program(count,b";"+bytes([value])+b"\n")))
    rows.append(("shifted-full-match-spans",HEADER+b"\n"+raw[len(HEADER):]))
    rows.append(("same-length-body-mutation",raw.replace(b"ret()",b"add()",1)))
    return rows
