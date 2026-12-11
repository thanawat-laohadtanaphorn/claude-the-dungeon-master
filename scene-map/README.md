# Scene map

One HTML page per fight or scene, built from a scene state file and published as an Artifact. Claude updates the state each post, rebuilds, and republishes to the same link.

```
python3 build.py scenes/cellar-01.json cellar.html --portraits portraits --party party.json --journal journal.json
```

Needs Python 3 and Pillow (`pip install pillow`). The build refuses to run if any token has no portrait.

## Modes

- `"mode": "combat"`: turn-order strip (`order`), round chip (`round`), gold glow and "Now acting" on `active`.
- `"mode": "explore"`: no turn order. The top row is everyone in the scene: tokens with `"focus": true` first (who the party is talking to), then allies, neutrals, foes, and the party last. The chip shows `time`.

## Grid

- `map` is a list of strings, one per row, one character per 5 ft square. Each character is a key in `terrain`.
- Squares are named by column letter and row number: x 2, y 9 is C10 (`colName(x) + (y + 1)`). Tapping a square shows its name, terrain and occupant.
- `terrain[key]`: `name` (shown in the legend, include the rule: "difficult terrain", "half cover"), `fill`, optional `ink`, `mark` (`reeds`, `planks`, `roof`, `stake`, `ladder`, `flame`) and `dot` (a colour). The legend draws each swatch with the same code as the map.
- `labels`: text on the map, `{x, y, text, size, color, anchor}`.

## Tokens

| Field | Meaning |
| --- | --- |
| `id`, `name`, `short_name` | Id, full name, short label for the cards |
| `img` | Picture id: `portraits/<img>.jpg`, the character's one picture (required). Token and card face crops are cut from it, using `portraits/faces.json` if present |
| `side` | `ally`, `foe`, or anything else for neutral. Party members are allies with an entry in `party.json` |
| `x`, `y` | Square (0-based) |
| `hp` | Allies: `"cur/max"`, shown exactly with a bar |
| `health` | Foes and NPCs: Unhurt, Scratched, Bloodied, Badly hurt, Down (no numbers shown) |
| `ac`, `role`, `note` | Shown on cards and panels |
| `conds` | Conditions (red chips), e.g. Poisoned |
| `tags` | Ongoing effects (teal chips), e.g. Mage Armor |
| `res` | Per-fight counts that override `party.json`, e.g. `{"1st": "3/4", "Action Surge": "0/1"}` |
| `size` | 2 for Large, 3 for Huge |
| `speed`, `fly`, `climb`, `swim` | Feet. Used by move reach. Missing `speed` comes from `party-state.json`, else 30 |
| `creature_size` | tiny, small, medium, large, huge, gargantuan (for who can pass through whom) |
| `level` | Id of the level the token is on (missing = main) |
| `down`, `dead` | `down` = at 0 HP or asleep. Add `"dead": true` for a corpse (grey, crossed, no longer blocks movement); otherwise it's drawn as a normal sleeping or unconscious token |
| `share_ok` | Two living creatures really share a square (an owl on a shoulder, a rider) |
| `invisible`, `focus` | Flags |

One token per creature: the build refuses any token with `count` > 1. `python3 split_groups.py state.json` splits a group into single tokens on the nearest free squares (set `member`, e.g. "Grey Hound", to name them Grey Hound 1, 2, 3); check the result against the story.

Figure: tapping the round portrait in anyone's panel shows their whole picture.

## Terrain movement

Each terrain can set `move`: `block` (impassable: bold wall line and a darker tile), `difficult`, `climb` (dashed line, costs double) or `swim`. `"wall": "s"` (n, e, s or w) blocks just one edge of a square, for a window or a fence. `tex` picks a texture (cobble, stone, wood, roof, water, marsh, grass, foliage, earth, sand, snow, rubble, web, plain or none); otherwise it's guessed from `mark` and the name. `"light": true` makes a tile glow at night.

## Move reach

Every standing token has a small dot on its ring. Tapping it shades the squares it can reach: blue for a normal move, dashed lilac for a sprint (Dash). It follows the 2014 rules: difficult terrain, climbing, swimming and crawling cost extra; allies' and neutrals' spaces can be crossed but not ended in; hostile creatures block unless two sizes apart; the dead don't block. Conditions like Grappled or Restrained stop movement.

## Mood

`"mood"`: day (default), dawn, dusk, night, torchlit, fog, rain or snow. It tints the map; at night, flame tiles and anything with `"light": true` glow. A level can have its own mood.

## Levels

For a cellar, an upper floor or a roof, the top-level `map` is the main level (name its tab with `level_name`, short tag `level_tag`), and `levels` lists the others: `{"id": "cellar", "name": "The cellar", "tag": "Cellar", "z": -10, "map": [...], "terrain": {...}, "labels": [...], "links": [...]}`. A level's `terrain` adds new letters only. `links` mark the way between levels on both sides, `{"x": 4, "y": 6, "to": "cellar"}`, on a square whose terrain has `mark` stairs, hatch, chute or ladder. Square names on a multi-level map carry the tag: "Cellar C4".

## Extending the map

When anyone moves off the edge, write a section file (`name`, `side`: west/east/north/south, `offset`, `map`, new `terrain` letters only, optional `labels` and `tokens` in the section's own coordinates) and run:

```
python3 extend_map.py scenes/fight-03.json section.json scenes/fight-04.json [--level cellar]
```

Squares are re-lettered from the new top-left; the script prints the shift (e.g. "old A1 is now U1"), which the post mentions once in parentheses.

## Build checks

The build refuses group tokens, broken levels and tokens off the grid, and warns when two living tokens share a square. It also says which down tokens it reads as dead and which as unconscious.

## Character panels (`party.json`)

Tapping a party member opens tabs: Use (slots, resources, then everything usable grouped by action, bonus action, reaction, free, out of combat), Passive, Gear and Bag. See `templates/party.json` for the shape. Things that can't be used right now are greyed out with the reason.

## Journal (`journal.json`)

Shown as a card under the map with Main, Side and Loose ends tabs. Player-facing only. See `templates/journal.json`.
