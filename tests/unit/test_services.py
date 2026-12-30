from abc import abstractmethod

import pytest

from emush_rag.services import Service, get, needs, provide, test_scope


class Greeter(Service):
    @abstractmethod
    def greet(self) -> str:
        pass


@Greeter.default
class RealGreeter(Greeter):
    def greet(self) -> str:
        return "real"


@Greeter.test
class FakeGreeter(Greeter):
    def greet(self) -> str:
        return "fake"


class Unfaked(Service):
    pass


@Unfaked.default
class RealUnfaked(Unfaked):
    pass


class Host:
    greeter = needs(Greeter)


def test_should_use_the_fake_in_a_test_without_wiring_it() -> None:
    assert Host().greeter.greet() == "fake"


def test_should_share_a_fake_inside_a_scope_but_not_between_scopes() -> None:
    greeter = get(Greeter)

    assert Host().greeter is greeter
    with test_scope():
        assert Host().greeter is not greeter


def test_should_use_the_provided_implementation_until_the_end_of_the_block() -> None:
    with provide({Greeter: RealGreeter()}):
        assert Host().greeter.greet() == "real"

    assert Host().greeter.greet() == "fake"


def test_should_never_fall_back_to_production_when_the_fake_is_missing() -> None:
    with pytest.raises(LookupError, match="Unfaked has no 'test' implementation"):
        get(Unfaked)
