"""Files of the player: what is unlocked for every run, and the run being played, saved after each move."""
import json
import os
import pickle
import time
from pathlib import Path

from game import BIG, BUYERS, WAREHOUSES, Game

UNLOCKED = Path(__file__).with_name("unlocks.json")
SAFE = {"game", "suppliers"}             # the only modules whose classes a save can bring


class Reader(pickle.Unpickler):
    """A save can only hold data of the game, never run other code."""
    def find_class(self, module, name):
        if (module in SAFE and name in ("Game", "Product", "Shipment", "Group", "Stock", "Account", "Client", "Cargo", "Supplier")
                or (module, name) in (("random", "Random"), ("builtins", "set"))):
            return super().find_class(module, name)
        raise pickle.UnpicklingError(f"{module}.{name} doesn't belong in a save.")


def write(path, data):
    """All or nothing: a crash in the middle keeps the old file."""
    new = path.with_name(path.name + ".new")
    with open(new, "wb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())
    os.replace(new, path)


def unlocked(path):
    try:
        keys = json.loads(path.read_text())
        return {k for k in keys if isinstance(k, str)} if isinstance(keys, list) else set()
    except (FileNotFoundError, ValueError):
        return set()


def unlock(path, keys):
    """Adds to what was already there."""
    if set(keys) - unlocked(path):
        write(path, json.dumps(sorted(unlocked(path) | set(keys))).encode())


def save(path, game, news=()):
    write(path, pickle.dumps((game, list(news))))


def load(path):
    """(game, news) of the saved run, or None. A file that can't be read is put aside, never deleted."""
    try:
        with open(path, "rb") as f:
            game, news = Reader(f).load()
        # a save of an older version doesn't have what was added later. Before the warehouses there was space for everything
        new = Game(0)
        old, always = "warehouse" not in game.__dict__, "missing" not in game.__dict__
        game.__dict__ = {**new.__dict__, **game.__dict__}
        for k, p in game.products.items():       # the seasons belong to the rules, not to the run
            p.season = new.products[k].season
        for key, a in [*game.accounts.items(), *game.proposals.items()]:
            a.name = BIG[key]        # they had no names before
        if (game.takeover or game.offer is not None) and not game.buyer:
            game.buyer = BUYERS[max(BUYERS, key=game.category_share)]
        if always:               # every supplier was always in the market before. The ones you know stay
            game.missing = set()
            game.scatter({*game.delivered_by, *(s.supplier for s in game.shipments)})
        while old and game.warehouse < len(WAREHOUSES) - 1 and game.stored() + game.waiting() > game.capacity():
            game.warehouse += 1
        return game, news
    except FileNotFoundError:
        return None
    except Exception:                # a broken pickle can raise anything
        put_aside(path)
        return None


def put_aside(path):
    if path.exists():
        os.replace(path, path.with_name(f"{path.name}.{time.strftime('%Y%m%d-%H%M%S')}.old"))
