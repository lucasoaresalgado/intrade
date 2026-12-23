"""What each run can unlock for the next ones, and what has to be done for it. Every number here is a placeholder to be tuned."""
from dataclasses import dataclass
from typing import Callable


@dataclass(frozen=True)
class Milestone:
    kind: str                # country, product, supplier or service
    how: str                 # what the player reads
    now: Callable            # game: how far this run got
    goal: float = 1


def sells(key):
    return lambda g: g.stock[key].weeks_sold


def orders_from(country):
    return lambda g: sum(n for s, n in g.delivered_by.items() if g.roster[s].country == country)


def received(g):
    return g.received


def licenses(g):
    return len(g.licenses)


KM_WEEK, KM_RADAR = 90, 3                # Keller + Müller show up at whichever comes first: a week or a RADAR tier

UNLOCKS = {
    # countries
    "china": Milestone("country", "Receive 3 shipments", received, 3),
    "mexico": Milestone("country", "Get your first RADAR upgrade", lambda g: g.radar),
    "canada": Milestone("country", "Get 2 import licenses", licenses, 2),
    "germany": Milestone("country", "Receive 10 shipments", received, 10),
    "france": Milestone("country", "Sell 1,000,000 LC in total", lambda g: g.total_sales, 1_000_000),
    "dubai": Milestone("country", "Trade USD 300,000 in total", lambda g: g.traded, 300_000),
    "japan": Milestone("country", "Receive 20 shipments", received, 20),
    # products
    "emoto": Milestone("product", "Reach the USD 150,000 RADAR tier", lambda g: g.radar),
    "brake": Milestone("product", "Sell car tires for 10 weeks", sells("car"), 10),
    "ceramic": Milestone("product", "Sell brake kits for 20 weeks", sells("brake"), 20),
    "solar": Milestone("product", "Sell notebooks for 20 weeks", sells("notebook"), 20),
    "bearing": Milestone("product", "Sell 4 different products", lambda g: sum(s.weeks_sold > 0 for s in g.stock.values()), 4),
    "precision": Milestone("product", "Sell bearings for 20 weeks", sells("bearing"), 20),
    "noodle": Milestone("product", "Sell beverages for 10 weeks", sells("drink"), 10),
    "fries": Milestone("product", "Receive 5 orders from Argentina", orders_from("argentina"), 5),
    "dates": Milestone("product", "Sell lentils for 20 weeks", sells("lentil"), 20),
    "finewine": Milestone("product", "Sell Argentine wine for 15 weeks", sells("wine"), 15),
    "tequila": Milestone("product", "Sell fine wine for 15 weeks", sells("finewine"), 15),
    "toy": Milestone("product", "Get 3 import licenses", licenses, 3),
    "medicine": Milestone("product", "Get 4 import licenses", licenses, 4),
    "perfume": Milestone("product", "Have 500,000 LC in cash", lambda g: g.cash, 500_000),
    "oud": Milestone("product", "Sell designer perfume for 15 weeks", sells("perfume"), 15),
    "kit": Milestone("product", "Buy a refrigerated room (after the first RADAR upgrade)", lambda g: g.room),
    "cigarette": Milestone("product", "Reach the end of the first elections, in week 31 of year 2", lambda g: g.week, 82),
    "ecig": Milestone("product", "Get away with a misdeclaration", lambda g: "cheated" in g.feats),      # one opens them all
    # suppliers: every country has at least one from the start
    "ohmbrook": Milestone("supplier", "Receive 5 orders from the United States", orders_from("us"), 5),
    "candlewick": Milestone("supplier", "Sell food safety test kits for 15 weeks", sells("kit"), 15),
    "tenrivers": Milestone("supplier", "Receive 10 orders from China", orders_from("china"), 10),
    "voltpanda": Milestone("supplier", "Receive 20 orders from China", orders_from("china"), 20),
    "jadekettle": Milestone("supplier", "Sell noodles for 10 weeks", sells("noodle"), 10),
    "brightox": Milestone("supplier", "Throw away oxidized units instead of selling them", lambda g: "threw away" in g.feats),
    "rustdragon": Milestone("supplier", "Get raided by the police", lambda g: g.raids),
    "zahnwerk": Milestone("supplier", "Receive 5 orders from Germany", orders_from("germany"), 5),
    "goldendhow": Milestone("supplier", "Receive 5 orders from Dubai", orders_from("dubai"), 5),
    "soindoux": Milestone("supplier", "Sell medicines for 15 weeks", sells("medicine"), 15),
    "coteauvert": Milestone("supplier", "Receive 5 orders from France", orders_from("france"), 5),
    "rivesaline": Milestone("supplier", "Receive 10 orders from France", orders_from("france"), 10),
    "northfork": Milestone("supplier", "Receive 5 orders from Canada", orders_from("canada"), 5),
    "trescomales": Milestone("supplier", "Receive 5 orders from Mexico", orders_from("mexico"), 5),
    "cuatrovientos": Milestone("supplier", "Receive 10 orders from Argentina", orders_from("argentina"), 10),
    # services
    "wallet": Milestone("service", "Trade USD 50,000 in total", lambda g: g.traded, 50_000),
    "consolidation": Milestone("service", "Have 4 shipments on the way at the same time", lambda g: len(g.shipments), 4),
    "omega": Milestone("service", "Sell 3,000,000 LC in total", lambda g: g.total_sales, 3_000_000),
    "omega_analysts": Milestone("service", "Work with Omega Trading for 26 weeks", lambda g: g.omega_weeks, 26),
    "km": Milestone("service", f"Reach week {KM_WEEK % 52 + 1} of year {KM_WEEK // 52 + 1}, or the USD 1,000,000 RADAR tier",
                    lambda g: KM_WEEK if g.radar >= KM_RADAR else g.week, KM_WEEK),
}
