"""Intrade prototype: game rules only, no input/output. One turn = one week.

Every number here is a placeholder to be tuned.
"""
import json
import random
import statistics
from dataclasses import dataclass, field, replace
from pathlib import Path
from milestones import UNLOCKS
from suppliers import NEW_NAMES, SUPPLIERS

TRADE = json.loads(Path(__file__).with_name("trade_data.json").read_text())      # made by extract_data.py

START_CASH = 150_000
USD_SWING = TRADE["usd_daily_swing"]     # the real one
USD_START, USD_FLOOR, USD_CEILING = 5.40, 2.0, 6.0
USD_TARGET = {"left": (5.4, 6.0), "right": (2.0, 4.8)}   # where the dollar slowly goes with each side in your country
USD_PULL = .005              # how fast, per day
USD_SPREAD = .01             # what the bank keeps when you buy or sell dollars
IOF = .08                    # tax when you sell dollars
OVERDRAFT = -30_000          # below this the company is bankrupt
OVERHEAD = 5_000             # LC per month
ANALYST_SALARY = 4_000       # LC per month
OMEGA_ANALYST_SALARY = 8_000 # LC per month, replaces the regular analyst
SUPPLY_SALARY = 6_000        # LC per month, Omega's supply chain analyst
GROUP_FREIGHT = {1: 1, 2: .75, 3: .65}   # freight of a consolidated shipment, by number of orders (3 = 3 or more)
GROUP_MAX, GROUP_WEEKS = 5, 2            # orders in a group, weeks until everything should be in the warehouse
WAREHOUSE_RISK = {"china": .7, "canada": .7, "japan": .7, "mexico": 1.4, "germany": 1.4, "france": 1.4}  # others 1
WAREHOUSE_LOSS = (.05, .20)
CALM = .03                   # stress the supply chain analyst loses every week
AUTO_STRESS = .02            # stress of a week doing your job
QUIT_RISK, QUIT_CHANCE = .8, .3          # above this stress they can quit any week. At 1 they always do
REST_WEEKS, SENIOR_REST_WEEKS, REST_RELIEF = 2, 1, .5
RESERVE = 25_000             # LC the analyst tries to keep, less when anxious
GUESS_ERROR = .20            # how wrong the predictions of a calm analyst are
PANIC = .8                   # how impulsive stress makes the analyst
VACANCY_WEEKS = 4            # to get a new analyst after one quits
HISTORY = 26                 # weeks of sales the supply chain analyst looks at
DEFECT = (.05, .30)          # part of the units that come bad, when it happens
DEFECT_MEAN = sum(DEFECT) / 2
SERVICE = 1.65               # safety stock factor, about 95% of the weeks without running out
ORDER_COVER = 8              # weeks of sales in each suggested order
WIN_SHARE = 0.45
WIN_SALES = 60_000_000       # LC sold in the last 52 weeks
MAX_OFFERS = 4               # refusing the last one closes the company
RETIREMENT = 520             # weeks
PRICE_REVIEW = {"us": 26, "china": 26, "dubai": 26, "japan": 26, "germany": 13, "france": 13, "mexico": 52}     # weeks. The others never change
PRICE_SPREAD = (.20, .35)    # how far from the average of the country a supplier price can go. The products that move more in real life get more
MISSING = (.25, .45)         # part of the suppliers that aren't in the market when a run starts
NEW_BATCH, BATCH_CHANCE, BATCH_SIZE = 13, .7, 3      # weeks between the batches of new suppliers, chance of each, most suppliers in one
UNRELIABLE = .15             # chance of delay from which a supplier can be up to 5 weeks late, not 3
PRICING = {                  # selling price compared to the usual one: where it starts to make the product harder to sell, and where nobody buys
    "partner": (1.0, 2.0), "intersales": (1.5, 2.5), "manager": (2.0, 3.0)}
NEW_REACH = .08              # customer base of a product you just started selling
NO_ANALYST_CAP = 0.44
KM_ANALYST_SALARY = 12_000   # LC per month, Keller + Müller's data analyst
STUDY_EVERY, STUDY_SIZE = 52, 2      # weeks between market studies, products in each one
CATEGORIES = {               # the market share that counts is the one of a category
    "vehicles": "Vehicles and parts", "tech": "Electronics and energy", "industry": "Industrial supplies", "food": "Food",
    "drinks": "Drinks", "health": "Health and beauty", "leisure": "Leisure and convenience",
}
PLACES = {                   # product: main category, secondary one. The weights change every game and the player is never told
    "quad": ("vehicles", "leisure"), "car": ("vehicles", None), "emoto": ("vehicles", "tech"), "brake": ("vehicles", None),
    "ceramic": ("vehicles", "industry"), "notebook": ("tech", None), "solar": ("tech", "industry"), "bearing": ("industry", "vehicles"),
    "precision": ("industry", "tech"), "noodle": ("food", "leisure"), "lentil": ("food", None), "fries": ("food", None),
    "dates": ("food", "health"), "drink": ("drinks", "leisure"), "wine": ("drinks", None), "finewine": ("drinks", None),
    "tequila": ("drinks", "leisure"), "kit": ("health", "food"), "medicine": ("health", None), "perfume": ("health", None),
    "oud": ("health", "leisure"), "toy": ("leisure", None), "cigarette": ("leisure", None),
}
MAIN_WEIGHT, SECOND_WEIGHT = (1, 6), (.2, .5)        # the secondary is a part of the main one
SHARE_WINDOW = 8             # weeks used to measure market share
COMPETITORS = 2.2            # strength of the competition
RADAR = [50_000, 150_000, 400_000, 1_000_000, 2_500_000, None]      # USD per 26 weeks
RADAR_RULES = {              # tier: (shipments received, total USD traded)
    1: (3, 30_000), 2: (6, 150_000), 3: (12, 500_000), 4: (20, 1_500_000), 5: (30, 4_000_000)}
FREIGHT_FIXED = 400          # USD per shipment: documents, handling, minimum margin
RATE_SWING = TRADE["brent_monthly_swing"] / 2      # weekly, freight rates follow the oil price
CONTRACT_WEEKS = 12          # minimum contract with a forwarder who bills monthly
LICENSE_FEE, LICENSE_WEEKS = 6_000, 4
DODGE_CAUGHT, DODGE_FINE = .40, (1_000, .01)     # hiding the need for a license with a wrong HS code: chance, fine (LC, share of the goods)
BUYOUT = 60_000              # LC to let the partner go
INTERSALES_COST = 12_000     # LC per month
MANAGER_MIN, MANAGER_MAX = 5_000, 20_000     # LC per month
SALESMAN_COST, SALESMAN_HIRING, MAX_SALESMEN = 3_000, 2_000, 10
ACCOUNT_REACH = .3           # customer base needed before a big customer shows up
ACCOUNT_START, ACCOUNT_ANSWER, ACCOUNT_RENEW, ACCOUNT_AWAY = 10, 4, 26, 52     # weeks
SUSPEND_AFTER, SUSPEND_WINDOW, SUSPEND_WEEKS = 3, 26, 8
CLAIM_COST = 1_500
LAW_GROWTH, LAW_GROWTH_WEEKS = .03, 30   # the weekly chance of one more law goes up by 3 points every 30 weeks
HOME = "home"                # the player's country, in the elections
VOTERS = (HOME, "canada", "france", "germany", "japan", "mexico")
ELECTION_START, ELECTION_LENGTH, ELECTION_EVERY = 74, 8, 104     # weeks: the middle of the second year, then every 2 years
CLOSING_START = ELECTION_START + ELECTION_LENGTH + 26            # 6 months after the first election, then every year
PLANT_NEWS, PLANT_BUILD = 96, 8          # week a multinational starts building a factory, weeks until it sells (year 3)
PLANT_PRICE = .85            # compared to the cheapest way of importing the same product
PLANT_DROP = .10             # of your sales, lost every week
PLANT_SCRAP = .10            # what the leftover stock is worth when nobody buys from you, compared to the factory price
CREDIT_AFTER = 15            # shipments delivered by a monthly forwarder before they offer to bill every 2 months
LEGAL_COUNT, LEGAL_AFTER = (1, 4), 8      # prohibited products a president allows in the elections, weeks they stay legal after them
SMUGGLER_SHARE = .20         # your market shares of the prohibited products, added up, that bother a competitor
SMUGGLER_RISK = .03          # weekly chance of being reported, for each week above that
RAID_SHARES = (.30, .45, .50)            # added shares that always bring the police: 1st time, 2nd time, and to arrest you
POLICE_FINES = (.30, .50)    # of your LC: 1st time, 2nd time on
FREEZE_WEEKS = 4
CLIENT_START, CLIENT_RECEIVED = (10, 80), 3      # weeks the companies look for you, shipments you need to be known
CLIENT_MARGIN = (.08, .14)   # over the cost of the shipment
CLIENT_ANSWER, CLIENT_WEEKS, CLIENT_BACK, CLIENT_REFUSED = 4, 26, (4, 12), 26    # weeks: to answer, contract, until they come back
CLIENT_LATE = 5              # weeks of delay that upset them
CLIENT_NEWS = 2              # weeks to tell them about a problem
CLIENT_PATIENCE, CLIENT_MEMORY = 2, 26   # problems, in how many weeks
CLIENT_MARKET = .14          # forwarder margin the clients consider normal: they pay the market price of the airfreight
CLIENT_RISK = (.01, .04)     # chances: lost, robbed
BIG = {                      # the big customer of each product. Every name is invented
    "quad": "Trilha Brava Quads", "car": "Jatobá Pneus", "notebook": "Lumiko Eletro", "emoto": "Zunido Entregas", "cigarette": "Tabacaria Brasa Velha",
    "kit": "Frigorífico Três Cutelos", "drink": "Supermercados Girassol Azul", "noodle": "Restaurantes Panela Torta", "wine": "Mercados Vila Caiçara",
    "finewine": "Hotéis Solar do Araçá", "perfume": "Cosméticos Flor de Nácar", "oud": "Magazine Pavão Dourado", "solar": "Energia Vento Norte",
    "bearing": "Máquinas Ferrabraz", "precision": "Oficina Asa Firme", "toy": "Brinquedos Pião Maluco", "brake": "Oficinas Mão na Roda",
    "ceramic": "Garagem Relâmpago Rubro", "tequila": "Bares Coruja Boêmia", "lentil": "Empório Grão de Ouro", "fries": "Burgers Topete",
    "medicine": "Farmácias Boa Folha", "dates": "Empório Raiz Viva"}
BUYERS = {                   # the multinational of each category, that wants to buy your company
    "vehicles": "Titanwerke Mobility", "tech": "Hexavolt Global", "industry": "Ironmarch Industries", "food": "Colossal Harvest Foods",
    "drinks": "Grand Meridian Beverages", "health": "Vitalume Group", "leisure": "Merrimount Holdings"}
GOODBYE = 8                  # weeks that a big customer who left stays in the contracts
CLIENTS = (                  # name, cargo, country, USD of airfreight, weeks between shipments
    ("Hospital Santa Aurora", "surgical implants", "germany", 5_500, 4),
    ("Trigal Dourado Seeds", "seed samples", "argentina", 3_500, 3),
    ("Brisamar Telecom", "network equipment", "china", 7_000, 4),
    ("Ferrovia Vale Alto", "urgent train parts", "us", 9_000, 5),
    ("Kitanda Eletro", "spare parts", "mexico", 5_000, 3))
CLOSINGS = (3, 5)            # suppliers that go out of business each time
SPEECHES = {                 # of the new president of your country
    "right": ("My friends, today the country chose order and hard work! We will protect our families: those who live "
              "off alcohol and nicotine will pay their share, and so will the big laboratories.",
              "They said it was impossible, and here we are! Our borders will be respected, our health is not a "
              "business for foreign laboratories, and vices will no longer be cheap in this country."),
    "left": ("Comrades, this victory belongs to the workers! Everyone will contribute a little, and those who fill our "
             "streets with imported tires and motorcycles will contribute a lot more.",
             "Today hope won! We will rebuild our industry with our own hands. If it can be made here, it will cost "
             "more to bring it from abroad, starting with tires and motorcycles.")}
# what a right wing president taxes, and what a left wing one taxes the most
RIGHT_TAXES = {"alcohol": ("wine", "finewine", "tequila"), "nicotine": ("ecig", "pouch", "cigarette"), "pharmaceuticals": ("medicine",),
               "food safety test kits": ("kit",)}
LEFT_TAXES = {"motorcycles": ("emoto",), "car tires": ("car",), "quad bike tires": ("quad",)}
BIG_TAX, SMALL_TAX, SMALL_TAX_SPREAD = (.10, .20), (.02, .05), .6        # rates, share of the products with a small one
TENSE_PRICE, TENSE_LATE, TENSE_YELLOW, TENSE_RED = 1.05, .08, .05, .02   # trading with a government of the other side
SENIOR_WEEKS = 30            # weeks of orders until the supply chain analyst is promoted
SENIOR_CALM = .5             # stress and mistakes of a senior, compared to a junior
LAW_AIM = .10               # chance of a new law aiming at something you sell, not at a random product
AGENCY_FINE, AGENCY_RATE = 2_000, .10     # LC, plus a share of the goods value
STORAGE = .005               # of the goods value, per week held
ABANDON_WEEKS = 13
ANALYST_AUTO = 1_000_000     # total sales in LC that bring the analyst automatically
ROOM_PRICE, ROOM_ENERGY = 120_000, 2_000      # refrigerated room: price, LC per month
ROOM_BREAKS = .02            # chance per week
REPAIR_COST = 10_000
SPOIL_WEEKS = 2              # weeks a broken room takes to ruin the stock
COLD_FREIGHT = 2.5
COLD_FAILS = {"sea": .06, "air": .03, "land": .05}
LOSSES = {"sea": (.07, .05, .08), "land": (.05, .10, .08)}       # chances: lost, robbed, damaged
LAND_WEEKS = {"argentina": 2}            # countries that can send trucks
LAND_FREIGHT = .7            # compared to the sea
COURIER = {                  # small and light products: kg and liters of each unit, already packed
    "ecig": (.05, .2), "pouch": (.02, .07), "expired": (.15, .6), "hair": (.12, .2), "cigarette": (.3, 1.5),
    "perfume": (.35, .8), "oud": (.35, .8), "medicine": (.3, .9)}
COURIER_KG, COURIER_LITERS = 30, 120     # the biggest package, about 60 x 50 x 40 cm
COURIER_LIMIT, COURIER_WEEKS = 3_000, 4  # USD of products: the sum of the couriers of these weeks has to be below it
COURIER_TAX = .35            # simplified: one tax on everything
COURIER_FREIGHT, COURIER_FIXED = 2, 40   # compared to the sea (air is 5), USD per shipment
COURIER_FINE, COURIER_DUE = 1.0, 2       # above the limit: fine compared to the products, weeks to pay the tariff
COURIER_SUSPICION = ((15, 1.0), (9, .7), (5, .3))    # more couriers of a prohibited product than this, in the whole game: chance of losing it
COURIER_ODDS = .2            # inspection odds compared to a normal shipment
OXIDATION = .08              # chance per maritime shipment of eletronics
TRUST_LOSS = .93             # weekly, forever, after selling oxidized units

WAREHOUSES = (               # name, cubic meters, LC to move into it. You start in the first one
    ("Garage", 60, 0), ("Small warehouse", 250, 60_000), ("Big warehouse", 1_000, 250_000), ("Distribution center", 4_000, 900_000))
KM_SPACE, KM_RENT = 1_500, 1_500         # Keller + Müller's warehouse, for their clients: cubic meters, LC per month
PORT_FEE = .02               # of what the goods cost, for each week waiting at the port for space
VOLUME = {                   # cubic meters of each unit, packed
    "quad": .06, "car": .08, "notebook": .012, "emoto": 1.2, "kit": .01, "drink": .015, "noodle": .003, "wine": .012, "finewine": .012,
    "tequila": .012, "perfume": .0008, "oud": .0008, "solar": .06, "bearing": .008, "precision": .008, "toy": .05, "brake": .008, "ceramic": .008,
    "lentil": .035, "fries": .02, "medicine": .0009, "dates": .008, "cigarette": .0015,
    "ecig": .0002, "pouch": .00007, "motor": .5, "expired": .0006, "pesticide": .03, "hair": .0002}
DIFFICULTY = {"easy": 0, "medium": .25, "hard": .45}     # how much less a product sells when nobody knows how to sell it
SELLING = {                  # the others are easy. The prohibited ones sell alone, whoever sells them
    "car": "medium", "notebook": "medium", "toy": "medium", "wine": "medium", "fries": "medium", "bearing": "medium", "perfume": "medium",
    "dates": "medium", "emoto": "hard", "kit": "hard", "solar": "hard", "precision": "hard", "ceramic": "hard", "finewine": "hard",
    "tequila": "hard", "oud": "hard"}
FAME, FAME_SHARE = .25, .4   # with this share of a product everybody knows you: that much more selling power, and it isn't difficult anymore
AGENCY_HELP, FULL_TEAM = .5, 5           # part of the difficulty that Intersales or a manager alone takes away, salesmen that take away the rest

COUNTRIES = {"us": "United States", "china": "China", "argentina": "Argentina", "mexico": "Mexico",
             "germany": "Germany", "france": "France", "canada": "Canada", "dubai": "Dubai", "japan": "Japan"}
SEA_WEEKS = {"us": 4, "china": 6, "argentina": 3, "mexico": 3, "germany": 4, "france": 4, "canada": 4,
             "dubai": 5, "japan": 7}
MERCOSUR = {"argentina"}     # no import duty
LOYALTY, LOYALTY_MAX = .01, .05          # discount for every 3 orders delivered by the same supplier
SEASON_SWING = .35           # every legal product goes at least this much above or below its average in some month
SEASON_WEEKS = 26            # weeks selling a product until you know its seasons
MONTHS = ("January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December")
SEASON_LEAD = 2              # months between the peak of the imports and the peak of the sales


@dataclass
class Product:
    name: str
    fob: dict                # USD per unit, by country
    sea: float               # USD freight per unit
    price: float             # LC market price
    demand: float            # units per week, whole market
    ii: float
    ipi: float
    license: bool = False
    prohibited: bool = False
    fake: tuple = (0.10, 0.0)   # (II, IPI) of the wrong HS code
    fake_name: str = "a similar product"
    agency: str = "The licensing agency"
    big: str = ""            # who the big customer is, empty = there isn't one
    cold: bool = False
    eletronic: bool = False  # can oxidize on maritime freight
    easy: bool = False       # sells without building a customer base
    shelf: int = 0           # weeks from the order to the limit date, 0 = doesn't expire
    season: tuple = ()       # demand of each month compared to the average, January first
    swing: float = 0         # how much the real import prices move


def real_fob(data, kg, *countries):
    """USD per unit, from what the country really paid per tonne."""
    price = TRADE["products"][data]["usd_per_tonne"]
    return {c: round(price[c] * kg / 1000, 2) for c in countries}


def strong(season):
    """The seasons of the game are stronger than the real ones, and change little by little from one month to the next."""
    if not season:
        return season
    soft = [(season[m - 1] + 2 * season[m] + season[(m + 1) % 12]) / 4 for m in range(12)]
    mean = sum(soft) / 12
    swing = max(abs(x - mean) for x in soft)
    more = max(1.8, (SEASON_SWING + .6 * swing) / swing)
    return tuple(round(max(.3, 1 + (x / mean - 1) * more), 3) for x in soft)


def add_real_data(products):
    """Seasons and price swings of the real imports. The swing also has changes of mix, so only part counts."""
    for key, p in products.items():
        data = TRADE["products"].get(REAL_DATA.get(key, key))
        if data:
            p.season = tuple(data["season"][(m - SEASON_LEAD) % 12] for m in range(12))
            p.swing = min(data["price_swing"], .10) * .3
        p.season = strong(p.season)
    return products


REAL_DATA = {"finewine": "wine", "oud": "perfume", "precision": "bearing", "ceramic": "brake"}


def catalog():
    return add_real_data({
        "quad": Product("Quad bike tires", {"us": 30, "china": 22, "japan": 24, "germany": 33}, 3.5, 380, 1100, .10, 0,
                        fake=(.02, 0), fake_name="tire parts", big="A quad bike factory"),
        "car": Product("Car tires", {"us": 40, "china": 28, "argentina": 45}, 4, 560, 750, .35, .02, license=True,
                       fake_name="quad bike tires", agency="INMETRO", big="A national tire store chain"),
        "notebook": Product("Notebooks", {"us": 420, "china": 330, "mexico": 517}, 8, 5200, 150, .12, .12,
                            fake=(.08, .05), fake_name="computer parts", big="An eletronics retail chain", eletronic=True),
        "emoto": Product("Eletric motorcycles", {"us": 1500, "china": 900}, 130, 22000, 40, .35, .25,
                         fake=(.16, .05), fake_name="eletric scooters", big="A delivery company", eletronic=True),
        "ecig": Product("Eletronic cigarettes", {"us": 6, "china": 3}, .3, 90, 5000, .16, .10,
                        prohibited=True, fake=(.16, .10), fake_name="eletronic accessories", eletronic=True, easy=True),
        "pouch": Product("Nicotine pouches", {"us": 2.2, "canada": 2.4, "china": 1.1}, .1, 38, 8000, .16, .10,
                         prohibited=True, fake=(.16, .05), fake_name="chewing gum", easy=True),
        "motor": Product("Used car motors", {"china": 180}, 25, 4200, 90, .18, .05,
                         prohibited=True, fake=(.18, .05), fake_name="new car parts", easy=True),
        "expired": Product("Expired medication (box)", {"argentina": 5}, .2, 100, 3500, .08, 0,
                           prohibited=True, fake=(.08, .05), fake_name="vitamins", easy=True),
        "pesticide": Product("Toxic pesticides", {"us": 22}, 1.5, 480, 1000, .14, 0,
                             prohibited=True, fake=(.14, .05), fake_name="fertilizers", easy=True),
        "hair": Product("Unregulated hair growth", {"china": 2.5}, .15, 75, 4200, .18, .10,
                        prohibited=True, fake=(.18, .10), fake_name="shampoo", easy=True),
        # legal, but the taxes are huge
        "cigarette": Product("Cigarettes (carton)", {"us": 14, "canada": 15, "china": 9}, .5, 290, 1700, .20, .60, license=True,
                             fake=(.16, .30), fake_name="herbal tea", agency="ANVISA", big="A tobacco shop chain",
                             season=(1.08, 1.05, .98, .94, .93, .95, 1, .98, .94, .97, 1.03, 1.15)),
        "kit": Product("Food safety test kits", {"us": 60, "china": 40, "japan": 97}, 2, 1000, 1250, .02, 0, license=True,
                       fake=(0, 0), fake_name="lab plastics", big="A big meat company", agency="MAPA", cold=True),
        "drink": Product("Beverages", {"us": 4, "china": 3, "argentina": 4.2, "germany": 2.8}, .6, 85, 6000, .20, .15, license=True,
                         fake=(.10, .05), fake_name="syrups", big="A supermarket chain", agency="MAPA", shelf=16),
        "noodle": Product("Noodles", {"china": .8}, .15, 9.5, 40000, .16, 0,
                          fake=(.10, 0), fake_name="flour", big="A restaurant chain", shelf=20),
        # from here on, the prices are what the real imports cost per tonne (trade_data.json)
        "wine": Product("Argentine wine (6 bottles)", real_fob("wine", 8, "argentina"), 1.6, 330, 1200, .27, .10,
                        fake=(.10, .05), fake_name="grape juice", big="A supermarket chain"),
        "finewine": Product("Fine wine (6 bottles)", real_fob("wine", 8, "france", "us"), 1.6, 1100, 350, .27, .10,
                            fake=(.10, .05), fake_name="grape juice", big="A hotel chain"),
        "perfume": Product("Designer perfume", real_fob("perfume", .35, "france", "us"), .1, 310, 1300, .18, .25,
                           license=True, fake=(.18, .07), fake_name="body lotion", agency="ANVISA",
                           big="A cosmetics chain"),
        "oud": Product("Arabian perfume", real_fob("perfume", .35, "dubai"), .1, 95, 3000, .18, .25,
                       license=True, fake=(.18, .07), fake_name="body lotion", agency="ANVISA",
                       big="A department store"),
        "solar": Product("Solar panels", real_fob("solar", 25, "china", "mexico"), 3, 600, 2300, .25, 0,
                         fake=(.12, 0), fake_name="glass panels", big="An energy company"),
        "bearing": Product("Bearings (box)", real_fob("bearing", 10, "china"), 1.5, 700, 700, .16, .05,
                           fake=(.08, 0), fake_name="steel rings", big="A machine factory"),
        "precision": Product("Precision bearings (box)", real_fob("bearing", 10, "japan", "germany"), 1.5,
                             2500, 190, .16, .05, fake=(.08, 0), fake_name="steel rings", big="An aircraft workshop"),
        "toy": Product("Toys (box)", real_fob("toy", 10, "china"), 2.5, 560, 1500, .20, .10, license=True,
                       fake=(.10, 0), fake_name="plastic parts", agency="INMETRO", big="A toy store chain"),
        "brake": Product("Brake kits", real_fob("brake", 5, "china", "argentina"), 1,
                         240, 3700, .18, .05, fake=(.08, 0), fake_name="metal parts", big="A car repair chain"),
        "ceramic": Product("Premium brake kits", real_fob("brake", 5, "germany", "canada", "mexico"), 1,
                           620, 700, .18, .05, fake=(.08, 0), fake_name="metal parts", big="A sports car workshop"),
        "tequila": Product("Tequila (6 bottles)", real_fob("tequila", 8, "mexico"), 1.6, 620, 480, .20, .30,
                           fake=(.10, .10), fake_name="agave syrup", big="A bar chain"),
        "lentil": Product("Lentils (25 kg)", real_fob("lentil", 25, "canada", "us", "argentina"), 2, 320, 900, .10, 0,
                          license=True, fake=(.02, 0), fake_name="animal feed", agency="MAPA", big="A food packer"),
        "fries": Product("Frozen fries (box)", real_fob("fries", 10, "argentina"), 1, 190, 4500, .14, 0,
                         fake=(.10, 0), fake_name="frozen vegetables", big="A burger chain", cold=True, shelf=40),
        "medicine": Product("Medicines (box)", real_fob("medicine", .3, "france", "china"), .1, 360, 2500, .08, 0,
                            license=True, fake=(.02, 0), fake_name="vitamins", agency="ANVISA", big="A pharmacy chain"),
        "dates": Product("Dates (5 kg)", real_fob("dates", 5, "dubai"), .8, 270, 800, .10, 0,
                         fake=(.04, 0), fake_name="raisins", big="A health food chain", shelf=30),
    })


# The margin is hidden: the player only sees prices that already include it.
# freight: what they pay the carriers, compared to the market rate.
# monthly: they pay the freight, taxes and storage, and bill everything plus margin at the end of the month.
FORWARDERS = {
    "gsb": dict(name="GSB", warehouse=.08, margin=.08, growth=.02, errors=.12, hard={"kit": .60}, catch=.15, freight=1.0,
                news=False, monthly=False),
    "tradexperts": dict(name="Tradexperts", warehouse=.04, margin=.14, growth=0, errors=.04, hard={}, catch=0, freight=.97,
                        news=True, monthly=False),
    "omega": dict(name="Omega Trading", warehouse=.05, margin=.18, growth=0, errors=.04, hard={}, catch=0, freight=1.0,
                  news=False, monthly=False),
    "km": dict(name="Keller + Müller", warehouse=.01, margin=.25, growth=0, errors=0, hard={}, catch=0, freight=.95, air=.55,
               news=True, monthly=True),
}

# FDS, the courier company, is hired directly: officially, those shipments have nothing to do with your company
CARRIERS = {**FORWARDERS, "courier": dict(name="FDS", margin=0, growth=0, errors=0, hard={}, catch=0, freight=1.0, news=False,
                                          monthly=False)}

TRICKS = {
    "none": "Declare the truth",
    "code": "Wrong HS code",
    "value": "Undervalue by 50%",
    "quantity": "Declare 30% fewer items",
    "disguise": "Disguise as an allowed product",
}
UNDERVALUE_YELLOW = .10      # suspicious prices attract the auditor
CATCH_YELLOW = {"code": .5, "value": .8, "disguise": .5, "quantity": .1}
CATCH_RED = {"code": .95, "value": .9, "disguise": .95, "quantity": .95}

def listed(names):
    return " and ".join([", ".join(names[:-1]), names[-1]] if len(names) > 1 else names)


class Refused(Exception):
    """The player asked for something the rules don't allow."""


@dataclass(eq=False)
class Shipment:
    id: int
    country: str
    product: str
    qty: int
    mode: str
    term: str
    insured: bool
    trick: str
    forwarder: str
    arrives: int
    goods: float             # USD
    freight: float           # USD
    declared: float = 0      # USD
    ordered: int = 0         # week
    supplier: str = ""
    guess: float = 1.0       # how wrong the estimate of a monthly invoice is
    paid: float = 0          # USD already paid
    insurance: float = 0     # USD, already inside the freight
    group: object = None     # Group, when consolidated
    factor: float = 1        # freight discount of the consolidation
    checked: bool = False    # the supplier's delay was already decided
    state: str = "transit"   # supplier, warehouse (consolidated only), transit, customs, held
    release: int = 0
    held_since: int = 0
    cost: float = 0          # LC spent so far
    expires: int = 0
    formal: bool = False     # a courier above the limit, treated as a normal import
    due: float = 0           # LC of tariff to release it
    deadline: int = 0        # week you lose it if you don't pay

    def informal(self):
        """On the record, it has no commercial purpose and nothing to do with your company."""
        return self.mode == "courier" and not self.formal


@dataclass(eq=False)
class Group:
    """Orders of the same country consolidated in one shipment."""
    id: int
    country: str
    shipments: list
    due: int                 # week everything should be in the warehouse
    state: str = "collecting"            # collecting, packing, sailing
    leaves: int = 0
    asked: bool = False      # the player was told that a supplier is late


@dataclass
class Stock:
    qty: int = 0
    cost: float = 0          # LC average landed cost
    price: float = 0
    reach: float = NEW_REACH
    trust: float = 1.0       # 1.0 = never sold oxidized units
    sold: list = field(default_factory=list)
    market: list = field(default_factory=list)
    history: list = field(default_factory=list)      # (units, LC), only weeks that started with stock
    batches: list = field(default_factory=list)      # [limit week, qty], perishables only
    weeks_sold: int = 0      # weeks with sales, to learn the seasons
    records: list = field(default_factory=list)      # last year: (week, units, LC, market units, stock left, LC of cost)


@dataclass
class Account:
    """A big customer, first as a proposal and then as a contract."""
    key: str
    name: str
    qty: int                 # units per week
    price: float
    expires: int             # week the proposal ends
    start: int = 0
    renew: int = 0
    asking: int = 0          # week to answer the discount request, 0 = no request
    mood: float = 1.0


@dataclass(eq=False)
class Client:
    """A company that may hire you to coordinate its shipments."""
    name: str
    cargo: str
    country: str
    freight: float           # USD per shipment, by air, before the freight market and the forwarder
    every: int               # weeks between shipments
    calls: int = 0           # week they look for you
    answer: int = 0          # week the proposal ends, 0 = no proposal
    margin: float = 0
    until: int = 0           # week the contract ends, 0 = no contract
    leaves: int = 0          # week of the next shipment
    problems: list = field(default_factory=list)     # weeks
    lost: bool = False
    paid: int = -99          # week of the last shipment that arrived


@dataclass(eq=False)
class Cargo:
    """A shipment you coordinate for a client. Nothing here is yours."""
    id: int
    client: Client
    forwarder: str
    arrives: int
    guess: float
    bill: float = 0          # LC, what the client pays, before your margin
    cost: float = 0          # LC, what you spent
    late: int = 0            # weeks
    checked: bool = False
    tell: int = 0            # last week to tell the client about a problem, 0 = nothing to tell
    silent: bool = False     # the client found out alone


class Game:
    def __init__(self, seed=None, unlocked=()):
        self.rng = random.Random(seed)
        self.products = catalog()
        secret = random.Random(self.rng.getrandbits(32) if seed is None else f"weights {seed}")      # apart, not to change the rest of the game
        self.weights = {k: {} for k in CATEGORIES}       # category: {product: weight}
        for key, (main, second) in PLACES.items():
            weight = self.weights[main][key] = secret.uniform(*MAIN_WEIGHT)
            if second:
                self.weights[second][key] = weight * secret.uniform(*SECOND_WEIGHT)
        self.studied = []            # products whose weights you know
        self.next_study = 0          # week
        self.week = 0
        self.cash = float(START_CASH)
        self.usd = USD_START
        self.usd_history = [USD_START]   # one per week
        self.dollars, self.dollar_cost = 0.0, 0.0        # USD in the wallet, and LC paid for each one
        self.pay_with_dollars = True     # False: the wallet is kept, and everything is paid in LC
        self.unlocked = set(unlocked)    # by the runs before this one
        self.earned = []                 # milestones of this run: they are unlocked for the next ones
        self.feats = set()               # what some milestones need to remember
        self.omega_weeks = 0             # working with Omega Trading
        self.grey_zone = tuple(k for k, p in self.products.items() if p.prohibited)      # even while a president allows some
        self.legal_until = {}            # prohibited product: week the ban is back
        self.banned = {}                 # prohibited product: week the ban came back
        self.forwarder = "gsb"
        self.gsb_margin = FORWARDERS["gsb"]["margin"]
        self.contract_until = 0          # week you can leave a monthly forwarder
        self.invoice = []                # [shipment, LC] advanced by a monthly forwarder
        self.rates = {c: 1.0 for c in COUNTRIES}     # freight market, by country
        self.prices = {}                 # (supplier, product): price compared to the average of the country, when it changed
        self.moves = {}                  # (supplier, product): the last change
        self.delivered_by = {}           # supplier: orders delivered
        self.roster = dict(SUPPLIERS)    # changes along the game
        self.missing = set()             # suppliers that aren't in the market yet
        self.closed = {}                 # supplier: week it comes back or is replaced, None = never
        self.names = {c: list(names) for c, names in NEW_NAMES.items()}
        self.guess = self.rng.uniform(.5, 1.5)   # error of the monthly forwarder estimates
        self.team = "partner"            # partner, intersales or manager
        self.partner_cost = 3_000.0
        self.manager_salary = 0
        self.salesmen = 0
        self.partner_revenge = None      # (week, product)
        self.analyst = False
        self.omega_analyst = False       # the analyst is Omega's, with a better dashboard
        self.km_analyst = False          # the analyst is Keller + Müller's
        self.supply_analyst = False
        self.stress = 0.0                # of the supply chain analyst, 0 to 1
        self.auto_weeks = 0              # weeks this analyst did your orders
        self.absent = 0                  # week the analyst is back, or that a new one can come
        self.groups = []
        self.radar = 0
        self.usage = []                  # (week, USD declared)
        self.couriers = []               # (week, USD of products, product)
        self.licenses = set()
        self.pending_licenses = {}
        self.mistakes = {}               # product: weeks of the agency's findings
        self.suspended = {}              # product: week the suspension ends
        self.shipments = []
        self.next_id = 1
        self.received = 0
        self.traded = 0.0                # USD declared on everything received
        self.stock = {k: Stock(price=p.price) for k, p in self.products.items()}
        self.yellow, self.permanent, self.grey = .10, 0.0, 0.0
        self.offenses = 0
        self.tariffs = []                # (expires, product, extra II)
        self.coming_laws = []            # (week, kind, product), announced 4 weeks before
        self.first_license = {k: p.license for k, p in self.products.items()}
        self.side = {c: self.rng.choice(("left", "right")) for c in VOTERS}
        self.usd_target = self.rng.uniform(*USD_TARGET[self.side[HOME]])
        self.taxes_of = {c: {} for c in VOTERS}          # product: extra tax of each president
        self.taxes_due = {c: self.rng.randint(4, 12) for c in VOTERS}    # week each president announces them
        self.votes = {}                  # chance of the right winning, during the elections
        self.revenue = []
        self.total_sales = 0.0
        self.accounts = {}               # product: big customer under contract
        self.proposals = {}              # product: big customer waiting for an answer
        self.away = {}                   # product: week a new big customer may come
        self.noticed = set()             # products that the analyst already said your partner can't sell
        self.oxidized = []               # units waiting for the player's decision
        self.warehouse = 0               # tier
        self.km_space = False            # renting Keller + Müller's
        self.port = []                   # what doesn't fit: dict(key, qty, cost of each, limit week)
        self.room = False
        self.broken = None               # week the refrigerated room broke
        self.repair_due = None
        self.offer = None
        self.buyer = None                # who wants the company
        self.goodbyes = []               # big customers who left: dict(key, name, week, reason)
        self.offers_made = 0
        self.dumping = 1.0
        self.takeover = False
        self.next_offer = 0
        self.km_shipments = 0            # delivered by a monthly forwarder
        self.credit = None               # None, "offered" or "on": one invoice every 8 weeks
        self.smuggling = 0               # weeks selling a lot of prohibited products
        self.raids = 0
        self.frozen = 0                  # week the police gives your account back
        self.plant = None                # the factory: product, week it opens, price, part of your sales it took
        self.clients = [Client(*c, calls=self.rng.randint(*CLIENT_START)) for c in CLIENTS]
        self.cargos = []
        self.over = None                 # None, "sold", "bankrupt", "closed", "arrested" or "retired"
        self.score = 0
        self.log = []
        self.scatter()

    # ---- helpers
    def when(self, week):
        """Weeks go from 1 to 52 every year. The year is only said when it isn't this one."""
        week = int(week)
        return f"week {week % 52 + 1}" + (f" of year {week // 52 + 1}" if week // 52 != self.week // 52 else "")

    def say(self, text):
        self.log.append(text)

    def available(self, key):
        if key in self.grey_zone:
            key = "ecig"             # one opens them all
        key = key.rstrip("*")        # who took the place of a supplier
        return key not in UNLOCKS or key in self.unlocked

    def earn(self):
        """Milestones of this run. What they unlock only comes in the next one."""
        for key, m in UNLOCKS.items():
            if key not in self.unlocked and key not in self.earned and m.now(self) >= m.goal:
                self.earned.append(key)
                self.say(f"MILESTONE: {m.how}. You get a new card when this run is over.")

    def give_up(self):
        if self.over:
            raise Refused("The game is over.")
        self.earn()
        self.offer = None
        self.over = "quit"

    def title(self, key):
        """Name of something that can be unlocked."""
        names = {**COUNTRIES, "wallet": "Dollar wallet", "consolidation": "Consolidated shipments", "omega_analysts": "Omega's analysts", "ecig": "The grey zone"}
        if key in names:
            return names[key]
        return FORWARDERS[key]["name"] if key in FORWARDERS else (SUPPLIERS if key in SUPPLIERS else self.products)[key].name

    def licensed(self, key):
        return key in self.licenses and key not in self.suspended

    def quality(self):
        """Manager performance, from 0 (cheapest) to 1 (best)."""
        return (self.manager_salary - MANAGER_MIN) / (MANAGER_MAX - MANAGER_MIN)

    def sales(self):
        """power: sales performance. grow/lose: weekly change of the customer base with/without
        stock. accounts: how well they deal with big customers, 0 to 1. top: how big it can get. firm: how much a price above the market hurts."""
        if self.team == "partner":
            return dict(power=1.0, grow=1.03, lose=.96, top=1.6, firm=2.5, accounts=0)
        if self.team == "intersales":
            return dict(power=1.25, grow=1.05, lose=.985, top=1.6, firm=2.5, accounts=.6)
        q, n = self.quality(), self.salesmen
        return dict(power=(.6 + .4 * q) * (.5 + 1.6 * n / (n + 4)), grow=1.01 + .05 * q,
                    lose=.93 + .06 * q, top=1.1 + .6 * q, firm=2.2 - .7 * q,
                    accounts=.05 + .95 * q)

    def difficulty(self, key):
        """Part of the sales you lose because the product is hard to sell. Intersales takes half of it away, a manager with a team all.
        Your partner can't sell the hard ones at all. The bigger your share, the less difficult it is. A high price adds to it."""
        if self.cant_sell(key):
            return 1
        return 1 - (1 - self.product_difficulty(key)) * (1 - self.overpriced(key))

    def overpriced(self, key):
        """Difficulty added by your price, from 0 to 1 = nobody buys. How far you can go depends on who sells."""
        start, stop = PRICING[self.team]
        return min(1, max(0, (self.stock[key].price / self.products[key].price - start) / (stop - start)))

    def product_difficulty(self, key):
        if self.products[key].easy:
            return 0
        help = {"partner": 0, "intersales": AGENCY_HELP}.get(self.team)
        if help is None:
            help = AGENCY_HELP + (1 - AGENCY_HELP) * min(1, self.salesmen / FULL_TEAM)
        return DIFFICULTY[SELLING.get(key, "easy")] * (1 - help) * (1 - self.fame(key))

    def cant_sell(self, key):
        """It stays in the warehouse until you hire somebody who knows how to sell it."""
        return self.team == "partner" and SELLING.get(key) == "hard"

    def fame(self, key):
        """How well known your product is, from 0 to 1. The prohibited ones have no brand."""
        return 0 if self.products[key].easy else min(1, self.share(key) / FAME_SHARE)

    def appeal(self, key):
        """What the product itself does to your selling power: its difficulty, and how well known it is."""
        return (1 - self.difficulty(key)) * (1 + FAME * self.fame(key))

    # ---- space, in cubic meters
    def capacity(self):
        return WAREHOUSES[self.warehouse][1] + (KM_SPACE if self.km_space else 0)

    def stored(self):
        return sum(s.qty * VOLUME[k] for k, s in self.stock.items())

    def waiting(self):
        """What will need space: at the port and on the way."""
        return sum(x["qty"] * VOLUME[x["key"]] for x in self.port) + sum(s.qty * VOLUME[s.product] for s in self.shipments)

    def fits(self, key):
        """Units that fit now. Your warehouse goes first, and then Keller + Müller's."""
        return max(0, int((self.capacity() - self.stored()) / VOLUME[key] + 1e-6))

    def store(self, key, qty, unit, expires=0):
        """Returns how many units had no space and wait at the port."""
        st, now = self.stock[key], min(qty, self.fits(key))
        if now:
            st.cost = (st.cost * st.qty + now * unit) / (st.qty + now)
            st.qty += now
            if expires:
                st.batches = sorted(st.batches + [[expires, now]])
        if qty > now:
            self.port.append(dict(key=key, qty=qty - now, unit=unit, expires=expires))
        return qty - now

    def move_in(self):
        """What waits at the port comes in as you sell. The rest pays for another week there."""
        lots, self.port, fee = self.port, [], 0
        for x in lots:
            self.store(**x)
        for x in self.port:
            fee += x["qty"] * x["unit"] * PORT_FEE
        self.cash -= fee
        if lots and not self.port:
            self.say("Everything that waited at the port is in the warehouse now.")

    def buy_warehouse(self):
        if self.warehouse == len(WAREHOUSES) - 1:
            raise Refused("You already have the biggest warehouse.")
        self.spend(WAREHOUSES[self.warehouse + 1][2])
        self.warehouse += 1
        self.move_in_now()

    def rent_km_space(self):
        if self.forwarder != "km":
            raise Refused("Only for Keller + Müller's clients.")
        if self.km_space:
            raise Refused("You already rent their warehouse.")
        self.spend(KM_RENT)
        self.km_space = True
        self.move_in_now()

    def move_in_now(self):
        lots, self.port = self.port, []
        for x in lots:
            self.store(**x)

    def leave_km_space(self):
        if not self.km_space:
            raise Refused("You don't rent their warehouse.")
        if self.stored() > WAREHOUSES[self.warehouse][1]:
            raise Refused("There are still products of yours in Keller + Müller's warehouse. Sell them or buy more space first.")
        self.km_space = False

    def sales_cost(self):
        return {"partner": self.partner_cost, "intersales": INTERSALES_COST,
                "manager": self.manager_salary + self.salesmen * SALESMAN_COST}[self.team]

    def margin(self):
        return self.gsb_margin if self.forwarder == "gsb" else FORWARDERS[self.forwarder]["margin"]

    def owed(self):
        """What the next monthly invoice will be. The player only sees owed_estimate()."""
        return sum(x * (1 + CARRIERS[s.forwarder]["margin"]) for s, x in self.invoice)

    def owed_estimate(self):
        return sum(x * (1 + CARRIERS[s.forwarder]["margin"] * s.guess) for s, x in self.invoice)

    def radar_left(self):
        limit = RADAR[self.radar]
        if limit is None:
            return float("inf")
        return limit - sum(v for w, v in self.usage if w > self.week - 26)

    def courier_left(self):
        """USD of products that can still go by courier. It doesn't matter in how many shipments."""
        return max(0, COURIER_LIMIT - sum(usd for week, usd, _ in self.couriers if week > self.week - COURIER_WEEKS))

    def courier_max(self, key):
        """Units that fit in one package, by weight and by size."""
        kg, liters = COURIER[key]
        return int(min(COURIER_KG / kg, COURIER_LITERS / liters) + 1e-9)

    def package(self, key, qty):
        kg, liters = COURIER[key]
        return f"{qty:,} units weigh {qty * kg:,.0f} kg and take {qty * liters:,.0f} liters"

    def courier_count(self, key, week=None):
        """Couriers of a product ordered until that week. Customs never forgets."""
        week = self.week if week is None else week
        return sum(k == key and w <= week for w, _, k in self.couriers)

    def suspicion(self, key, count):
        """Chance of customs opening the package, when it's the nth courier of a prohibited product."""
        if not self.products[key].prohibited:
            return 0
        return next((chance for above, chance in COURIER_SUSPICION if count > above), 0)

    def release(self, id):
        """Pays the tariff of a courier above the limit."""
        s = next((s for s in self.shipments if s.id == id and s.due), None)
        if s is None:
            raise Refused("That shipment isn't waiting for a tariff.")
        self.spend(s.due)
        s.cost += s.due
        s.due, s.release = 0, max(s.release, self.week + 1)

    def radar_back(self):
        """When the used limit comes back: [(week, USD)]."""
        back = {}
        for week, usd in self.usage:
            if week > self.week - 26:
                back[week + 26] = back.get(week + 26, 0) + usd
        return sorted(back.items())

    def duty(self, key, country=None):
        base = 0 if country in MERCOSUR else self.products[key].ii
        return max(0, base + sum(x for _, p, x in self.tariffs if p == key)) + self.president_tax(key, country)

    def president_tax(self, key, country=None):
        """Yours taxes everything that comes in, the others what leaves their country."""
        return self.taxes_of[HOME].get(key, 0) + self.taxes_of.get(country, {}).get(key, 0)

    def tense(self, country):
        """Governments of opposite sides make the trade harder. Without elections, nothing changes."""
        return country in self.side and self.side[country] != self.side[HOME]

    def lateness(self, supplier):
        s = self.roster[supplier]
        return s.late + (TENSE_LATE if self.tense(s.country) else 0)

    def market_price(self, key):
        return self.products[key].price * self.dumping

    def season(self, key, week=None):
        """Demand of that week compared to the average of the year."""
        months = self.products[key].season
        return months[(self.week if week is None else week) % 52 * 12 // 52] if months else 1

    def knows_season(self, key):
        """You learn when a product sells best by selling it."""
        return self.stock[key].weeks_sold >= SEASON_WEEKS

    def best_months(self, key):
        """Names of the months that sell clearly more than the average. Empty if there are none."""
        return [MONTHS[m] for m, x in enumerate(self.products[key].season) if x > 1.15]

    def learn_season(self, key):
        best = self.best_months(key)
        self.say(f"SEASONS UNLOCKED: after {SEASON_WEEKS} weeks selling {self.products[key].name}, you know "
                 + (f"it sells best in {listed(best)}." if best else "it sells about the same all year."))

    def suppliers(self, country, key):
        return [k for k, s in self.roster.items() if s.country == country and key in s.sells and self.trading(k)]

    def trading(self, supplier):
        return supplier not in self.closed and supplier not in self.missing and self.available(supplier)

    def pool(self):
        """Every supplier that you could have in this run, in the market or not."""
        return [k for k, s in self.roster.items() if self.available(k) and self.available(s.country) and self.closed.get(k, 0) is not None
                and any(self.available(x) for x in s.sells)]

    def needed(self, supplier, among):
        """Nobody else sells one of its products, or it's the last one of its country."""
        rest = [self.roster[k] for k in among if k != supplier]
        s = self.roster[supplier]
        return not any(x.country == s.country for x in rest) or not {x for x in s.sells if self.available(x)} <= {x for r in rest for x in r.sells}

    def scatter(self, keep=()):
        """Which suppliers this run starts without. Every product and every country keeps at least one."""
        there = self.pool()
        wanted = max(1, round(len(there) * self.rng.uniform(*MISSING)))
        for k in self.rng.sample(there, len(there)):
            if len(self.missing) < wanted and k not in keep and k not in self.closed and not self.needed(k, there):
                self.missing.add(k)
                there.remove(k)

    def newcomers(self):
        """Every 3 months some of the missing suppliers may arrive, but never all of them."""
        if self.week % NEW_BATCH:
            return
        pool = self.pool()
        waiting = [k for k in pool if k in self.missing]
        most = min(BATCH_SIZE, len(waiting) - max(1, round(.1 * len(pool))))
        if most < 1 or self.rng.random() > BATCH_CHANCE:
            return
        new = self.rng.sample(waiting, self.rng.randint(1, most))
        self.missing -= set(new)
        self.say("NEW SUPPLIERS in the market: " + listed([f"{self.roster[k].name} ({COUNTRIES[self.roster[k].country]})" for k in new]) + ".")

    def price_range(self, key):
        """Lowest and highest supplier price of a product, compared to the average of the country."""
        spread = min(PRICE_SPREAD[1], PRICE_SPREAD[0] + 5 * self.products[key].swing)
        return 1 - spread, 1 + spread

    def level(self, supplier, key):
        """Price of a supplier compared to the average of the country."""
        return self.prices.get((supplier, key), self.roster[supplier].price)

    def next_review(self, country):
        every = PRICE_REVIEW.get(country)
        return self.week - self.week % every + every if every else None

    def reprice(self):
        """Each country has its own time to change prices. They can rise, fall or stay, and tend to come back to normal."""
        news = []                    # only about what you trade, first the suppliers you know
        for k, s in self.roster.items():
            every = PRICE_REVIEW.get(s.country)
            if not every or self.week % every:
                continue
            for key in s.sells:
                low, high = self.price_range(key)
                now = self.level(k, key)
                pull = min(max((s.price - now) * 2, -.25), .25)
                roll, move = self.rng.random(), self.rng.uniform(.03, .03 + high / 2 - .5)
                change = move if roll < .4 + pull else -move if roll > .6 + pull else 0
                new = min(max(now * (1 + change), low), high)
                self.prices[k, key], self.moves[k, key] = new, new / now - 1
                st = self.stock[key]
                if self.trading(k) and self.available(s.country) and round(new / now - 1, 2) and (st.qty or st.weeks_sold or any(x.product == key for x in self.shipments)):
                    news.append((bool(self.delivered_by.get(k)), abs(new / now - 1), f"{self.products[key].name} from {s.name} {new / now - 1:+.0%}"))
        if news:
            news.sort(key=lambda x: x[:2], reverse=True)
            self.say("SUPPLIER PRICES CHANGED: " + ", ".join(x[2] for x in news[:4]) + (f", and {len(news) - 4} more changes" if len(news) > 4 else "") + ".")

    def regular_supplier(self, country, key):
        """The most average one, used when you don't choose."""
        options = self.suppliers(country, key)
        if not options:
            raise Refused(f"Nobody in {COUNTRIES[country]} sells {self.products[key].name} right now.")
        return min(options, key=lambda k: abs(self.roster[k].price - 1))

    def loyalty(self, supplier):
        return min(self.delivered_by.get(supplier, 0) // 3 * LOYALTY, LOYALTY_MAX)

    def fob(self, country, key, supplier=None):
        """USD per unit this week."""
        supplier = supplier or self.regular_supplier(country, key)
        return (self.products[key].fob[country] * self.level(supplier, key)
                * (1 - self.loyalty(supplier)) * (TENSE_PRICE if self.tense(country) else 1))

    def share(self, key):
        s = self.stock[key]
        total = sum(s.market)
        return sum(s.sold) / total if total else 0.0

    def category_share(self, category):
        """The average of your shares of its products. The heavy ones count more. The locked ones don't exist in this run."""
        weights = self.weighed(category)
        return sum(self.share(k) * w for k, w in weights.items()) / sum(weights.values()) if weights else 0.0

    def weighed(self, category):
        return {k: w for k, w in self.weights[category].items() if self.available(k)}

    def weight(self, key):
        """How much a product counts in its categories: [(category, part of it)], the main one first."""
        return [(c, self.weights[c][key] / sum(self.weighed(c).values())) for c in PLACES[key] if c]

    def study(self):
        """Once a year, the supply chain analyst or Keller + Müller's data analyst finds out how much 2 products weigh."""
        if self.week < self.next_study or not (self.present() or self.km_analyst):
            return
        left = [k for k in PLACES if k not in self.studied and self.available(k)]
        self.rng.shuffle(left)
        left.sort(key=lambda k: not any(self.stock[k].sold))      # what you sell comes first
        found = left[:STUDY_SIZE]
        if not found:
            return
        self.next_study = self.week + STUDY_EVERY
        self.studied += found
        who = "Keller + Müller's data analyst" if self.km_analyst else "your supply chain analyst"
        self.say(f"MARKET STUDY by {who}: " + ". ".join(f"{self.products[k].name} weigh " + " and ".join(
            f"{part:.0%} of {CATEGORIES[c]}" + (" (main category)" if i == 0 else " (secondary)") for i, (c, part) in enumerate(self.weight(k)))
            for k in found) + ".")

    def taxes(self, key, goods, freight, mode, trick="none", country=None):
        """Import taxes in LC for what is declared (USD values)."""
        p = self.products[key]
        ii, ipi = self.duty(key, country), p.ipi
        if trick in ("code", "disguise"):
            ii, ipi = 0 if country in MERCOSUR else p.fake[0], p.fake[1]
            if p.prohibited:         # the nicotine tax is already in the wholesale price
                ii += self.president_tax(key, country)
        factor = {"value": .5, "quantity": .7}.get(trick, 1)
        v = (goods * factor + freight) * self.usd
        if mode == "courier":
            return v * COURIER_TAX
        duty = v * ii
        excise = (v + duty) * ipi
        base = v + duty + excise + v * .1175
        base += freight * self.usd * .08 if mode == "sea" else 0   # AFRMM
        return base / .82 - v + 150                                # ICMS on top + Siscomex

    def travel_weeks(self, country, mode):
        return {"sea": SEA_WEEKS, "land": LAND_WEEKS}.get(mode, {}).get(country, 1)

    def usual_mode(self, country):
        return "land" if country in LAND_WEEKS else "sea"

    def quote(self, country, key, qty, mode, term, insured, trick, supplier=None):
        p, courier = self.products[key], mode == "courier"
        supplier = supplier or self.regular_supplier(country, key)
        goods = self.fob(country, key, supplier) * qty
        fwd = CARRIERS["courier" if courier else self.forwarder]
        if courier:
            term, insured = "fob", False
        freight = p.sea * qty * {"air": 5, "land": LAND_FREIGHT, "courier": COURIER_FREIGHT}.get(mode, 1) * self.rates[country]
        freight *= COLD_FREIGHT if p.cold else 1
        freight += COURIER_FIXED if mode == "courier" else FREIGHT_FIXED
        margin = 0 if fwd["monthly"] or courier else self.margin()
        if term == "cif":            # supplier arranges freight and insurance
            freight *= 1.15 * (1 + margin / 2)
            insurance = 0
        else:
            freight *= fwd["freight"] * (1 + margin) * (fwd.get("air", 1) if mode == "air" else 1)
            insurance = goods * .015 if insured else 0
        taxes = self.taxes(key, goods, freight, mode, trick, country)
        services = (freight + insurance) * self.usd + taxes
        if fwd["monthly"]:           # only an estimate until the invoice comes
            services *= 1 + fwd["margin"] * self.guess
        total = goods * self.usd + services
        return dict(goods=goods, freight=freight + insurance, insurance=insurance, taxes=taxes, services=services, total=total,
                    unit=total / qty, deposit=goods * self.roster[supplier].deposit * self.usd)

    # ---- player actions
    def order(self, country, key, qty, mode="sea", term="fob", insured=False, trick="none", supplier=None):
        p = self.products[key]
        self.check_frozen()
        if qty < 1:
            raise Refused("Order at least 1 unit.")
        if not (self.available(country) and self.available(key)):
            raise Refused("That is still locked.")
        if country not in p.fob:
            raise Refused(f"{COUNTRIES[country]} doesn't sell {p.name}.")
        if mode == "land" and country not in LAND_WEEKS:
            raise Refused(f"Trucks can't come from {COUNTRIES[country]}.")
        courier = mode == "courier"
        if courier and key not in COURIER:
            raise Refused(f"{p.name}: only small and light products can go by courier.")
        if courier and qty > self.courier_max(key):
            raise Refused(f"FDS refuses it: {self.package(key, qty)}. The biggest package has {COURIER_KG} kg and {COURIER_LITERS} liters, "
                          f"which is {self.courier_max(key):,} {p.name}.")
        if courier and trick not in ("none", "disguise"):
            raise Refused("A courier is declared as having no commercial purpose, there is nothing else to lie about.")
        if p.cold and not self.room:
            raise Refused("You need a refrigerated room first.")
        if trick == "disguise" and not p.prohibited:
            raise Refused("Only prohibited products need a disguise.")
        if p.prohibited and trick not in ("disguise", "none"):
            raise Refused("A prohibited product must be disguised, or declared as what it is.")
        supplier = supplier or self.regular_supplier(country, key)
        if supplier not in self.suppliers(country, key):
            raise Refused(f"{self.roster[supplier].name} " + ("is out of business." if supplier in self.closed else "isn't in the market yet." if supplier in self.missing
                                                              else "doesn't sell that."))
        q = self.quote(country, key, qty, mode, term, insured, trick, supplier)
        if q["goods"] < self.roster[supplier].minimum:
            raise Refused(f"{self.roster[supplier].name} only takes orders from USD {self.roster[supplier].minimum:,}.")
        if self.forwarder == "km" and p.prohibited and not courier:
            raise Refused("Keller + Müller refuses prohibited products.")
        if self.forwarder == "km" and trick != "none" and not courier:
            raise Refused("Keller + Müller refuses any misdeclaration.")
        if self.forwarder == "tradexperts" and not courier:
            if p.prohibited:
                raise Refused("Tradexperts refuses prohibited products.")
            if trick != "none" and q["goods"] > 20_000:
                raise Refused("Tradexperts only accepts misdeclaring orders up to USD 20,000.")
        declared = q["goods"] * {"value": .5, "quantity": .7}.get(trick, 1)
        if declared > self.radar_left() and not courier:
            raise Refused(f"Over your RADAR limit (USD {self.radar_left():,.0f} left).")
        deposit = q["goods"] * self.roster[supplier].deposit
        if max(0, deposit - self.spendable()) * self.usd > self.cash:
            kept = self.dollars >= 1 and not self.pay_with_dollars
            raise Refused("Not enough cash for the deposit." + (" You chose to keep your dollars and pay in LC." if kept else ""))
        formal = courier and q["goods"] >= self.courier_left()
        if not courier:
            self.usage.append((self.week, declared))
        else:
            self.couriers.append((self.week, q["goods"], key))
        weeks = self.travel_weeks(country, mode)
        s = Shipment(self.next_id, country, key, qty, mode, term, (insured or term == "cif") and not courier, trick,
                     "courier" if courier else self.forwarder, self.week + weeks, q["goods"], q["freight"],
                     declared=declared, ordered=self.week, guess=self.guess, supplier=supplier, insurance=q["insurance"],
                     paid=deposit, formal=formal,
                     expires=self.week + p.shelf if p.shelf else 0)
        self.pay_usd(s, deposit)
        self.next_id += 1
        self.shipments.append(s)
        return s

    def consolidate(self, orders):
        """Several orders, from the same country and by sea, in one shipment.
        orders: dicts with the arguments of order(), without mode and term."""
        self.check_unlocked("consolidation")
        if not 2 <= len(orders) <= GROUP_MAX:
            raise Refused(f"Consolidate from 2 to {GROUP_MAX} orders.")
        if len({o["country"] for o in orders}) > 1:
            raise Refused("All the orders must come from the same country.")
        before = self.cash, self.dollars, list(self.usage), list(self.shipments), self.next_id
        try:
            new = [self.order(**o) for o in orders]
        except Refused:              # all or nothing
            self.cash, self.dollars, self.usage, self.shipments, self.next_id = before
            raise
        group = Group(new[0].id, new[0].country, new, self.week + GROUP_WEEKS)
        for s in new:
            s.group, s.state, s.checked = group, "supplier", True
            s.arrives = self.week + self.rng.randint(1, GROUP_WEEKS)
            if self.rng.random() < self.lateness(s.supplier):
                s.arrives = group.due + self.rng.randint(1, 3)
        self.group_freight(group, len(new))
        self.groups.append(group)
        return group

    def group_freight(self, group, orders):
        for s in group.shipments:
            full = (s.freight - s.insurance) / s.factor
            s.factor = GROUP_FREIGHT[min(orders, 3)]
            s.freight = full * s.factor + s.insurance

    def leave_group(self, s):
        """The order travels alone, at full price."""
        s.group.shipments.remove(s)
        s.freight = (s.freight - s.insurance) / s.factor + s.insurance
        s.factor, s.group, s.state = 1, None, "transit"
        s.arrives = max(s.arrives, self.week) + SEA_WEEKS[s.country]

    def decide_group(self, group, choice):
        """When a supplier is late: 'separate' (every order travels alone) or 'ship' (consolidate what
        is already in the warehouse, the late ones travel alone). To wait, do nothing."""
        if group not in self.groups or group.state != "collecting":
            raise Refused("It's too late to change this consolidation.")
        here = [s for s in group.shipments if s.state == "warehouse"]
        if choice == "ship" and len(here) < 2:
            raise Refused("There must be at least 2 orders in the warehouse.")
        for s in list(group.shipments):
            if choice == "separate" or s not in here:
                self.leave_group(s)
        if choice == "separate":
            self.groups.remove(group)
        else:
            self.group_freight(group, len(here))
            self.pack(group)

    def pack(self, group):
        group.state, group.leaves = "packing", self.week + 1
        chance = FORWARDERS[group.shipments[0].forwarder]["warehouse"] * WAREHOUSE_RISK.get(group.country, 1)
        if self.rng.random() < chance:
            s = self.rng.choice(group.shipments)
            lost = min(s.qty - 1, max(1, round(s.qty * self.rng.uniform(*WAREHOUSE_LOSS))))
            if lost:
                self.say(f"The warehouse in {COUNTRIES[group.country]} lost {lost:,} of your "
                         f"{self.products[s.product].name}.")
                self.insure(s, lost / s.qty)
                s.qty -= lost
                self.worry(.08)

    def move_group(self, group):
        if group.state == "collecting":
            for s in group.shipments:
                if s.state == "supplier" and s.arrives <= self.week:
                    s.state = "warehouse"
            late = [s for s in group.shipments if s.state == "supplier"]
            if not late:
                self.pack(group)
            elif self.week >= group.due and not group.asked:
                group.asked = True
                self.say(f"Consolidation #{group.id}: {', '.join(self.roster[s.supplier].name for s in late)} "
                         f"didn't deliver to the warehouse yet. Wait, or change the plan (consolidate).")
                self.worry(.05)
        elif group.state == "packing" and group.leaves <= self.week:
            group.state = "sailing"
            self.groups.remove(group)
            for s in group.shipments:
                s.state, s.arrives = "transit", self.week + SEA_WEEKS[group.country]
            self.say(f"Consolidation #{group.id} left {COUNTRIES[group.country]}, expected on {self.when(s.arrives)}.")

    def set_price(self, key, price):
        if price <= 0:
            raise Refused("The price must be positive.")
        self.stock[key].price = price

    def request_license(self, key):
        if key in self.licenses or key in self.pending_licenses:
            raise Refused("You already have or requested it.")
        if key in self.grey_zone:
            raise Refused("There is no license for a prohibited product.")
        self.spend(LICENSE_FEE)
        self.pending_licenses[key] = self.week + LICENSE_WEEKS

    def upgrade_radar(self):
        if self.radar == len(RADAR) - 1:
            raise Refused("You are already unlimited.")
        need, traded = RADAR_RULES[self.radar + 1]
        if self.received < need:
            raise Refused(f"You need {need} shipments received (you have {self.received}).")
        if self.traded < traded:
            raise Refused(f"You need USD {traded:,} traded in total (you have {self.traded:,.0f}).")
        self.radar += 1

    def check_unlocked(self, key):
        if not self.available(key):
            raise Refused(f"Still locked. In one run: {UNLOCKS[key].how}.")

    def hire_analyst(self):
        if self.analyst:
            raise Refused("You already have a data analyst.")
        self.spend(ANALYST_SALARY)
        self.analyst = True

    def hire_omega_analyst(self):
        if self.forwarder != "omega":
            raise Refused("Only for Omega Trading's clients.")
        if self.omega_analyst:
            raise Refused("You already have Omega's data analyst.")
        self.check_unlocked("omega_analysts")
        self.spend(OMEGA_ANALYST_SALARY)
        self.analyst = self.omega_analyst = True

    def hire_km_analyst(self):
        if self.forwarder != "km":
            raise Refused("Only for Keller + Müller's clients.")
        if self.km_analyst:
            raise Refused("You already have Keller + Müller's data analyst.")
        self.spend(KM_ANALYST_SALARY)
        self.analyst = self.km_analyst = True

    def hire_supply_analyst(self):
        if self.forwarder != "omega":
            raise Refused("Only for Omega Trading's clients.")
        if self.supply_analyst:
            raise Refused("You already have the supply chain analyst.")
        self.check_unlocked("omega_analysts")
        if self.week < self.absent:
            raise Refused(f"Omega only has another analyst for you on {self.when(self.absent)}.")
        self.spend(SUPPLY_SALARY)
        self.supply_analyst = True
        self.stress, self.auto_weeks = 0.0, 0

    # ---- the analyst's nerves
    def senior(self):
        return self.supply_analyst and self.auto_weeks >= SENIOR_WEEKS

    def present(self):
        """Is the supply chain analyst working this week?"""
        return self.supply_analyst and self.week >= self.absent

    def mood(self):
        x = self.stress
        return "calm" if x < .25 else "worried" if x < .5 else "anxious" if x < QUIT_RISK else "ABOUT TO QUIT"

    def worry(self, amount):
        """Something went wrong, and the supply chain analyst takes it personally."""
        if self.present():
            self.stress += amount * (SENIOR_CALM if self.senior() else 1)

    def nerves(self):
        if not self.present():
            return
        self.stress = max(0.0, self.stress - CALM)
        if self.stress >= 1 or (self.stress > QUIT_RISK and self.rng.random() < QUIT_CHANCE):
            self.supply_analyst, self.absent = False, self.week + VACANCY_WEEKS
            self.say("Omega's supply chain analyst couldn't take the stress and QUIT. "
                     f"You can hire another in {VACANCY_WEEKS} weeks.")

    def rest(self):
        """Paid time off for the supply chain analyst."""
        if not self.present():
            raise Refused("There is no analyst working right now.")
        self.stress = max(0.0, self.stress - REST_RELIEF)
        self.absent = self.week + (SENIOR_REST_WEEKS if self.senior() else REST_WEEKS)

    def committed(self):
        """LC still to pay for everything on the way."""
        total, dollars = self.owed_estimate(), 0
        for s in self.shipments:
            if s.state in ("supplier", "warehouse", "transit"):
                extra = 1 + CARRIERS[s.forwarder]["margin"] * s.guess if CARRIERS[s.forwarder]["monthly"] else 1
                dollars += s.goods - s.paid + (0 if CARRIERS[s.forwarder]["monthly"] else s.freight)
                total += (s.goods - s.paid) * self.usd + extra * (
                    s.freight * self.usd + self.taxes(s.product, s.goods, s.freight, s.mode, s.trick, s.country))
        total += sum(s.due for s in self.shipments)
        total += sum(self.client_cost(c)[1] for c in self.clients if c.until and c.leaves <= min(self.week + 1, c.until - 1))
        return total - min(self.spendable(), dollars) * self.usd     # already in the wallet

    def attention(self):
        """What only the player can decide."""
        out = {("customer", k) for k in self.proposals} | {("discount", k) for k, a in self.accounts.items() if a.asking}
        out |= {("late", g.id) for g in self.groups if g.asked}
        out |= {("client", c.name) for c in self.clients if c.answer} | {("inform", c.id) for c in self.cargos if c.tell}
        if self.credit == "offered":
            out.add("credit")
        out |= {("tariff", s.id) for s in self.shipments if s.due}
        if self.oxidized:
            out.add("oxidized")
        if self.broken is not None and self.repair_due is None:
            out.add("room")
        if self.cash < 0:
            out.add("money")
        return out

    def analyst_orders(self):
        """The supply chain analyst buys for you. Their numbers are never exact, and stress makes them impulsive."""
        if self.week < self.frozen:
            return ["The analyst can't order anything while the account is frozen."]
        r, stress, plans, notes = self.rng, min(self.stress, 1), [], []
        skill = SENIOR_CALM if self.senior() else 1
        budget = self.cash - self.committed() - RESERVE * (1 - stress)
        radar, space = self.radar_left(), self.capacity() - self.stored() - self.waiting()
        for a in sorted(self.advice(), key=lambda x: x["abc"]):
            key, have = a["key"], a["stock"] + a["coming"]
            name = self.products[key].name
            wrong = max(.4, 1 + r.gauss(0, (GUESS_ERROR + .3 * stress) * skill))      # the prediction isn't exact
            week, point = a["week"] * wrong, a["point"] * wrong
            if a["license"] or a["doomed"] or week <= 0:
                continue
            panic = r.random() < (stress - .15) * PANIC * skill
            usual = self.usual_mode(a["country"])
            mode, trigger, more = usual, 1, 1
            if panic:
                if have <= point and r.random() < .35:
                    notes.append(f"The analyst got scared and did NOT order {name}.")
                    continue
                trigger, more = 1.6, r.uniform(1.3, 1.9)
                mode = "air" if r.random() < .4 else usual
            if have > point * trigger:
                continue
            if a["unit"] > .95 * min(self.market_price(key), self.stock[key].price):
                notes.append(f"The analyst did not order {name}: importing it costs more than it sells for now.")
                continue
            shelf = self.products[key].shelf
            lead = self.travel_weeks(a["country"], usual) + 1
            cover = min(ORDER_COVER, shelf - lead - 1) if shelf else ORDER_COVER
            unit = self.quote(a["country"], key, 1000, mode, "fob", True, "none", a["supplier"])["unit"]
            fob = self.fob(a["country"], key, a["supplier"])
            want = (point + week * cover - have) * more
            room = space / VOLUME[key] + min(have, week * lead)      # some of it will be sold until then
            qty = int(min(want, budget / unit, radar / fob * .99, room))
            if room < want * .5:
                notes.append(f"The analyst would order more {name}, but the warehouse has no space.")
            if qty * fob < max(2_000, self.roster[a["supplier"]].minimum):
                continue
            budget -= qty * unit
            radar -= qty * fob
            space -= qty * VOLUME[key]
            plans.append((mode, dict(country=a["country"], key=key, qty=qty, insured=True, supplier=a["supplier"])))
            notes.append(f"The analyst {'PANICKED and ' if panic else ''}ordered {qty:,} {name} from "
                         f"{self.roster[a['supplier']].name}{' by air' if mode == 'air' else ''}.")
        for country in COUNTRIES:
            sea = [o for mode, o in plans if mode == "sea" and o["country"] == country]
            calm = self.available("consolidation") and stress < .5 and 2 <= len(sea) <= GROUP_MAX and not any(self.products[o["key"]].shelf for o in sea)
            try:
                if calm:             # too anxious to wait for a consolidation otherwise
                    self.consolidate(sea)
                    notes.append(f"The analyst consolidated the {len(sea)} orders from {COUNTRIES[country]}.")
                else:
                    for o in sea:
                        self.order(**o)
                for mode, o in plans:
                    if mode != "sea" and o["country"] == country:
                        self.order(mode=mode, **o)
            except Refused as e:
                notes.append(f"The analyst couldn't place every order: {e}")
        return notes

    def delegate(self):
        """One week with the supply chain analyst doing your orders. Returns what happened."""
        if not self.supply_analyst:
            raise Refused("You need Omega's supply chain analyst.")
        if not self.present():
            raise Refused(f"The analyst is resting until {self.when(self.absent)}.")
        if self.over or self.offer is not None:
            raise Refused("Answer the offer first.")
        notes = self.analyst_orders()
        self.worry(AUTO_STRESS)
        self.auto_weeks += 1
        if self.auto_weeks == SENIOR_WEEKS:
            notes.append(f"After {SENIOR_WEEKS} weeks of doing your orders, your supply chain analyst is now a SENIOR: "
                         "calmer, more precise, and one week of rest is enough.")
        return notes + self.advance()

    def fire_supply_analyst(self):
        if not self.supply_analyst:
            raise Refused("You don't have a supply chain analyst.")
        self.supply_analyst = False
        self.absent = 0

    def forecast(self, key, weeks=8):
        """Demand per week expected in some weeks, from the recent trend (Omega's data analyst). Keller + Müller's knows the real demand."""
        if self.km_analyst:
            return self.products[key].demand * self.season(key, self.week + weeks)
        m = self.stock[key].market
        half = len(m) // 2
        if not half:
            return None
        old, new = sum(m[:half]) / half, sum(m[-half:]) / half
        growth = max(-.03, min(.03, (new / old - 1) / half)) if old else 0
        season = self.season(key, self.week + weeks) / self.season(key, self.week - half // 2)
        return new * (1 + growth / 2) ** weeks * season      # half of the trend is usually noise

    def abc(self):
        """Class A: the products that make the first 80% of the sales. B: up to 95%. C: the rest."""
        value = {k: sum(v for _, v in st.history) for k, st in self.stock.items()}
        total, before, classes = sum(value.values()), 0, {}
        for k in sorted(value, key=value.get, reverse=True):
            if value[k]:
                classes[k] = "A" if before < .8 * total else "B" if before < .95 * total else "C"
                before += value[k]
        return classes

    def best_source(self, key):
        """Best supplier to bring a product by sea or truck: (supplier, landed cost in LC, counting the defects).
        None if you can't bring it."""
        p = self.products[key]
        if not self.available(key) or key in self.grey_zone or (p.cold and not self.room):
            return None
        qty = max(200, round(p.demand * .1 * ORDER_COVER))
        units = {}
        for c in p.fob:
            for s in self.suppliers(c, key) if self.available(c) else ():
                q = self.quote(c, key, qty, self.usual_mode(c), "fob", True, "none", s)
                if q["goods"] >= self.roster[s].minimum:
                    units[s] = q["unit"] / (1 - self.roster[s].defect * DEFECT_MEAN)
        return min(units.items(), key=lambda x: x[1]) if units else None

    def advice(self):
        """What the supply chain analyst says about each product you sell."""
        if not self.supply_analyst:
            raise Refused("You need Omega's supply chain analyst.")
        if not self.present():
            raise Refused(f"The analyst is resting until {self.when(self.absent)}.")
        out, classes = [], self.abc()
        for key, letter in classes.items():
            source = self.best_source(key)
            if source is None or self.cant_sell(key):
                continue
            country = self.roster[source[0]].country
            p, st = self.products[key], self.stock[key]
            units = [u for u, _ in st.history]
            lead = self.travel_weeks(country, self.usual_mode(country)) + 1            # one week for the customs
            # what you sold, corrected by the season you are going into
            past = statistics.mean(self.season(key, self.week - i) for i in range(len(units)))
            ahead = statistics.mean(self.season(key, self.week + i) for i in range(1, lead + ORDER_COVER + 1))
            week = statistics.mean(units) * ahead / past
            safety = round(SERVICE * statistics.pstdev(units) * lead ** .5)
            coming = sum(s.qty for s in self.shipments if s.product == key) + sum(x["qty"] for x in self.port if x["key"] == key)
            point = round(week * lead + safety)      # order when stock + coming gets here
            cover = min(ORDER_COVER, p.shelf - lead - 1) if p.shelf else ORDER_COVER
            have = st.qty + coming
            wait = max(0, int((have - point) / week)) if week else None
            out.append(dict(key=key, abc=letter, week=week, stock=st.qty, coming=coming, safety=safety, point=point,
                            supplier=source[0], country=country, wait=wait, qty=max(0, round(point + week * cover - have)),
                            unit=source[1], license=p.license and not self.licensed(key), doomed=self.doomed(key, lead)))
        return out

    def opportunities(self):
        """Legal products you don't sell yet, best margin first: (product, supplier, landed cost, margin)."""
        if not self.supply_analyst:
            raise Refused("You need Omega's supply chain analyst.")
        out = []
        for key, st in self.stock.items():
            source = self.best_source(key)
            if source and not st.history and not self.doomed(key) and not self.cant_sell(key) and not any(s.product == key for s in self.shipments):
                out.append((key, *source, 1 - source[1] / self.market_price(key)))
        return sorted((x for x in out if x[3] > 0), key=lambda x: -x[3])

    def decide_oxidized(self, sell):
        if not self.oxidized:
            raise Refused("You have no oxidized products.")
        lot = self.oxidized.pop(0)
        if sell:
            st = self.stock[lot["key"]]
            self.store(lot["key"], lot["qty"], lot["cost"] / lot["qty"])
            st.trust = min(st.trust, .99)
            return 0
        self.feats.add("threw away")
        if lot["insured"] and lot["value"] > CLAIM_COST:
            self.cash += lot["value"] - CLAIM_COST
            return lot["value"] - CLAIM_COST
        return 0

    def sign_customer(self, key):
        if key not in self.proposals:
            raise Refused("There is no proposal for that product.")
        a = self.accounts[key] = self.proposals.pop(key)
        a.start = self.week + ACCOUNT_START
        a.renew = a.start + ACCOUNT_RENEW

    def answer_discount(self, key, accept):
        a = self.accounts.get(key)
        if a is None or not a.asking:
            raise Refused("They are not asking for a discount.")
        a.asking, a.renew = 0, self.week + ACCOUNT_RENEW
        if accept:
            a.price *= .95
            a.mood = min(a.mood + .2, 1)
        elif self.rng.random() < .7 - .5 * self.sales()["accounts"]:
            self.lose_account(key, "didn't accept your refusal")
            return False
        return True

    def lose_account(self, key, reason):
        a = self.accounts.pop(key)
        self.away[key] = self.week + ACCOUNT_AWAY
        self.goodbyes = [x for x in self.goodbyes if x["week"] > self.week - GOODBYE] + [dict(key=key, name=a.name, week=self.week, reason=reason)]
        self.say(f"BIG CUSTOMER LOST: {a.name} ({self.products[key].name}) {reason}.")

    def big_customers(self):
        for key, a in list(self.proposals.items()):
            if a.expires <= self.week:
                del self.proposals[key]
                self.say(f"{a.name} got tired of waiting for your answer.")
        for key, a in list(self.accounts.items()):
            if self.taken(key) >= 1:
                self.lose_account(key, "now buys from the new factory")
            elif self.stock[key].trust < 1:
                self.lose_account(key, "found out about the oxidized products")
            elif a.asking and a.asking <= self.week:
                self.answer_discount(key, False)
            elif not a.asking and a.renew <= self.week:
                a.asking = self.week + ACCOUNT_ANSWER
                self.say(f"{a.name} wants 5% off to keep buying {self.products[key].name}.")
        if self.week % 4:
            return
        skill = self.sales()["accounts"]
        for key in list(self.accounts):
            if self.takeover:
                self.lose_account(key, f"now buys from {self.buyer}")
            elif self.week >= self.accounts[key].start and self.rng.random() < .05 - .04 * skill:
                self.lose_account(key, "was taken by a competitor")
        for key, p in self.products.items():
            st = self.stock[key]
            if (self.takeover or self.team == "partner" or not p.big or self.doomed(key, ACCOUNT_START) or key in self.accounts or key in self.proposals
                    or self.away.get(key, 0) > self.week or st.trust < 1 or st.reach < ACCOUNT_REACH):
                continue
            if self.rng.random() < .04 + .16 * skill:
                a = Account(key, BIG[key], max(1, round(p.demand * self.rng.uniform(.12, .20))),
                            self.market_price(key) * self.rng.uniform(.85, .95), self.week + ACCOUNT_ANSWER)
                self.proposals[key] = a
                self.say(f"BIG CUSTOMER: {a.name} ({p.big[0].lower() + p.big[1:]}) wants {a.qty:,} {p.name} every week for {a.price:,.2f} LC each.")

    def supply(self, key):
        """Delivers the week's volume to the big customer. Returns (units sold, units wanted)."""
        a = self.accounts.get(key)
        if a is None or self.week < a.start:
            return 0, 0
        wanted = round(a.qty * (1 - self.taken(key)))
        if self.plant and self.plant["key"] == key and self.week >= self.plant["opens"] and self.stock[key].price <= self.plant["price"]:
            a.price = min(a.price, self.plant["price"])      # they want the new price too
        sent = min(self.stock[key].qty, wanted)
        if sent == wanted:
            a.mood = min(a.mood + .02, 1)
        else:
            a.mood -= .25 * (1 - sent / wanted) * (1.4 - .8 * self.sales()["accounts"])
            if a.mood <= 0:
                self.lose_account(key, "gave up after so many failed deliveries")
            else:
                self.say(f"{a.name} received {sent:,} of {wanted:,} {self.products[key].name}. "
                         f"Satisfaction: {a.mood:.0%}.")
        self.big_income += sent * a.price
        return sent, a.qty

    def buy_room(self):
        if self.room:
            raise Refused("You already have a refrigerated room.")
        if self.radar == 0:
            raise Refused("Only available after your first RADAR upgrade.")
        self.spend(ROOM_PRICE)
        self.room = True

    def call_repair(self):
        if self.broken is None:
            raise Refused("The refrigerated room is working.")
        if self.repair_due is not None:
            raise Refused("The technician is already on the way.")
        self.spend(REPAIR_COST)
        self.repair_due = self.week + (1 if self.rng.random() < .7 else 2)

    def leave_partner(self, extra=0):
        """Buys the partner out the first time you change the sales team."""
        if self.team != "partner":
            return self.spend(extra)
        self.spend(BUYOUT + extra)
        main = max(self.stock, key=lambda k: sum(self.stock[k].sold) * self.stock[k].price)
        self.partner_revenge = (self.week + 52, main)

    def hire_intersales(self):
        if self.team == "intersales":
            raise Refused("You already work with Intersales.")
        self.leave_partner()
        self.team, self.manager_salary, self.salesmen = "intersales", 0, 0

    def hire_manager(self, salary, salesmen=0):
        """Also replaces the current manager, keeping the salesmen."""
        if not MANAGER_MIN <= salary <= MANAGER_MAX:
            raise Refused(f"Managers cost from {MANAGER_MIN:,} to {MANAGER_MAX:,} LC per month.")
        if salesmen < 0 or self.salesmen + salesmen > MAX_SALESMEN:
            raise Refused(f"You can have up to {MAX_SALESMEN} salesmen.")
        self.leave_partner(salesmen * SALESMAN_HIRING)
        self.team, self.manager_salary = "manager", salary
        self.salesmen += salesmen

    def set_salesmen(self, total):
        if self.team != "manager":
            raise Refused("You need a sales manager first.")
        if not 0 <= total <= MAX_SALESMEN:
            raise Refused(f"You can have from 0 to {MAX_SALESMEN} salesmen.")
        self.spend(max(total - self.salesmen, 0) * SALESMAN_HIRING)
        self.salesmen = total

    def hire_forwarder(self, key):
        """Shipments on the way stay with the old forwarder."""
        if key == self.forwarder:
            raise Refused(f"You already work with {FORWARDERS[key]['name']}.")
        self.check_unlocked(key)
        if self.week < self.contract_until:
            raise Refused(f"Your contract with {FORWARDERS[self.forwarder]['name']} "
                          f"goes until {self.when(self.contract_until)}.")
        if self.km_space:
            self.leave_km_space()
            self.say("You don't use Keller + Müller's warehouse anymore.")
        if self.omega_analyst:
            self.omega_analyst = False
            self.say("Omega's data analyst left with them. A regular one takes their place.")
        if self.km_analyst:
            self.km_analyst = False
            self.say("Keller + Müller's data analyst left with them. A regular one takes their place.")
        self.supply_analyst = False
        self.credit = None           # what you owe comes on the next monthly invoice
        self.forwarder = key
        self.contract_until = self.week + CONTRACT_WEEKS if FORWARDERS[key]["monthly"] else 0

    def spend(self, amount):
        if amount > self.cash:
            raise Refused(f"Not enough cash (needs {amount:,.0f} LC).")
        self.cash -= amount

    def answer_offer(self, accept):
        if self.offer is None:
            raise Refused("There is no offer.")
        if accept:
            self.over, self.score = "sold", self.offer
        elif self.offers_made == MAX_OFFERS - 1:
            self.over = "closed"
            self.say(f"You refused the last offer. {self.buyer} took your customers and the company closed.")
        else:
            self.say(f"You refused. {self.buyer} starts dumping prices.")
            self.takeover = True
            self.next_offer = self.week + 4
        self.offer = None
        self.earn()

    # ---- weekly turn
    def advance(self):
        if self.over:
            raise Refused("The game is over.")
        if self.offer is not None:
            raise Refused("Answer the offer first.")
        self.log = []
        self.week += 1
        self.omega_weeks += self.forwarder == "omega"
        for _ in range(5):
            self.usd *= 1 + self.rng.gauss(0, USD_SWING) + (self.usd_target / self.usd - 1) * USD_PULL
            self.usd = min(max(self.usd, USD_FLOOR), USD_CEILING)
        self.usd_history.append(self.usd)
        for c, rate in self.rates.items():
            rate *= 1 + self.rng.gauss(0, RATE_SWING) + (1 - rate) * .1
            self.rates[c] = min(max(rate, .6), 1.6)
        self.guess = self.rng.uniform(.5, 1.5)
        self.yellow += self.rng.choice((-1, 1)) * self.rng.uniform(.01, .02)
        self.yellow = min(max(self.yellow, 0), .6)
        for key, due in list(self.pending_licenses.items()):
            if due <= self.week:
                del self.pending_licenses[key]
                self.licenses.add(key)
                self.say(f"License approved: {self.products[key].name}.")
        for key, until in list(self.suspended.items()):
            if until <= self.week:
                del self.suspended[key]
                self.say(f"The license suspension of {self.products[key].name} ended.")
        self.laws()
        self.business()
        self.newcomers()
        self.reprice()
        try:
            self.upgrade_radar()
            limit = RADAR[self.radar]
            self.say("RADAR UPGRADED: " + ("no limit any more" if limit is None else f"up to USD {limit:,} every 6 months") + ".")
        except Refused:
            pass                     # not yet
        for group in list(self.groups):
            self.move_group(group)
        for s in list(self.shipments):
            if s in self.shipments:  # a consolidated one may have left with the first of its group
                self.move(s)
        self.coordinate()
        self.refrigerate()
        self.expire()
        self.factory()
        self.big_customers()
        self.sell()
        if self.week % 4 == 0:
            self.monthly()
        self.multinational()
        self.police()
        self.study()
        self.nerves()
        if self.cash < 0 < self.dollars:             # the bank turns your dollars into LC
            usd = min(self.dollars, -self.cash / self.dollar_sale())
            self.sell_dollars(usd)
            self.say(f"You had no LC left: USD {usd:,.0f} of your wallet were sold, with {IOF:.0%} of IOF.")
        self.earn()
        if self.over == "arrested":
            return self.log
        if self.cash < OVERDRAFT and not self.over:
            self.over = "bankrupt"
            self.say("You ran out of money. The company is bankrupt.")
        if self.week == RETIREMENT - 52:
            self.say("You will retire in 1 year. Sell the company before that.")
        if self.week >= RETIREMENT and self.offer is None and not self.over:
            self.over = "retired"
            self.say("After 10 years, you retired without selling the company.")
        return self.log

    def refrigerate(self):
        if self.repair_due is not None and self.repair_due <= self.week:
            self.broken = self.repair_due = None
            self.say("The refrigerated room was fixed.")
        elif self.broken is not None:
            if self.week - self.broken >= SPOIL_WEEKS:
                for key, st in self.stock.items():
                    if self.products[key].cold and st.qty:
                        self.say(f"You lost {st.qty} {self.products[key].name}: the refrigerated room is broken.")
                        st.qty, st.batches = 0, []
        elif self.room and self.rng.random() < ROOM_BREAKS:
            self.broken = self.week
            self.say("The refrigerated room BROKE. Call someone to fix it before the stock is ruined.")

    def expire(self):
        for key, st in self.stock.items():
            name = self.products[key].name
            for limit, qty in st.batches:
                if limit <= self.week:
                    st.qty -= qty
                    self.say(f"{qty} {name} passed the limit date and were thrown away.")
                elif limit - self.week == 3:
                    self.say(f"{qty} {name} must be sold in 3 weeks.")
            st.batches = [b for b in st.batches if b[0] > self.week]
        for x in [x for x in self.port if x["expires"] and x["expires"] <= self.week]:
            self.port.remove(x)
            self.say(f"{x['qty']} {self.products[x['key']].name} passed the limit date at the port and were thrown away.")

    def election(self):
        """Weeks since the election period started, None outside of it."""
        week = (self.week - ELECTION_START) % ELECTION_EVERY
        return week if self.week >= ELECTION_START and week < ELECTION_LENGTH else None

    def next_election(self):
        """Week the next election period starts."""
        return self.week + (ELECTION_START - self.week) % ELECTION_EVERY

    def laws(self):
        for t in [t for t in self.tariffs if t[0] <= self.week]:
            self.tariffs.remove(t)
            self.say(f"The {'extra tariff' if t[2] > 0 else 'tariff cut'} on {self.products[t[1]].name} expired.")
        self.politics()
        every = self.week % 13 == 9          # one law each 3 months, and more and more on top of it
        extra = self.rng.random() < self.week // LAW_GROWTH_WEEKS * LAW_GROWTH
        for _ in range(every + extra):
            legal = [k for k in self.products if k not in self.grey_zone and self.available(k)]
            mine = [k for k in legal if any(self.stock[k].sold)]
            if mine and self.rng.random() < LAW_AIM:
                legal = mine
            kind, key = self.rng.choice(("tariff", "license")), self.rng.choice(legal)
            self.coming_laws.append((self.week + 4, kind, key))
            if FORWARDERS[self.forwarder]["news"]:
                self.say(f"{FORWARDERS[self.forwarder]['name']}: we expect a {kind} change on {self.products[key].name} in 4 weeks.")
        for law in [x for x in self.coming_laws if x[0] <= self.week]:
            self.coming_laws.remove(law)
            self.good_law(law[2]) if self.election() is not None else self.new_law(*law[1:])

    def new_law(self, kind, key):
        p = self.products[key]
        if kind == "tariff":
            extra = self.rng.choice((.10, .15, .20))
            again = any(k == key and x > 0 for _, k, x in self.tariffs)
            self.tariffs.append((self.week + self.rng.randint(13, 52), key, extra))
            self.say(f"{'LAW CHANGED' if again else 'NEW LAW'}: import duty on {p.name} goes up by {extra:.0%}"
                     f"{' more' if again else ''}.")
        else:
            p.license = not p.license
            self.say(f"NEW LAW: {p.name} " + ("now need" if p.license else "no longer need") + " an import license.")
        if kind == "tariff" or p.license:
            self.worry(.25 if any(self.stock[key].sold) else .08)

    def good_law(self, key):
        """In the elections, only laws that help the trade pass."""
        p = self.products[key]
        if p.license and self.rng.random() < .5:
            p.license = False
            self.say(f"NEW LAW (elections): {p.name} no longer need an import license.")
        else:
            cut = self.rng.choice((.05, .10))
            self.tariffs.append((self.week + self.rng.randint(13, 52), key, -cut))
            self.say(f"NEW LAW (elections): import duty on {p.name} goes down by {cut:.0%}.")

    def legalize(self):
        """In the elections, the president allows some prohibited products to get votes. It doesn't last."""
        if not self.available("ecig"):
            return
        until = self.week + ELECTION_LENGTH + LEGAL_AFTER
        keys = self.rng.sample(self.grey_zone, self.rng.randint(*LEGAL_COUNT))
        for key in keys:
            self.products[key].prohibited = False
            self.legal_until[key] = until
        self.say(f"LEGAL FOR NOW: to get votes, the {self.side[HOME]} wing president of your country allowed "
                 f"{', '.join(self.products[k].name for k in keys)}. The ban is back on {self.when(until)}, also for what is still on the way.")

    def ban_again(self):
        back = [k for k, week in self.legal_until.items() if week <= self.week]
        for key in back:
            del self.legal_until[key]
            self.products[key].prohibited = True
            self.banned[key] = self.week
        if back:
            self.say(f"PROHIBITED AGAIN: {', '.join(self.products[k].name for k in back)}. The police counts what you sell from now on, "
                     "and what arrives declared as what it is will be seized.")

    def politics(self):
        self.ban_again()
        now = self.election()
        if now == 0:
            self.legalize()
            self.votes = {c: min(max(self.rng.gauss(.5, .2), .1), .9) for c in VOTERS}
            self.tariffs = [t for t in self.tariffs if t[2] < 0]
            self.taxes_of = {c: {} for c in VOTERS}
            self.taxes_due = {}
            for key, p in self.products.items():
                p.license = p.license and self.first_license[key]
            self.say(f"ELECTIONS in your country and 5 others, in {ELECTION_LENGTH} weeks. Extra taxes and new licenses were "
                     "dropped, and only laws that help the trade pass until then.")
        elif now is None and self.votes:
            before = {c for c in VOTERS if self.tense(c)}
            self.side = {c: "right" if self.rng.random() < p else "left" for c, p in self.votes.items()}
            self.votes = {}
            self.usd_target = self.rng.uniform(*USD_TARGET[self.side[HOME]])
            self.taxes_due = {c: self.week + self.rng.randint(2, 10) for c in VOTERS}
            self.say("ELECTION RESULTS: " + ", ".join(f"{self.government(c)} {s}" for c, s in self.side.items()) + ".")
            after = {c for c in VOTERS if self.tense(c)}
            if after - before:
                self.say("Trade gets harder with " + ", ".join(COUNTRIES[c] for c in after - before) + ".")
            if before - after:
                self.say("Trade gets easier with " + ", ".join(COUNTRIES[c] for c in before - after) + ".")
            self.speech()
        for c in [c for c, week in self.taxes_due.items() if week <= self.week]:
            del self.taxes_due[c]
            self.president_taxes(c)

    def speech(self):
        side = self.side[HOME]
        text = self.rng.choice(SPEECHES[side])
        friends = [COUNTRIES[c] for c in VOTERS if c != HOME and not self.tense(c)]
        rivals = [COUNTRIES[c] for c in VOTERS if self.tense(c)]
        text += (" The dollar will be cheap again!" if side == "right" else " We won't spend our reserves to please "
                 "those who want a cheap dollar.")
        if friends:
            text += f" We will work side by side with our friends: {', '.join(friends)}."
        if rivals:
            text += f" And to the governments of {', '.join(rivals)}, I say: the easy days are over."
        self.say(f'SPEECH of the new {side} wing president of your country: "{text}"')

    def business(self):
        """Every year some suppliers go out of business. At the end of the next year they are back, or replaced."""
        for key, week in list(self.closed.items()):
            if week is None or week > self.week:
                continue
            old = self.roster[key]
            if self.rng.random() < .5 or not self.names[old.country]:
                del self.closed[key]
                self.say(f"{old.name} ({COUNTRIES[old.country]}) is back in business.")
                continue
            name = self.names[old.country].pop(0)
            worse = self.rng.uniform(.5, 1.5)        # less reliable, and cheaper because of it
            self.closed[key] = None
            self.roster[f"{key}*"] = replace(old, name=name, price=round(old.price * (1 - .1 * (worse - 1)), 2),
                                             late=round(old.late * worse, 3),
                                             defect=round(old.defect * self.rng.uniform(.5, 1.5), 3))
            self.say(f"NEW SUPPLIER: {name} takes the place of {old.name} in {COUNTRIES[old.country]}.")
        if self.week < CLOSING_START or (self.week - CLOSING_START) % 52:
            return
        back = (self.week // 52 + 2) * 52 - 1        # last week of the next year
        candidates = [k for k, s in self.roster.items() if self.trading(k) and self.available(s.country)]
        self.rng.shuffle(candidates)
        gone, wanted = [], self.rng.randint(*CLOSINGS)
        for key in candidates:
            others = {x for k in candidates if k != key and k not in self.closed for x in self.roster[k].sells}
            if len(gone) < wanted and others.issuperset(self.roster[key].sells):     # no product disappears
                self.closed[key] = back
                gone.append(key)
        if not gone:
            return
        self.say("OUT OF BUSINESS: " + ", ".join(f"{self.roster[k].name} ({COUNTRIES[self.roster[k].country]})" for k in gone)
                 + f". Back or replaced around {self.when(back)}. What is already on the way still arrives.")
        if any(self.delivered_by.get(k) for k in gone):
            self.worry(.15)

    def government(self, c):
        return "your country" if c == HOME else COUNTRIES[c]

    def president_taxes(self, c):
        r, where = self.rng, "" if c == HOME else f" from {COUNTRIES[c]}"
        big = RIGHT_TAXES if self.side[c] == "right" else LEFT_TAXES
        taxes = {}
        if self.side[c] == "left":
            for key, p in self.products.items():
                if key not in self.grey_zone and r.random() < SMALL_TAX_SPREAD:
                    taxes[key] = round(r.uniform(*SMALL_TAX), 2)
        hit = []
        for name, keys in big.items():
            rate = round(r.uniform(*BIG_TAX), 2)
            keys = [k for k in keys if c == HOME or c in self.products[k].fob]
            taxes.update({k: rate for k in keys})
            hit += [f"{name} {rate:.0%}"] if keys else []
        if c != HOME:                # only what they sell
            taxes = {k: x for k, x in taxes.items() if c in self.products[k].fob}
        self.taxes_of[c] = taxes
        if not taxes:
            return
        small = sum(x <= SMALL_TAX[1] for x in taxes.values())
        text = ", ".join(hit + ([f"small ones on {small}{' other' if hit else ''} product{'s' if small > 1 else ''}"] if small else []))
        self.say(f"The {self.side[c]} wing president of {self.government(c)} announced new taxes on goods{where}: {text}.")
        if any(any(self.stock[k].sold) for k in taxes):
            self.worry(.10)

    def polls(self):
        """Chance of the right winning, as the data analyst sees it. Omega's analyst reads the polls better."""
        if not self.analyst:
            raise Refused("You need a data analyst for the dashboard.")
        error = .02 if self.km_analyst else .05 if self.omega_analyst else .15
        noise = random.Random(self.week)         # the same poll all week, without touching the game
        return {c: min(max(p + noise.gauss(0, error), .02), .98) for c, p in self.votes.items()}

    def batch(self, s):
        """The orders that travel and clear customs together."""
        return [x for x in s.group.shipments if x in self.shipments] if s.group else [s]

    def label(self, batch):
        s = batch[0]
        if s.group:
            return f"Consolidation #{s.group.id} ({len(batch)} orders)"
        return f"Shipment #{s.id} ({s.qty} {self.products[s.product].name})"

    def move(self, s):
        batch = self.batch(s)
        if s is not batch[0]:
            return                   # moves with the first one
        if s.state == "transit" and s.arrives <= self.week:
            self.arrive(batch)
        elif s.state in ("customs", "held"):
            if any(x.state == "held" for x in batch):    # one problem holds everything
                for x in batch:
                    self.service(x, x.goods * self.usd * STORAGE)
            self.clear(batch)

    def clear(self, batch):
        for s in list(batch):
            if s.due and self.week >= s.deadline:
                self.shipments.remove(s)
                batch.remove(s)
                self.say(f"{self.label([s])}: you didn't pay the tariff in {COURIER_DUE} weeks, and lost the shipment for good.")
            if s.state != "held" or s not in batch:
                continue
            if self.licensed(s.product) or not self.products[s.product].license:
                s.state = "customs"
            elif self.week - s.held_since >= ABANDON_WEEKS:
                self.shipments.remove(s)
                batch.remove(s)
                self.say(f"{self.label([s])} was held too long without a license and was auctioned by customs.")
        if not batch or any(s.state == "held" or s.due or s.release > self.week for s in batch):
            return
        if not batch[0].informal():
            self.received += 1       # a consolidation counts as one shipment
            self.count_credit(batch[0].forwarder)
        for s in batch:
            self.deliver(s)

    def pay(self, s, amount):
        self.cash -= amount
        s.cost += amount

    def spendable(self):
        """Dollars of the wallet that can pay for shipments."""
        return self.dollars if self.pay_with_dollars else 0.0

    def pay_usd(self, s, usd):
        """The dollar wallet goes first, at the price you paid for those dollars, unless you chose to pay in LC."""
        used = min(self.spendable(), usd)
        self.dollars -= used
        s.cost += used * self.dollar_cost
        self.pay(s, (usd - used) * self.usd)

    def buy_dollars(self, usd):
        self.check_unlocked("wallet")
        self.check_frozen()
        if usd <= 0:
            raise Refused("The number must be positive.")
        price = self.usd * (1 + USD_SPREAD)
        self.spend(usd * price)
        self.dollar_cost = (self.dollar_cost * self.dollars + usd * price) / (self.dollars + usd)
        self.dollars += usd

    def dollar_sale(self):
        """LC you get for each dollar you sell."""
        return self.usd * (1 - USD_SPREAD) * (1 - IOF)

    def sell_dollars(self, usd):
        if not 0 < usd <= self.dollars:
            raise Refused(f"You have USD {self.dollars:,.2f}.")
        self.dollars -= usd
        self.cash += usd * self.dollar_sale()

    def service(self, s, amount, usd=0):
        """Freight (usd), taxes and storage (amount, in LC): a monthly forwarder pays now and bills later, in LC."""
        fwd = CARRIERS[s.forwarder]
        if not fwd["monthly"]:
            self.pay_usd(s, usd)
            return self.pay(s, amount)
        amount += usd * self.usd
        self.invoice.append([s, amount])
        s.cost += amount * (1 + fwd["margin"] * s.guess)

    def count_credit(self, forwarder):
        fwd = CARRIERS[forwarder]
        self.km_shipments += fwd["monthly"]
        if fwd["monthly"] and forwarder == self.forwarder and self.km_shipments > CREDIT_AFTER and not self.credit:
            self.credit = "offered"
            self.say(f"CREDIT: after {self.km_shipments} shipments, {fwd['name']} trusts you and offers to send the invoice "
                     "every 8 weeks instead of 4 (forwarder).")

    def accept_credit(self):
        if self.credit != "offered":
            raise Refused("There is no credit offer.")
        self.credit = "on"

    def next_bill(self):
        """Week of the next invoice."""
        every = 8 if self.credit == "on" else 4
        return self.week + every - self.week % every

    def bill(self):
        if not self.invoice:
            return
        total = self.owed()
        for s, amount in self.invoice:       # replace the estimates with the real cost
            wrong = amount * CARRIERS[s.forwarder]["margin"] * (1 - s.guess)
            if isinstance(s, Cargo):
                s.cost += wrong
                continue
            st = self.stock[s.product]
            if s in self.shipments:
                s.cost += wrong
            elif s.state == "delivered" and st.qty:
                st.cost += wrong / s.qty * min(s.qty, st.qty) / st.qty
        name = FORWARDERS[self.invoice[0][0].forwarder]["name"]
        self.invoice = []
        self.cash -= total
        self.say(f"{name} sent the invoice: {total:,.0f} LC.")

    def lose(self, batch):
        for s in batch:
            self.insure(s, 1.0)
            self.shipments.remove(s)
            self.release_radar(s)

    def release_radar(self, s):
        """What never got to the customs doesn't use the RADAR limit."""
        if (s.ordered, s.declared) in self.usage:
            self.usage.remove((s.ordered, s.declared))
            self.say(f"USD {s.declared:,.0f} of your RADAR limit is free again.")

    def arrive(self, batch):
        r, s, name = self.rng, batch[0], self.label(batch)
        if s.release == 0:           # travel events are rolled once
            late = 0
            if not s.checked and r.random() < self.lateness(s.supplier):
                late = r.randint(1, 5 if self.lateness(s.supplier) >= UNRELIABLE else 3)
                self.say(f"{self.roster[s.supplier].name} shipped late: {name} arrives on {self.when(s.arrives + late)}.")
            elif s.mode == "land" and r.random() < .10:
                late = 1
                self.say(f"{name} is stopped at the border until {self.when(s.arrives + late)}.")
            elif s.mode == "sea" and r.random() < .03:
                late = r.randint(3, 5)
                self.say(f"{name} is delayed until {self.when(s.arrives + late)}.")
            elif s.mode in ("air", "courier") and r.random() < .60:
                late = 1
                self.say(f"{name} is delayed by a few days.")
            for x in batch:
                x.release = -1
                x.arrives += late
            if late:
                self.worry(.01 if s.mode in ("air", "courier") else .05)
                return
        for x in batch:
            self.pay_usd(x, x.goods - x.paid)
            self.service(x, 0, x.freight)
        cold = [x for x in batch if self.products[x.product].cold]
        if cold and r.random() < COLD_FAILS[s.mode]:
            self.say(f"{self.label(cold)}: the refrigeration failed during the transport and everything arrived bad.")
            self.lose(cold)
            self.worry(.15)
            batch = [x for x in batch if x not in cold]
        if s.mode in LOSSES and batch:
            lost, robbed, damaged = LOSSES[s.mode]
            roll = r.random()
            if roll < lost + robbed:
                self.lose(batch)
                self.worry(.15)
                return self.say(f"{name} was " + ("robbed." if roll >= lost else "lost at sea." if s.mode == "sea" else "lost on the road."))
            if roll < lost + robbed + damaged:
                size = r.random()
                loss = (r.uniform(.05, .30) if size < .7 else r.uniform(.31, .60) if size < .9 else 1.0)
                self.say(f"{name} arrived damaged: {loss:.0%} was lost.")
                self.worry(.08)
                for x in batch:
                    self.insure(x, loss)
                    x.qty = int(x.qty * (1 - loss))
                    if x.qty == 0:
                        self.shipments.remove(x)
                        self.release_radar(x)
                batch = [x for x in batch if x.qty]
        if batch:
            self.customs(batch)

    def insure(self, s, loss):
        value = s.goods * self.usd * loss
        if s.insured and value > CLAIM_COST:
            self.cash += value - CLAIM_COST
            self.say(f"The insurance paid {value - CLAIM_COST:,.0f} LC.")

    def errors(self, s):
        """Chance of a document mistake."""
        fwd = CARRIERS[s.forwarder]
        return fwd["hard"].get(s.product, fwd["errors"])

    def customs(self, batch):
        r, name, first = self.rng, self.label(batch), batch[0]
        fwd = CARRIERS[first.forwarder]
        watched = first.mode == "courier" and self.suspicion(first.product, self.courier_count(first.product, first.ordered))
        if watched and r.random() < watched:
            self.shipments.remove(first)
            self.worry(.15)
            return self.say(f"{name}: customs got suspicious of so many couriers, opened this one and found the "
                            f"{self.products[first.product].name}. CONFISCATED for good.")
        paid = {}
        for s in batch:
            paid[s.id] = self.taxes(s.product, s.goods, s.freight, "air" if s.formal else s.mode, s.trick, s.country)
            if s.formal:
                fine = s.goods * self.usd * COURIER_FINE
                self.pay(s, fine)
                s.due, s.deadline = paid[s.id], self.week + COURIER_DUE
                self.usage.append((s.ordered, s.declared))       # now it's on the record of your company
                self.say(f"{name}: your couriers add up to more than USD {COURIER_LIMIT:,}. You are FINED {fine:,.0f} LC, "
                         "and it becomes a formal import of your company.")
            else:
                self.service(s, paid[s.id])
        confessed = [self.products[s.product].name for s in batch if self.products[s.product].prohibited and s.trick == "none"]
        if confessed:                # no luck involved
            return self.seize(batch, f"{name}: the documents say {' and '.join(confessed)}, which can't be imported.")
        banned = any(self.products[s.product].prohibited for s in batch)
        extra_y, extra_r = (.20, .10) if banned else (0, 0)
        if self.tense(first.country):
            extra_y, extra_r = extra_y + TENSE_YELLOW, extra_r + TENSE_RED
        extra_y += UNDERVALUE_YELLOW if any(s.trick == "value" for s in batch) else 0
        roll = r.random()
        red = self.permanent + extra_r
        yellow = max(self.yellow, self.permanent) + extra_y
        if first.formal:
            red, yellow = 0, 1       # always yellow
        elif watched:
            red, yellow = 0, 0       # customs already decided not to open it
        elif first.mode == "courier":
            red, yellow = red * COURIER_ODDS, yellow * COURIER_ODDS
        channel = "red" if roll < red else "yellow" if roll < red + yellow else "green"
        error = {s.id: r.random() < self.errors(s) for s in batch}
        caught = {s.id: False for s in batch}
        for s in batch:
            if channel != "green" and s.trick != "none" and not self.dodges_license(s):
                odds = (CATCH_RED if channel == "red" else CATCH_YELLOW)[s.trick]
                caught[s.id] = r.random() < odds + fwd["catch"]
            s.state, s.release = "customs", self.week + (channel == "red")
        if channel == "red":
            self.grey += .01
        self.say(f"{name}: {channel} channel.")
        if channel != "green":
            self.worry(.08 if channel == "red" else .03)
        if channel != "green" and (any(error.values()) or any(caught.values())):
            if channel == "yellow" and r.random() < self.grey:
                return self.seize(batch)
            self.permanent = min(self.permanent + .05, .5)
            self.worry(.08)
        for s in list(batch):
            self.inspect(s, channel, error[s.id], caught[s.id], paid[s.id])
            if s not in self.shipments:
                batch.remove(s)
            elif s.due:
                self.say(f"Pay the tariff of {s.due:,.0f} LC to release {name} (release). On {self.when(s.deadline)} you lose it for good.")
        self.clear(batch)

    def dodges_license(self, s):
        """A formal shipment with the HS code of a product that doesn't need the license you don't have."""
        return (s.trick == "code" and self.products[s.product].license and not self.licensed(s.product)
                and (s.mode != "courier" or s.formal))

    def seize(self, batch, why=""):
        """Grey channel."""
        for s in batch:
            self.shipments.remove(s)
        self.permanent = min(self.permanent + .05, .5)
        self.offenses += 1
        self.worry(.28)
        self.say(f"{why} GREY CHANNEL: the whole shipment was seized.".strip())

    def inspect(self, s, channel, error, caught, paid):
        """What customs and the licensing agency find in each order."""
        name, p, fwd = self.label([s]) if not s.group else f"{s.qty} {self.products[s.product].name}", \
            self.products[s.product], CARRIERS[s.forwarder]
        if channel != "green" and error and not caught:
            self.pay(s, 1_000 + .01 * s.goods * self.usd)
            s.release = max(s.release, self.week + 1)
            self.say(f"The auditor found a mistake made by {fwd['name']}. You pay a small fine.")
        if caught:
            self.offenses += 1
            value = s.goods * self.usd
            if p.prohibited:
                self.pay(s, value * .5 * min(self.offenses, 3))
                self.shipments.remove(s)
                return self.say("The auditor found the prohibited product. Cargo lost, and you are fined.")
            missing = max(self.taxes(s.product, s.goods, s.freight, "air" if s.formal else s.mode, country=s.country) - paid, 0)
            self.pay(s, missing + missing * .75 * min(self.offenses, 3) + value * .005)
            s.release = max(s.release, self.week + 1)
            self.say(f"CAUGHT misdeclaring ({TRICKS[s.trick].lower()}). You pay the missing taxes and a fine.")
        if self.dodges_license(s):
            if self.rng.random() >= DODGE_CAUGHT:
                return self.feats.add("cheated")
            fine = DODGE_FINE[0] + DODGE_FINE[1] * s.goods * self.usd
            self.pay(s, fine)
            s.state, s.held_since = "held", self.week
            self.worry(.10)
            return self.say(f"CAUGHT: {name} came with the HS code of {p.fake_name}. You pay a small fine of {fine:,.0f} LC, "
                            "and need the import license to release it.")
        # wrong HS codes hide the need for a license, unless you are caught
        visible = (s.trick != "code" or caught) and (s.mode != "courier" or channel != "green")      # couriers are overlooked
        if p.license and visible and s.product in self.suspended:
            s.state, s.held_since = "held", self.week
            self.worry(.10)
            return self.say(f"{name} is held: your license is suspended until {self.when(self.suspended[s.product])}.")
        if p.license and s.product not in self.licenses and visible:
            self.pay(s, s.goods * self.usd * .15)
            s.state, s.held_since = "held", self.week
            self.worry(.10)
            return self.say(f"{name} is held: {p.name} need an import license. You are fined.")
        if p.license and visible and error:
            weeks = self.rng.randint(1, 2)
            s.release = max(s.release, self.week + weeks)
            self.pay(s, AGENCY_FINE + s.goods * self.usd * (AGENCY_RATE + STORAGE * weeks))
            self.worry(.08)
            self.say(f"{p.agency} found a document mistake made by {fwd['name']}. "
                     f"{name} is held until {self.when(s.release)} and you are fined.")
            recent = [w for w in self.mistakes.get(s.product, []) if w > self.week - SUSPEND_WINDOW]
            recent.append(self.week)
            if len(recent) >= SUSPEND_AFTER:
                recent = []
                self.suspended[s.product] = self.week + SUSPEND_WEEKS
                self.say(f"{p.agency} SUSPENDED your {p.name} license until {self.when(self.week + SUSPEND_WEEKS)}: "
                         f"{SUSPEND_AFTER} document mistakes in 6 months.")
            self.mistakes[s.product] = recent
        if s.trick != "none" and not caught:
            self.feats.add("cheated")

    def deliver(self, s):
        name = self.label([s]) if not s.group else f"Order #{s.id} ({s.qty} {self.products[s.product].name})"
        self.shipments.remove(s)
        s.state = "delivered"
        st = self.stock[s.product]
        self.delivered_by[s.supplier] = self.delivered_by.get(s.supplier, 0) + 1
        if s.qty > 1 and self.rng.random() < self.roster[s.supplier].defect:
            bad = max(1, round(s.qty * self.rng.uniform(*DEFECT)))
            s.qty -= bad
            self.say(f"{bad:,} {self.products[s.product].name} came with defects from {self.roster[s.supplier].name} "
                     "and were thrown away.")
            self.worry(.04)
        unit = s.cost / s.qty
        good = s.qty
        if self.products[s.product].eletronic and s.mode == "sea" and self.rng.random() < OXIDATION:
            bad = max(1, round(s.qty * self.rng.uniform(.2, 1)))
            good -= bad
            self.oxidized.append(dict(key=s.product, qty=bad, cost=bad * unit, insured=s.insured,
                                      value=s.goods * self.usd * bad / s.qty))
            self.say(f"{bad} {self.products[s.product].name} arrived OXIDIZED. Sell them anyway or throw them away?")
        out = self.store(s.product, good, unit, s.expires) if good else 0
        self.traded += 0 if s.informal() else s.declared
        about = "Estimated landed cost, until the invoice" if CARRIERS[s.forwarder]["monthly"] else "Landed cost"
        self.say(f"{name} delivered. {about}: {unit:,.2f} LC per unit.")
        if out:
            self.say(f"NO SPACE: {out:,} {self.products[s.product].name} don't fit in the warehouse. They wait at the port, for {PORT_FEE:.0%} "
                     "of their cost per week, and come in as you sell.")

    def sell(self):
        self.big_income = 0.0
        income = 0
        team = self.sales()
        self.move_in()
        for key, st in self.stock.items():
            p = self.products[key]
            p.demand *= 1 + self.rng.gauss(.001, .015)
            demand = max(1, round(p.demand * self.season(key) * self.rng.uniform(.85, 1.15)))
            if st.trust < 1:
                st.trust = st.trust * TRUST_LOSS if st.trust > .05 else 0.0
            taken, market = self.taken(key), self.market_price(key)
            if self.doomed(key) and st.price <= self.plant["price"]:
                market = min(market, self.plant["price"])    # you sell at the factory price
            ratio = market / st.price
            power = team["power"] * st.trust * (1.6 if p.easy else st.reach)
            power *= self.appeal(key)
            power *= ratio ** (team["firm"] if ratio < 1 else 2.5)
            if self.partner_revenge and self.week >= self.partner_revenge[0] and key == self.partner_revenge[1]:
                power *= .75
            share = power / (power + COMPETITORS)
            if not self.analyst:
                share = min(share, NO_ANALYST_CAP)
            had, big = st.qty, self.big_income
            sent, contract = self.supply(key)
            want = max(demand - contract, 0) * share * (1 - taken)
            units = int(want) + (self.rng.random() < want % 1)
            if not self.analyst:
                sold8, market8 = sum(st.sold[1 - SHARE_WINDOW:]), sum(st.market[1 - SHARE_WINDOW:])
                units = min(units, max(0, int((market8 + demand) * NO_ANALYST_CAP) - sold8 - sent))
            sold = min(st.qty - sent, units)
            if not sold:
                st.reach = max(st.reach * team["lose"], NEW_REACH)
            elif st.reach > team["top"]:             # a worse team can't keep all the customers
                st.reach = max(st.reach * .97, team["top"])
            else:
                st.reach = min(st.reach * team["grow"], team["top"])
            income += sold * st.price
            if had:
                st.history = (st.history + [(sold + sent, sold * st.price + self.big_income - big)])[-HISTORY:]
            sold += sent
            st.qty -= sold
            if had or st.records:
                value = (sold - sent) * st.price + self.big_income - big
                st.records = (st.records + [(self.week, sold, value, demand, st.qty, sold * st.cost)])[-52:]
            if sold:
                st.weeks_sold += 1
                if st.weeks_sold == SEASON_WEEKS:
                    self.learn_season(key)
            left = sold
            for batch in st.batches:     # the oldest goes first
                used = min(batch[1], left)
                batch[1] -= used
                left -= used
            st.batches = [b for b in st.batches if b[1]]
            self.cash -= st.qty * st.cost * .002
            st.sold = (st.sold + [sold])[-SHARE_WINDOW:]
            st.market = (st.market + [demand])[-SHARE_WINDOW:]
        self.notice_unsold()
        income += self.big_income
        self.cash += income
        self.revenue = (self.revenue + [income])[-52:]
        self.total_sales += income
        if not self.analyst and self.total_sales >= ANALYST_AUTO:
            self.analyst = True
            self.say("Your company reached 1,000,000 LC in sales. Sales and Marketing hired a data analyst.")

    def notice_unsold(self):
        """The data analyst sees the products that only fill the warehouse, once for each."""
        stuck = {k for k, st in self.stock.items() if st.qty and self.cant_sell(k)}
        new = [k for k in self.stock if k in stuck - self.noticed]
        if self.analyst and new:
            names = listed([self.products[k].name for k in new])
            self.say(f"DATA ANALYST: your partner CAN'T SELL {names}. They only fill the warehouse until you hire Intersales or a sales manager.")
            self.noticed |= set(new)
        self.noticed &= stuck

    def monthly(self):
        self.cash -= OVERHEAD + self.sales_cost() + (SUPPLY_SALARY if self.supply_analyst else 0)
        self.cash -= KM_ANALYST_SALARY if self.km_analyst else OMEGA_ANALYST_SALARY if self.omega_analyst else ANALYST_SALARY if self.analyst else 0
        self.cash -= (ROOM_ENERGY if self.room else 0) + (KM_RENT if self.km_space else 0)
        if self.credit != "on" or self.week % 8 == 0:
            self.bill()
        self.gsb_margin *= 1 + FORWARDERS["gsb"]["growth"]
        if self.team == "partner" and self.week % 24 == 0:
            self.partner_cost *= 1.10
            self.say(f"Your partner now costs {self.partner_cost:,.0f} LC per month.")
        if self.team == "manager":
            leave = .02 + .28 * (1 - self.quality())
            left = sum(self.rng.random() < leave for _ in range(self.salesmen))
            if left:
                self.salesmen -= left
                self.say(f"{left} of your salesmen left for other companies. {self.salesmen} remain.")

    def year_sales(self):
        return sum(self.revenue)

    def taken(self, key):
        """Part of your sales of a product that the factory took."""
        return self.plant["taken"] if self.plant and self.plant["key"] == key else 0

    def doomed(self, key, weeks=0):
        """Will the factory be selling this product in some weeks?"""
        return bool(self.plant) and self.plant["key"] == key and self.week + weeks >= self.plant["opens"]

    def landed(self, key):
        """LC per unit of the cheapest honest way to import a product, in big orders. None if nobody sells it."""
        units = [self.quote(c, key, 10_000, self.usual_mode(c), "fob", False, "none", s)["unit"]
                 for c in self.products[key].fob if self.available(c) for s in self.suppliers(c, key)]
        return min(units) if units else None

    def factory(self):
        """A multinational starts to make, in your country, the product you sell the most."""
        if self.plant is None:
            if self.week < PLANT_NEWS or self.takeover:
                return
            sales = {k: sum(v for _, v in st.history) for k, st in self.stock.items() if k not in self.grey_zone}
            key = max(sales, key=sales.get)
            if not sales[key]:
                return               # they wait until you sell something legal
            self.plant = dict(key=key, opens=self.week + PLANT_BUILD, price=0, taken=0)
            self.worry(.15)
            return self.say(f"FACTORY: a multinational is building a {self.products[key].name} factory in your country. It starts "
                            f"selling on {self.when(self.plant['opens'])}, way cheaper than importing.")
        plant, key = self.plant, self.plant["key"]
        name, st = self.products[key].name, self.stock[key]
        if self.week < plant["opens"]:
            return
        if plant["taken"] < 1:
            cost, old = self.landed(key), plant["price"]
            matched = old and st.price <= old
            price = min([.7 * self.market_price(key)] + ([cost * PLANT_PRICE] if cost else []) + ([old] if old else []))
            plant["price"] = round(price, 2)
            if not old:
                self.say(f"FACTORY: the {name} factory opened and sells for {price:,.2f} LC. You lose {PLANT_DROP:.0%} of your sales "
                         "every week, unless you meet that price, which is below the cost of importing.")
                matched = st.price <= plant["price"]
            elif matched and plant["price"] < st.price:
                self.say(f"The {name} factory lowered its price to {price:,.2f} LC.")
            if not matched:
                plant["taken"] = min(1, round(plant["taken"] + PLANT_DROP, 2))
                if plant["taken"] == 1:
                    self.say(f"FACTORY: nobody buys {name} from you anymore.")
        if plant["taken"] == 1:
            for x in [x for x in self.port if x["key"] == key]:
                self.port.remove(x)
                st.qty += x["qty"]
        if plant["taken"] == 1 and st.qty:
            money = st.qty * plant["price"] * PLANT_SCRAP
            self.cash += money
            self.say(f"Your last {st.qty:,} {name} were sold as scrap for {money:,.0f} LC.")
            st.qty, st.batches = 0, []

    # ---- the end of the easy money
    def check_frozen(self):
        if self.week < self.frozen:
            raise Refused(f"The police froze your account until {self.when(self.frozen)}: no imports, contracts or dollars.")

    def smuggled_share(self):
        """Your market shares of all the prohibited products, added up."""
        total = 0
        for k, p in self.products.items():
            weeks = min(SHARE_WINDOW, self.week + 1 - self.banned.get(k, -SHARE_WINDOW))     # what you sold while it was legal doesn't count
            sold, market = self.stock[k].sold[-weeks:], self.stock[k].market[-weeks:]
            if p.prohibited and weeks and sum(market):
                total += sum(sold) / sum(market) * len(market) / SHARE_WINDOW
        return total

    def police(self):
        """A competitor gets tired of losing sales to smuggled products and reports you. Too much of it always brings the police."""
        share, limit = self.smuggled_share(), RAID_SHARES[min(self.raids, 2)]
        if share < SMUGGLER_SHARE:
            self.smuggling = max(0, self.smuggling - 1)
            return
        self.smuggling += 1
        if self.smuggling == 1:
            self.say(f"RUMOR: a competitor is asking around where your products come from. You have {share:.0%} of the prohibited "
                     f"markets, added up. The police {'will ARREST you' if self.raids >= 2 else 'comes for sure'} at {limit:.0%}, "
                     "and the risk of being reported before that grows every week.")
        if share >= limit and self.raids >= 2:
            self.over = "arrested"
            return self.say(f"POLICE: you had {share:.0%} of the prohibited markets after {self.raids} raids. You were ARRESTED.")
        if share < limit and self.rng.random() >= self.smuggling * SMUGGLER_RISK:
            return
        taken = []
        for k, p in self.products.items():
            st = self.stock[k]
            if p.prohibited:
                st.qty += sum(x["qty"] for x in self.port if x["key"] == k)
                self.port = [x for x in self.port if x["key"] != k]
                taken += [f"{st.qty:,} {p.name}"] if st.qty else []
                st.qty, st.batches, st.sold = 0, [], [0] * len(st.sold)      # your customers are gone too
        self.oxidized = [lot for lot in self.oxidized if not self.products[lot["key"]].prohibited]
        rate = POLICE_FINES[min(self.raids, 1)]
        fine, dollars = abs(self.cash) * rate, self.dollars      # with a negative balance, the debt grows
        self.cash -= fine
        self.dollars = self.dollar_cost = 0.0
        self.smuggling, self.frozen = 0, self.week + FREEZE_WEEKS
        self.raids += 1
        self.offenses += 1
        self.worry(.30)
        self.say(f"POLICE (raid {self.raids}): {'they found out how much you smuggle' if share >= limit else 'a competitor reported you'}. "
                 f"They took {', '.join(taken) or 'no stock'} and USD {dollars:,.0f} of your wallet, fined you {fine:,.0f} LC ({rate:.0%}), "
                 f"and froze your account until {self.when(self.frozen)}: no imports, contracts or dollars. "
                 + (f"Next time they come for sure at {RAID_SHARES[1]:.0%}." if self.raids == 1 else
                    f"If you reach {RAID_SHARES[2]:.0%} again, you will be ARRESTED."))

    # ---- shipments of other companies
    def client_cost(self, c):
        """What a shipment of the client costs today: (USD, LC). With a monthly forwarder, the LC are an estimate."""
        fwd = FORWARDERS[self.forwarder]
        usd = (c.freight * self.rates[c.country] + FREIGHT_FIXED) * fwd["freight"] * fwd.get("air", 1) * (1 if fwd["monthly"] else 1 + self.margin())
        return usd, usd * self.usd * (1 + fwd["margin"] * self.guess if fwd["monthly"] else 1)

    def client_price(self, c):
        """What the client pays for a shipment that leaves today, before your margin: in LC."""
        return (c.freight * self.rates[c.country] + FREIGHT_FIXED) * (1 + CLIENT_MARKET) * self.usd

    def client(self, name):
        c = next((c for c in self.clients if c.name == name), None)
        if c is None or not c.answer:
            raise Refused("There is no proposal from them.")
        return c

    def accept_client(self, name):
        c = self.client(name)
        self.check_frozen()
        c.answer, c.until, c.leaves = 0, self.week + CLIENT_WEEKS, self.week + 1

    def refuse_client(self, name):
        c = self.client(name)
        c.answer, c.calls = 0, self.week + CLIENT_REFUSED

    def inform(self):
        """Tells the clients about everything that went wrong. Returns the shipments."""
        news = [x for x in self.cargos if x.tell]
        if not news:
            raise Refused("No client is waiting for news.")
        for x in news:
            x.tell = 0
        return news

    def upset(self, c, reason):
        c.problems = [w for w in c.problems if w > self.week - CLIENT_MEMORY] + [self.week]
        if c.lost:
            return
        if len(c.problems) >= CLIENT_PATIENCE:
            c.lost, c.until, c.answer = True, 0, 0
            self.say(f"CLIENT LOST: {c.name}'s cargo {reason}, the second problem in 6 months. They will never hire you again.")
        else:
            self.say(f"{c.name} is UPSET: their cargo {reason}. One more problem in the next 6 months and you lose them.")

    def coordinate(self):
        for x in list(self.cargos):
            self.move_cargo(x)
        for c in self.clients:
            if c.lost:
                continue
            if c.answer:
                if c.answer <= self.week:
                    self.refuse_client(c.name)
                    self.say(f"{c.name} got tired of waiting for your answer.")
            elif c.until:
                if self.week >= c.until:
                    c.until, c.calls = 0, self.week + self.rng.randint(*CLIENT_BACK)
                    self.say(f"The contract with {c.name} ended.")
                elif self.week >= max(c.leaves, self.frozen):
                    self.send_cargo(c)
            elif self.week >= c.calls and self.received >= CLIENT_RECEIVED:
                c.answer, c.margin = self.week + CLIENT_ANSWER, self.rng.uniform(*CLIENT_MARGIN)
                self.say(f"CONTRACT: {c.name} wants you to coordinate their shipments of {c.cargo} from {COUNTRIES[c.country]} "
                         f"for 6 months. Answer before {self.when(c.answer)} (contracts).")

    def send_cargo(self, c):
        x = Cargo(self.next_id, c, self.forwarder, self.week + (1 if self.rng.random() < .4 else 2), self.guess, bill=self.client_price(c))
        self.next_id += 1
        self.service(x, 0, self.client_cost(c)[0])
        self.cargos.append(x)
        c.leaves = self.week + c.every

    def move_cargo(self, x):
        r, c = self.rng, x.client
        name = f"{c.name}'s shipment #{x.id} ({c.cargo})"
        if x.tell and x.tell <= self.week:
            x.tell, x.silent = 0, True
            self.say(f"{c.name} found out alone about the problem with shipment #{x.id}. They will not pay your margin.")
        if x.arrives > self.week:
            return
        if not x.checked:
            x.checked = True
            lost, robbed = CLIENT_RISK
            roll = r.random()
            if roll < lost + robbed:
                self.cargos.remove(x)
                back = max(x.cost - CLAIM_COST, 0)       # always insured, but only what you spent
                self.cash += back
                self.say(f"{name} was {'lost' if roll < lost else 'robbed'}. The insurance paid you {back:,.0f} LC, and they pay nothing.")
                return self.upset(c, "was " + ("lost" if roll < lost else "robbed"))
            roll = r.random()
            x.late = r.randint(1, 3) if roll < .10 else r.randint(4, 7) if roll < .14 else 0
            audit = max(self.yellow, self.permanent) + self.permanent + (TENSE_YELLOW if self.tense(c.country) else 0)
            if r.random() < audit and r.random() < FORWARDERS[x.forwarder]["errors"]:
                x.late += r.randint(1, 2)
            if x.late:
                x.arrives += x.late
                x.tell = self.week + CLIENT_NEWS
                self.say(f"{name} is delayed until {self.when(x.arrives)}. Tell them about it (inform).")
                if x.late >= CLIENT_LATE:
                    self.upset(c, f"is {x.late} weeks late")
                return
        self.cargos.remove(x)
        self.count_credit(x.forwarder)
        paid = x.bill * (1 if x.silent or x.tell else 1 + c.margin)
        self.cash += paid
        c.paid = self.week
        self.say(f"{name} arrived. They paid {paid:,.0f} LC.")

    def value(self):
        stock = sum(s.qty * s.cost for s in self.stock.values()) + sum(x["qty"] * x["unit"] for x in self.port)
        return max(self.cash + self.dollars * self.usd + sum(x.bill for x in self.cargos) - self.owed() + stock * .8 + sum(self.revenue[-26:]), 10_000)

    def multinational(self):
        if self.takeover:
            self.dumping = max(self.dumping * .94, .4)
            if self.week >= self.next_offer:
                self.offers_made += 1
                self.offer = self.first_offer * .75 ** self.offers_made
                last = " This is their LAST offer." if self.offers_made == MAX_OFFERS - 1 else ""
                self.say(f"{self.buyer} is back with a lower offer: {self.offer:,.0f} LC.{last}")
        elif self.analyst and self.week >= SHARE_WINDOW and self.year_sales() >= WIN_SALES:
            for c, name in CATEGORIES.items():
                if self.category_share(c) >= WIN_SHARE:
                    self.buyer = BUYERS[c]
                    self.first_offer = self.offer = self.value()
                    self.say(f"You have {self.category_share(c):.0%} of the {name} market. "
                             f"{self.buyer} offers {self.offer:,.0f} LC for your company.")
                    break
