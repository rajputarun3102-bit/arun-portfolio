"""
Quest and encounter stage seed data for CodeQuest.
15 immersive Python coding stages across 5 thematic chapters.
"""
import json
from database.models import QuestStage, ShopItem, User, db

def seed_quest_stages(db):
    """Seed all 15 adventure quest encounters and shop merchandise."""
    
    stages = [
        # ==================== CHAPTER 1: WHISPERING WOODS ====================
        QuestStage(
            chapter_id=1,
            chapter_name="Whispering Woods of Variables",
            chapter_icon="🌲",
            stage_number=1,
            title="The Broken Forest Bridge",
            description="Repair the bridge using integer multiplication to strike the Forest Ogre!",
            story_intro="You step into the Whispering Woods, but a roaring canyon halts your march. Across the chasm stands a grunting Forest Ogre guarding the path. The wooden bridge is missing key planks! You must channel your magic to forge planks.",
            objective='Write `build_bridge(planks, nails)` to calculate `planks * nails`. Use that value to repair the bridge and make the hero attack the Forest Ogre. Your Python must control the game: the stronger the bridge, the stronger the hammer strike.',
            monster_name="Forest Ogre",
            monster_avatar="🧌",
            monster_hp=60,
            monster_attack=10,
            monster_quote="No coders cross my bridge! Smashing time!",
            starter_code='def build_bridge(planks, nails):\n    # 1. Calculate the bridge strength\n    strength = planks * nails\n    # 2. Use Python to control the world\n    environment.repair_bridge(strength)\n    hero.move("forward", min(4, strength / 5))\n    hero.attack("bridge_hammer", min(60, strength * 2))\n    return strength\n',
            solution_code='def build_bridge(planks, nails):\n    strength = planks * nails\n    environment.repair_bridge(strength)\n    hero.move("forward", min(4, strength / 5))\n    hero.attack("bridge_hammer", min(60, strength * 2))\n    return strength\n',
            test_code="""assert build_bridge(5, 4) == 20, "build_bridge(5, 4) should return 20"
assert build_bridge(10, 2) == 20, "build_bridge(10, 2) should return 20"
assert build_bridge(3, 7) == 21, "build_bridge(3, 7) should return 21"
print("🌟 Spell Cast: The bridge planks snap into place with a shockwave! Direct hit on the Ogre!")
""",
            hints_json=json.dumps([
                "Use the multiplication operator '*' in Python.",
                "Example: return planks * nails"
            ]),
            xp_reward=100,
            coin_reward=30,
            is_boss=False
        ),
        QuestStage(
            chapter_id=1,
            chapter_name="Whispering Woods of Variables",
            chapter_icon="🌲",
            stage_number=2,
            title="Chant of the Hero Banner",
            description="Summon your battle cry using Python formatted strings (f-strings)!",
            story_intro="A snarling Shadow Wolf lunges from the fog. Ancient glowing stones surround you—they respond only to the spoken truth of an adventurer's identity. You must chant your battle title to manifest a burst of holy light!",
            objective='Write `chant_title(name, level)` using an f-string. Then use the generated chant to activate the runes and give the hero a radiant attack. Your returned string should still be exactly `Hero <name> is Level <level>`.',
            monster_name="Shadow Wolf",
            monster_avatar="🐺",
            monster_hp=80,
            monster_attack=12,
            monster_quote="Grrrr... your words hold no power in the dark!",
            starter_code='def chant_title(name, level):\n    # Build the message with an f-string\n    chant = f"Hero {name} is Level {level}"\n    # Make your Python result affect the game\n    environment.activate_runes(chant)\n    hero.use_ability("radiant_chant", min(60, level * 8))\n    return chant\n',
            solution_code='def chant_title(name, level):\n    chant = f"Hero {name} is Level {level}"\n    environment.activate_runes(chant)\n    hero.use_ability("radiant_chant", min(60, level * 8))\n    return chant\n',
            test_code="""assert chant_title("Arun", 5) == "Hero Arun is Level 5", "Expected 'Hero Arun is Level 5'"
assert chant_title("Priya", 1) == "Hero Priya is Level 1", "Expected 'Hero Priya is Level 1'"
assert chant_title("Kael", 10) == "Hero Kael is Level 10", "Expected 'Hero Kael is Level 10'"
print("🌟 Spell Cast: Golden runes blaze across your banner! The radiant flash burns the wolf!")
""",
            hints_json=json.dumps([
                "You can use an f-string: f'Hero {name} is Level {level}'",
                "Or string concatenation: 'Hero ' + str(name) + ' is Level ' + str(level)"
            ]),
            xp_reward=120,
            coin_reward=35,
            is_boss=False
        ),
        QuestStage(
            chapter_id=1,
            chapter_name="Whispering Woods of Variables",
            chapter_icon="🌲",
            stage_number=3,
            title="Boss: The Type-Error Goblin King",
            description="Cast type conversions to neutralize the Goblin King's corrupted data!",
            story_intro="At the heart of the forest sits the Type-Error Goblin King atop a throne of mismatched variables. He hurls strings of digits into float matrices, causing memory rifts! You must cleanse his corrupted spells by converting string inputs into numbers.",
            objective="Write `cast_dispel(num_str, bonus_float)` by converting `num_str` to an integer and adding `bonus_float`. Use the resulting power to trigger the hero's Data Purge ability.",
            monster_name="Type-Error Goblin King",
            monster_avatar="👺",
            monster_hp=130,
            monster_attack=16,
            monster_quote="TypeError! TypeError! You cannot add strings and numbers, fool!",
            starter_code='def cast_dispel(num_str, bonus_float):\n    # Convert the string to a number\n    power = int(num_str) + bonus_float\n    # The calculated value powers the hero\'s ability\n    hero.use_ability("data_purge", min(60, power))\n    return power\n',
            solution_code='def cast_dispel(num_str, bonus_float):\n    power = int(num_str) + bonus_float\n    hero.use_ability("data_purge", min(60, power))\n    return power\n',
            test_code="""assert cast_dispel("40", 2.5) == 42.5, "cast_dispel('40', 2.5) should equal 42.5"
assert cast_dispel("100", 0.0) == 100.0, "cast_dispel('100', 0.0) should equal 100.0"
assert cast_dispel("15", 4.75) == 19.75, "cast_dispel('15', 4.75) should equal 19.75"
print("🌟 Spell Cast: The Type mismatch dissolves into crystal dust! The Goblin King stumbles!")
""",
            hints_json=json.dumps([
                "Convert the string to an integer using int(num_str).",
                "Add it to bonus_float: return int(num_str) + bonus_float"
            ]),
            xp_reward=250,
            coin_reward=80,
            is_boss=True
        ),

        # ==================== CHAPTER 2: GATES OF LOGIC ====================
        QuestStage(
            chapter_id=2,
            chapter_name="Crossroads of Decisions",
            chapter_icon="⚖️",
            stage_number=4,
            title="The Gatekeeper Golem",
            description="Use if/elif/else logic to outsmart the ancient Sentinel!",
            story_intro="Leaving the forest, you arrive at the Crossroads of Decisions. A massive Stone Golem blocks the portal, evaluating your combat readiness. It attacks unless you calculate the optimal battle stance!",
            objective='Write `decide_tactic(hero_hp, enemy_hp)` using `if/elif/else`. The branch you choose must control the hero: Attack → attack, Defend → shield, Heal → healing ability.',
            monster_name="Stone Golem",
            monster_avatar="🗿",
            monster_hp=120,
            monster_attack=15,
            monster_quote="Logical criteria unsatisfied. Intruder will be crushed.",
            starter_code='def decide_tactic(hero_hp, enemy_hp):\n    if hero_hp > enemy_hp:\n        hero.attack("tactical_blade", 45)\n        return "Attack"\n    elif hero_hp == enemy_hp:\n        hero.defend()\n        return "Defend"\n    else:\n        hero.use_ability("healing_light", 30)\n        return "Heal"\n',
            solution_code='def decide_tactic(hero_hp, enemy_hp):\n    if hero_hp > enemy_hp:\n        hero.attack("tactical_blade", 45)\n        return "Attack"\n    elif hero_hp == enemy_hp:\n        hero.defend()\n        return "Defend"\n    else:\n        hero.use_ability("healing_light", 30)\n        return "Heal"\n',
            test_code="""assert decide_tactic(100, 50) == "Attack", "When hero HP is higher, return 'Attack'"
assert decide_tactic(70, 70) == "Defend", "When HPs are equal, return 'Defend'"
assert decide_tactic(30, 90) == "Heal", "When hero HP is lower, return 'Heal'"
print("🌟 Spell Cast: Pure tactical logic manifests a shield of light! The Golem cracks!")
""",
            hints_json=json.dumps([
                "Use 'if hero_hp > enemy_hp:' then return 'Attack'",
                "Use 'elif hero_hp == enemy_hp:' for equality check (double equals '==')",
                "Use 'else:' for the remaining case"
            ]),
            xp_reward=150,
            coin_reward=45,
            is_boss=False
        ),
        QuestStage(
            chapter_id=2,
            chapter_name="Crossroads of Decisions",
            chapter_icon="⚖️",
            stage_number=5,
            title="The Runic Triple Gate",
            description="Master compound boolean operators: and, or, and not!",
            story_intro="A spectral Illusion Specter glides before three sealed energy gates. To bypass its deceptive illusions, you must determine if the magic barrier conditions are satisfied.",
            objective='Write `can_open_gate(has_key, has_gem, knows_magic)` using `or` and `and`. When the result is true, open the gate and move the hero forward. Otherwise make the hero defend.',
            monster_name="Illusion Specter",
            monster_avatar="👻",
            monster_hp=140,
            monster_attack=18,
            monster_quote="My illusions weave truths and lies... you cannot decipher them!",
            starter_code='def can_open_gate(has_key, has_gem, knows_magic):\n    can_open = has_key or (has_gem and knows_magic)\n    if can_open:\n        environment.open_gate()\n        hero.move("forward", 3)\n        hero.use_ability("gate_burst", 45)\n    else:\n        hero.defend()\n    return can_open\n',
            solution_code='def can_open_gate(has_key, has_gem, knows_magic):\n    can_open = has_key or (has_gem and knows_magic)\n    if can_open:\n        environment.open_gate()\n        hero.move("forward", 3)\n        hero.use_ability("gate_burst", 45)\n    else:\n        hero.defend()\n    return can_open\n',
            test_code="""assert can_open_gate(True, False, False) == True, "has_key alone can open the gate"
assert can_open_gate(False, True, True) == True, "gem + magic together can open the gate"
assert can_open_gate(False, True, False) == False, "gem alone cannot open without magic"
assert can_open_gate(False, False, False) == False, "no items should return False"
print("🌟 Spell Cast: The boolean matrix verifies true! The illusions shatter into pieces!")
""",
            hints_json=json.dumps([
                "Use boolean operators: 'has_key or (has_gem and knows_magic)'",
                "Parentheses clarify operator precedence"
            ]),
            xp_reward=170,
            coin_reward=50,
            is_boss=False
        ),
        QuestStage(
            chapter_id=2,
            chapter_name="Crossroads of Decisions",
            chapter_icon="⚖️",
            stage_number=6,
            title="Boss: The Boolean Behemoth",
            description="Exploit elemental weaknesses with branched combat logic!",
            story_intro="Tremors shake the ground as the Boolean Behemoth rises from the earth! Its armor shifts between elemental alignments. You must strike it with the exact elemental counterspell to inflict maximum damage!",
            objective="Write `elemental_strike(element, enemy_shield)` using `if/elif/else`. The selected element must control the hero's actual weapon/ability and the returned damage value.",
            monster_name="Boolean Behemoth",
            monster_avatar="🦏",
            monster_hp=180,
            monster_attack=22,
            monster_quote="Roaaar! Your logic is too weak to penetrate my elemental plates!",
            starter_code='def elemental_strike(element, enemy_shield):\n    if element == "fire" and enemy_shield == "ice":\n        hero.use_ability("fire_blast", 60)\n        return 100\n    elif element == "water" and enemy_shield == "fire":\n        hero.use_ability("water_blast", 60)\n        return 100\n    elif element == "lightning":\n        hero.use_ability("lightning", 50)\n        return 75\n    else:\n        hero.attack("basic_strike", 25)\n        return 25\n',
            solution_code='def elemental_strike(element, enemy_shield):\n    if element == "fire" and enemy_shield == "ice":\n        hero.use_ability("fire_blast", 60)\n        return 100\n    elif element == "water" and enemy_shield == "fire":\n        hero.use_ability("water_blast", 60)\n        return 100\n    elif element == "lightning":\n        hero.use_ability("lightning", 50)\n        return 75\n    else:\n        hero.attack("basic_strike", 25)\n        return 25\n',
            test_code="""assert elemental_strike("fire", "ice") == 100, "Fire vs Ice shield deals 100"
assert elemental_strike("water", "fire") == 100, "Water vs Fire shield deals 100"
assert elemental_strike("lightning", "earth") == 75, "Lightning always deals 75"
assert elemental_strike("earth", "air") == 25, "Default strike deals 25"
print("🌟 Spell Cast: Super-effective counterstrike! The Behemoth's armor implodes!")
""",
            hints_json=json.dumps([
                "Check the conditions in order using if, elif, elif, else.",
                "Remember to check equality with '=='"
            ]),
            xp_reward=350,
            coin_reward=120,
            is_boss=True
        ),

        # ==================== CHAPTER 3: LABYRINTH OF LOOPS ====================
        QuestStage(
            chapter_id=3,
            chapter_name="Labyrinth of Loops",
            chapter_icon="🌀",
            stage_number=7,
            title="The Staircase of Flames",
            description="Use a 'for' loop to summon an ascending staircase of steps!",
            story_intro="You enter the swirling Labyrinth of Loops. Fire rivers cascade down vertical cliffs. Floating stone steps are missing in the sequence. You must summon a staircase of integers from 1 up to 'steps' to reach the ledge!",
            objective='Write `sum_staircase(steps)` using a `for` loop. For every step, create the step in the world and move the hero forward. Then use the final sum to power a Staircase Blast. Return the sum of 1..steps.',
            monster_name="Flame Imp",
            monster_avatar="😈",
            monster_hp=130,
            monster_attack=18,
            monster_quote="Hahaha! Burn in the infinite loop of flames!",
            starter_code='def sum_staircase(steps):\n    total = 0\n    for i in range(1, steps + 1):\n        total += i\n        environment.create_step(i)\n        hero.move("forward", 0.8)\n    hero.use_ability("staircase_blast", min(60, total))\n    return total\n',
            solution_code='def sum_staircase(steps):\n    total = 0\n    for i in range(1, steps + 1):\n        total += i\n        environment.create_step(i)\n        hero.move("forward", 0.8)\n    hero.use_ability("staircase_blast", min(60, total))\n    return total\n',
            test_code="""assert sum_staircase(4) == 10, "1+2+3+4 should be 10"
assert sum_staircase(5) == 15, "1+2+3+4+5 should be 15"
assert sum_staircase(10) == 55, "Sum of 1..10 should be 55"
print("🌟 Spell Cast: Golden steps materialize above the magma! The Imp is blown back!")
""",
            hints_json=json.dumps([
                "You can use 'for i in range(1, steps + 1):' and accumulate a total.",
                "Or use Python's built-in sum(range(1, steps + 1))"
            ]),
            xp_reward=180,
            coin_reward=55,
            is_boss=False
        ),
        QuestStage(
            chapter_id=3,
            chapter_name="Labyrinth of Loops",
            chapter_icon="🌀",
            stage_number=8,
            title="Crystal Energy Harvest",
            description="Filter and count even mana crystals with a loop and modulo!",
            story_intro="Deep in the labyrinth caverns, a Crystal Gargoyle guards raw mana deposits. Only balanced, even-numbered crystals resonate with magic energy. You must count how many crystals have even energy values.",
            objective="Write `count_even_crystals(crystal_list)` using the even test `n % 2 == 0`. Use the resulting count to power the hero's Crystal Beam. Return the count.",
            monster_name="Crystal Gargoyle",
            monster_avatar="🦇",
            monster_hp=150,
            monster_attack=20,
            monster_quote="Clack clack! My crystal spikes will pierce your shield!",
            starter_code='def count_even_crystals(crystal_list):\n    count = len([n for n in crystal_list if n % 2 == 0])\n    hero.use_ability("crystal_beam", min(60, count * 20))\n    return count\n',
            solution_code='def count_even_crystals(crystal_list):\n    count = len([n for n in crystal_list if n % 2 == 0])\n    hero.use_ability("crystal_beam", min(60, count * 20))\n    return count\n',
            test_code="""assert count_even_crystals([2, 4, 6]) == 3, "All three are even"
assert count_even_crystals([1, 3, 5]) == 0, "None are even"
assert count_even_crystals([10, 15, 20, 25, 30]) == 3, "10, 20, 30 are even (count: 3)"
print("🌟 Spell Cast: The even crystals ignite into a laser beam, shattering the Gargoyle!")
""",
            hints_json=json.dumps([
                "A number is even if 'n % 2 == 0'",
                "Initialize count = 0, loop over crystal_list, increment count if even"
            ]),
            xp_reward=200,
            coin_reward=60,
            is_boss=False
        ),
        QuestStage(
            chapter_id=3,
            chapter_name="Labyrinth of Loops",
            chapter_icon="🌀",
            stage_number=9,
            title="Boss: The Infinite Loop Hydra",
            description="Tame the multi-headed Hydra by simulating turns with a while loop!",
            story_intro="From a whirlpool of infinite repetitions, the Infinite Loop Hydra emerges! Each time a head is lopped off, two more spawn unless you mathematically simulate the exact turns required to exhaust its life force.",
            objective='Write `drain_hydra(hydra_hp, damage_per_turn)` with a `while` loop. Every iteration must make the hero attack once. Return the number of turns. The sandbox protects against infinite loops.',
            monster_name="Infinite Loop Hydra",
            monster_avatar="🐉",
            monster_hp=220,
            monster_attack=24,
            monster_quote="I run forever and ever! You cannot break my cycle!",
            starter_code='def drain_hydra(hydra_hp, damage_per_turn):\n    turns = 0\n    while hydra_hp > 0:\n        hydra_hp -= damage_per_turn\n        turns += 1\n        hero.attack("hydra_strike", damage_per_turn)\n    return turns\n',
            solution_code='def drain_hydra(hydra_hp, damage_per_turn):\n    turns = 0\n    while hydra_hp > 0:\n        hydra_hp -= damage_per_turn\n        turns += 1\n        hero.attack("hydra_strike", damage_per_turn)\n    return turns\n',
            test_code="""assert drain_hydra(100, 25) == 4, "100 HP with 25 damage takes 4 turns"
assert drain_hydra(100, 30) == 4, "100 HP with 30 damage takes 4 turns (30, 60, 90, 120)"
assert drain_hydra(50, 50) == 1, "50 HP with 50 damage takes 1 turn"
print("🌟 Spell Cast: The loop reaches its termination condition! The Hydra dissolves into the void!")
""",
            hints_json=json.dumps([
                "Initialize turns = 0",
                "Use 'while hydra_hp > 0:', subtract damage_per_turn, and increment turns += 1"
            ]),
            xp_reward=450,
            coin_reward=160,
            is_boss=True
        ),

        # ==================== CHAPTER 4: CAVERNS OF COLLECTIONS ====================
        QuestStage(
            chapter_id=4,
            chapter_name="Caverns of Collections",
            chapter_icon="🎒",
            stage_number=10,
            title="The Alchemist's Potion Bag",
            description="Filter an inventory list using string matching or list comprehensions!",
            story_intro="A toxic Poison Slime blocks the corridor, spitting corrosive venom. Your pack is full of various supplies, but you urgently need only the potions to brew a neutralizing solvent!",
            objective='Write `filter_healing_potions(items)` using a list comprehension to keep only items ending in `Potion`. Use the resulting list length to trigger the Alchemy Burst, then return the filtered list.',
            monster_name="Poison Slime",
            monster_avatar="🧪",
            monster_hp=160,
            monster_attack=20,
            monster_quote="Glub... glub... your gear is dissolving in my acid!",
            starter_code='def filter_healing_potions(items):\n    potions = [item for item in items if item.endswith("Potion")]\n    hero.use_ability("alchemy_burst", min(60, len(potions) * 25))\n    return potions\n',
            solution_code='def filter_healing_potions(items):\n    potions = [item for item in items if item.endswith("Potion")]\n    hero.use_ability("alchemy_burst", min(60, len(potions) * 25))\n    return potions\n',
            test_code="""assert filter_healing_potions(["Iron Sword", "Health Potion", "Shield", "Mana Potion"]) == ["Health Potion", "Mana Potion"], "Should filter only potions"
assert filter_healing_potions(["Bow", "Arrow"]) == [], "Should return empty list if no potions"
assert filter_healing_potions(["Mega Potion"]) == ["Mega Potion"], "Single potion match"
print("🌟 Spell Cast: Purifying elixirs combine into an alchemical burst! Slime neutralized!")
""",
            hints_json=json.dumps([
                "You can use item.endswith('Potion') to check strings.",
                "Use a list comprehension: [item for item in items if item.endswith('Potion')]"
            ]),
            xp_reward=220,
            coin_reward=70,
            is_boss=False
        ),
        QuestStage(
            chapter_id=4,
            chapter_name="Caverns of Collections",
            chapter_icon="🎒",
            stage_number=11,
            title="The Monster Bestiary Vault",
            description="Query monster stats from a Python dictionary!",
            story_intro="In the ancient crypt, an undead Mummy Scribe guards the Bestiary of the Ancients. To decipher the guardian's fatal weakness, you must find which stat in a monster's dictionary holds the highest value.",
            objective="Write `find_highest_stat(stats_dict)` to return the key with the largest value. Use that key to choose the hero's strongest weapon attack.",
            monster_name="Mummy Scribe",
            monster_avatar="📜",
            monster_hp=170,
            monster_attack=22,
            monster_quote="Knowledge buried for ten thousand years shall remain sealed!",
            starter_code='def find_highest_stat(stats_dict):\n    best = max(stats_dict, key=stats_dict.get)\n    hero.use_weapon(best)\n    hero.attack("best_stat_weapon", min(60, stats_dict[best]))\n    return best\n',
            solution_code='def find_highest_stat(stats_dict):\n    best = max(stats_dict, key=stats_dict.get)\n    hero.use_weapon(best)\n    hero.attack("best_stat_weapon", min(60, stats_dict[best]))\n    return best\n',
            test_code="""assert find_highest_stat({"hp": 80, "attack": 95, "defense": 60}) == "attack", "Highest should be attack"
assert find_highest_stat({"magic": 120, "speed": 40}) == "magic", "Highest should be magic"
print("🌟 Spell Cast: The Bestiary glyph reveals the truth! Divine lightning smites the Mummy!")
""",
            hints_json=json.dumps([
                "You can use max(stats_dict, key=stats_dict.get)",
                "Or track best_key and best_val while looping over stats_dict.items()"
            ]),
            xp_reward=250,
            coin_reward=80,
            is_boss=False
        ),
        QuestStage(
            chapter_id=4,
            chapter_name="Caverns of Collections",
            chapter_icon="🎒",
            stage_number=12,
            title="Boss: The Dictionary Dragon",
            description="Count rune frequencies to breach the Dragon's gemstone scales!",
            story_intro="The cavern opens to a grand subterranean hall where the Dictionary Dragon slumbers upon piles of gemstone key-value pairs! It awakens, spewing fire. To weaken its scales, count the exact frequency of magic runes.",
            objective='Write `count_magic_runes(rune_list)` using a dictionary. Count each rune, then use the number of unique runes to activate the Dragon Breaker ability. Return the counts dictionary.',
            monster_name="Dictionary Dragon",
            monster_avatar="🐲",
            monster_hp=260,
            monster_attack=28,
            monster_quote="I am the master of all key-value mappings! Burn in my fury!",
            starter_code='def count_magic_runes(rune_list):\n    counts = {}\n    for r in rune_list:\n        counts[r] = counts.get(r, 0) + 1\n    hero.use_ability("dragon_breaker", min(60, len(counts) * 20))\n    return counts\n',
            solution_code='def count_magic_runes(rune_list):\n    counts = {}\n    for r in rune_list:\n        counts[r] = counts.get(r, 0) + 1\n    hero.use_ability("dragon_breaker", min(60, len(counts) * 20))\n    return counts\n',
            test_code="""assert count_magic_runes(["A", "B", "A"]) == {"A": 2, "B": 1}, "A: 2, B: 1"
assert count_magic_runes(["FIRE", "ICE", "FIRE", "FIRE"]) == {"FIRE": 3, "ICE": 1}, "FIRE: 3, ICE: 1"
assert count_magic_runes([]) == {}, "Empty list returns empty dict"
print("🌟 Spell Cast: The rune frequencies synchronize perfectly! The dragon's fiery breath backfires!")
""",
            hints_json=json.dumps([
                "Create an empty dict: counts = {}",
                "Loop through rune_list: counts[rune] = counts.get(rune, 0) + 1",
                "Return counts"
            ]),
            xp_reward=550,
            coin_reward=200,
            is_boss=True
        ),

        # ==================== CHAPTER 5: CITADEL OF MASTERY ====================
        QuestStage(
            chapter_id=5,
            chapter_name="Citadel of Mastery",
            chapter_icon="🏰",
            stage_number=13,
            title="The Spellcraft Forge",
            description="Define reusable functions with default parameters!",
            story_intro="You breach the Citadel of Mastery, where the rogue artificial intelligence has taken root. An Arcane Sentry guards the gate. To overload its defense grid, define a modular spell forge function with default power parameters.",
            objective='Write `forge_spell(spell_name, power=10, multiplier=2)`. Calculate `power * multiplier`, use that result to forge the spell weapon, and return the required formatted string.',
            monster_name="Arcane Sentry",
            monster_avatar="🤖",
            monster_hp=180,
            monster_attack=22,
            monster_quote="Intruder detected in Citadel Core. Initiating defense protocols.",
            starter_code='def forge_spell(spell_name, power=10, multiplier=2):\n    total_dmg = power * multiplier\n    hero.use_weapon(spell_name)\n    hero.use_ability("forged_spell", min(60, total_dmg))\n    return f"{spell_name} deals {total_dmg} damage"\n',
            solution_code='def forge_spell(spell_name, power=10, multiplier=2):\n    total_dmg = power * multiplier\n    hero.use_weapon(spell_name)\n    hero.use_ability("forged_spell", min(60, total_dmg))\n    return f"{spell_name} deals {total_dmg} damage"\n',
            test_code="""assert forge_spell("Fireball") == "Fireball deals 20 damage", "Default parameters should give 10 * 2 = 20"
assert forge_spell("Thunder", power=25) == "Thunder deals 50 damage", "power=25 with default multiplier=2 gives 50"
assert forge_spell("Blizzard", power=30, multiplier=3) == "Blizzard deals 90 damage", "30 * 3 = 90"
print("🌟 Spell Cast: The modular spell surges with overwhelming voltage! Sentry disabled!")
""",
            hints_json=json.dumps([
                "Include the default parameters in the def line: def forge_spell(spell_name, power=10, multiplier=2):",
                "Return f'{spell_name} deals {power * multiplier} damage'"
            ]),
            xp_reward=280,
            coin_reward=90,
            is_boss=False
        ),
        QuestStage(
            chapter_id=5,
            chapter_name="Citadel of Mastery",
            chapter_icon="🏰",
            stage_number=14,
            title="The Reversing Mirror",
            description="Detect palindromes to reflect the Doppelganger's dark magic!",
            story_intro="A room of infinite mirrors traps you. Out steps your dark reflection: the Mirror Doppelganger! It mirrors every movement. The only way to defeat it is with symmetric magic that reads the same forwards and backwards.",
            objective='Write `is_magic_palindrome(word)` by lowercasing the word and comparing it with its reverse. If it is a palindrome, activate Mirror Breaker; otherwise defend. Return True/False.',
            monster_name="Mirror Doppelganger",
            monster_avatar="🪞",
            monster_hp=200,
            monster_attack=25,
            monster_quote="I am you, but without your syntax errors!",
            starter_code='def is_magic_palindrome(word):\n    clean = word.lower()\n    result = clean == clean[::-1]\n    if result:\n        hero.use_ability("mirror_breaker", 55)\n    else:\n        hero.defend()\n    return result\n',
            solution_code='def is_magic_palindrome(word):\n    clean = word.lower()\n    result = clean == clean[::-1]\n    if result:\n        hero.use_ability("mirror_breaker", 55)\n    else:\n        hero.defend()\n    return result\n',
            test_code="""assert is_magic_palindrome("racecar") == True, "racecar is a palindrome"
assert is_magic_palindrome("Racecar") == True, "Case insensitive check"
assert is_magic_palindrome("python") == False, "python is not a palindrome"
assert is_magic_palindrome("radar") == True, "radar is a palindrome"
print("🌟 Spell Cast: The mirror reflection shatters into diamond dust!")
""",
            hints_json=json.dumps([
                "Convert word to lowercase: clean = word.lower()",
                "Reverse a string using slicing: clean[::-1]",
                "Return clean == clean[::-1]"
            ]),
            xp_reward=320,
            coin_reward=100,
            is_boss=False
        ),
        QuestStage(
            chapter_id=5,
            chapter_name="Citadel of Mastery",
            chapter_icon="🏰",
            stage_number=15,
            title="Final Boss: The Syntax Overlord",
            description="Unleash algorithmic power to purify the realm once and for all!",
            story_intro="At the summit of the Citadel stands the source of the realm's corruption: THE SYNTAX OVERLORD! Waves of negative glitch energy pulse from its crown. Write the ultimate purification algorithm to filter the corruption, sort the positive values, and strike with total magnitude!",
            objective="Write `overlord_strike(glitches)` using filtering, sorting, a condition, and arithmetic. Use the final calculated power to trigger the hero's Final Code ability. The Syntax Overlord is defeated only when your Python produces a real game action.",
            monster_name="The Syntax Overlord",
            monster_avatar="👑",
            monster_hp=350,
            monster_attack=32,
            monster_quote="I am the master of all glitches! Nothing escapes my infinite recursion!",
            starter_code='def overlord_strike(glitches):\n    positives = [n for n in glitches if n >= 0]\n    positives.sort()\n    if not positives:\n        hero.defend()\n        return 0\n    power = sum(positives) * len(positives)\n    hero.use_ability("final_code", min(60, power))\n    return power\n',
            solution_code='def overlord_strike(glitches):\n    positives = [n for n in glitches if n >= 0]\n    positives.sort()\n    if not positives:\n        hero.defend()\n        return 0\n    power = sum(positives) * len(positives)\n    hero.use_ability("final_code", min(60, power))\n    return power\n',
            test_code="""assert overlord_strike([-5, 2, 4, -1, 10]) == 48, "Positives are [2, 4, 10], sum=16, count=3 => 16 * 3 = 48"
assert overlord_strike([-10, -20]) == 0, "No positives should return 0"
assert overlord_strike([5, 5]) == 20, "Positives [5, 5], sum=10, len=2 => 20"
print("🌟 ULTIMATE SPELL CAST: The realm is restored! The Syntax Overlord is purified!")
""",
            hints_json=json.dumps([
                "Filter: positives = [n for n in glitches if n >= 0]",
                "Check: if not positives: return 0",
                "Return sum(positives) * len(positives)"
            ]),
            xp_reward=1000,
            coin_reward=500,
            is_boss=True
        ),
    ]


    for s in stages:
        db.session.add(s)
    db.session.flush()

    # ==================== TOWN SHOP ITEMS ====================
    shop_items = [
        ShopItem(name="Health Potion", description="Instantly restores +50 HP in battle or camp", price=30, currency="coins", icon="🧪", item_type="potion", stat_bonus="hp:+50"),
        ShopItem(name="Super Health Potion", description="Restores +100 HP to full health", price=55, currency="coins", icon="🧴", item_type="potion", stat_bonus="hp:+100"),
        ShopItem(name="Elixir of Wisdom", description="Grants an instant surge of +250 XP", price=90, currency="coins", icon="⚡", item_type="tome", stat_bonus="xp:+250"),
        ShopItem(name="Mithril Rune Blade", description="Permanently increases Attack by +5", price=140, currency="coins", icon="🗡️", item_type="weapon", stat_bonus="attack:+5"),
        ShopItem(name="Aegis Energy Shield", description="Permanently increases Defense by +5", price=140, currency="coins", icon="🛡️", item_type="armor", stat_bonus="defense:+5"),
        ShopItem(name="Hermes Swift Boots", description="Permanently increases Speed & Crit chance by +3", price=120, currency="coins", icon="👢", item_type="armor", stat_bonus="speed:+3"),
        ShopItem(name="Archmage Logic Tome", description="Permanently increases Magic power by +6", price=160, currency="coins", icon="📖", item_type="tome", stat_bonus="magic:+6"),
        ShopItem(name="Phoenix Crown Avatar", description="Regal crown avatar with full HP resurrection", price=40, currency="gems", icon="👑", item_type="tome", stat_bonus="avatar:👑"),
    ]

    for item in shop_items:
        db.session.add(item)

    # Demo Adventurers
    demo_users = [
        ('Arun', 'arun@test.com', 'password', 'pymancer'),
        ('Priya', 'priya@test.com', 'password', 'cyber_knight'),
        ('Rahul', 'rahul@test.com', 'password', 'syntax_ranger'),
        ('Sneha', 'sneha@test.com', 'password', 'data_alchemist'),
        ('Vikram', 'vikram@test.com', 'password', 'bug_hunter'),
    ]

    from database.models import CHARACTER_CLASSES
    for uname, email, pwd, char_class in demo_users:
        existing = User.query.filter_by(username=uname).first()
        if not existing:
            cls_info = CHARACTER_CLASSES[char_class]
            u = User(
                username=uname, email=email,
                avatar=cls_info['avatar'],
                character_class=char_class,
                character_selected=True,
                attack=cls_info['stats']['attack'],
                defense=cls_info['stats']['defense'],
                magic=cls_info['stats']['magic'],
                speed=cls_info['stats']['speed'],
                max_hp=cls_info['stats']['hp'],
                health=cls_info['stats']['hp'],
                potions=3,
                coins=200, gems=20
            )
            u.set_password(pwd)
            db.session.add(u)

    db.session.commit()
    print("All 15 quest stages and shop items seeded successfully!")
