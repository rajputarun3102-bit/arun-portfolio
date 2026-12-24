# 🛡️ SkillVerse: A Gamified Learning Platform

SkillVerse is an **adventure RPG coding game** that turns learning Python into a quest. Players pick a hero class, travel through 5 themed chapters, and defeat monsters by writing real Python code that passes test suites — earning XP, coins, stars, and boss trophies along the way.

## 🎮 Game Features

- 🧙 **5 playable hero classes** (PyMancer, Cyber Knight, Syntax Ranger, Bug Hunter, Data Alchemist) — each with unique stats, a special ability, and XP/coin multipliers
- 🗺️ **15 story-driven quest stages** across 5 chapters, from *Whispering Woods of Variables* to the final boss *Syntax Overlord*
- ⚔️ **Python-controlled 3D battles**: player Python generates real movement, weapon, ability, defense, and environment actions; the hero visibly responds line-by-line
- 💻 **Restricted local code execution + action bridge** — player code runs in an separate subprocess; approved `hero.*`, `monster.*`, and `environment.*` commands are captured as structured actions with source-line numbers
- ⭐ **XP / leveling system** with stat growth on every level-up
- 🪙 **Economy**: coins, gems, health potions, and a Town Shop with permanent stat-boosting equipment
- 💀 **Boss fights** at the end of every chapter with bonus rewards
- 🏆 **Hall of Heroes** leaderboard ranked by quests cleared and total XP
- 🔥 **Daily streak rewards** and a hero activity chronicle
- 🔊 **Web-Audio sound effects** (correct/wrong/level-up/achievement/coin) with a mute toggle — zero audio files needed

## 🛠️ Technologies

| Layer | Technology |
|-------|-----------|
| **Frontend** | HTML5, CSS3, Jinja2 Templates, vanilla JS |
| **Backend** | Python, Flask |
| **Database** | SQLite with SQLAlchemy ORM |
| **Authentication** | Flask-Login with Werkzeug password hashing |
| **Code Runner** | Local subprocess runner with timeout |
| **Styling** | Custom dark RPG-themed CSS |

## 📁 Project Structure

```
SkillVerse/
├── app.py                  # Main Flask application (auth, adventure, battle, shop, leaderboard)
├── requirements.txt        # Python dependencies
├── database/
│   ├── __init__.py         # SQLAlchemy initialization
│   └── models.py           # User, QuestStage, UserStageProgress, ShopItem, ActivityLog + hero classes
├── game/
│   ├── __init__.py
│   └── code_runner.py      # Sandboxed Python code execution engine
├── utils/
│   ├── __init__.py
│   └── adventure_data.py   # Seeds 15 quest stages, shop items, and demo heroes
├── templates/
│   ├── base.html           # Base template with navbar + hero stats
│   ├── login.html / signup.html
│   ├── character_select.html  # Hero class picker
│   ├── adventure.html      # Chapter/stage world map
│   ├── battle.html         # Code-vs-monster battle arena
│   ├── shop.html           # Town merchant
│   └── leaderboard.html    # Hall of Heroes
├── static/
│   ├── game.css            # Dark RPG theme
│   ├── script.js           # Flash-message helpers
│   └── sounds.js           # Web Audio sound engine
├── archive/                # Old learning-platform files (kept for reference)
└── instance/
    └── skillverse.db       # SQLite database (auto-created)
```

## 🚀 How to Run

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Run the application:**
   ```bash
   python app.py
   ```

3. **Open in browser:**
   ```
   http://127.0.0.1:5000
   ```

4. **Demo accounts** (password: `password`):
   - Arun, Priya, Rahul, Sneha, Vikram

   Or sign up fresh — you'll be taken straight to hero selection.

## 🕹️ How to Play

1. **Choose a hero class** — every class has different stats and a special ability.
2. **Explore the Adventure map** — stages unlock one by one; bosses gate each chapter.
3. **Enter a battle** — read the story and objective, then write the Python function in the editor.
4. **Cast your spell** — click **CAST PYTHON SPELL**. The code runs against hidden assertions:
   - ✅ All assertions pass → you deal damage (crit chance scales with Speed) and win the stage
   - ❌ Error or failed assertion → the monster counterattacks and you lose HP
5. **Earn stars** (1–3) based on how much HP you kept, then move to the next stage.
6. **Spend coins in the Shop** for potions and permanent stat upgrades.

## 🎯 XP & Leveling

- Levels require `200 + (level - 1) * 120` XP.
- On level-up: **+3 ATK, +2 DEF, +3 MAG, +1 SPD, +15 Max HP**, full heal, +75 coins, +5 gems.
- Every 7-day login streak grants a bonus of +100 coins and +10 gems.

## 🤖 Hero Classes

| Class | Icon | Ability | Bonus |
|-------|------|---------|-------|
| **PyMancer** | 🔮 | Arcane Insight | +25% XP |
| **Cyber Knight** | 🛡️ | Iron Frame (+40 HP, armor) | — |
| **Syntax Ranger** | 🏹 | Eagle Eye | +40% coins |
| **Bug Hunter** | 🗡️ | Critical Debug (25% crit) | +15% coins |
| **Data Alchemist** | 🧪 | Refactor & Heal (+15 HP per solve) | +10% XP & coins |

---

**Built with ❤️ as a gamified way to learn Python**
## Mentor Demo

For a quick project-review presentation, start Flask and open **http://127.0.0.1:5000/mentor-demo**. This route does not require login and launches the existing procedural Three.js 3D hero + monster battle engine with a Python learning challenge overlay.

## Cinematic Mentor Demo
Open `/mentor-demo` for the presentation flow: story of the destroyed village → 3D world map → Python Forest → enemy patrol journey → learning challenge → Syntax Warden battle → XP/victory. The scene uses original procedural human heroes, human soldiers and fantasy creatures, with synthesized cinematic audio that works offline.


## Python Fundamentals Tutorial Gate

Every battlefield now opens through a **Python Fundamentals briefing**. The tutorial explains the concept needed for that stage, shows simple syntax, and explicitly connects the concept to the 3D hero before the player enters the arena.

Flow:

`World Map → Python Tutorial → Enter Battlefield → Write Python → Execute → Hero Acts → Monster Reacts → Learn`

The tutorial covers:
1. Functions, variables and arithmetic
2. Strings, f-strings and return values
3. Data types and type conversion
4. if / elif / else and comparisons
5. Boolean logic (and / or / not)
6. Nested conditions and logical operators
7. for loops, range and accumulators
8. Lists, indexing and comprehensions
9. while loops and state changes
10. Filtering, string methods and lists
11. Dictionaries and key/value access
12. Dictionaries, loops and counting
13. Parameters, default arguments and calculations
14. String methods, slicing and Boolean results
15. Problem solving, filtering, sorting and conditions

### Mentor Demo Account

**Username:** `Arun`  
**Password:** `password`

The Arun demo account is pre-cleared through all 15 stages so a mentor can open/replay any battlefield and demonstrate the complete Python → gameplay loop without having to complete the earlier stages first.

## Interactive Python Tutorial Chamber

Each battlefield can now open an interactive Python learning chamber before combat.
Players can:
- read the stage-specific Python fundamentals,
- edit the example in a real code editor,
- run Python in the local practice runner,
- see stdout and errors immediately,
- reset or clear the editor,
- inspect captured SkillVerse game actions,
- preview how Python can become hero/world actions,
- unlock the battlefield after a successful practice run.

Tutorial practice is separate from battle completion: it does not spend HP, grant battle rewards, or clear a stage.


## New AI Learning Flow
- Python level selection: Beginner, Medium, Pro, Ultra Pro.
- ARIA AI Python Mentor for interactive concept explanations.
- Separate Python Practice Lab with non-game problems.
- Existing game missions remain focused on Python-driven hero/world actions.


## Local demonstration and security notes

The repository contains a development prototype, not a hardened hosted service. Run it locally with trusted code only. The runner uses AST checks and a subprocess timeout, not a production-grade isolation boundary. Public deployment requires stronger isolation, authentication and operational controls. Seeded demo accounts are for local use only. The database is created automatically; the original SQLite file is not published. Set the environment variable SKILLVERSE_SECRET_KEY to a fresh random value if persistent local sessions are needed. No live LLM API is required for the bundled learning features.

Three.js r128 is bundled with its original MIT license header; see [third-party notice](THIRD_PARTY_NOTICES.md).
