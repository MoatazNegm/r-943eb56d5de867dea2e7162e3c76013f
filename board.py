"""board: the kept book of jobs (read only; stand-in: a dict in memory per folder name)."""
import copy

BOOKS = {}


def load(d):
    """A fresh copy of the book: {"mine": {job id: entry}, "won": {}, "out": [message, ...]}."""
    return copy.deepcopy(BOOKS[d])
