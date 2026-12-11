# Claude the Dungeon Master 🐉

**A solo fifth-edition campaign kit with Claude as your Dungeon Master.** Paste one set of instructions into a Claude project and get a DM that keeps the story on track, plays by the rules, and draws a live scene map for every fight and scene.

![A story post beside its scene map: everyone in the scene, the grid, and every name linked to a portrait](docs/story.png)

## See it in play 🎬

**Story.** Claude narrates in character, links every name to its portrait, and keeps the scene map beside the story in exploring mode.

**Combat.** The turn-order strip shows who's acting. Your party's HP, slots and position are exact, and foes only show "Bloodied" or "Badly hurt". Claude stops on each of your characters' turns and waits for your order.

![Combat: Holt's turn, the turn order with a gold "Now acting" card, and the round summary](docs/combat-turn.png)

**Rules and reactions.** When an attack would hit and you have a reaction like Shield, Claude stops and asks before resolving it.

![Claude pausing to offer the Shield reaction, with both outcomes spelled out](docs/rules-shield-reaction.png)

**Play it your way.** Anything your characters could try, you can try. Here Wren uses Speak with Animals to rally the party's mule Turnip and the horses, and the herd charges the Grey Hounds.

![Wren shouts to Turnip and the herd through Speak with Animals, and the horses trample the Grey Hounds](docs/speak-with-animals.png)

<br>

<table>
<tr>
<td width="50%" valign="top"><img src="docs/character-panel.png" alt="Character panel: stats, conditions and effects right now, and slots left to use"></td>
<td width="50%" valign="top"><img src="docs/journal.png" alt="The quest journal: main quests with the next step, side quests and loose ends"></td>
</tr>
</table>

Tap any character for their panel (spells, abilities, gear and bag), or open the journal to see your quests and what to do next.

## What you get

- 🗺️ **Scene map** for every fight and scene: a top-down 5 ft grid with named squares (C10), textured terrain with light and shadow, a legend, portrait cards, and a built-in quest journal. **Combat mode** shows turn order and who's acting; **exploring mode** shows who's in the scene.
  - 👣 **Move reach:** tap the dot on a token's ring to see every square it can reach with a move or a sprint, by the 2014 rules (difficult terrain, climbing, swimming, who blocks whom).
  - 🏚️ **Levels:** cellars, upper floors and roofs get their own tabs, linked by stairs, ladders, hatches and chutes.
  - 🧭 **The map grows:** when someone leaves the edge, a new section is joined on, so nobody is ever "off the map".
  - 🌙 **Mood:** dawn, dusk, night, torchlight, fog, rain or snow, with glowing fires and lamps after dark.
  - 🐺 **One token per creature,** never a ×N stack, and nobody living is ever hidden under a corpse.
- 📜 **Main quests with direction:** by default every main quest has 3 stages and at least one twist, the first is about your hero, and later ones are about a companion or familiar. Before each one, Claude interviews you (you can change any of these defaults there) and drafts the whole quest in a hidden DM file, so the story never drifts.
- ✨ **Rare, meaningful magic:** spell scrolls and magic items come only from the story, never from shops, 1 to 2 of each per main quest. Each one is tied to a person, place or event, so every new spell or item has a story behind it. (A default you can change.)
- 📖 **Quest journal** to track your quests: main quests, side quests and loose ends, each with what you know so far, the next step, where it leads and who's involved. Finished quests fold into Done, chapter by chapter. It's built into every scene map, and it only holds what your character knows, so there are no spoilers.
- 🧵 **Thread naming** that tracks where you are: `3.2. Thal at Coldhearth` = main quest 3, second thread.
- 🔁 **New episodes open themselves**: after about 20 turns (or at a new stage), Claude closes at a calm point and has the project's coordinator start the next thread with a full recap of HP, slots, position and quests. You just keep playing.
- ⚔️ **Turn-by-turn combat:** your party acts one character at a time, and a turn only ends when you say "end turn". After each action Claude shows what's left (action, bonus action, movement, reaction). Enemies act on their own, and Claude warns you before an area spell would catch your own side.
- 📖 **Story first:** fights come mostly when the story calls for them, with the occasional ambush to keep the world alive.
- ⚖️ **Rules kept honest:** 5e 2014 (SRD 5.1). Anything illegal is flagged before the roll, with legal options.
- 📋 **Party state file:** one JSON file holds HP, slots, resources and positions, and the map is built from it.
- 🖼️ **One picture for every character:** Claude finds one on the internet (public-domain paintings or freely licensed photos, with credits), or you give it a picture you found or made yourself. For important NPCs, Claude shows a few options for you to pick from. That one picture is shown two ways: as a **portrait** (a face crop on the map's tokens and cards) and as a **figure** (the whole picture, opened from every linked name in the story). It's reused whenever that character returns.
- 🎚️ **Level-up interviews:** Claude never picks your choices for you.
- ✅ **A pre-post checklist** Claude runs before every story post.

## Requirements 📋

- **A paid Claude plan** (Pro or above) with access to **Projects**, so the campaign can run as a project chat that opens story threads for you.
- **Claude Opus**, at medium effort or above.
- **Artifacts** turned on. The scene map is published as an Artifact.
- **Internet access in the project's cloud environment** (step 3 below), so Claude can find portraits. Optional if you send your own pictures.
- **Python 3 and Pillow** to build the scene map and crop portraits. Claude installs Pillow in its own cloud environment when needed; you don't install anything on your computer.
- A web browser to download the kit and view the scene map. Nothing else: no dice, books or VTT.

## Quick start 🚀

**1. Download the kit.** On this page, click the green **Code** button, then **Download ZIP**. Unzip it. You'll get a folder called `claude-the-dungeon-master-main`.

**2. Create a Claude project.** In [Claude](https://claude.ai), open **Projects** and click **New project**.
- **Name:** anything you like, e.g. *Claude the Dungeon Master*.
- **Context:** click **+** and add the unzipped `claude-the-dungeon-master-main` folder.
- Click **Create project**.

**3. Let Claude reach the internet for portraits.** Claude finds character portraits online (mostly Wikimedia Commons), and the default cloud environment blocks those sites.
- Open **Project settings**, then the **Cloud environment** menu.
- Click the gear beside the selected environment (or **Add cloud environment** if there is none yet).
- Set **Network access** to **Full** and save. The change applies to chats started after it.

See [Anthropic's network access docs](https://code.claude.com/docs/en/cloud-environments#network-access) for details.

You can also send Claude a picture for any character at any time, one you found or made. It crops it and uses it instead.

**4. Pick the model.** Use **Claude Opus** at **medium effort or above**. A DM juggles rules, positions, HP and story in every post, and lower effort tends to slip on those (wrong slot counts, missed reactions, map numbers that don't match). Set this for every thread, story threads included.

**5. Send the first prompt.** In the project chat, type:

> **Use `project-instructions.md` from the context folder as this project's instructions. Then let's create a new character.**

Claude builds your hero with you step by step, then interviews you about main quest 1. After that, the adventure begins in its own story thread. 🎲

## How a campaign runs

```
interview → hidden draft → stage 1 → stage 2 → stage 3 → interview → next main quest …
```

Each main quest is played in a series of story threads, named `MainQuest.Post Name` (`3.1.`, `3.2.` …), with a new thread at each new stage or after about 20 turns. See [`guides/main-quests.md`](guides/main-quests.md).

## Make it yours

- **House rules:** none are built in. Add yours to [`house-rules.md`](house-rules.md); it ships with *flammable grease* as an example you can edit or delete.
- **Rare magic:** don't want it? Say so in a pre-main-quest interview, or edit the *Spell scrolls and magic items* section of the instructions.
- **Portraits:** bring your own pictures for your characters ([`guides/portraits.md`](guides/portraits.md)).
- **Anything else:** the instructions are plain text. Change what you like.

## What's inside

| Path | What it is |
| --- | --- |
| `project-instructions.md` | The DM's standing rules (paste into your project) |
| `house-rules.md` | Your house rules, with one example |
| `guides/` | Main quests, portraits, level-ups |
| `templates/` | Blank party state, journal, character panels, scene, campaign log, sheets, and the DM-only main quest plan |
| `scene-map/` | The map page, its build script and field reference |
| `tools/set_face.py` | Records where the face is in a character's picture, for the map's face crops |
| `examples/thal/` | A real campaign in progress: Thal, Wren and Holt |

## Credits and licences

Made by **Thanawat Laohadtanaphorn**. Code is MIT; instructions, guides, templates and sample material are CC BY 4.0. Sample NPC portraits are public-domain or freely licensed works from Wikimedia Commons, credited in [`examples/thal/portraits/index.md`](examples/thal/portraits/index.md). Includes material from the SRD 5.1 by Wizards of the Coast LLC (CC BY 4.0). See [`NOTICE.md`](NOTICE.md).

Unofficial fan content, not affiliated with or endorsed by Wizards of the Coast or Anthropic.
