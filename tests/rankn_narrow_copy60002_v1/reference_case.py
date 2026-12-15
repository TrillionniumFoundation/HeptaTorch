"""Actual Torch narrow_copy observations; no expected output, Version or Bool rewrite."""
import traceback
import weakref

def execute(torch, pin, fixtures, snapshot, sample, order):
    row=sample['input'];dtype={0:torch.float32,1:torch.bool,2:torch.int64,4:torch.float64,5:torch.float16,6:torch.bfloat16}[row['dtype']]
    backing=bytearray.fromhex(row['physical_hex'])
    storage=torch.frombuffer(backing,dtype=dtype) if backing else torch.empty(0,dtype=dtype)
    values={'source':torch.as_strided(storage,row['shape'],row['strides'],row['offset']).detach()}
    del storage
    weak={'source':weakref.ref(values['source'])};observations=[];errors=[]
    def capture(stage):
        observations.append(dict(stage=stage,snapshots={name:snapshot(value,pin) for name,value in values.items()},
            identities={name:dict(tensor_impl=int(value._cdata),storage=int(value.untyped_storage()._cdata),data_ptr=int(value.data_ptr())) for name,value in values.items()}))
    try:
        capture('source-created')
        values['output']=torch.narrow_copy(values['source'],sample['dim'],sample['start'],sample['length'])
        weak['output']=weakref.ref(values['output'])
        capture('copied')
        with torch.no_grad():values['source'].fill_(0)
        capture('source-mutated')
        with torch.no_grad():values['output'].fill_(0)
        capture('output-mutated')
        for test in fixtures.refusals(sample):
            try:
                unexpected=torch.narrow_copy(values['source'],test['dim'],test['start'],test['length'])
                errors.append(dict(input=test,status='returned',snapshot=snapshot(unexpected,pin)))
                del unexpected
            except Exception as error:
                errors.append(dict(input=test,status='error',exception_type=type(error).__name__,message=str(error)))
        first,last=('source','output') if order=='source_then_output' else ('output','source')
        del values[first]
        released_first=weak[first]() is None
        capture('survivor')
        del values[last]
        return dict(input=sample,input_sha256=fixtures.digest(sample),release_order=order,observations=observations,
            errors=errors,status='captured',first_public_object_released=released_first,
            all_public_objects_released=all(ref() is None for ref in weak.values()),
            snapshots=sum(len(x['snapshots']) for x in observations),fields=sum(len(x['snapshots'])*17 for x in observations))
    except Exception as error:
        return dict(input=sample,input_sha256=fixtures.digest(sample),release_order=order,observations=observations,
            errors=errors,status='exception',exception_type=type(error).__name__,message=str(error),traceback=traceback.format_exc(),
            snapshots=sum(len(x['snapshots']) for x in observations),fields=sum(len(x['snapshots'])*17 for x in observations))
