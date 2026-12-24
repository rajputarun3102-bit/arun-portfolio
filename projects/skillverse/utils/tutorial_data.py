"""
Python tutorial content shown before every SkillVerse battlefield.
Each stage introduces the Python fundamentals needed for the upcoming gameplay.
"""

TUTORIALS = {
    1: {
        "concept": "Functions + Variables + Arithmetic",
        "title": "Forge the Bridge with Python",
        "intro": "Before the Forest Ogre battle, learn how Python stores values, calculates with them, and packages reusable instructions inside a function.",
        "learn": [
            ("Variables", "A variable gives a name to a value.", 'planks = 6\nnails = 4'),
            ("Arithmetic", "Python can calculate values using +, -, *, / and more.", 'strength = planks * nails'),
            ("Functions", "A function groups instructions so you can call them when needed.", 'def build_bridge(planks, nails):\n    return planks * nails'),
            ("Calling a function", "Arguments are the values you pass into a function.", 'strength = build_bridge(6, 4)')
        ],
        "example": 'def build_bridge(planks, nails):\n    strength = planks * nails\n    return strength\n\nstrength = build_bridge(6, 4)\nprint(strength)',
        "game": "The calculated strength can be sent to the bridge controller, then the hero can cross and attack."
    },
    2: {
        "concept": "Strings + F-Strings + Return Values",
        "title": "Speak the Code",
        "intro": "The Shadow Wolf responds to correctly formatted messages. Learn strings, f-strings and how a function can return a result.",
        "learn": [
            ("Strings", "Text values are written inside quotes.", 'name = "Arun"'),
            ("F-strings", "Put variables inside readable text using f\"...{variable}...\".", 'chant = f"Hero {name}"'),
            ("Return", "return sends a value back from a function.", 'return chant'),
            ("Function call", "Calling the function runs its instructions.", 'message = chant_title("Arun", 2)')
        ],
        "example": 'def chant_title(name, level):\n    chant = f"Hero {name} is Level {level}"\n    return chant\n\nmessage = chant_title("Arun", 2)\nprint(message)',
        "game": "The returned chant becomes the command that activates the ancient rune."
    },
    3: {
        "concept": "Data Types + Type Conversion",
        "title": "Purify the Data",
        "intro": "The corrupted data guardian mixes text and numbers. Learn common Python data types and convert values when needed.",
        "learn": [
            ("String", "Text is represented by str.", 'num_text = "25"'),
            ("Integer", "Whole numbers are int values.", 'power = 25'),
            ("Float", "Decimal numbers are float values.", 'bonus = 5.5'),
            ("Conversion", "int() converts compatible text into a whole number.", 'power = int(num_text)')
        ],
        "example": 'num_text = "25"\nbonus = 5.5\npower = int(num_text) + bonus\nprint(power)',
        "game": "The converted number becomes the power value used by the hero's data-purge ability."
    },
    4: {
        "concept": "if / elif / else + Comparisons",
        "title": "Choose Your Battle Tactic",
        "intro": "The Stone Golem changes its behavior based on health. Learn how conditions let a program make decisions.",
        "learn": [
            ("if", "Runs a block when a condition is True.", 'if hero_hp > enemy_hp:'),
            ("elif", "Checks another condition if the previous one was False.", 'elif hero_hp == enemy_hp:'),
            ("else", "Runs when none of the earlier conditions match.", 'else:'),
            ("Comparisons", "Use >, <, ==, >= and <= to compare values.", 'hero_hp > enemy_hp')
        ],
        "example": 'if hero_hp > enemy_hp:\n    print("Attack")\nelif hero_hp == enemy_hp:\n    print("Defend")\nelse:\n    print("Dodge")',
        "game": "The branch that evaluates to True determines the hero's real battle action."
    },
    5: {
        "concept": "Boolean Logic: and / or / not",
        "title": "Unlock the Energy Gate",
        "intro": "The gate requires a combination of conditions. Learn True/False values and combine them with and, or and not.",
        "learn": [
            ("Boolean", "A Boolean has only two values: True or False.", 'has_key = True'),
            ("and", "Both conditions must be True.", 'has_gem and knows_magic'),
            ("or", "At least one condition must be True.", 'has_key or has_gem'),
            ("not", "Reverses True to False or False to True.", 'not locked')
        ],
        "example": 'has_key = False\nhas_gem = True\nknows_magic = True\n\ncan_open = has_key or (has_gem and knows_magic)\nprint(can_open)',
        "game": "When the Boolean expression becomes True, Python opens the energy gate and moves the hero forward."
    },
    6: {
        "concept": "Nested Conditions + Logical Operators",
        "title": "Exploit the Elemental Weakness",
        "intro": "The elemental guardian has a weakness. Learn how multiple conditions can be combined to choose the correct ability.",
        "learn": [
            ("Nested logic", "Put one decision inside another to handle more specific situations.", 'if element == "fire":'),
            ("and", "Require two facts to be True.", 'element == "fire" and shield == "ice"'),
            ("elif", "Try another strategy when the first condition fails.", 'elif element == "water":'),
            ("Equality", "== checks whether two values are equal.", 'element == "fire"')
        ],
        "example": 'if element == "fire" and shield == "ice":\n    attack = "fire_blast"\nelif element == "water" and shield == "fire":\n    attack = "water_blast"\nelse:\n    attack = "sword"',
        "game": "The selected branch chooses the actual weapon or ability used by the hero."
    },
    7: {
        "concept": "for Loops + range() + Accumulators",
        "title": "Build the Stairway",
        "intro": "The ruins need many steps. Learn how a for loop repeats instructions and how a variable can accumulate a result.",
        "learn": [
            ("for loop", "Repeats a block for each value in a sequence.", 'for i in range(1, 6):'),
            ("range()", "Generates a sequence of numbers.", 'range(1, 6)'),
            ("Accumulator", "Start a variable and update it repeatedly.", 'total = 0'),
            ("Indentation", "Indented lines belong to the loop block.", 'for i in range(3):\n    total += i')
        ],
        "example": 'total = 0\nfor i in range(1, 6):\n    total += i\n    print(i)\nprint(total)',
        "game": "Every loop iteration creates a staircase step and makes the hero move, so you can literally see repetition."
    },
    8: {
        "concept": "Lists + Indexing + Comprehensions",
        "title": "Control the Crystal Arsenal",
        "intro": "The crystal field contains many values. Learn how lists store multiple items and how Python can inspect them.",
        "learn": [
            ("List", "A list stores multiple values in one variable.", 'crystals = [2, 5, 8, 11]'),
            ("Index", "Python indexes start at 0.", 'first = crystals[0]'),
            ("Looping a list", "Use for to visit each item.", 'for crystal in crystals:'),
            ("List comprehension", "Create a new list from another sequence using a compact loop.", 'even = [x for x in crystals if x % 2 == 0]')
        ],
        "example": 'crystals = [2, 5, 8, 11]\neven = [x for x in crystals if x % 2 == 0]\nprint(even)',
        "game": "The number of matching crystals determines the power of the Crystal Beam."
    },
    9: {
        "concept": "while Loops + State Changes",
        "title": "Drain the Hydra",
        "intro": "The Hydra keeps fighting until its health reaches zero. Learn while loops and why the loop state must change.",
        "learn": [
            ("while", "Repeats while its condition remains True.", 'while hydra_hp > 0:'),
            ("State", "A changing value controls when the loop ends.", 'hydra_hp -= damage'),
            ("Counter", "Track how many iterations happened.", 'turns += 1'),
            ("Safety", "SkillVerse limits loop execution to prevent infinite loops.", "Always make sure the loop can eventually become False.")
        ],
        "example": 'hydra_hp = 60\ndamage = 20\nturns = 0\n\nwhile hydra_hp > 0:\n    hydra_hp -= damage\n    turns += 1\nprint(turns)',
        "game": "Each loop iteration becomes a real hero attack until the Hydra's simulated health reaches zero."
    },
    10: {
        "concept": "Filtering + String Methods + Lists",
        "title": "Purify the Potion Inventory",
        "intro": "The alchemy chamber contains mixed items. Learn how to inspect strings and filter a list into useful items.",
        "learn": [
            ("Method", "Methods perform actions on an object, such as endswith().", 'item.endswith("Potion")'),
            ("Filtering", "A condition can select only matching values.", 'if item.endswith("Potion")'),
            ("List result", "Store the selected values in a new list.", 'potions = [...]'),
            ("len()", "Counts how many items are in a collection.", 'len(potions)')
        ],
        "example": 'items = ["Health Potion", "Sword", "Mana Potion"]\npotions = [item for item in items if item.endswith("Potion")]\nprint(len(potions))',
        "game": "The number of potions found controls the Alchemy Burst power."
    },
    11: {
        "concept": "Dictionaries + key/value access",
        "title": "Read the Fortress Stats",
        "intro": "The fortress stores its statistics as key/value pairs. Learn dictionaries and how to select the strongest stat.",
        "learn": [
            ("Dictionary", "Stores data as key:value pairs.", 'stats = {"attack": 50, "speed": 30}'),
            ("Access", "Use a key inside [] to get its value.", 'stats["attack"]'),
            ("keys", "keys identify the values stored in a dictionary.", 'for key in stats:'),
            ("max", "max() can find the largest value when used with a key function.", 'max(stats, key=stats.get)')
        ],
        "example": 'stats = {"attack": 50, "defense": 30, "speed": 20}\nbest = max(stats, key=stats.get)\nprint(best, stats[best])',
        "game": "The strongest dictionary stat selects the weapon and attack power used by the hero."
    },
    12: {
        "concept": "Dictionaries + Loops + Counting",
        "title": "Decode the Rune Archive",
        "intro": "The dragon stores repeated runes. Learn how dictionaries can count occurrences while a loop processes each item.",
        "learn": [
            ("Counter dictionary", "Use a dictionary to remember how many times each item appears.", 'counts = {}'),
            ("get()", "get(key, default) safely retrieves a value.", 'counts.get(r, 0)'),
            ("Update", "Add one to the existing count.", 'counts[r] = counts.get(r, 0) + 1'),
            ("Loop", "Process every rune in the list.", 'for r in rune_list:')
        ],
        "example": 'runes = ["fire", "ice", "fire", "wind"]\ncounts = {}\nfor r in runes:\n    counts[r] = counts.get(r, 0) + 1\nprint(counts)',
        "game": "The number of unique rune types determines the Dragon Breaker ability power."
    },
    13: {
        "concept": "Parameters + Default Arguments + Calculations",
        "title": "Forge a Custom Spell",
        "intro": "The forge lets you build reusable spells. Learn parameters, default arguments and calculations inside a function.",
        "learn": [
            ("Parameter", "A parameter is a named input in a function definition.", 'def forge_spell(name, power):'),
            ("Argument", "An argument is the value supplied when calling the function.", 'forge_spell("Nova", 20)'),
            ("Default", "A default value is used when an argument is omitted.", 'multiplier=2'),
            ("Calculation", "Use parameters in expressions to produce a result.", 'total = power * multiplier')
        ],
        "example": 'def forge_spell(name, power=10, multiplier=2):\n    total = power * multiplier\n    return total\n\nprint(forge_spell("Nova", 20))',
        "game": "The calculated result becomes the forged spell's power and the supplied name becomes its weapon."
    },
    14: {
        "concept": "String Methods + Slicing + Boolean Result",
        "title": "Break the Mirror",
        "intro": "The Mirror Guardian reacts to symmetrical words. Learn string methods, slicing and Boolean comparisons.",
        "learn": [
            ("lower()", "Convert text to lowercase for a consistent comparison.", 'clean = word.lower()'),
            ("Slicing", "text[::-1] creates a reversed copy of a string.", 'reverse = clean[::-1]'),
            ("Comparison", "Comparing two strings produces True or False.", 'clean == reverse'),
            ("Boolean result", "Use the result in an if statement.", 'if result:')
        ],
        "example": 'word = "level"\nclean = word.lower()\nresult = clean == clean[::-1]\nprint(result)',
        "game": "A True palindrome result activates Mirror Breaker; otherwise the hero defends."
    },
    15: {
        "concept": "Problem Solving + Lists + Sorting + Conditions",
        "title": "Conquer the Code Core",
        "intro": "The Null combines everything you have learned. Plan your algorithm, transform data, make decisions and control the final ability.",
        "learn": [
            ("Algorithm", "Break a big problem into small, ordered steps.", 'filter → sort → calculate → act'),
            ("List filtering", "Keep only values that satisfy a condition.", 'positives = [n for n in glitches if n >= 0]'),
            ("Sorting", "sort() arranges values so your program can reason about order.", 'positives.sort()'),
            ("Final decision", "Use if/else to choose the correct final strategy.", 'if positives: ... else: ...')
        ],
        "example": 'positives = [n for n in glitches if n >= 0]\npositives.sort()\nif positives:\n    power = sum(positives)\nelse:\n    power = 0\nprint(power)',
        "game": "Your complete Python strategy determines the final Code Core attack. The Null cannot be defeated by a manual button."
    }
}
