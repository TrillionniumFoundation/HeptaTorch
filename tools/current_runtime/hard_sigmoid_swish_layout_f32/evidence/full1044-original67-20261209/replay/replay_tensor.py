"""Consume actual Hard Torch entities; reconstruct only bytes and integer layout.

There are no floating activation, gradient, add, or mutation implementations.
Each such operation consumes its exact actually recorded operand and result.
Factory/view operations are the bounded API surface of the frozen qualifier.
"""
import math
import struct
from types import SimpleNamespace

from capture_common import need

WIDTH = {'torch.float32': 4, 'torch.float16': 2, 'torch.bfloat16': 2}
META = ('dtype','element_bytes','shape','strides','offset','numel','version',
        'requires_grad','is_leaf','is_view','storage_bytes')


def strides_for(shape):
    size, strides = 1, []
    for dim in reversed(shape):
        strides.append(size)
        size *= max(1, dim)
    return tuple(reversed(strides))


def shape_tuple(value):
    return (value,) if type(value) is int else tuple(value)


class Storage:
    def __init__(self, raw, version=0):
        self.raw = bytes(raw)
        self.version = version
        self.actual_identity = None

    def __bytes__(self): return self.raw
    def nbytes(self): return len(self.raw)


class Tensor:
    def __init__(self, torch, storage, shape, strides, offset, dtype, *, requires_grad=False,
                 is_leaf=True, is_view=False):
        self.torch, self.storage = torch, storage
        self.shape, self.strides, self.offset, self.dtype = tuple(shape), tuple(strides), offset, dtype
        self.requires_grad, self.is_leaf, self.view_flag = requires_grad, is_leaf, is_view
        self.grad, self.actual_python_id = None, None
        need(dtype in WIDTH and len(self.shape) == len(self.strides)
             and all(type(x) is int and x >= 0 for x in self.shape + self.strides)
             and type(offset) is int and offset >= 0, 'bounded integer tensor geometry')
        self.logical()

    @property
    def _version(self): return self.storage.version
    def numel(self): return math.prod(self.shape)
    def stride(self): return self.strides
    def storage_offset(self): return self.offset
    def element_size(self): return WIDTH[self.dtype]
    def untyped_storage(self): return self.storage
    def _is_view(self): return self.view_flag

    def logical(self):
        chunks=[]
        width=self.element_size()
        for index in range(self.numel()):
            at,remainder=self.offset,index
            for size,stride in reversed(tuple(zip(self.shape,self.strides))):
                at += (remainder % size) * stride
                remainder //= size
            at *= width
            need(0<=at<=len(self.storage.raw)-width,'every complete element is in recorded physical storage')
            chunks.append(self.storage.raw[at:at+width])
        return b''.join(chunks)

    def requires_grad_(self, value=True):
        need(type(value) is bool and self.is_leaf,'only original leaf requires_grad mutation')
        self.requires_grad=value
        return self

    def reshape(self, shape):
        shape=shape_tuple(shape)
        need(math.prod(shape)==self.numel() and self.is_contiguous()
             and not self.requires_grad,'only original contiguous factory reshape before requires_grad')
        return Tensor(self.torch,self.storage,shape,strides_for(shape),self.offset,self.dtype,
                      requires_grad=False,is_leaf=True,is_view=True)

    def is_contiguous(self):
        if not self.numel(): return True
        expected=1
        for size,stride in reversed(tuple(zip(self.shape,self.strides))):
            if size!=1:
                if stride!=expected: return False
                expected*=size
        return True

    def contiguous(self):
        if self.is_contiguous(): return self
        return Tensor(self.torch,Storage(self.logical()),self.shape,strides_for(self.shape),0,self.dtype,
                      requires_grad=self.requires_grad,is_leaf=not self.requires_grad,is_view=False)

    def add_(self,value):
        raise ValueError('uncaptured mutation is forbidden; use the explicit original capture hook')

    def __add__(self,other):
        raise ValueError('uncaptured arithmetic is forbidden; use the explicit original capture hook')


def metadata(value):
    return dict(dtype=value.dtype,element_bytes=value.element_size(),shape=list(value.shape),
                strides=list(value.strides),offset=value.offset,numel=value.numel(),version=value._version,
                requires_grad=value.requires_grad,is_leaf=value.is_leaf,is_view=value._is_view(),
                storage_bytes=len(value.storage.raw))


class NoGrad:
    def __init__(self,torch): self.torch=torch
    def __enter__(self):
        self.before=self.torch.grad_enabled
        self.torch.grad_enabled=False
    def __exit__(self,*args):
        self.torch.grad_enabled=self.before
        return False


class ReplayTorch:
    float32='torch.float32'
    float16='torch.float16'
    bfloat16='torch.bfloat16'

    def __init__(self,state,calls,blobs,backend):
        self.state,self.calls,self.blobs=state,calls,blobs
        self.at=0
        self.grad_enabled=True
        self.__version__=backend['version']
        self.version=SimpleNamespace(git_version=backend['git'])
        self.backends=SimpleNamespace(cpu=SimpleNamespace(get_cpu_capability=lambda:backend['cpu']))
        self.threads=backend['threads']
        self.nn=SimpleNamespace(functional=SimpleNamespace(
            hardsigmoid=lambda value:self.forward('hardsigmoid',value,{}),
            hardswish=lambda value:self.forward('hardswish',value,{}),
            leaky_relu=lambda value,**kwargs:self.forward('leaky_relu',value,kwargs)))

    def get_num_threads(self): return self.threads
    def no_grad(self): return NoGrad(self)

    def frombuffer(self,raw,*,dtype):
        need(type(raw) is bytearray and dtype in WIDTH and len(raw)>0 and len(raw)%WIDTH[dtype]==0,
             'exact original independently owned literal bytearray factory')
        return Tensor(self,Storage(raw),(len(raw)//WIDTH[dtype],),(1,),0,dtype)

    def empty(self,shape):
        shape=shape_tuple(shape)
        need(math.prod(shape)==0,'uninitialized nonempty Torch allocation is outside recorded original API')
        return Tensor(self,Storage(b''),shape,strides_for(shape),0,self.float32)

    def ones(self,shape):
        shape=shape_tuple(shape)
        need(all(type(n) is int and n>=0 for n in shape),'literal original ones shape')
        raw=struct.pack('<I',0x3f800000)*math.prod(shape)
        return Tensor(self,Storage(raw),shape,strides_for(shape),0,self.float32)

    def as_strided(self,base,shape,strides,offset):
        need(isinstance(base,Tensor),'actual original view base reconstructed from bytes')
        return Tensor(self,base.storage,shape,strides,offset,base.dtype,
                      requires_grad=base.requires_grad,is_leaf=not base.requires_grad,is_view=True)

    def record_tensor(self,row):
        physical=self.blobs.get(row['physical'])
        value=Tensor(self,Storage(physical,row['version']),row['shape'],row['strides'],row['offset'],row['dtype'],
                     requires_grad=row['requires_grad'],is_leaf=row['is_leaf'],is_view=row['is_view'])
        self.match(value,row)
        return value

    def match(self,value,row):
        need(isinstance(value,Tensor) and metadata(value)=={key:row[key] for key in META},
             'whole actual Tensor dtype/shape/stride/offset/version/leaf/view metadata matches reconstructed operand')
        need(value.storage.raw==self.blobs.get(row['physical']) and value.logical()==self.blobs.get(row['logical']),
             'complete actual operand physical and logical bytes match')
        identity=(row['storage_id'],row['storage_data_ptr'],row['storage_bytes'])
        if value.storage.actual_identity is None: value.storage.actual_identity=identity
        need(value.storage.actual_identity==identity,'same live reconstructed storage retains actual identity')
        if value.actual_python_id is None: value.actual_python_id=row['python_id']
        need(value.actual_python_id==row['python_id'],'same live reconstructed Tensor retains actual object identity')

    def consume(self,kind):
        need(self.at<len(self.calls),'one complete actual reference call remains')
        row=self.calls[self.at]
        need(row['index']==self.at and row['kind']==kind and row['current_case']==self.state.current_case(),
             'exact recorded reference operation, index, and original current-case boundary')
        self.at+=1
        return row

    def forward(self,name,value,kwargs):
        row=self.consume('forward')
        need(row['operation']==name and row['kwargs']==kwargs,'same original activation and complete keyword arguments')
        self.match(value,row['input'])
        need(row['input_after']==row['input'],'real recorded forward did not mutate its input')
        return self.record_tensor(row['output'])

    def round(self,value): return self.forward('round',value,{})

    def backward(self,value,gradient,*,observed_leaf,**kwargs):
        row=self.consume('backward')
        need(row['kwargs']==kwargs and observed_leaf.is_leaf,'same original backward arguments and observed leaf')
        self.match(value,row['input']);self.match(gradient,row['gradient']);self.match(observed_leaf,row['leaf_before'])
        previous=row['previous_leaf_gradient']
        need((observed_leaf.grad is None)==(previous is None),'exact actual prior leaf-gradient presence')
        if previous is not None: self.match(observed_leaf.grad,previous)
        self.match(observed_leaf,row['leaf_after'])
        observed_leaf.grad=None if row['observed_leaf_gradient'] is None else self.record_tensor(row['observed_leaf_gradient'])
        if not row['succeeded']:
            error=row['exception']
            need(error['type']=='RuntimeError' and error['module']=='builtins'
                 and 'modified by an inplace operation' in error['message'],'exact actually recorded saved-version exception')
            raise RuntimeError(error['message'])
        need(row['exception'] is None,'recorded successful backward')
        return None

    def add_(self,value,amount):
        row=self.consume('add_inplace')
        need(type(amount) is float and struct.unpack('<Q',struct.pack('<d',amount))[0]==row['value_binary64_word']==0x3ff0000000000000
             and self.grad_enabled is row['grad_enabled'] is False and row['returned_same_tensor'] is True,
             'same original actual no-grad add_(1.0) call')
        self.match(value,row['input'])
        after=row['input_after']
        need(after['version']==value._version+1,'recorded in-place operation increments version once')
        value.storage.raw=self.blobs.get(after['physical'])
        value.storage.version=after['version']
        self.match(value,after)
        return value

    def add(self,left,right):
        row=self.consume('add')
        need(row['operation']=='Tensor.__add__' and row['grad_enabled'] is self.grad_enabled is True,
             'same original real grad-enabled fanout addition')
        self.match(left,row['left']);self.match(right,row['right'])
        need(row['left_after']==row['left'] and row['right_after']==row['right'],'actual addition operands unchanged')
        return self.record_tensor(row['output'])

    def finish(self):
        need(self.at==len(self.calls)==1900,'all 1064 forward, 831 backward and five arithmetic calls consumed')
        return dict(actual_reference_calls_consumed=self.at,Torch_executed=False,numerical_reference_math_computed=False,
                    factory_and_view_reconstruction='original literal bytes and bounded integer metadata only')
