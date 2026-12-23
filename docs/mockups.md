# Concept images

Three images that show the look and the mood of the visual interface. They are concepts: where they differ from the
game, the game is right. The plan made from them is in [interface.md](interface.md).

## What the three have in common

- **Style:** pixel art, with chunky outlined panels whose corners are cut in steps.
- **Colors:** night blue panels, cream "paper" for the main content, gold for what is selected or can be done, green for
  good and red for bad. The background is a harbor at sunset, with cranes and containers, from purple to orange.
- **Frame:** logo and slogan on the top left, the four numbers that matter on the top (cash, dollar, RADAR, week), the
  sections on the left, and a man in suit and glasses commenting at the bottom. The main action is a big gold button on
  the bottom right.
- **Sections:** Order, Market, Ships, RADAR, Dashboard and Contracts, each with an icon. The open one is gold, with an arrow.

## 1. Placing an order

![Order screen](<../Interface de Importação INTRADE Retro.png>)

*File: `Interface de Importação INTRADE Retro.png`. Week 0, with 150,000 LC.*

The whole order fits on one screen, without steps:

- **Left column:** country (Japan, with its flag), product (quad bike tires) and supplier. The two suppliers are cards
  to compare: price, deposit and delays. The chosen one is gold.
- **Right column:** quantity, with the most that the RADAR limit allows; freight (maritime, airfreight or FDS courier, with
  what is left of the USD 3,000); and term (FOB or CIF).
- **Side cards:** market demand with a small bar chart, price and trend; your inventory; and the estimated cost, split in
  goods, freight and taxes, with the total and the cost per unit.
- **Bottom:** a tip about the country, and "Confirm order".

*Differs from the game:* tires can't go by courier. Demand and trend need a data analyst. Insurance and the declaration
of the documents are missing. "Confirm order" takes the place of "Next week".

## 2. Following the shipments

![Shipments screen](<../Simulador Retrô de Logística Global.png>)

*File: `Simulador Retrô de Logística Global.png`. Week 3.*

- **Center:** one card per shipment, with a picture of the transport, number, product, quantity, origin and freight. The state
  is a colored label with an icon and a word: Delivered (green), In transit (blue, with a progress bar) or Delayed (red, with
  the old and the new week).
- **Right side:** a world map with the route of a ship, a line chart of the dollar with the last value marked, and the
  total inventory.
- **Bottom:** the last events, one per line, with an icon for good, neutral or bad news. The button is "Next week".

*Differs from the game:* the perfume comes from the United Arab Emirates with the flag of Japan, and the plane is 12 weeks away.
Week 4 news appears on week 3. The dollar chart needs a data analyst.

## 3. One shipment in detail

![Shipment detail screen](<../Tela de Estratégia Comercial em Pixel Art.png>)

*File: `Tela de Estratégia Comercial em Pixel Art.png`. Week 2, in a darker, red sunset.*

- **Center:** a big world map with the ship on its route from Japan to South America, and a paper card over it with the
  shipment: product, supplier, quantity, freight and arrival.
- **Row of cards below:** supplier, freight, exchange rate, market demand, and the landed cost next to the market price, with the
  difference in %. It answers the question that matters: *will this order make money?*
- **Bottom:** a comment about the decision, and "Next week".

*Differs from the game:* the "Order" section is selected on what is a shipment screen. The man talks about demand in
Japan, but you sell in your own country.

## What we keep from them

1. The frame: numbers on top, sections on the left, news and "Next week" at the bottom.
2. The order on a single screen, with the cost always visible.
3. States with color, icon and word together.
4. The world map with the routes.
5. Landed cost and market price always side by side.
