"""Services find their implementation by themselves: the adapter in production, the fake in tests.

A port is a direct subclass of `Service`, and its implementations are the classes that inherit from it.
Those written in `tests` are the fakes. Nothing has to be registered.
"""

import importlib
import pkgutil
from abc import ABC
from collections.abc import Iterator
from contextlib import contextmanager
from typing import Any, ClassVar, cast


class Service(ABC):
    """Base class of the ports."""

    implementations: ClassVar[list[type["Service"]]]
    in_tests: ClassVar[bool]

    def __init_subclass__(cls, in_tests: bool = False) -> None:
        """`in_tests` is for adapters without side effects: tests run the real one."""
        super().__init_subclass__()
        cls.in_tests = in_tests or _is_test_code(cls)
        if Service in cls.__bases__:
            cls.implementations = []
        elif "<locals>" not in cls.__qualname__:
            cls.implementations.append(cls)


class needs[T]:
    """Attribute giving the current implementation of a service, each time it is read."""

    def __init__(self, service: type[T]):
        self.service = service

    def __get__(self, instance: object, owner: type | None = None) -> T:
        return get(self.service)


def get[T](service: type[T]) -> T:
    """The current implementation of a port. Asking for a fake by its class gives the one in use."""
    port = _port_of(service)
    if port not in _current.instances:
        _current.instances[port] = _implementation_of(port, _current.is_test)()
    instance = _current.instances[port]
    if not isinstance(instance, service):
        raise TypeError(f"{port.__name__} is {type(instance).__name__} here, not {service.__name__}")
    return instance


@contextmanager
def provide(*implementations: Service) -> Iterator[None]:
    """Use these implementations inside the block, and keep the others."""
    provided = {_port_of(type(implementation)): implementation for implementation in implementations}
    with _replace_scope(_Scope(_current.is_test, {**_current.instances, **provided})):
        yield


@contextmanager
def fresh_fakes() -> Iterator[None]:
    with _replace_scope(_Scope(is_test=True, instances={})):
        yield


class _Scope:
    def __init__(self, is_test: bool, instances: dict[type, Any]):
        self.is_test = is_test
        self.instances = instances


# A global rather than a ContextVar: a thread started by a test must never fall back to production.
_current = _Scope(is_test=False, instances={})


@contextmanager
def _replace_scope(scope: _Scope) -> Iterator[None]:
    global _current
    previous, _current = _current, scope
    try:
        yield
    finally:
        _current = previous


def _is_test_code(cls: type) -> bool:
    return cls.__module__.split(".")[0] == "tests"


def _port_of(service: type) -> type[Service]:
    return next(cast(type[Service], cls) for cls in service.__mro__ if Service in cls.__bases__)


def _implementation_of(port: type[Service], is_test: bool) -> type[Service]:
    _import_all("emush_rag.adapters")
    if is_test:
        _import_all("tests.test_doubles")
        candidates = [cls for cls in port.implementations if cls.in_tests]
        candidates = [cls for cls in candidates if _is_test_code(cls)] or candidates
    else:
        candidates = [cls for cls in port.implementations if not _is_test_code(cls)]
    if len(candidates) != 1:
        found = ", ".join(cls.__name__ for cls in candidates) or "none"
        kind = "fake" if is_test else "adapter"
        raise LookupError(f"{port.__name__} needs one {kind}, found {found}: write it, or provide() one")
    return candidates[0]


def _import_all(package_name: str) -> None:
    package = importlib.import_module(package_name)
    for module in pkgutil.iter_modules(package.__path__, f"{package_name}."):
        importlib.import_module(module.name)
