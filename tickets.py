"""Simple in-memory support ticket system."""

PRIORITIES = ("low", "medium", "high")
NEXT_STATUS = {"open": "in_progress", "in_progress": "closed"}


class TicketSystem:
    def __init__(self):
        self.tickets = {}

    def create(self, title, priority="medium"):
        if not title or not title.strip():
            raise ValueError("title is required")
        if len(title.strip()) > 100:
            raise ValueError("title is too long")
        if priority not in PRIORITIES:
            raise ValueError("invalid priority")
        ticket_id = len(self.tickets) + 1
        self.tickets[ticket_id] = {"title": title.strip(), "priority": priority, "status": "open"}
        return ticket_id

    def advance(self, ticket_id):
        ticket = self.tickets[ticket_id]
        if ticket["status"] not in NEXT_STATUS:
            raise ValueError("ticket is already closed")
        ticket["status"] = NEXT_STATUS[ticket["status"]]
        return ticket["status"]

    def by_priority(self, priority):
        return [i for i, t in self.tickets.items() if t["priority"] == priority]
