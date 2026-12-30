from abc import abstractmethod

import pytest

from emush_rag.adapters.in_memory_rate_limiter import InMemoryRateLimiter
from emush_rag.adapters.system_clock import SystemClock
from emush_rag.ports.clock import Clock
from emush_rag.ports.rate_limiter import RateLimiter
from emush_rag.services import Service, fresh_fakes, get, needs, provide
from tests.test_doubles import FakeClock


class Unfaked(Service):
    @abstractmethod
    def call_the_network(self) -> None:
        pass


class Host:
    clock = needs(Clock)


def test_should_find_the_fake_without_any_declaration() -> None:
    assert isinstance(Host().clock, FakeClock)


def test_should_give_the_fake_in_use_when_asked_by_its_class() -> None:
    assert get(FakeClock) is Host().clock


def test_should_run_an_adapter_without_side_effects_for_real() -> None:
    assert isinstance(get(RateLimiter), InMemoryRateLimiter)


def test_should_start_each_test_with_fresh_fakes() -> None:
    clock = get(Clock)

    with fresh_fakes():
        assert get(Clock) is not clock


def test_should_use_the_provided_implementation_until_the_end_of_the_block() -> None:
    with provide(SystemClock()):
        assert isinstance(Host().clock, SystemClock)

    assert isinstance(Host().clock, FakeClock)


def test_should_never_fall_back_to_production_when_the_fake_is_missing() -> None:
    with pytest.raises(LookupError, match="Unfaked needs one fake, found none"):
        get(Unfaked)
