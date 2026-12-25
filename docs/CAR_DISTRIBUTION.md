# Car Distribution Rules

How vehicles are chosen when spawning moving traffic (`ParisTraffic`, `TrafficManager`) and curb-parked cars (`ParisParking`).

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

All cars in `VehicleFactory.KINDS` are sampled proportionally to `effective_weight`. Cumulative tables are precomputed once per `(profile, context)` pair so spawning and parking initialization do zero per-call allocation.

---

## 2. Tiers & Rarity Guidelines

Use these base-weight bands when classifying existing and newly added cars:

| Tier | Description | Typical Base Weight | Examples (current & future) |
|---|---|---:|---|
| `economy` | Mass-market small cars and superminis | `0.55 – 1.05` (`0.20` for one long out of production, like the Fiat 500) | Renault 5 TL, Citroën 2CV 6, Ford Fiesta 1.1 L, Peugeot 205, Citroën Visa |
| `compact` | Everyday hatchbacks and small saloons | `0.65 – 0.95` | VW Golf I CL, Renault 9 GTL, Renault 11 GTL, Peugeot 305 |
| `family` | Mid-size French & European saloons | `0.65 – 1.00` | Peugeot 504 GL, Citroën GS 1220 Club, Talbot Solara, Renault 18, Citroën CX |
| `utility` | Delivery vans, commercial & tradesman vehicles | `0.40 – 0.70` | Peugeot J7, Citroën H Van, Renault Estafette, Renault 4 F4 |
| `executive` | Upscale German, Swedish, and French luxury saloons | `0.25 – 0.50` | Mercedes-Benz 230 E (W123), Saab 99 GL, BMW 320 (E21), BMW 5 Series, Peugeot 604, Renault 25 |
| `sports` | Period sports coupés, GTs, and hot hatches | `0.15 – 0.35` | Renault 17 TS, Alpine A310, VW Golf GTI, Alfa Romeo GTV, Porsche 924/944 |
| `luxury` | Prestige saloons, chauffeur cars, rare imports | `0.10 – 0.22` | Lincoln Town Car, Mercedes S-Class (W126), Jaguar XJ, Rolls-Royce Silver Spirit |
| `exotic` | Rare supercars and grand tourers | `0.03 – 0.09` | Ferrari 308 GTS, Aston Martin V8 Vantage, Porsche 911 Turbo, Lamborghini Countach, Maserati Merak |
| `taxi` | Active street cabs (traffic only) | `0.75 – 1.00` | Lincoln Town Car Taxi, future Parisian taxi models |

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
| `taxi` | `1.30` | `1.15` | `0.65` | Concentrated around central landmarks, stations, and grand boulevards |

### Context Multipliers

| Context | Adjustments | Reason |
|---|---|---|
| `traffic` | All tiers `1.0` | Full street mix, including active taxis |
| `parking` | `taxi = 0.0`, `exotic = 0.70`, others `1.0` | Taxis cruise rather than fill static curb rows; exotics stay rare on the curb |

---

## 4. Current Fleet Shares (22 Models)

Effective traffic shares across the three Paris neighborhood profiles:

| Preset | Make & Model | Tier | Base | `affluent` | `historic` | `popular` |
|---|---|---|---:|---:|---:|---:|
| `rolltop` | Citroën 2CV 6 | `economy` | 1.05 | 5.0% | 8.1% | 11.0% |
| `renault5` | Renault 5 TL | `economy` | 0.80 | 3.8% | 6.2% | 8.4% |
| `laureate` | Renault 5 Lauréate TL | `economy` | 0.60 | 2.9% | 4.6% | 6.3% |
| `fiesta` | Ford Fiesta 1.1 L | `economy` | 0.60 | 2.9% | 4.6% | 6.3% |
| `hatch205` | Peugeot 205 GL | `economy` | 0.55 | 2.6% | 4.3% | 5.8% |
| `cinquecento` | Fiat 500 L | `economy` | 0.20 | 1.0% | 1.5% | 2.1% |
| `golf1` | Volkswagen Golf I CL | `compact` | 0.85 | 5.3% | 6.9% | 7.6% |
| `renault9` | Renault 9 GTL | `compact` | 0.85 | 5.3% | 6.9% | 7.6% |
| `renault11` | Renault 11 GTL | `compact` | 0.75 | 4.7% | 6.1% | 6.7% |
| `gs` | Citroën GS 1220 Club | `family` | 0.95 | 7.3% | 7.7% | 6.3% |
| `peugeot504` | Peugeot 504 GL | `family` | 1.00 | 7.7% | 8.1% | 6.6% |
| `solara` | Talbot Solara 1.6 GLS | `family` | 0.75 | 5.8% | 6.1% | 4.9% |
| `bx` | Citroën BX 14 RE | `family` | 0.65 | 5.0% | 5.3% | 4.3% |
| `j7` | Peugeot J7 | `utility` | 0.65 | 2.2% | 4.8% | 7.8% |
| `w123` | Mercedes-Benz 230 E | `executive` | 0.45 | 8.0% | 3.1% | 1.2% |
| `e21` | BMW 320 | `executive` | 0.30 | 5.3% | 2.1% | 0.8% |
| `saab99` | Saab 99 GL | `executive` | 0.25 | 4.4% | 1.7% | 0.7% |
| `coupe` | Renault 17 TS | `sports` | 0.32 | 5.2% | 2.2% | 1.0% |
| `landau` | Lincoln Town Car | `luxury` | 0.18 | 4.2% | 1.0% | 0.3% |
| `targa` | Ferrari 308 GTS Quattrovalvole | `exotic` | 0.05 | 1.7% | 0.2% | 0.04% |
| `v8gt` | Aston Martin V8 Vantage | `exotic` | 0.03 | 1.0% | 0.1% | 0.02% |
| `taxi` | Lincoln Town Car Taxi | `taxi` | 0.90 | 8.6% | 8.0% | 4.5% |

Combined `executive + sports + luxury + exotic` share: **~29.8%** in affluent arrondissements, **~10.6%** in historic central quarters, and **~4.0%** in popular districts.

---

## 5. Checklist When Adding a New Batch of Cars

Follow these steps after every new batch of vehicle models so rarity and neighborhood balance stay realistic as the roster grows:

1. **Add each model to `VehicleFactory` (`scripts/vehicles/vehicle_factory.gd`):**
   - Add the preset key to `KINDS`, its entry to `PRESETS`, its make and model to `DISPLAY_NAMES` for the HUD banner, and its minimal pool size (`1–3`) to `TrafficManager.POOL`. Its colors come from the paint catalogue ([rules](VEHICLE_COLORS.md)).
2. **Register each model in `CarDistribution.CATALOG` (`scripts/vehicles/car_distribution.gd`):**
   - Pick the right `tier` from Section 2 (`economy`, `compact`, `family`, `utility`, `executive`, `sports`, `luxury`, `exotic`, or `taxi`).
   - Pick a `weight` inside that tier's base-weight band (higher for domestic French bestsellers, lower for imports or rarer trims).
3. **Rebalance tier totals if a batch adds many cars to one tier:**
   - Because weights are summed across all cars, adding e.g. 6 new `exotic` sports cars at `0.08` each would total `0.48` (too common!).
   - Keep these **target tier sum caps** in `CATALOG` (sum of `base_weight` across all cars in the tier):
     - `economy`: ~`2.8 – 3.8` total
     - `compact`: ~`2.2 – 3.2` total
     - `family`: ~`2.4 – 3.4` total
     - `utility`: ~`0.6 – 1.1` total
     - `executive`: ~`0.6 – 1.0` total
     - `sports`: ~`0.30 – 0.55` total
     - `luxury`: ~`0.18 – 0.35` total
     - `exotic`: ~`0.08 – 0.18` total (even with 10 exotic models, divide this budget across them, e.g. `0.015` each!)
     - `taxi`: ~`0.85 – 1.05` total (split across taxi variants if you add French taxis like Peugeot 504/505 Taxi or Mercedes W123 Taxi!)
4. **Update Section 4 of this document** with the new models and verify via `run_tests.ps1 -Only distribution,budgets`.
