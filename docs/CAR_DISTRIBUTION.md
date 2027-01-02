# Car Distribution Rules

How vehicles are chosen when spawning moving traffic (`ParisTraffic`, `TrafficManager`) and curb-parked cars (`ParisParking`).
The car beside the player at the start is drawn from the same tables as the traffic there (`CarDistribution.pick_starter`), without the kinds in `AT_WORK`: postal van, police car, fire engine, taxis, bus and the van of SOS Dépannage.
Add any new vehicle with a service livery to that list.

The implementation lives in [`scripts/vehicles/car_distribution.gd`](../scripts/vehicles/car_distribution.gd) and [`scripts/paris/paris_districts.gd`](../scripts/paris/paris_districts.gd).

---

## 1. Formula

Every spawnable car has a **tier** and a **base weight** (its baseline rarity relative to an average car at `1.0`). When a car is spawned at world position `pos` in a given `context` (`"traffic"` or `"parking"`), its effective spawn weight is:

```text
effective_weight(car, pos, context)
    = base_weight(car)
    × profile_multiplier(profile_at(pos), tier(car))
    × context_multiplier(context, tier(car))
```

A car with `only` in its entry appears in that one profile and nowhere else.

All cars in `VehicleFactory.KINDS` are sampled proportionally to `effective_weight`. Cumulative tables are precomputed once per `(profile, context)` pair so spawning and parking initialization do zero per-call allocation.

---

## 2. Tiers & Rarity Guidelines

Use these base-weight bands when classifying existing and newly added cars:

| Tier | Description | Typical Base Weight | Examples (current & future) |
|---|---|---:|---|
| `economy` | Mass-market small cars and superminis | `0.55 – 1.05` (`0.20` for one long out of production, like the Fiat 500) | Renault 5 TL, Citroën 2CV 6, Ford Fiesta 1.1 L, Peugeot 205, Talbot Samba GLS, Citroën Visa Club, Citroën Ami 8, Peugeot 104 ZS, Fiat Panda 45, Autobianchi A112 Junior, Renault Supercinq GTL, Mini 1000 |
| `compact` | Everyday hatchbacks and small saloons | `0.42 – 0.60` (`0.35` for one no longer built, like the Simca 1100) | VW Golf I CL, Renault 9 GTL, Renault 11 GTL, Renault 14 TL, Peugeot 305, Talbot Horizon GL, Simca 1100 GLS, Ford Escort 1.3 GL, Lancia Delta 1300 LX (`0.10`) |
| `family` | Mid-size French & European saloons | `0.50 – 1.00` | Peugeot 504 GL, Peugeot 505 GR, Citroën GS 1220 Club, Talbot Solara, Talbot 1308 GT, Talbot 1510 GLS, Renault 12 TL, Renault 18, Citroën CX, Renault 16 TL, Simca 1301 GL, Renault Espace 2000 TSE, Ford Taunus 1.6 GL |
| `utility` | Delivery vans, commercial & tradesman vehicles | `0.40 – 0.70` (`0.10 – 0.15` for a fleet like the post or the police) | Peugeot J7, Citroën H Van, Renault Estafette, Renault 4 F4, police cars |
| `executive` | Upscale German, Swedish, and French luxury saloons | `0.25 – 0.50` | Mercedes-Benz 230 E (W123), Saab 99 GL, BMW 320 (E21), BMW 5 Series, Peugeot 604, Renault 25, Renault 25 V6 Injection |
| `sports` | Period sports coupés, GTs, and hot hatches | `0.15 – 0.35` (`0.06` for one built in small numbers, like the Manta GT/E) | Renault 17 TS, Opel Manta A GT/E, Alpine A310 V6 (`0.05`), VW Golf GTI, Alfa Romeo GTV, Porsche 924/944, Opel Manta B Berlinetta |
| `luxury` | Prestige saloons, chauffeur cars, rare imports | `0.10 – 0.22` (`0.01` for an American car or a Rolls-Royce Camargue, `0.02` for a Corniche) | Lincoln Town Car, Mercedes S-Class (W126), Range Rover (`0.05`), Jaguar XJ6 (`0.04`), Jaguar XJ12 (`0.008`), Rolls-Royce Silver Spirit |
| `exotic` | Rare supercars and grand tourers | `0.03 – 0.09` | Ferrari 308 GTS, Aston Martin V8 Vantage, Porsche 911 Turbo, Lamborghini Countach, Ferrari Testarossa |
| `taxi` | Taxis of Paris. They work, so none is parked | `0.10 – 0.30` | Peugeot 504, Peugeot 505, Mercedes W123, Talbot 1510, later perhaps a Renault 20 or a Citroën CX |
| `rescue` | Fire engines, later perhaps ambulances. They wait in their stations, so none is parked. The same everywhere | `0.02 – 0.05` | Renault JN 90 FPTL, Berliet 770 KB ladder truck (as long as a bus, so it starts only on lanes where one fits) |
| `bus` | City buses. Never drawn from these tables: see [Buses](#5-buses) | any | SAVIEM SC 10, Renault PR 180 |

---

## 3. Neighborhood Profiles

### Paris (1984 Arrondissements)

Each of the 20 arrondissements in `ParisDistricts.INFO` maps to one of three wealth/character profiles:

- **`affluent`** (*Beaux Quartiers* — embassies, luxury boutiques, grand avenues, haute bourgeoisie):
  **1er** (Louvre), **6e** (Luxembourg), **7e** (Palais-Bourbon), **8e** (Élysée), **16e** (Passy), **17e** (Batignolles-Monceau)
- **`historic`** (*Central / Commercial / University / Middle-Class*):
  **2e** (Bourse), **3e** (Temple), **4e** (Hôtel-de-Ville), **5e** (Panthéon), **9e** (Opéra), **14e** (Observatoire), **15e** (Vaugirard)
- **`popular`** (*Working-Class / Workshops / Eastern & Outer Paris*):
  **10e** (Entrepôt), **11e** (Popincourt), **12e** (Reuilly), **13e** (Gobelins), **18e** (Buttes-Montmartre), **19e** (Buttes-Chaumont), **20e** (Ménilmontant)

### Invented City (`--city=invented`)

- `City.Zone.DOWNTOWN`, `City.Zone.PARK` → `affluent`
- `City.Zone.MIDTOWN`, `City.Zone.RESIDENTIAL` → `historic`
- `City.Zone.INDUSTRIAL` → `popular`

### Profile Multipliers

| Tier | `affluent` | `historic` | `popular` | Effect |
|---|---:|---:|---:|---|
| `economy` | `0.65` | `1.00` | `1.35` | Twice as common in working-class areas as in posh quarters |
| `compact` | `0.85` | `1.05` | `1.15` | Steady everyday presence everywhere |
| `family` | `1.05` | `1.05` | `0.85` | Core Parisian street traffic |
| `utility` | `0.45` | `0.95` | `1.55` | ~3.5× more vans in commercial/working districts than Champs-Élysées |
| `executive` | `2.40` | `0.90` | `0.35` | ~7× more likely in affluent arrondissements than popular ones |
| `sports` | `2.20` | `0.90` | `0.40` | ~5.5× more likely in affluent arrondissements |
| `luxury` | `3.20` | `0.70` | `0.20` | ~16× more likely in affluent arrondissements |
| `exotic` | `4.50` | `0.60` | `0.10` | ~45× more likely in affluent arrondissements; ultra-rare elsewhere |
| `taxi` | `1.30` | `1.15` | `0.65` | Twice as common where hotels, offices and stations are as in the outer east |

### Context Multipliers

| Context | Adjustments | Reason |
|---|---|---|
| `traffic` | `bus = 0.0`, others `1.0` | Full street mix; a bus depends on the lane |
| `parking` | `taxi = 0.0`, `bus = 0.0`, `rescue = 0.0`, `exotic = 0.70`, others `1.0` | Taxis drive; exotics stay rare on the curb |

---

## 4. Current Fleet Shares (87 Models)

Effective traffic shares across the three Paris neighborhood profiles:

| Preset | Make & Model | Tier | Base | `affluent` | `historic` | `popular` |
|---|---|---|---:|---:|---:|---:|
| `renault4` | Renault 4 GTL | `economy` | 0.79 | 2.6% | 4.2% | 5.5% |
| `rolltop` | Citroën 2CV 6 | `economy` | 0.73 | 2.4% | 3.9% | 5.1% |
| `ami8` | Citroën Ami 8 | `economy` | 0.24 | 0.8% | 1.3% | 1.7% |
| `renault5` | Renault 5 TL | `economy` | 0.67 | 2.2% | 3.5% | 4.7% |
| `laureate` | Renault 5 Lauréate TL | `economy` | 0.33 | 1.1% | 1.7% | 2.3% |
| `fiesta` | Ford Fiesta 1.1 L | `economy` | 0.34 | 1.1% | 1.8% | 2.4% |
| `hatch205` | Peugeot 205 GL | `economy` | 0.40 | 1.3% | 2.1% | 2.8% |
| `cinquecento` | Fiat 500 L | `economy` | 0.10 | 0.3% | 0.5% | 0.7% |
| `mini` | Mini 1000 | `economy` | 0.30 | 1.0% | 1.6% | 2.1% |
| `beetle` | Volkswagen Coccinelle 1300 | `economy` | 0.20 | 0.7% | 1.1% | 1.4% |
| `samba` | Talbot Samba GLS | `economy` | 0.24 | 0.8% | 1.3% | 1.7% |
| `peugeot104` | Peugeot 104 ZS | `economy` | 0.20 | 0.7% | 1.1% | 1.4% |
| `panda` | Fiat Panda 45 | `economy` | 0.20 | 0.7% | 1.1% | 1.4% |
| `a112` | Autobianchi A112 Junior | `economy` | 0.18 | 0.6% | 1.0% | 1.3% |
| `supercinq` | Renault Supercinq GTL | `economy` | 0.07 | 0.2% | 0.4% | 0.5% |
| `visa` | Citroën Visa Club | `economy` | 0.36 | 1.2% | 1.9% | 2.5% |
| `golf1` | Volkswagen Golf I CL | `compact` | 0.57 | 2.5% | 3.2% | 3.4% |
| `renault9` | Renault 9 GTL | `compact` | 0.60 | 2.6% | 3.3% | 3.6% |
| `renault11` | Renault 11 GTL | `compact` | 0.48 | 2.1% | 2.7% | 2.9% |
| `renault14` | Renault 14 TL | `compact` | 0.45 | 1.9% | 2.5% | 2.7% |
| `peugeot305` | Peugeot 305 GL | `compact` | 0.56 | 2.4% | 3.1% | 3.3% |
| `horizon` | Talbot Horizon GL | `compact` | 0.42 | 1.8% | 2.3% | 2.5% |
| `escort` | Ford Escort 1.3 GL | `compact` | 0.34 | 1.5% | 1.9% | 2.0% |
| `alfasud` | Alfa Romeo Alfasud Super 1.3 | `compact` | 0.22 | 1.0% | 1.2% | 1.3% |
| `delta` | Lancia Delta 1300 LX | `compact` | 0.10 | 0.4% | 0.6% | 0.6% |
| `simca1100` | Simca 1100 GLS | `compact` | 0.35 | 1.5% | 1.9% | 2.1% |
| `gs` | Citroën GS 1220 Club | `family` | 0.53 | 2.8% | 2.9% | 2.3% |
| `peugeot504` | Peugeot 504 GL | `family` | 0.57 | 3.0% | 3.2% | 2.5% |
| `peugeot505` | Peugeot 505 GR | `family` | 0.45 | 2.4% | 2.5% | 2.0% |
| `cx` | Citroën CX 2400 Pallas | `family` | 0.38 | 2.0% | 2.1% | 1.7% |
| `solara` | Talbot Solara 1.6 GLS | `family` | 0.32 | 1.7% | 1.8% | 1.4% |
| `talbot1308` | Talbot 1308 GT | `family` | 0.36 | 1.9% | 2.0% | 1.6% |
| `talbot1510` | Talbot 1510 GLS | `family` | 0.22 | 1.2% | 1.2% | 1.0% |
| `bx` | Citroën BX 14 RE | `family` | 0.38 | 2.0% | 2.1% | 1.7% |
| `renault12` | Renault 12 TL | `family` | 0.46 | 2.5% | 2.5% | 2.0% |
| `renault16` | Renault 16 TL | `family` | 0.38 | 2.0% | 2.1% | 1.7% |
| `simca1301` | Simca 1301 GL | `family` | 0.09 | 0.5% | 0.5% | 0.4% |
| `taunus` | Ford Taunus 1.6 GL | `family` | 0.22 | 1.2% | 1.2% | 1.0% |
| `audi80` | Audi 80 GL | `family` | 0.25 | 1.3% | 1.4% | 1.1% |
| `renault20` | Renault 20 TS | `family` | 0.36 | 1.9% | 2.0% | 1.6% |
| `rancho` | Talbot-Matra Rancho | `family` | 0.08 | 0.4% | 0.4% | 0.4% |
| `renault4_f4` | Renault 4 F4 | `utility` | 0.23 | 0.5% | 1.2% | 1.8% |
| `renault4_ptt` | Renault 4 F4 PTT | `utility` | 0.10 | 0.2% | 0.5% | 0.8% |
| `renault12_police` | Renault 12 Break Police | `utility` | 0.09 | 0.2% | 0.5% | 0.7% |
| `j7` | Peugeot J7 | `utility` | 0.14 | 0.3% | 0.7% | 1.1% |
| `typeh` | Citroën Type H | `utility` | 0.11 | 0.3% | 0.6% | 0.9% |
| `estafette` | Renault Estafette 800 | `utility` | 0.13 | 0.3% | 0.7% | 1.0% |
| `trafic` | Renault Trafic T1000 | `utility` | 0.13 | 0.3% | 0.7% | 1.0% |
| `trafic_sos` | Renault Trafic SOS Dépannage | `utility` | 0 | never drawn: one is parked near 17 rue du Faubourg-Montmartre, Paris 9e, and one at the gate of the zoo of Vincennes (`ParisParking.ONE_OF_A_KIND`) | | |
| `j9` | Peugeot J9 | `utility` | 0.13 | 0.3% | 0.7% | 1.0% |
| `sg2` | Saviem SG2 | `utility` | 0.08 | 0.2% | 0.4% | 0.6% |
| `w123` | Mercedes-Benz 230 E | `executive` | 0.37 | 4.5% | 1.8% | 0.7% |
| `e21` | BMW 320 | `executive` | 0.25 | 3.0% | 1.2% | 0.5% |
| `saab99` | Saab 99 GL | `executive` | 0.19 | 2.3% | 0.9% | 0.3% |
| `w115` | Mercedes-Benz 220 D | `executive` | 0.14 | 1.7% | 0.7% | 0.3% |
| `volvo245` | Volvo 245 DL | `executive` | 0.16 | 2.0% | 0.8% | 0.3% |
| `renault30` | Renault 30 TX | `executive` | 0.15 | 1.8% | 0.7% | 0.3% |
| `renault25` | Renault 25 V6 Injection | `executive` | 0.09 | 1.1% | 0.4% | 0.2% |
| `espace` | Renault Espace 2000 TSE | `family` | 0.03 | 0.2% | 0.2% | 0.1% |
| `coupe` | Renault 17 TS | `sports` | 0.20 | 2.2% | 1.0% | 0.4% |
| `ritmo` | Fiat Ritmo Abarth 130 TC | `sports` | 0.11 | 1.2% | 0.5% | 0.2% |
| `manta` | Opel Manta A GT/E | `sports` | 0.06 | 0.7% | 0.3% | 0.1% |
| `mantab` | Opel Manta B Berlinetta | `sports` | 0.13 | 1.5% | 0.6% | 0.3% |
| `mustang_marginal` | Ford Mustang 289 (*Le Marginal*, `9 TL 75`) | `sports` | 0 | parked once in the courtyard off rue Louis Girard, Aubervilliers, at (2430, -5383). Approximate filming location (`ParisParking.ONE_OF_A_KIND`) | | |
| `a310` | Alpine A310 V6 | `sports` | 0.05 | 0.6% | 0.2% | 0.1% |
| `landau` | Lincoln Town Car | `luxury` | 0.01 | 0.2% | — | — |
| `corniche` | Rolls-Royce Corniche | `luxury` | 0.02 | 0.3% | 0.1% | 0.02% |
| `camargue` | Rolls-Royce Camargue | `luxury` | 0.01 | 0.2% | 0.04% | 0.01% |
| `w116` | Mercedes-Benz 450 SEL 6.9 | `luxury` | 0.03 | 0.5% | 0.1% | 0.03% |
| `mulsanne` | Bentley Mulsanne | `luxury` | 0.015 | 0.2% | 0.1% | 0.02% |
| `rangerover` | Range Rover | `luxury` | 0.05 | 0.8% | 0.2% | 0.1% |
| `xj6` | Jaguar XJ6 4.2 | `luxury` | 0.04 | 0.7% | 0.1% | 0.04% |
| `xj12` | Jaguar XJ12 Sovereign H.E. | `luxury` | 0.008 | 0.1% | 0.03% | 0.01% |
| `targa` | Ferrari 308 GTS Quattrovalvole | `exotic` | 0.025 | 0.6% | 0.1% | 0.01% |
| `targa_open` | Ferrari 308 GTS Quattrovalvole without its roof | `exotic` | 0.025 | 0.6% | 0.1% | 0.01% |
| `v8gt` | Aston Martin V8 Vantage | `exotic` | 0.025 | 0.6% | 0.1% | 0.01% |
| `porsche911` | Porsche 911 SC Targa | `exotic` | 0.025 | 0.6% | 0.1% | 0.01% |
| `porsche911_open` | Porsche 911 SC Targa without its roof | `exotic` | 0.025 | 0.6% | 0.1% | 0.01% |
| `countach` | Lamborghini Countach 5000 S | `exotic` | 0.02 | 0.5% | 0.1% | 0.01% |
| `testarossa` | Ferrari Testarossa | `exotic` | 0.02 | 0.5% | 0.1% | 0.01% |
| `f275` | Ferrari 275 GTB | `exotic` | 0.01 | 0.2% | 0.03% | 0.01% |
| `peugeot504_taxi` | Peugeot 504 GLD Taxi | `taxi` | 0.24 | 1.6% | 1.5% | 0.8% |
| `peugeot505_taxi` | Peugeot 505 GRD Taxi | `taxi` | 0.28 | 1.8% | 1.7% | 0.9% |
| `w123_taxi` | Mercedes-Benz 240 D Taxi | `taxi` | 0.14 | 0.9% | 0.8% | 0.5% |
| `talbot1510_taxi` | Talbot 1510 GL Taxi | `taxi` | 0.10 | 0.7% | 0.6% | 0.3% |
| `jn90` | Renault JN 90 FPTL | `rescue` | 0.05 | 0.3% | 0.3% | 0.3% |
| `berliet770` | Berliet 770 KB EPA | `rescue` | 0.02 | 0.1% | 0.1% | 0.1% |

Combined `executive + sports + luxury + exotic` share: **~29.6%** in affluent arrondissements, **~10.2%** in historic central quarters, and **~3.9%** in popular districts.

**The Lincoln** (the owner's decision, 27 December 2026): now that the map is Paris, an American car must be a great rarity and belong to the wealthy districts. Of the 82,500 cars
parked in the whole map 67 were Lincolns after that, all in the six affluent arrondissements (before: 1,478, everywhere). One that drives may leave them.

**The taxis** (27 December 2026) are 5.0% of the traffic in the affluent arrondissements, 4.6% in the historic ones and 2.6% in the popular ones. Paris had about
[14,000 of them](https://fr.wikipedia.org/wiki/Taxis_parisiens), which drive for most of the day while other cars stand at the curb. How large their share of the traffic was, and how the makes were
divided, are guesses. They wear the colours of the ordinary car, because the taxis of Paris had no livery. The yellow
Lincoln that the game had before was a cab of New York (a search found no trace of one in Paris).

**The fire engine** (28 December 2026) is one vehicle in about 290, so less than half of the time there is one among the 120 cars around the player. That is a guess, too.

---

## 5. Buses

A bus of 11 m does not fit everywhere, so its lane decides and not its weight: `tools/paris/buses.py` drives one along every lane and turn of the finished map and
writes down where it gets through (`assets/paris/buses.bin`). `ParisTraffic._try_spawn` makes every new vehicle a bus with the chance `BUSES` (5%), but only on
lanes from which a bus can go on for a kilometre or more, and `ParisDriver` keeps it there. That gives none to four buses among 120 cars, most of them around the Opéra and at Auteuil. Some parking
spaces on major streets stay free for them. There are no buses in the invented city, and none parked.

Where the articulated PR 180 gets through as well and can go on for a kilometre (315 km of lanes against 511), it takes the place of the SC 10 with the chance `LONG` (35%). The RATP had only just begun
to buy them: line 91 got the first in May 1983.

---

## 6. Checklist When Adding a New Batch of Cars

The whole way from a name to a finished car is in [VEHICLE_RESEARCH.md](VEHICLE_RESEARCH.md). Follow these steps after every new batch of vehicle models so rarity and neighborhood balance stay realistic as the roster grows:

1. **Add each model to `VehicleFactory` (`scripts/vehicles/vehicle_factory.gd`):**
   - Add the preset key to `KINDS`, its entry to `PRESETS`, its make and model to `DISPLAY_NAMES` for the HUD banner, and its minimal pool size (`1–3`) to `TrafficManager.POOL`. Its colors come from the paint catalogue ([rules](VEHICLE_COLORS.md)).
2. **Register each model in `CarDistribution.CATALOG` (`scripts/vehicles/car_distribution.gd`):**
   - Pick the right `tier` from Section 2 (`economy`, `compact`, `family`, `utility`, `executive`, `sports`, `luxury`, `exotic` or `taxi`; `bus` is chosen by lane).
   - Pick a `weight` inside that tier's base-weight band (higher for domestic French bestsellers, lower for imports or rarer trims).
   - Versions of one car share its weight. The Ferrari 308 with its roof and without it have half of 0.05 each, and so do the two of the Porsche 911, so each car stays as rare as it was. A test keeps the two equal (`OPEN_CARS` in `test_all.gd`).
3. **Rebalance tier totals if a batch adds many cars to one tier:**
   - Because weights are summed across all cars, adding e.g. 6 new `exotic` sports cars at `0.08` each would total `0.48` (too common!).
   - Keep these **target tier sum caps** in `CATALOG` (sum of `base_weight` across all cars in the tier):
     - `economy`: ~`2.8 – 3.8` total
     - `compact`: ~`2.2 – 3.2` total
     - `family`: ~`2.4 – 3.7` total
     - `utility`: ~`0.6 – 1.1` total
     - `executive`: ~`0.6 – 1.0` total
     - `sports`: ~`0.30 – 0.55` total
     - `luxury`: ~`0.18 – 0.35` total
     - `exotic`: ~`0.08 – 0.18` total (even with 10 exotic models, divide this budget across them, e.g. `0.015` each!)
     - `taxi`: ~`0.5 – 0.8` total (a new kind takes its share from the others)
4. **Update Section 4 of this document** with the new models and verify via `run_tests.ps1 -Only distribution,budgets`.
