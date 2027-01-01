function(original){
function need(v,m){if(!v)throw Error(m)}
const begin=original.indexOf("class Adam:\n"),end=original.indexOf('__all__ += ["Adam"]');
need(begin>=0&&end>begin,"complete original Adam class");
const parent=original.slice(begin,end),methods={};const ms=[...parent.matchAll(/^    def (\w+)\(/gm)];
for(let i=0;i<ms.length;i++)methods[ms[i][1]]=parent.slice(ms[i].index,ms[i+1]?.index??parent.length);
function rename(x){return x.replaceAll("Adam","RMSprop")}
const initTail=methods.__init__.slice(methods.__init__.indexOf("        self.state = defaultdict(dict)"));
const init=`    def __init__(self, params, lr=1e-2, alpha=0.99, eps=1e-8,
                 weight_decay=0, momentum=0, centered=False,
                 capturable=False, foreach=None, maximize=False,
                 differentiable=False):
        if any(isinstance(x, Tensor) for x in (lr, alpha, eps, weight_decay, momentum)):
            raise NotImplementedError("native RMSprop exposes scalar hyperparameters")
        for value, label in ((lr, "learning rate"), (eps, "epsilon value"),
                             (momentum, "momentum value"),
                             (weight_decay, "weight_decay value"), (alpha, "alpha value")):
            if not 0.0 <= value:
                raise ValueError(f"Invalid {label}: {value}")
        self.defaults = dict(lr=lr, momentum=momentum, alpha=alpha, eps=eps,
                             centered=centered, weight_decay=weight_decay,
                             capturable=capturable, foreach=foreach,
                             maximize=maximize, differentiable=differentiable)
`+initTail;
let parameter=rename(methods._parameter).replace('metadata.dtype not in (float32, float64)','metadata.dtype is not float32').replaceAll('F32/F64','F32');
let command=rename(methods._command);
const commandBefore=`        # The original encoder admits and places every field and Payload.
        # A single versioned frame keeps those literal offsets unchanged.
        body = b"HTOPT067" + body[8:24] + struct.pack("<Q", 1) + body[32:]
`;
need(command.includes(commandBefore),"original command version binding");
command=command.replace(commandBefore,"").replace('"""Use the existing version-67 optimizer entry for this RMSprop object."""','"""Use the standard packet and existing type-4 RMSprop native route."""');
const newHandle=`    def _new_handle(self, parameters, group):
        if any(group[name] for name in ("capturable", "differentiable", "foreach")):
            raise NotImplementedError("the requested RMSprop execution option is not exposed "
                                      "by this native optimizer object")
        defaults = Payload(struct.pack("<5d3Q", group["lr"], group["alpha"],
                                       group["eps"], group["weight_decay"], group["momentum"],
                                       int(group["centered"]), int(group["maximize"]), 0), 8)
        handles = [self._session._handle(p) for p in parameters]
        group_data = struct.pack("<11Q", 1, len(handles), 0, *([0] * 8))
        group_data += struct.pack("<" + "Q" * len(handles), *handles)
        row = self._command(71, 4, defaults, Payload(group_data, 8))
        if not 0 < row.value < 1 << 64 or not row.value >> 32 or (row.value >> 24) & 255 != 8:
            raise ProtocolError("native RMSprop returned an invalid optimizer handle")
        self._live_handles.add(row.value)
        if len(row.payload) != 32:
            self._drop_handle(row.value)
            raise ProtocolError("native RMSprop creation returned an invalid inventory")
        return row.value

`;
let initialize=rename(methods._initialize);
const namesBefore=`            names = ["step", "exp_avg", "exp_avg_sq"]
            if group["amsgrad"]:
                names.append("max_exp_avg_sq")
            for index, name in enumerate(names, 1):
`;
need(initialize.includes(namesBefore),"original initialized state names");
initialize=initialize.replace(namesBefore,`            fields = [(1, "step"), (2, "square_avg")]
            if group["momentum"] > 0:
                fields.append((4, "momentum_buffer"))
            if group["centered"]:
                fields.append((3, "grad_avg"))
            for index, name in fields:
`);
const step=`    def step(self, closure=None):
        self._live()
        loss = None
        if closure is not None:
            with enable_grad():
                loss = closure()
        with no_grad():
            for group in self.param_groups:
                active = []
                for parameter in group["params"]:
                    with self._session._gate:
                        if not self._has_gradient(parameter):
                            continue
                        self._parameter(parameter)
                        values = self.state[parameter]
                        if not values:
                            self._initialize(parameter, group, values)
                        entry = [values["step"], values["square_avg"],
                                 values["grad_avg"] if group["centered"] else None,
                                 values["momentum_buffer"] if group["momentum"] > 0 else None]
                        active.append((parameter, entry))
                if not active:
                    continue
                with self._session._gate:
                    handle = self._new_handle([p for p, _ in active], group)
                    try:
                        for index, (_, values) in enumerate(active):
                            slots = [self._session._handle(value) if value is not None else 0
                                     for value in values]
                            row = self._command(
                                77, handle, 0, index, 5, Payload(struct.pack("<4Q", *slots), 8))
                            if row.value != 1 or row.payload:
                                raise ProtocolError("native RMSprop state binding returned an invalid acknowledgement")
                        row = self._command(72, handle)
                        if row.value != 1 or row.payload:
                            raise ProtocolError("native RMSprop step returned an invalid acknowledgement")
                    finally:
                        self._drop_handle(handle)
        return loss

`;
let loadState=rename(methods.load_state_dict);
const defaultsBefore=`            for key, value in (("amsgrad", False), ("maximize", False), ("foreach", None),
                               ("capturable", False), ("differentiable", False),
                               ("decoupled_weight_decay", False), ("fused", None)):
`;
need(loadState.includes(defaultsBefore),"original checkpoint defaults");
loadState=loadState.replace(defaultsBefore,`            for key, value in (("momentum", 0), ("centered", False), ("foreach", None),
                               ("maximize", False), ("differentiable", False),
                               ("capturable", False)):
`);
const pieces=[init,rename(methods.__repr__),rename(methods._live),parameter,rename(methods.add_param_group),command,newHandle,rename(methods._drop_handle),initialize,rename(methods._has_gradient),step,rename(methods.zero_grad),rename(methods.state_dict),loadState,rename(methods.close)];
const extension='\n\nclass RMSprop:\n    """Native CPU F32 RMSprop with rank-0..64 tensors and public state.\n\n    Centered statistics, momentum and all updates run in HIA. Public state\n    supports lazy initialization, zero_grad and checkpoint restoration within\n    one TensorSession. Scalar hyperparameters and ordinary nondifferentiable\n    execution are supported; tensor hyperparameters, foreach, capturable and\n    differentiable execution are outside this implementation.\n    """\n\n'+pieces.join("")+'\n__all__ += ["RMSprop"]\n';
return {source:original+extension,extension,original_prefix_unchanged:true,new_class:"RMSprop",original_class_body:parent,derived_methods:pieces};
}