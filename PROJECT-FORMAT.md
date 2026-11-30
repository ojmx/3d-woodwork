# Project file format (`woodwork-project/1`)

A project file is a plain-text JSON file that describes one build. The viewer reads it and draws the model, cut list, fixings and steps. **All measurements are in millimetres.** For a complete working example, see `projects/box-with-legs.json`.

## The big picture

```
project file
├── project    – name, description, settings
├── materials  – the stock you buy (colour used in 3D)
├── cutList    – one row per distinct piece you cut (with quantity)
├── cuttingPlan – optional: stock to buy and what to cut from each piece
├── parts      – every individual piece in the model, placed in 3D
├── fixings    – screws, bolts, glue etc. and what they join
└── steps      – the build guide, in order
```

**Cut list and parts are different on purpose.** The cut list says "cut 4 legs at 450 mm". The parts list holds the 4 individual legs, each with its own place in the model. Each part points to its cut-list row with `cutListId`, so the sizes only need typing once.

## Where things are: the coordinate system

Picture standing in front of the finished piece:

| Axis | Direction | Example |
|---|---|---|
| **x** | left → right | width |
| **y** | front → back | depth |
| **z** | floor → up | height |

The origin `[0, 0, 0]` is the **front-left corner at floor level**.

`position` is `[x, y, z]` and gives the part's **front-left-bottom corner**: the corner nearest the origin. To position by the middle of a part instead, set `"positionsFrom": "centre"` in `project` (or `"positionFrom": "centre"` on a single part).

## Which way a part lies: `orientation`

Each part has a length, width and thickness. `orientation` says which way it lies:

| orientation | Length runs | Width runs | Thickness runs | Typical use |
|---|---|---|---|---|
| `flat-x` *(default)* | left–right | front–back | up | worktops, shelves, bottoms |
| `flat-y` | front–back | left–right | up | cleats/bearers running front to back |
| `edge-x` | left–right | up | front–back | front/back panels, aprons, rails |
| `edge-y` | front–back | up | left–right | side panels, side rails |
| `upright-x` | up | left–right | front–back | legs, posts |
| `upright-y` | up | front–back | left–right | uprights facing sideways |

For anything at an odd angle (a diagonal brace, say), add `"rotation": [x, y, z]` in degrees. The part turns about its own centre, about x first, then y, then z.

## Sections in detail

### `project`
| Field | Meaning |
|---|---|
| `name` | Title shown at the top |
| `description` | Shown on the overview |
| `author`, `version` | Optional, for your records |
| `positionsFrom` | `"corner"` (default) or `"centre"` |
| `explodeFactor` | How far apart the exploded view spreads parts (default 0.45) |

### `materials`
`id` (short code), `name`, `type` (`"sheet"` gives cut-list totals in m², `"timber"` gives linear metres), `colour` (hex, e.g. `"#d4a86f"`).

### `cutList`
`id` (e.g. `"C1"`), `name`, `material` (a material id), `length`, `width`, `thickness`, `quantity`, `notes`.
The viewer warns you if the quantity doesn't match the number of parts using that row.

### `cuttingPlan` *(optional)*
Shows what stock to buy and what to cut from each piece. It appears on the Cut list tab. Each row has:
- `stock`: what you buy, e.g. `"CLS 38 × 89 mm, 2.4 m"`
- `material`: optional, for the colour swatch
- `quantity`: how many to buy
- `cuts`: a list of lines saying what to cut from each piece
- `notes`: optional

```json
"cuttingPlan": [
  { "stock": "CLS 38 × 89 mm, 2.4 m", "material": "cls", "quantity": 6,
    "cuts": ["2 × 924 cross rails", "One offcut: 2 × 120 foot-block pieces"] }
]
```

### `parts`
| Field | Meaning |
|---|---|
| `id` | Unique short code, e.g. `"L1"` |
| `name` | e.g. `"Leg – front left"` |
| `cutListId` | The cut-list row it is cut from |
| `length`, `width`, `thickness` | *Optional*: taken from the cut-list row if left out |
| `material` | *Optional*: taken from the cut-list row if left out |
| `orientation` | See table above |
| `position` | `[x, y, z]` in mm |
| `rotation` | *Optional*, degrees |
| `explode` | *Optional* `[x, y, z]` in mm: overrides how far this part moves in exploded view |
| `cutouts` | *Optional*: openings, holes and notches (see below) |
| `bought` | *Optional* `true` for bought-in items (a saw, castors, a vice). They need `length`, `width`, `thickness` and `material` of their own and don't need a cut-list row |
| `notes` | *Optional* |

### Cut-outs
By default a cut-out goes right through the part's thickness. Add `depth` to cut only part-way in (see below). They are measured on the part's face: **a** along its length and **b** along its width, from the end and edge nearest the origin (left / front / bottom).

```json
"cutouts": [
  { "from": [0, 0], "size": [775, 960], "note": "saw opening" },
  { "from": [19, 0], "size": [89, 38], "note": "notch round leg" },
  { "circle": 20, "centre": [860, 630], "repeat": { "count": [16, 4], "spacing": [96, 96] }, "note": "dog holes" }
]
```

- A rectangle can run off an edge. That makes a notch or an opening.
- A circle must sit fully inside the part.
- `repeat` makes a grid: `count` is [along the length, along the width], and `spacing` is the gap between centres in mm.
- **Part-depth cuts** (rebates, grooves, housings, notches into a face): add `"depth"` in mm. It's measured from the face furthest from the origin (top, back or right) unless you add `"side": "bottom"`, which measures from the face nearest the origin (bottom, front or left). Which face that is depends on the part's orientation: it's the face across its thickness.

```json
{ "from": [900, 35], "size": [1450, 30], "depth": 12.5, "note": "T-track groove" },
{ "from": [150, 0], "size": [180, 89], "depth": 25, "side": "bottom", "note": "notch in the front face for the vice jaw" }
```

- A part-depth cut can sit inside a through cut. For example, a router-plate rebate can surround a smaller opening, which leaves a lip for the plate to rest on.

### `fixings`
`id`, `type` (e.g. `"Countersunk wood screw"`), `size` (e.g. `"4.0 × 30 mm"`), `quantity` (total for the project), `joins` (list of part ids), `notes`.
The Fixings tab adds these up into a shopping list.

### `steps`
| Field | Meaning |
|---|---|
| `number` | Step number |
| `title` | Short heading |
| `instruction` | The text. A new line starts a new paragraph; lines starting with `- ` become bullet points |
| `add` | Parts that first appear in this step |
| `highlight` | *Optional*: parts shown in colour. Defaults to `add`. Use it to point at earlier parts too |
| `fixings` | Fixing ids, or `{ "id": "F1", "quantity": 4 }` to say how many are used in this step |
| `tip` | *Optional*: green tip box |
| `warning` | *Optional*: red safety box |
| `tools` | *Optional*: list of tools |

In each step, parts from earlier steps show in grey, the step's highlighted parts show in colour, and later parts are hidden. Step 0 (the overview) shows the finished build.

## Checking a file
Open it in the viewer and look at the **Info** tab. It lists any problems, such as a part pointing at a missing cut-list row, wrong quantities, a part never added in a step, or a typo in an id.
