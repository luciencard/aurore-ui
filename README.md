<p align="center"><img src="docs/icon.png" width="96" alt="icon"></p>

# Aurore UI

**A resource pack that gives Minecraft night-blue menus and buttons.** The main menu, every button, slider, text field, tab, list, tooltip, inventory and the hotbar get a new dark-blue look with turquoise and violet "northern lights" touches. It goes well with [Aurore Shaders](https://modrinth.com/shader/aurore-shaders).

![Aurore UI main menu](docs/1-title-screen.png)

- **Works on:** Minecraft 1.20.5 up to 26.4 (tested on 26.4)
- **No mod needed:** it is a normal resource pack (Vanilla, Fabric, NeoForge, Forge, OptiFine...)
- **Light:** only GUI textures, no effect on FPS

📥 **Download:** [Modrinth](https://modrinth.com/resourcepack/aurore-ui)
🎬 **Video:** [YouTube](https://youtu.be/VbeRQ6hbESo)
📖 **Wiki:** [How to install it](https://github.com/luciencard/aurore-ui/wiki)
🐞 **Bugs / ideas:** [Issues](https://github.com/luciencard/aurore-ui/issues)

## What it changes
- Buttons: night blue with a turquoise edge; they glow turquoise when you point at them; disabled buttons are grey
- Main menu background: a starry night sky with northern lights over dark hills
- Sliders, text fields, check boxes, tabs, scroll bars, close buttons
- Menu and list backgrounds, northern lights separators
- Tooltips: dark glass with a turquoise-to-violet frame
- Inventories and containers: blue-grey panels with dark-blue slots (titles stay easy to read)
- Hotbar: night blue, with a glowing turquoise selection

## Install
1. Download `aurore-ui-<version>.zip` (do not unzip it).
2. In Minecraft: **Options → Resource Packs → Open Pack Folder**, and put the zip there.
3. Click the arrow on **Aurore UI** to move it to *Selected*, then **Done**.

## Building
All the textures are drawn by [`build.py`](build.py) (Python 3 with Pillow and NumPy):

```
python build.py      # -> dist/aurore-ui-<version>.zip
```

The inventory textures are recolored from the game's own layout: set `MC_JAR` to a Minecraft client jar if it is not found automatically.

---

## 🇫🇷 En français

**Un resource pack qui donne à Minecraft des menus et des boutons bleu nuit.** Le menu principal, tous les boutons, curseurs, champs de texte, onglets, listes, bulles d'aide, inventaires et la barre d'objets prennent un style bleu foncé avec des touches turquoise et violettes, comme une aurore boréale.

- **Versions :** Minecraft 1.20.5 à 26.4 (testé sur 26.4), aucun mod nécessaire
- **Installation :** **Options → Packs de ressources → Ouvrir le dossier**, mets le zip dedans (sans le décompresser), puis active **Aurore UI**.

## License
[MIT](LICENSE). Minecraft is a trademark of Mojang; this pack is not affiliated with Mojang.
