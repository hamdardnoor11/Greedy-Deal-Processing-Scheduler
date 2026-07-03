# Greedy Deal Processing Scheduler

## Project Overview

This is a CS 460 final project written in Python. It uses a greedy scheduling idea to help a used car dealership decide which vehicle deals need funding follow-up and which funded deals should be registered first.

Each deal stores:

- Last 6 digits of VIN
- Agreement signed date
- Estimated funding date
- Funding type
- Funding transfer status
- Current deal status

Dates can be entered as `MM/DD/YYYY` or as `MMDDYYYY`. For example, both `06/03/2026` and `06032026` work.

## Real-World Use Case

At a used car dealership, deals are not always ready for registration right away. Some deals are waiting on finance companies, cashier checks, personal checks, or cash payments. The office needs a simple way to know:

- Which unfunded deal should be followed up on first
- Which funded deal should be registered first
- Which deals are delayed or failed

## How the Greedy Algorithm Works

The project uses two priority queues with Python's `heapq`.

1. Funding Priority Queue
   - Stores deals where funds have not transferred yet.
   - Sorts by the earliest estimated funding date.
   - This greedily picks the deal that needs follow-up soonest.

2. Registration Priority Queue
   - Stores deals where funds have transferred successfully.
   - Sorts by the oldest agreement signed date.
   - This greedily registers the oldest funded deal first.

When a deal is marked as funded, it is removed from the Funding Queue and moved into the Registration Queue.

Delayed funding updates the estimated funding date and reorders the Funding Queue. Bounced or failed funding marks the deal as failed and removes it from active scheduling.

The user can register the next oldest funded deal, or register a specific funded deal by entering its VIN.

## Project Structure

```text
auto_scheduler/
├── src/
│   ├── main.py
│   ├── deal.py
│   └── scheduler.py
├── tests/
│   └── test_scheduler.py
├── README.md
├── requirements.txt
└── Makefile
```

## How to Run

```bash
python3 src/main.py
```

## How to Run Tests

```bash
python3 -m unittest discover tests
```

The tests use Python's built-in `unittest` module.

## Time Complexity

- Add Deal: `O(log n)`
- Update Funding Status: `O(n)` because finding/removing by VIN requires a search, then the heap is updated
- Register Next Deal: `O(log n)`

## Space Complexity

- `O(n)` because the scheduler stores all active deals in priority queues and a dictionary.
