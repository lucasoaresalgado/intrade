# Visual interface

The plan of the visual interface, made from the [concept images](mockups.md), the terminal version and the research below.

## What the research says, and what we do with it

| Principle | In Intrade |
|---|---|
| Show first what is used all the time, and leave the rest one step away ([NN/g, progressive disclosure](https://www.nngroup.com/articles/progressive-disclosure/)) | 7 sections instead of 26 commands. The wrong declarations stay behind "The papers", closed by default |
| Confirm only what is serious, and say exactly what will happen. Too many confirmations make people stop reading them. Name the buttons, no "Yes/No" ([NN/g, confirmation dialogs](https://www.nngroup.com/articles/confirmation-dialog/)) | Confirmations only for what can't be undone or costs a lot (buying the partner out, selling the company). Orders have none: the cost panel is the review, and the button becomes "Order anyway" when there is a warning |
| Keep a main resource in sight and organize the rest around it, and keep together what a decision needs ([Game Developer](https://www.gamedeveloper.com/design/-ux-design-balancing-information-and-its-expressiveness---analysis-of-ui-information-presentation-of-games)) | Cash, dollar, RADAR and week are always on top. Landed cost and market price are side by side |
| Explain a concept where it shows up ([Victoria 3 dev diary](https://forum.paradoxplaza.com/forum/developer-diary/victoria-3-dev-diary-29-user-experience.1506484/page-5)) | Short explanations next to FOB, CIF, RADAR and the others, no manual |
| Never use color alone, big and well spaced controls, readable text, simple language, let people read at their own pace ([Game Accessibility Guidelines](https://gameaccessibilityguidelines.com/basic/)) | Every state has an icon and a word. Buttons are at least 40 px tall. The news stay until you move on, and there is a history |
| Contrast of 4.5:1 for text and 3:1 for controls ([Xbox Accessibility Guideline 102](https://learn.microsoft.com/en-us/gaming/accessibility/xbox-accessibility-guidelines/102)) | Measured in the palette. The pixel font is only for titles, buttons and numbers, and can be turned off |
| Pixel art with hard edges ([MDN](https://developer.mozilla.org/en-US/docs/Games/Techniques/Crisp_pixel_art_look)) | Icons, map and harbor are drawn in whole pixels |

## Architecture

```
game.py  (the rules, only copy)  <-  server.py  (local, standard library)  <-  web/  (TypeScript + Svelte, pure CSS)
```

- The rules stay in Python, so the terminal, the simulations, the tests and the browser play exactly the same game.
- `GET /api/state` returns everything the player may know. What a data analyst would show is **not sent** without one,
  and neither is anything the game hides, like the margin of the freight forwarder.
- `POST /api/quote` tries the order on a copy of the game. It answers the cost, the warnings and why it would be refused, so
  the screen never repeats a rule.
- `POST /api/<action>` plays, and returns the new state.
- The server only listens to this computer, and only accepts requests from its own page.

## Screens

| Section | What is there |
|---|---|
| **Order** | A single order, or several consolidated |
| **Market** | Your products (stock, cost, price, sales, license), the catalog of what you can import, and the supply chain analyst's advice. With a data analyst: the analyst's comments, your share of each category, market studies, and graphs of sales, margin and seasons |
| **Ships** | Map with the routes, your shipments, consolidations, tariffs to pay and clients to inform |
| **RADAR** | Your limit, the next tiers and what is still locked |
| **Dashboard** | Dollar wallet, with a switch to pay with your dollars or keep them and pay in LC, dollar graph, governments and laws |
| **Contracts** | Big customers and the companies whose shipments you coordinate |
| **Company** | Freight forwarder, sales team, analysts and refrigerated room |

On all of them:

- **Top:** cash, dollar, RADAR left, week.
- **"Needs you":** what waits for a decision, with a link to where it is decided. It is only there when there is something.
- **Bottom:** the news of the week, "Next week", and "Skip to news", which stops as soon as something happens.

**Changed from the images:** "Next week" never leaves its corner. In the images "Confirm order" takes its place, and an
automatic click there would spend a week by mistake. The order is confirmed below its cost.

**Keyboard:** `1` to `7` open the sections and `N` goes to the next week, except while typing.

**Small screens:** the sections become a row on the top and the columns become one.

## Look

- **Colors:** night blue `#12152b`, cream `#f1dfc0`, gold `#f2ab27`, and the sunset. Green, red and blue are only for states.
- **Fonts:** Jersey 15 for titles, buttons and big numbers, Barlow Semi Condensed for reading. The first pixel font we
  tried had a 5 that looked like an S, bad for a game about money. Both are open (SIL OFL) and
  come with the game, so it works offline.
- **CSS:** pure, with variables. No framework.

## Running it

```
cd web && npm install && npm run build && cd ..
python3 server.py [seed]
```

Then open http://localhost:8765. To work on the interface, leave the server on and run `npm run dev` in `web/`.

## Characters and motion

- The people are drawn by code in `web/src/lib/people.ts`: 64x64 pixels, shown at 2x, with 6 tones per color and the light always from the
  top left. `PEOPLE` has the look of each one (skin, hair, clothes, glasses...), so a new character is one more line there.
- They appear where they work: your freight forwarder brings the news, the analysts are in the Market, and everybody you can hire is in Company.
- They breathe, blink and look around. They talk while the text is being written, and react to it: sparkles for good news, a drop of sweat for bad news.
- Shipments move only while they are really on the way. A truck stopped at customs stays still.
- With "reduce motion" on in the system, everything stands still and the texts appear at once.

## Backgrounds

- `web/src/lib/scenes.ts` draws 7 places (sea, airport, city, port, office, highway, warehouse) at 480x300, in the morning, afternoon,
  evening and night. `view(week)` says which one: it changes every 4 weeks (`WEEKS`), and 28 views pass before one comes back.
- Things are painted in daylight colors, and `env` changes them for the hour. A new place is one more function in `PLACES`, but keep the
  number of places odd, so every place gets the 4 hours.
- The panels let the view through (`--glass`). The "View" link, or the V key, hides the game to look at it. "Plain font" makes the panels solid.
- There are no scroll bars: an arrow shows when there is more below. Cards lean to the mouse (`web/src/lib/tilt.ts`).

## Cards and runs

- **Your cards** (the button above "End run"): the 44 cards in four groups. The ones you have show their front. The others show what to do and how far this run got.
- **Run over:** a full screen with the ending, three numbers and the new cards face down, dealt one by one. A click (or Enter) turns one, "Turn all" turns the rest. It comes back after a refresh, until a new run starts.
- A card (`parts/PlayCard.svelte`) has two sides and a thickness, leans to the mouse and shines like a foil card. The pictures come from `lib/cards.ts`: a landscape for each country, a portrait for each supplier, the drawing of each product.
- With "reduce motion" on in the system, nothing sways or flies.

## Saving

The server writes the run to `run_browser.save` after every accepted move, and `unlocks.json` when a run is over. The terminal has its own run, in `run_terminal.save`. A save that can't be read is renamed to `.old`, never deleted. Starting the server with a seed begins another run and also keeps the old one that way.

## Warehouse and sale difficulty

- **Company > Warehouse:** a picture of the warehouse of your tier, with the boxes of each product in the space it takes, how full it is, what waits at the port, the tiers with their prices, and Keller + Müller's warehouse.
- **Order:** the space that the order takes, a button with the quantity that fits, and a warning when part of it would wait at the port.
- **Market and Order:** how hard each product is to sell, with bars and words, and how much your sales lose with who sells for you today.
- **What your partner can't sell:** with a data analyst, a red note on the product in Market and Order, a warning before ordering, and the first thing the analyst says. Without one, the product only shows as hard to sell.
- **Consolidate several:** a locked note with its milestone, until a run unlocks it.

## Companies and calendar

- **Logos:** 32x32 pixel art, drawn by code (`lib/logos.ts`), shown where a company appears: suppliers in Order, Ships, Market, Dashboard and their cards, customers and clients in Contracts, the buyer in the offer and at the end of the run, and all of them in the news.
- **People of the contracts:** `lib/people.ts`, with two moods more than the others. *joy*: they laugh, bounce, and hearts go up. *upset*: a red face, steam out of the ears, and the head says no. What they say is in a bubble next to them, and it also tells the mood to screen readers.
- **Calendar:** the top shows the year, the week from 1 to 52 and the month. Dates of another year say which one.
- **Supplier prices in Order:** next to each price, ▲ or ▼ with the last change. Below the suppliers, the lowest and highest price of the product in that country, when prices can change, and when new suppliers may arrive.
- **Your price in Market:** how it compares to the usual one, in red when it makes the product harder to sell. The bars of difficulty go up with it.
