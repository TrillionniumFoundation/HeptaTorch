"""Four exact original87 slots: one native-only leaf, one numerical sqrt and two observed aliases."""
from contextlib import contextmanager
import struct,types
from derive import need,identity
LABELS=('F64-factory-requires-grad','unsupported-F64-sqrt','unsupported-F64-detach','unsupported-F64-data-alias')
TAG=1<<63
def live_tables(snapshot):
    result={}
    for kind in range(1,9):
        result[kind]={(r[0]<<32)|(kind<<24)|(slot+1):list(r) for slot,r in enumerate(snapshot['tables'][str(kind)]) if r[1]}
    return result
class Model:
    """Exact84-word descriptor and all8 complete live table inventories, with no snapshot projection."""
    def __init__(self,driver,before,kind,source):
        self.driver,self.owner,self.before,self.kind,self.source=driver,driver.owner,before,kind,source
        self.index=before['header']['next'];self.counter=before['header']['incarnation'];self.tables=live_tables(before)
        self.source_index=None if source is None else self.owner.public_node(before,source)
        self.source_node=None if source is None else before['nodes'][str(self.source_index)]
        need(any(p['page']==self.index>>8 for p in before['pages']),'the exact original87 descriptor page already exists')
        self.old_role=self.owner.f64_role;self.old_leaf=self.owner.EXACT_F64_LEAF_ROLE
    def active(self,snapshot):
        n=snapshot['nodes'].get(str(self.index));return n is not None and n[38]!=0
    def structure(self,snapshot):
        need(self.active(snapshot),'the exact newly allocated descriptor is live');node=snapshot['nodes'][str(self.index)]
        token,storage,version=node[24],node[27],node[28];owner=self.owner
        s=owner._live_row(snapshot,2,storage,'exact-current-Storage');v=owner._live_row(snapshot,3,version,'exact-current-Version')
        shared_storage=self.kind in ('detach','data');shared_version=self.kind=='detach'
        need(token not in self.tables[1] and (shared_storage or storage not in self.tables[2]) and (shared_version or version not in self.tables[3]),'only fresh declared native owner capabilities')
        if self.source_node is not None:
            need((storage==self.source_node[27])==shared_storage and (version==self.source_node[28])==shared_version,'actual Storage and Version identity relation equals the independent Torch observation')
        expected=[0]*84;expected[0:3]=[1,2,TAG+s[2]];expected[4]=int(self.kind=='leaf')
        expected[8]=self.source_node[8] if shared_storage else self.index
        expected[12]=2;expected[16]=1;expected[24:31]=[token,1,0,storage,version,0,1]
        expected[38]=1;expected[40]=self.counter+1;expected[72]=4
        need(node==expected,'every one of the84 exact new native descriptor words')
        need(snapshot['header']['next']==self.index+1 and snapshot['header']['incarnation']==self.counter+1,'exactly one descriptor and incarnation')
        need(snapshot['pages']==self.before['pages'],'no hidden descriptor-page allocation')
        old_live={k for k,n in self.before['nodes'].items() if n[38]};new_live={k for k,n in snapshot['nodes'].items() if n[38]}
        need(new_live==old_live|{str(self.index)},'exact complete live descriptor population')
        for key in old_live:need(snapshot['nodes'][key]==self.before['nodes'][key],'all84 words of every preexisting live descriptor unchanged')
        expected_tables={k:{t:list(r) for t,r in table.items()} for k,table in self.tables.items()}
        expected_tables[1][token]=[token>>32,1,storage,version,0,16,self.index,0]
        if shared_storage:expected_tables[2][storage][5]+=1
        else:expected_tables[2][storage]=[storage>>32,1,s[2],16,16,1,1,0]
        if shared_version:expected_tables[3][version][3]+=1
        else:expected_tables[3][version]=[version>>32,1,0,1,0,0,0,0]
        need(live_tables(snapshot)==expected_tables,'all8 complete live owner tables equal their independently declared changes')
        need(s[3:5]==[16,16] and v[2]==0,'complete two-word raw Storage and zero Version')
        return dict(node=self.index,dtype=4,width=8,storage=storage,version=version,actual_version_value=0,storage_bytes=16,
            requires_grad=self.kind=='leaf',autograd_operation=0,ViewInfo_absent=True,Saved_absent=True,
            exact_current_original87_kind=self.kind,all84_descriptor_words_checked=True,all8_live_tables_checked=True,
            native_structure_only=self.kind=='leaf')
    def leaf_role(self,snapshot,index):
        if self.kind!='leaf' or index!=self.index or not self.active(snapshot):return False
        self.structure(snapshot);return True
    def role(self,snapshot,index):
        if self.kind=='leaf' and index==self.index and self.active(snapshot):return self.structure(snapshot)
        return self.old_role(snapshot,index)
    @contextmanager
    def installed(self):
        self.owner.EXACT_F64_LEAF_ROLE=self.leaf_role;self.owner.f64_role=self.role
        try:yield self
        finally:self.owner.EXACT_F64_LEAF_ROLE=self.old_leaf;self.owner.f64_role=self.old_role
    def released(self,snapshot):
        need(not self.active(snapshot) and live_tables(snapshot)==self.tables,'temporary result released and all8 live tables exactly restored')
        for key,node in self.before['nodes'].items():
            if node[38]:need(snapshot['nodes'][key]==node,'all84 preexisting live descriptors unchanged after release')
        need(snapshot['pages']==self.before['pages'] and snapshot['header']['next']==self.index+1 and snapshot['header']['incarnation']==self.counter+1,'only the one explicit retained constructor incarnation remains')
class Successor:
    def __init__(self,prior,reference,source_path):
        self.prior,self.reference,self.source_path=prior,reference,source_path
        self.rows={row['label']:row for row in reference['report']['rows']}
        self.proof=dict(schema='heptatorch.original87.unified2662.four-explicit-successors.v1',labels=list(LABELS),
            original_requests=87,retained_refusals=57,numeric_successors=25,view_successors=2,alias_successors=2,native_AD_structure_controls=1,
            AD_factory_Torch_compatibility_claimed=False,AD_factory_literal_raw_words=[1,2],new_numerical_and_alias_reference_sha256=reference['report_sha256'],
            all_original87_recipe_code_unchanged=True,all_original_nonselected_controls_preserved=True,
            native_factory_all84_words_and_all8_tables_checked=True,current_reference_custody=reference['custody'])
    def __getattr__(self,name):return getattr(self.prior,name)
    def observe(self,driver,token,wanted,label):
        return self.prior.negation.observe.__func__(self,driver,token,wanted,label)
    def success(self,driver,label,body,expected):
        leaf=label==LABELS[0];kind=('leaf' if leaf else self.rows[label]['operation']);source=None if leaf else driver.live['f64']
        need(expected==(5 if leaf else 7),'each exact predecessor refusal code')
        if leaf:exact=driver.n.factory_packet(4,[2],struct.pack('<2Q',1,2),True)
        else:
            row=self.rows[label];command=(3,11,source) if kind=='sqrt' else ((19,source) if kind=='detach' else (55,source))
            exact=driver.n.one.__globals__['WIRE'].packet([command])
        need(body==exact,'all original request header command and raw input bytes unchanged')
        originals={name:driver.n.tensor(token) for name,token in driver.live.items()}
        if not leaf:self.observe(driver,source,self.rows[label]['input'],label+'/input')
        before,_,_=driver.n.capture(label+'/explicit-current-before');model=Model(driver,before,kind,source)
        with model.installed():
            status,records=driver.n.exchange(body,label);after,_,raw=driver.n.capture(label+'/explicit-current-after')
            driver.check(label+'/actual-frame-status',status,0)
            driver.check(label+'/one-exact-result',[r['opcode'] for r in records],[97 if leaf else 3 if kind=='sqrt' else 19 if kind=='detach' else 55])
            driver.check(label+'/empty-result-payload',records[0]['payload'],b'')
            token=records[0]['value'];driver.check(label+'/record-publishes-exact-new-Tensor',self.owner_token(after,model.index),token)
            model.structure(after);actual=driver.n.tensor(token)
            if leaf:
                expected_metadata=dict(dtype='torch.float64',device='cpu',element_size=8,shape=[2],strides=[1],numel=2,storage_bytes=16,
                    storage_offset_elements=0,storage_offset_bytes=0,version=0,requires_grad=True,is_leaf=True,is_view=False,grad_fn=None,grad_is_none=True,retains_grad=False,base_tensor_identity=None)
                for key,value in expected_metadata.items():driver.check(label+'/native-only-'+key,actual[key],value)
                for key in ('logical','storage'):driver.check(label+'/native-only-literal-'+key,actual[key],struct.pack('<2Q',1,2))
            else:
                observed=self.observe(driver,token,self.rows[label]['result'],label+'/result');prior=originals['f64']
                driver.check(label+'/fresh-Tensor',observed['tensor_identity']!=prior['tensor_identity'],self.rows[label]['fresh_tensor'])
                driver.check(label+'/Storage-sharing',observed['storage_identity']==prior['storage_identity'],self.rows[label]['shared_storage'])
                driver.check(label+'/Version-sharing',observed['native_version_identity']==prior['native_version_identity'],self.rows[label]['shared_version_observed_by_separate_write'])
            driver.operations.append(dict(label=label,request_sha256=identity(body)['sha256'],actual_status=status,expected_status=0,
                record_count=1,predecessor_expected_status=expected,successor_kind='native-only-F64-leaf' if leaf else 'actual-Torch-'+kind,
                successor_reference_index=None if leaf else self.rows[label]['index'],Torch_compatibility_claimed=not leaf))
            driver.n.one(41,token);released,_,_=driver.n.capture(label+'/temporary-result-released');model.released(released)
        for name,original in originals.items():
            now=driver.n.tensor(driver.live[name]);need(set(now)==set(original),'complete original source observation population')
            for key in original:
                if key!='owner':driver.check(label+'/all-original-inputs-unchanged/'+name+'/'+key,now[key],original[key])
        driver.rng_unchanged(label+'/complete5056-RNG-unchanged');driver.check(label+'/whole-native-owner-audit',driver.n.one(53)['value'],1)
        return status
    @staticmethod
    def owner_token(snapshot,index):return snapshot['nodes'][str(index)][24]
    def wrap_entry(self,original):
        prior=original.__globals__['reject'];accepted=[]
        def reject(driver,label,body,expected,**kwargs):
            if label not in LABELS:return prior(driver,label,body,expected,**kwargs)
            need(not kwargs and label==LABELS[len(accepted)],'all and only the four original slots in original order')
            result=self.success(driver,label,body,expected);accepted.append(label);return result
        namespace=dict(original.__globals__,reject=reject)
        clone=types.FunctionType(original.__code__,namespace,original.__name__,original.__defaults__,original.__closure__);clone.__kwdefaults__=original.__kwdefaults__
        need(clone.__code__ is original.__code__,'every original87 recipe instruction unchanged')
        combined=self.prior.wrap_entry(clone)
        def execute(driver):
            need(not accepted,'fresh original87 current-control inventory');details=combined(driver)
            need(accepted==list(LABELS) and len(driver.operations)==87 and sum(x['expected_status']!=0 for x in driver.operations)==57,'entire original87 current accepted/refused population')
            return dict(details,actual_successful_sqrt=1,actual_successful_aliases=2,native_AD_structure_controls=1,
                AD_factory_Torch_compatibility_claimed=False,explicit_new4_successor=self.proof)
        return execute
