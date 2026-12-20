"""Derive original16 opcodes from every native emission site and encoder.

Reference payloads and handles remain arbitrary. The theorem only proves the
original opcode domain; it gives no dtype, descriptor, memory or native result.
"""
import ast,json,struct
from _heptatorch_original_command_v1_common import need,sha
MANIFEST='28ebdd8182315916c6caa58220f3225fae30050038b2419f674d28ddcad9639b'
RECIPES=['tests/tensor_to_original16_review/replay_as_strided_'+x+'.py'for x in ['copy4','reduction4','lanes2','branches6']]
OBSERVER='tests/tensor_to_original16_review/native_observer09.py'
PROTOCOL='tests/retained_nonleaf_review/protocol.py'
OWNER='tests/retained_nonleaf_review/owner_client.py'
def normalized(node):return ast.dump(node,include_attributes=False)
def defn(tree,name,owner=None):
 pool=tree.body if owner is None else next(n for n in tree.body if isinstance(n,ast.ClassDef)and n.name==owner).body
 rows=[n for n in pool if isinstance(n,ast.FunctionDef)and n.name==name];need(len(rows)==1,'one whole function '+str(owner)+'.'+name);return rows[0]
def exact_function(node,expected):
 want=ast.parse(expected).body[0];need(normalized(node)==normalized(want),'complete explicit transport encoding lemma '+node.name)
 return dict(name=node.name,complete_ast=normalized(node),relation='Input command first word preserved modulo 2**64; caller first words are small nonnegative literals.')
PACKET='''def packet(commands):
    end = 32 + 64 * len(commands)
    data = bytearray(); records = bytearray()
    for command in commands:
        assert 1 <= len(command) <= 8
        words = []
        for word in command:
            if isinstance(word, Payload):
                while (end + len(data)) % word.alignment: data.append(0)
                words.append(end + len(data)); data.extend(word.data)
            else:
                words.append(int(word) & ((1 << 64) - 1))
        records.extend(struct.pack('<8Q', *words, *([0] * (8 - len(words)))))
    body = b'HTORCH03' + struct.pack('<3Q', len(commands), end + len(data), 0) + records + data
    assert len(body) <= MIB
    return bytes(body)
'''
RUN='''def run(self, commands):
    status, records = parse(self.exchange(packet(commands)))
    assert status == 0 and len(records) == len(commands), (status, records)
    assert [record['opcode'] for record in records] == [command[0] for command in commands]
    return records
'''
ONE='''def one(self,*cmd):return self.s.run([cmd])[0]
'''
EXCHANGE='''def exchange(self,body):
    self.send(REQUEST_MAGIC+struct.pack('<Q',len(body))+body)
    return self.receive()
'''
RECIPE_ONE='''def one(*command):
    return native.one(*command)
'''
def literal(node):
 need(isinstance(node,ast.Constant)and type(node.value)is int,'literal complete opcode');return node.value
def command_rows(node):
 need(isinstance(node,ast.List),'explicit complete command list');rows=[]
 for command in node.elts:
  need(isinstance(command,ast.Tuple)and 1<=len(command.elts)<=8,'explicit command tuple');rows.append(literal(command.elts[0]))
 return rows
def flatten_add(node):return flatten_add(node.left)+flatten_add(node.right)if isinstance(node,ast.BinOp)and isinstance(node.op,ast.Add)else[node]
def raw_header(node):
 prefix=[];segments=[]
 for part in flatten_add(node):
  if isinstance(part,ast.Constant)and isinstance(part.value,bytes):prefix.extend(part.value);segments.append(dict(kind='literal',bytes=len(part.value),hex=part.value.hex()))
  elif isinstance(part,ast.Call)and ast.unparse(part.func)=='struct.pack':
   need(part.args and isinstance(part.args[0],ast.Constant)and part.args[0].value in('<3Q','<8Q'),'fixed-width pre-payload pack')
   count=int(part.args[0].value[1:-1]);need(len(part.args)==count+1 and not part.keywords and not any(isinstance(n,ast.Starred)for n in part.args),'complete pre-payload arguments')
   values=[]
   for value in part.args[1:]:
    v=value.value if isinstance(value,ast.Constant)and type(value.value)is int and 0<=value.value<(1<<64)else None
    values.append(v);prefix.extend(struct.pack('<Q',v)if v is not None else[None]*8)
   segments.append(dict(kind='fixed-little-endian-u64-pack',format=part.args[0].value,field_values=values,ast=normalized(part)))
  else:break
  if len(prefix)>=96:break
 need(len(prefix)==96 and prefix[:8]==list(b'HTORCH03'),'raw tensor prefix located before variable payload')
 def word(at):
  values=prefix[at:at+8];need(len(values)==8 and None not in values,'complete literal header field');return int.from_bytes(bytes(values),'little')
 need(word(8)==1 and word(24)==0,'one raw command and zero reserved header')
 return dict(opcode=word(32),command_count=1,command_start=32,record_bytes=64,payload_starts_at_or_after=96,segments=segments)

def recipe(raw,name):
 tree=ast.parse(raw);parent={c:n for n in ast.walk(tree)for c in ast.iter_child_nodes(n)};sites=[];one_def=[];packet_uses=[];packet_def=[];native_stores=[]
 allowed={'native.finish','native.memory','native.one','native.s.exchange','native.s.frames','native.s.owner','native.w.Payload','native.w.meta','native.w.packet','native.w.parse'}
 for node in ast.walk(tree):
  if isinstance(node,ast.FunctionDef)and node.name=='one':one_def.append(node)
  if isinstance(node,ast.Name)and node.id=='native':
   if isinstance(node.ctx,ast.Store):native_stores.append(node)
   else:need(isinstance(parent.get(node),ast.Attribute),'native transport object never passed or aliased')
  if isinstance(node,ast.Attribute):
   root=node
   while isinstance(root,ast.Attribute):root=root.value
   if isinstance(root,ast.Name)and root.id=='native':
    need(isinstance(node.ctx,ast.Load),'no transport attribute assignment')
    if not isinstance(parent.get(node),ast.Attribute):
     text=ast.unparse(node);need(text in allowed,'every native access belongs to the complete fixed surface')
     need(text=='native.s.frames'or isinstance(parent.get(node),ast.Call)and parent[node].func is node,'transport method never aliased')
  if isinstance(node,ast.Name)and node.id=='one':
   need(isinstance(node.ctx,ast.Load),'recipe forwarding function never rebound')
   need(isinstance(parent.get(node),ast.Call)and parent[node].func is node,'recipe forwarding function never aliased')
  if isinstance(node,ast.Name)and node.id=='packet':
   if isinstance(node.ctx,ast.Load):packet_uses.append(node)
   else:packet_def.append(node)
  if isinstance(node,ast.Call):
   target=ast.unparse(node.func)
   if target=='one':
    need(node.args and not node.keywords,'complete explicit command tuple');op=literal(node.args[0]);sites.append(dict(line=node.lineno,kind='literal-one-command',opcodes=[op],complete_call=ast.unparse(node)))
   elif target=='native.w.packet':
    need(len(node.args)==1 and not node.keywords,'complete packet arguments');ops=command_rows(node.args[0]);sites.append(dict(line=node.lineno,kind='literal-command-list',opcodes=ops,complete_call=ast.unparse(node)))
   elif target=='native.s.exchange':
    need(len(node.args)==1 and not node.keywords,'complete direct exchange');argument=node.args[0]
    need(isinstance(argument,ast.Name)and argument.id=='packet'or isinstance(argument,ast.Call)and ast.unparse(argument.func)=='native.w.packet','no other native request emitter')
 need(len(one_def)==1,'one complete recipe forwarder');forward=exact_function(one_def[0],RECIPE_ONE)
 need(len(native_stores)==1 and isinstance(parent[native_stores[0]],ast.Assign),'one transport instance per case')
 assignment=parent[native_stores[0]];need(len(assignment.targets)==1 and isinstance(assignment.value,ast.Call)and ast.unparse(assignment.value.func)=='observer.Native','actual original observer creates transport')
 need(len(packet_def)==len(packet_uses)==1,'raw packet has no reassignment or alias')
 assignment=parent[packet_def[0]];need(isinstance(assignment,ast.Assign)and len(assignment.targets)==1,'one complete raw packet construction')
 use=parent[packet_uses[0]];need(isinstance(use,ast.Call)and ast.unparse(use.func)=='native.s.exchange','raw packet sent directly unchanged')
 raw_proof=raw_header(assignment.value);sites.append(dict(line=assignment.lineno,kind='complete-raw-packet-prefix',opcodes=[raw_proof['opcode']],prefix_proof=raw_proof,complete_assignment=ast.unparse(assignment)))
 one_calls=[n for n in ast.walk(tree)if isinstance(n,ast.Call)and ast.unparse(n.func)=='native.one']
 need(len(one_calls)==1 and one_calls[0]in list(ast.walk(one_def[0])),'every observer one call uses the literal recipe route')
 opcodes=sorted({v for row in sites for v in row['opcodes']});need(opcodes and all(0<=v<=114 and v!=3 for v in opcodes),'all original16 commands satisfy the original prefix opcode domain')
 return dict(file=name,bytes=len(raw),sha256=sha(raw),status='PASS_ALL_ORIGINAL_RECIPE_EMISSION_SITES',opcodes=opcodes,sites=sites,whole_one_forwarder=forward,whole_ast_sha256=sha(normalized(tree).encode()),reference_payloads_and_handles_unrestricted=True)

def prove(files,manifest_raw):
 need(sha(manifest_raw)==MANIFEST,'fixed original16 population manifest');manifest=json.loads(manifest_raw)
 wanted=set(RECIPES+[OBSERVER,PROTOCOL,OWNER]);need(set(files)==wanted,'all original recipe and transport sources')
 for path,raw in files.items():
  pin=manifest['repository_files'][path];need(len(raw)==pin['bytes']and sha(raw)==pin['sha256'],'whole original byte identity '+path)
 observer=ast.parse(files[OBSERVER]);protocol=ast.parse(files[PROTOCOL]);owner=ast.parse(files[OWNER])
 transport=[exact_function(defn(observer,'one','Native'),ONE),exact_function(defn(protocol,'packet'),PACKET),exact_function(defn(protocol,'run','Session'),RUN),exact_function(defn(owner,'exchange','OwnerSession'),EXCHANGE)]
 rows=[recipe(files[path],path)for path in RECIPES]
 return dict(status='PASS_ORIGINAL16_SOURCE_DERIVED_REQUEST_OPCODE_DOMAIN',population=manifest['cases'],cases=sum(manifest['cases'].values()),manifest_sha256=sha(manifest_raw),files=[dict(path=k,bytes=len(v),sha256=sha(v))for k,v in sorted(files.items())],recipes=rows,transport_first_word_preservation=transport,opcodes=sorted({v for r in rows for v in r['opcodes']}),unary_opcode3_possible=False,new_command_opcodes_possible=False,dtype_domain_proved=False,descriptor_memory_invariant_proved=False,native_executed=False,full_source33_admission='HOLD')
