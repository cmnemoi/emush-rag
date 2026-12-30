"""Services: each port knows its production implementation, and tests register its fake."""

from abc import ABC
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from typing import Any, ClassVar, cast


class Service(ABC):
    """Base class of the ports."""

    implementations: ClassVar[dict[str, Callable[[], Any]]]

    def __init_subclass__(cls) -> None:
        super().__init_subclass__()
        if Service in cls.__bases__:
            cls.implementations = {}

    @classmethod
    def default[F: Callable[[], Any]](cls, factory: F) -> F:
        cls.implementations["default"] = factory
        return factory

    @classmethod
    def test[F: Callable[[], Any]](cls, factory: F) -> F:
        cls.implementations["test"] = factory
        return factory


class _Scope:
    def __init__(self, mode: str, instances: dict[type, Any] | None = None):
        self.mode = mode
        self.instances = instances or {}


# A global rather than a ContextVar: a thread started by a test must never fall back to production.
_current = _Scope("default")


def get[T](service: type[T]) -> T:
    if service not in _current.instances:
        factory = cast(type[Service], service).implementations.get(_current.mode)
        if factory is None:
            raise LookupError(f"{service.__name__} has no '{_current.mode}' implementation")
        _current.instances[service] = factory()
    return _current.instances[service]


class needs[T]:
    """Attribute resolved to the current implementation of a service, each time it is read."""

    def __init__(self, service: type[T]):
        self.service = service

    def __get__(self, instance: object, owner: type | None = None) -> T:
        return get(self.service)


@contextmanager
def _replace_scope(scope: _Scope) -> Iterator[None]:
    global _current
    previous, _current = _current, scope
    try:
        yield
    finally:
        _current = previous


def test_scope():
    """Fresh fakes for every service."""
    return _replace_scope(_Scope("test"))


test_scope.__test__ = False  # type: ignore[attr-defined]


def provide(implementations: dict[type, Any]):
    """Replace some services, keeping the others."""
    return _replace_scope(_Scope(_current.mode, {**_current.instances, **implementations}))
