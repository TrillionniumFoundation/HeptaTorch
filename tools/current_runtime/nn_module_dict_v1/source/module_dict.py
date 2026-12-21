class ModuleDict(Module):
    """Register named child modules in insertion order.

    Updates retain their successful prefix when a later entry is invalid.
    Keys, items and values are live views of the child registry.  Shared
    children are supported; registration keeps Module's acyclic contract.
    """

    def __init__(self, modules=None):
        super().__init__()
        if modules is not None:
            self.update(modules)

    def __getitem__(self, key):
        return self._modules[key]

    def __setitem__(self, key, module):
        if module is not None and not isinstance(module, Module):
            raise TypeError("child modules must be Module objects or None")
        self.add_module(key, module)

    def __delitem__(self, key):
        del self._modules[key]

    def __len__(self):
        return len(self._modules)

    def __iter__(self):
        return iter(self._modules)

    def __contains__(self, key):
        return key in self._modules

    def clear(self):
        self._modules.clear()

    def pop(self, key):
        module = self[key]
        del self[key]
        return module

    def keys(self):
        return self._modules.keys()

    def items(self):
        return self._modules.items()

    def values(self):
        return self._modules.values()

    def update(self, modules):
        if not isinstance(modules, Iterable):
            raise TypeError("ModuleDict.update requires an iterable of key/value pairs")
        if isinstance(modules, (OrderedDict, ModuleDict, Mapping)):
            for key, module in modules.items():
                self[key] = module
        else:
            for index, pair in enumerate(modules):
                if not isinstance(pair, Iterable):
                    raise TypeError(f"ModuleDict update element #{index} is not iterable")
                if len(pair) != 2:
                    raise ValueError(f"ModuleDict update sequence element #{index} has length {len(pair)}; 2 is required")
                self[pair[0]] = pair[1]

    def __dir__(self):
        return [name for name in super().__dir__() if not name[0].isdigit()]
