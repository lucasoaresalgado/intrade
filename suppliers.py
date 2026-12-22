"""Suppliers of the game. Every name here is invented."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Supplier:
    name: str
    country: str
    sells: tuple
    price: float = 1.0       # compared to the average price of the country
    late: float = .05        # chance of shipping 1 to 3 weeks late
    defect: float = .05      # chance of part of the units being unusable
    minimum: int = 0         # USD per order
    deposit: float = .30     # paid when you order


def S(name, country, sells, *rest):
    return Supplier(name, country, tuple(sells.split()), *rest)


SUPPLIERS = {
    # United States: medium reliability
    "redmesa": S("Redmesa Wholesale", "us", "quad car notebook emoto ecig kit drink lentil finewine perfume", 1.0, .06, .05),
    "ohmbrook": S("Ohmbrook Surplus", "us", "quad car notebook emoto", .90, .18, .16, 3_000, .50),
    "candlewick": S("Candlewick Biosupply", "us", "kit", 1.08, .02, .01, 0, .20),
    "dustyroute": S("Dusty Route Distribution", "us", "pouch cigarette pesticide", 1.0, .08, .08),
    # China: reliable, cheap ones ask for big orders
    "lanqiao": S("Lanqiao Star Export", "china", "quad car notebook emoto ecig kit drink noodle solar bearing toy brake", 1.0, .04, .05),
    "tenrivers": S("Ten Rivers Factory Group", "china", "quad car toy brake bearing", .91, .06, .08, 20_000, .40),
    "voltpanda": S("Voltpanda Devices", "china", "notebook emoto ecig solar", .90, .08, .12, 15_000, .40),
    "jadekettle": S("Jade Kettle Foods", "china", "noodle drink", .93, .08, .06, 8_000),
    "mingyao": S("Mingyao Health Export", "china", "medicine", 1.0, .05, .05),
    "brightox": S("Brightox Quality Works", "china", "notebook emoto solar toy kit", 1.07, .02, .01, 0, .20),
    "neonorchid": S("Neon Orchid Trading", "china", "cigarette pouch hair motor", 1.0, .08, .08),
    "rustdragon": S("Rust Dragon Salvage", "china", "motor", .90, .15, .16, 5_000, .50),
    # Germany: expensive, not that reliable
    "falkenrath": S("Falkenrath Technik", "germany", "quad precision ceramic", 1.0, .12, .03),
    "oberlind": S("Oberlind Getränke", "germany", "drink", 1.0, .12, .04),
    "zahnwerk": S("Zahnwerk Nordtal", "germany", "precision ceramic", 1.09, .05, .01, 0, .20),
    # Dubai: medium reliability
    "qamarsouk": S("Qamar Souk Trading", "dubai", "oud dates", 1.0, .08, .06),
    "goldendhow": S("Golden Dhow General Trading", "dubai", "oud dates", .90, .16, .15, 10_000, .50),
    # France: great margins, low reliability
    "valmedis": S("Laboratoires Valmédis", "france", "medicine", 1.0, .10, .03),
    "soindoux": S("Soindoux Génériques", "france", "medicine", .92, .20, .10, 6_000, .40),
    "belorme": S("Maison Belorme", "france", "perfume finewine", 1.0, .15, .05),
    "coteauvert": S("Caves du Coteau Vert", "france", "finewine", .92, .22, .10, 5_000),
    "rivesaline": S("Rivesaline Parfums", "france", "perfume", 1.08, .06, .01, 0, .20),
    # Canada: reliable
    "maplegrain": S("Maplegrain Co-op", "canada", "lentil", 1.0, .03, .03),
    "northfork": S("Northfork Pulses", "canada", "lentil", .94, .06, .06, 15_000),
    "tundraparts": S("Tundra Parts Depot", "canada", "ceramic", 1.0, .03, .02),
    "gravelpine": S("Gravel Pine Trading", "canada", "pouch cigarette", 1.0, .03, .03),
    # Mexico: cheap and disorganized
    "agavereal": S("Destiladora Agave Real del Sur", "mexico", "tequila", 1.0, .15, .06),
    "trescomales": S("Tres Comales Export", "mexico", "tequila ceramic", .90, .25, .14, 4_000, .50),
    "sierranova": S("Sierranova Manufactura", "mexico", "notebook solar ceramic", 1.0, .14, .07),
    # Argentina: close, medium reliability
    "pampaclara": S("Pampa Clara Alimentos", "argentina", "drink fries lentil", 1.0, .08, .05),
    "vinalejana": S("Bodega Viña Lejana", "argentina", "wine", 1.0, .08, .04),
    "cuatrovientos": S("Bodegas Cuatro Vientos", "argentina", "wine", .91, .18, .12, 5_000),
    "rosarino": S("Autopartes El Rosarino", "argentina", "car brake", 1.0, .10, .06),
    "farolgris": S("Distribuidora Farol Gris", "argentina", "expired", 1.0, .12, .08),
    # Japan: expensive, very reliable
    "hoshikawa": S("Hoshikawa Seimitsu", "japan", "precision quad", 1.0, .01, .01, 0, .20),
    "aomori": S("Aozora Medical Supply", "japan", "kit", 1.0, .01, .005, 0, .20),
}

# they take the place of the ones that go out of business for good, in this order
NEW_NAMES = {
    "us": ("Coppergate Traders", "Wrenfield Supply", "Bluehollow Goods"),
    "china": ("Nine Lanterns Export", "Qingshan Harbor Trading", "Paper Crane Industries", "Red Carp Works"),
    "germany": ("Grauwald Handel", "Lindenbrück Export", "Steinkamp & Vogt"),
    "dubai": ("Saffron Gate Trading", "Al Noor Dunes Export"),
    "france": ("Comptoir Hauterive", "Maison Clairvaux-Petit", "Atelier Montbrun"),
    "canada": ("Prairie Lantern Goods", "Silver Birch Export"),
    "mexico": ("Comercial Luna Alta", "Exportadora Nopal Azul", "Casa Tepozán"),
    "argentina": ("Los Teros Export", "Compañía del Río Manso", "Cerro Bayo Productos"),
    "japan": ("Kazehaya Shoji", "Minamoto Bay Trading"),
}
