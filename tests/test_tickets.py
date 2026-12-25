import pytest
from tickets import TicketSystem


@pytest.fixture
def system():
    return TicketSystem()


def test_create_ticket(system):
    ticket_id = system.create("Printer offline", "high")
    assert system.tickets[ticket_id]["status"] == "open"


@pytest.mark.parametrize("title", ["", "   ", None, "x" * 101])
def test_invalid_title(system, title):
    with pytest.raises(ValueError):
        system.create(title)


def test_title_at_limit(system):
    assert system.create("x" * 100) == 1


def test_invalid_priority(system):
    with pytest.raises(ValueError):
        system.create("Network down", "urgent")


def test_status_flow(system):
    ticket_id = system.create("Reset password")
    assert system.advance(ticket_id) == "in_progress"
    assert system.advance(ticket_id) == "closed"
    with pytest.raises(ValueError):
        system.advance(ticket_id)


def test_unknown_ticket(system):
    with pytest.raises(KeyError):
        system.advance(99)


def test_filter_by_priority(system):
    system.create("A", "low")
    high = system.create("B", "high")
    assert system.by_priority("high") == [high]
