# Support Ticket System with Tests

A small support ticket system in Python, built to practise software testing.

## Features
- Create tickets with a title and priority
- Move a ticket: open -> in_progress -> closed
- Filter tickets by priority

## Run the tests
    pip install pytest
    python -m pytest

## Test design
| Technique | Example |
|---|---|
| Boundary testing | title of 100 and 101 characters |
| Negative testing | empty title, invalid priority, unknown ticket |
| State transition | closed tickets cannot advance |
