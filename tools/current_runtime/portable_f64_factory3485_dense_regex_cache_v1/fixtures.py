"""Finite synthetic source envelopes; never compile or execute HIA."""
HEADER=b"hia-asm.v1 hepta.hia.program.v8 fixture\n"
def function(name=b"f",blocks=None,parameters=b"",results=b"",effects=b"",body=b""):
    if blocks is None:blocks=b"block b0()\n"
    return (b"fn "+name+b"("+parameters+b") -> ("+results+b") effects("+effects+
            b") entry(b0)\n"+blocks+body+b"end\n")
def external(name=b"g"):
    return b"fn "+name+b"() -> () effects() external()\n"
def program(body,exports=None):
    return HEADER+(b"" if exports is None else b"exports("+exports+b")\n")+body
def fixtures():
    f=function()
    params=lambda n:b",".join(b"p"+str(i).encode()+b":u64" for i in range(n))
    blocks=lambda n:b"".join(b"block b"+str(i).encode()+b"()\n" for i in range(n))
    call=b' v0 = call() {"function":"g"}\n'
    rows=[
        ("aggregate-one",program(f),False),("unit-one",program(f,b"f"),True),
        ("aggregate-unit-0",program(f),0),("unit-unit-1",program(f,b"f"),1),
        ("empty",b"",False),("wrong-header",b"wrong\n"+f,False),
        ("header-only",HEADER,False),("unterminated-export",HEADER+b"exports(f\n"+f,True),
        ("duplicate-export",program(f,b"f,f"),True),
        ("invalid-export",program(f,b"f bad"),True),("nonascii-export",program(f,b"\xff"),True),
        ("unit-no-export",program(f),True),("aggregate-with-export",program(f,b"f"),False),
        ("missing-export-definition",program(f,b"missing"),True),
        ("two",program(f+function(b"g")),False),("reverse",program(function(b"g")+f),False),
        ("duplicate-definition",program(f+f),False),
        ("invalid-parameter",program(function(parameters=b"bad parameter")),False),
        ("parameters-16",program(function(parameters=params(16))),False),
        ("parameters-17",program(function(parameters=params(17))),False),
        ("results-3",program(function(results=b"u64,u64,u64")),False),
        ("results-4",program(function(results=b"u64,u64,u64,u64")),False),
        ("duplicate-effect",program(function(effects=b"heap,heap")),False),
        ("effect-order",program(function(effects=b"write,read")),False),
        ("unterminated-function",program(f[:-4]),False),("unparsed-tail",program(f)+b"tail",False),
        ("no-block",program(function(blocks=b"")),False),
        ("invalid-block-name",program(function(blocks=b"block 0bad()\n")),False),
        ("block-crlf",program(function(blocks=b"block b0()\r\n")),False),
        ("duplicate-block-accepted-envelope",program(function(blocks=b"block b0()\nblock b0()\n")),False),
        ("block-parameters-16",program(function(blocks=b"block b0("+params(16)+b")\n")),False),
        ("block-parameters-17",program(function(blocks=b"block b0("+params(17)+b")\n")),False),
        ("blocks-per-function-256",program(function(blocks=blocks(256))),False),
        ("blocks-per-function-257",program(function(blocks=blocks(257))),False),
        ("missing-call-target",program(function(body=b" v0 = call()\n")),False),
        ("unmatched-call-target",program(function(body=b' {"function":"g"}\n')),False),
        ("malformed-call-target",program(function(body=b' v0 = call() {"function":"1bad"}\n')),False),
        ("aggregate-undeclared-call",program(function(body=call)),False),
        ("unit-undeclared-call",program(function(body=call),b"f"),True),
        ("unit-declared-import",program(external()+function(body=call),b"f"),True),
        ("aggregate-import-rejected",program(external()+function(body=call)),False),
        ("imports-only",program(external()),False),
        ("duplicate-call-target-set",program(external()+function(body=call+call),b"f"),True)]
    for n in (256,257):
        body=b"".join(function(b"f"+str(i).encode()) for i in range(n))
        rows.append(("unit-functions-"+str(n),program(body,b"f0"),True))
    body=b"".join(function(b"f"+str(i).encode(),blocks=blocks(256)) for i in range(10))
    rows += [("unit-blocks-2560",program(body,b"f0"),True),
             ("unit-blocks-2561",program(body+function(b"more"),b"f0"),True)]
    for n in (8192,8193):
        rows.append(("unit-instructions-"+str(n),program(function(body=b" v0 = constant()\n"*n),b"f"),True))
    base=program(function(body=b";\n"),b"f")
    for n in (1<<20,(1<<20)+1):
        rows.append(("unit-source-bytes-"+str(n),program(function(body=b";"+b"x"*(n-len(base))+b"\n"),b"f"),True))
    for value in range(256):
        body=function(body=b";"+bytes([value])+b"\n")
        rows.append(("body-byte-"+str(value)+"-aggregate",program(body),False))
        rows.append(("body-byte-"+str(value)+"-unit",program(body,b"f"),True))
    return rows
