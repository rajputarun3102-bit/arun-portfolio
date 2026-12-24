from database.models import (
    User, Skill, Lesson, Quiz, Achievement, ActivityLog, AdventureZone, CHARACTER_CLASSES
)


def seed_all(db):
    """Seed the database with initial data."""

    # ==================== USERS ====================
    users = []
    demo_users = [
        ('Arun', 'arun@test.com', 'password', 'warrior'),
        ('Priya', 'priya@test.com', 'password', 'mage'),
        ('Rahul', 'rahul@test.com', 'password', 'archer'),
        ('Sneha', 'sneha@test.com', 'password', 'healer'),
        ('Vikram', 'vikram@test.com', 'password', 'rogue'),
    ]

    import random

    for uname, email, pwd, char_class in demo_users:
        cls_info = CHARACTER_CLASSES[char_class]
        lvl = random.randint(1, 3)
        stat_boost = (lvl - 1) * 2
        u = User(username=uname, email=email,
                 avatar=cls_info['avatar'],
                 character_class=char_class,
                 character_selected=True,
                 attack=cls_info['stats']['attack'] + stat_boost,
                 defense=cls_info['stats']['defense'] + stat_boost,
                 magic=cls_info['stats']['magic'] + stat_boost,
                 speed=cls_info['stats']['speed'] + (lvl - 1),
                 max_hp=cls_info['stats']['hp'] + (lvl - 1) * 10,
                 health=cls_info['stats']['hp'] + (lvl - 1) * 10,
                 xp=random.randint(50, 300), level=lvl,
                 coins=random.randint(150, 500), gems=random.randint(10, 35),
                 streak=random.randint(1, 8),
                 total_quizzes_completed=random.randint(1, 5),
                 total_lessons_completed=random.randint(2, 6))
        u.set_password(pwd)
        db.session.add(u)
        users.append(u)

    db.session.flush()

    # ==================== SKILLS ====================
    python_skill = Skill(name='Python Basics', slug='python', description='Learn Python programming from scratch',
                         icon='\U0001f40d', category='programming', difficulty='beginner', unlock_level=1, total_xp=500)
    data_skill = Skill(name='Data Science', slug='data-science', description='Explore data analysis with Pandas and NumPy',
                       icon='\U0001f525', category='data', difficulty='intermediate', unlock_level=3, total_xp=800)
    ml_skill = Skill(name='Machine Learning', slug='machine-learning', description='Learn ML algorithms with Scikit-learn',
                     icon='\U0001f916', category='ai', difficulty='advanced', unlock_level=5, total_xp=1000)
    stats_skill = Skill(name='Statistics', slug='statistics', description='Master statistical concepts for data science',
                        icon='\U0001f4ca', category='data', difficulty='intermediate', unlock_level=2, total_xp=600)
    sql_skill = Skill(name='SQL & Databases', slug='sql', description='Learn SQL for data management',
                      icon='\U0001f5c3\ufe0f', category='data', difficulty='beginner', unlock_level=1, total_xp=500)

    for s in [python_skill, data_skill, ml_skill, stats_skill, sql_skill]:
        db.session.add(s)
    db.session.flush()

    # ==================== LESSONS ====================
    python_lessons = [
        Lesson(skill_id=python_skill.id, title='Variables & Data Types', content='<h2>Variables and Data Types in Python</h2><p>Python is a dynamically typed language, meaning you don\'t need to declare variable types explicitly.</p><h3>Basic Data Types</h3><ul><li><strong>int</strong> - Integer numbers: <code>x = 42</code></li><li><strong>float</strong> - Decimal numbers: <code>pi = 3.14</code></li><li><strong>str</strong> - Strings: <code>name = "SkillVerse"</code></li><li><strong>bool</strong> - Boolean: <code>active = True</code></li></ul><h3>Example</h3><pre><code>name = "Adventurer"\nlevel = 5\nhealth = 98.5\nis_alive = True\n\nprint(type(name))  # &lt;class \'str\'&gt;</code></pre><p>Variables in Python follow snake_case naming convention.</p>', order=1, xp_reward=50),
        Lesson(skill_id=python_skill.id, title='Strings & Operations', content='<h2>Strings in Python</h2><p>Strings are sequences of characters enclosed in quotes.</p><h3>String Operations</h3><pre><code>greeting = "Hello, SkillVerse!"\n\n# Slicing\nfirst_word = greeting[:5]  # "Hello"\n\n# Methods\nupper = greeting.upper()   # "HELLO, SKILLVERSE!"\nlength = len(greeting)     # 19\n\n# f-strings (formatted strings)\nname = "Hero"\nlevel = 10\nprint(f"{name} is level {level}")</code></pre><p>Strings are immutable in Python - you cannot change them after creation.</p>', order=2, xp_reward=50),
        Lesson(skill_id=python_skill.id, title='Lists & Tuples', content='<h2>Lists and Tuples</h2><p>Collections are used to store multiple values.</p><h3>Lists (mutable)</h3><pre><code>inventory = ["sword", "shield", "potion"]\ninventory.append("bow")      # Add item\ninventory.remove("shield")   # Remove item\nfirst = inventory[0]         # "sword"</code></pre><h3>Tuples (immutable)</h3><pre><code>coordinates = (10, 20)\n# coordinates[0] = 15  # Error!</code></pre><p>Use lists when data changes, tuples when it should stay fixed.</p>', order=3, xp_reward=60),
        Lesson(skill_id=python_skill.id, title='Functions & Scope', content='<h2>Functions in Python</h2><p>Functions are reusable blocks of code.</p><pre><code>def calculate_xp(level, multiplier=1.5):\n    """Calculate XP needed for next level."""\n    base_xp = 250\n    return int(base_xp * level * multiplier)\n\n# Call the function\nxp_needed = calculate_xp(5)\nprint(f"XP needed: {xp_needed}")  # XP needed: 1875</code></pre><h3>Key Concepts</h3><ul><li><strong>Default parameters</strong> - Provide fallback values</li><li><strong>Return values</strong> - Use <code>return</code> to output results</li><li><strong>Scope</strong> - Local vs Global variables</li></ul>', order=4, xp_reward=60),
        Lesson(skill_id=python_skill.id, title='Loops & Conditionals', content='<h2>Control Flow</h2><p>Control the execution path of your programs.</p><h3>Conditionals</h3><pre><code>level = 15\nif level >= 10:\n    rank = "Gold"\nelif level >= 5:\n    rank = "Silver"\nelse:\n    rank = "Bronze"</code></pre><h3>Loops</h3><pre><code># For loop\nfor i in range(1, 6):\n    print(f"Training day {i}")\n\n# While loop\nhealth = 100\nwhile health > 0:\n    health -= 10</code></pre>', order=5, xp_reward=70),
    ]

    data_lessons = [
        Lesson(skill_id=data_skill.id, title='Intro to Pandas', content='<h2>Pandas Library</h2><p>Pandas is the most popular data manipulation library in Python.</p><pre><code>import pandas as pd\n\n# Create a DataFrame\ndata = {\n    "student": ["Arun", "Priya", "Rahul"],\n    "score": [85, 92, 78],\n    "level": [3, 5, 2]\n}\ndf = pd.DataFrame(data)\nprint(df)</code></pre><h3>Key Operations</h3><ul><li><code>df.head()</code> - First 5 rows</li><li><code>df.describe()</code> - Statistics summary</li><li><code>df["score"].mean()</code> - Average score</li></ul>', order=1, xp_reward=70),
        Lesson(skill_id=data_skill.id, title='Data Cleaning', content='<h2>Data Cleaning with Pandas</h2><p>Real-world data is messy. Learn to clean it!</p><pre><code>import pandas as pd\nimport numpy as np\n\n# Handle missing values\ndf.isnull().sum()        # Count nulls\ndf.dropna()              # Drop rows with nulls\ndf.fillna(0)             # Fill with zero\n\n# Remove duplicates\ndf.drop_duplicates()\n\n# Type conversion\ndf["date"] = pd.to_datetime(df["date"])</code></pre>', order=2, xp_reward=70),
        Lesson(skill_id=data_skill.id, title='Data Visualization', content='<h2>Visualization with Matplotlib & Plotly</h2><p>Turn data into insights with charts.</p><pre><code>import matplotlib.pyplot as plt\nimport plotly.express as px\n\n# Matplotlib\nplt.figure(figsize=(10, 6))\nplt.bar(["Python", "JS", "Java"], [85, 70, 65])\nplt.title("Language Popularity")\nplt.show()\n\n# Plotly (interactive)\nfig = px.bar(df, x="student", y="score", color="level")\nfig.show()</code></pre>', order=3, xp_reward=80),
    ]

    ml_lessons = [
        Lesson(skill_id=ml_skill.id, title='What is Machine Learning?', content='<h2>Introduction to ML</h2><p>Machine Learning is the science of making computers learn from data.</p><h3>Types of ML</h3><ul><li><strong>Supervised Learning</strong> - Labeled data (classification, regression)</li><li><strong>Unsupervised Learning</strong> - No labels (clustering)</li><li><strong>Reinforcement Learning</strong> - Learn from rewards</li></ul><pre><code>from sklearn.model_selection import train_test_split\nfrom sklearn.ensemble import RandomForestClassifier\n\nX_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2)\nmodel = RandomForestClassifier()\nmodel.fit(X_train, y_train)\naccuracy = model.score(X_test, y_test)</code></pre>', order=1, xp_reward=80),
        Lesson(skill_id=ml_skill.id, title='Linear Regression', content='<h2>Linear Regression</h2><p>Predict continuous values with the simplest ML algorithm.</p><pre><code>from sklearn.linear_model import LinearRegression\nimport numpy as np\n\n# Sample data: hours studied vs quiz score\nX = np.array([[1], [2], [3], [4], [5]])\ny = np.array([50, 55, 65, 75, 85])\n\nmodel = LinearRegression()\nmodel.fit(X, y)\n\n# Predict\nprediction = model.predict([[6]])\nprint(f"Predicted score: {prediction[0]:.1f}")  # ~91.0</code></pre>', order=2, xp_reward=80),
    ]

    stats_lessons = [
        Lesson(skill_id=stats_skill.id, title='Mean, Median, Mode', content='<h2>Measures of Central Tendency</h2><pre><code>import statistics\n\ndata = [70, 80, 85, 90, 90, 95]\n\nmean = statistics.mean(data)      # 85.0\nmedian = statistics.median(data)  # 87.5\nmode = statistics.mode(data)      # 90</code></pre><p>These help summarize the "center" of your data.</p>', order=1, xp_reward=50),
        Lesson(skill_id=stats_skill.id, title='Standard Deviation', content='<h2>Standard Deviation</h2><p>Measures how spread out the data is from the mean.</p><pre><code>import numpy as np\n\ndata = [10, 12, 14, 15, 18, 20]\nstd = np.std(data)  # 3.38\n\n# Low std = data is close to mean\n# High std = data is spread out</code></pre>', order=2, xp_reward=50),
    ]

    sql_lessons = [
        Lesson(skill_id=sql_skill.id, title='SELECT & WHERE', content='<h2>Basic SQL Queries</h2><pre><code>-- Select all students\nSELECT * FROM students;\n\n-- Filter by condition\nSELECT name, score\nFROM students\nWHERE score > 80\nORDER BY score DESC;</code></pre>', order=1, xp_reward=40),
        Lesson(skill_id=sql_skill.id, title='JOINs', content='<h2>SQL JOINs</h2><p>Combine data from multiple tables.</p><pre><code>-- Inner JOIN\nSELECT s.name, q.score\nFROM students s\nINNER JOIN quiz_results q\nON s.id = q.student_id;\n\n-- Left JOIN\nSELECT s.name, q.score\nFROM students s\nLEFT JOIN quiz_results q\nON s.id = q.student_id;</code></pre>', order=2, xp_reward=50),
        Lesson(skill_id=sql_skill.id, title='GROUP BY & Aggregation', content='<h2>Aggregation with GROUP BY</h2><pre><code>-- Average score per skill\nSELECT skill_name, AVG(score) as avg_score\nFROM quiz_results\nGROUP BY skill_name\nHAVING AVG(score) > 70;\n\n-- Count, Sum, Min, Max\nSELECT COUNT(*) as total_quizzes,\n       SUM(score) as total_score,\n       MAX(score) as best_score\nFROM quiz_results;</code></pre>', order=3, xp_reward=50),
    ]

    all_lessons = python_lessons + data_lessons + ml_lessons + stats_lessons + sql_lessons
    for lesson in all_lessons:
        db.session.add(lesson)
    db.session.flush()

    # ==================== QUIZZES ====================
    python_quiz_1 = Quiz(
        skill_id=python_skill.id,
        title='Python Basics Quiz',
        description='Test your knowledge of Python fundamentals',
        difficulty='beginner',
        xp_reward=150,
        coin_reward=30,
        questions=json.dumps([
            {
                'question': 'What is the output of type(42)?',
                'options': ['<class \'str\'>', '<class \'int\'>', '<class \'float\'>', '<class \'bool\'>'],
                'correct': 1,
                'explanation': '42 is an integer, so type() returns <class \'int\'>'
            },
            {
                'question': 'Which keyword is used to define a function in Python?',
                'options': ['function', 'func', 'def', 'define'],
                'correct': 2,
                'explanation': 'The "def" keyword is used to define functions in Python'
            },
            {
                'question': 'What is the correct way to create a list in Python?',
                'options': ['list = (1, 2, 3)', 'list = [1, 2, 3]', 'list = {1, 2, 3}', 'list = <1, 2, 3>'],
                'correct': 1,
                'explanation': 'Square brackets [] are used to create lists'
            },
            {
                'question': 'What does len() function do?',
                'options': ['Returns the length of a sequence', 'Converts to lowercase', 'Rounds a number', 'Imports a module'],
                'correct': 0,
                'explanation': 'len() returns the number of items in an object'
            },
            {
                'question': 'Which operator is used for exponentiation in Python?',
                'options': ['^', '**', 'exp', '//'],
                'correct': 1,
                'explanation': '** is the exponentiation operator (e.g., 2**3 = 8)'
            }
        ])
    )

    python_quiz_2 = Quiz(
        skill_id=python_skill.id,
        title='Python Intermediate Quiz',
        description='Challenge yourself with intermediate Python concepts',
        difficulty='intermediate',
        xp_reward=200,
        coin_reward=40,
        questions=json.dumps([
            {
                'question': 'What is a lambda function?',
                'options': ['A named function', 'An anonymous inline function', 'A class method', 'A recursive function'],
                'correct': 1,
                'explanation': 'Lambda functions are small anonymous functions defined with the lambda keyword'
            },
            {
                'question': 'What does the "self" keyword represent in a class?',
                'options': ['The class itself', 'The current instance of the class', 'A parent class', 'A global variable'],
                'correct': 1,
                'explanation': 'self refers to the current instance of the class'
            },
            {
                'question': 'What is list comprehension?',
                'options': ['Understanding lists', 'A concise way to create lists', 'A type of loop', 'A sorting algorithm'],
                'correct': 1,
                'explanation': 'List comprehension offers a concise syntax to create new lists'
            },
            {
                'question': 'Which exception is raised when dividing by zero?',
                'options': ['ValueError', 'ZeroDivisionError', 'ArithmeticError', 'RuntimeError'],
                'correct': 1,
                'explanation': 'ZeroDivisionError is raised when dividing by zero'
            },
            {
                'question': 'What is the output of bool([])?',
                'options': ['True', 'False', 'None', 'Error'],
                'correct': 1,
                'explanation': 'Empty sequences evaluate to False in Python'
            }
        ])
    )

    data_quiz = Quiz(
        skill_id=data_skill.id,
        title='Pandas & Data Science Quiz',
        description='Test your data science knowledge',
        difficulty='intermediate',
        xp_reward=200,
        coin_reward=40,
        questions=json.dumps([
            {
                'question': 'What is a pandas DataFrame?',
                'options': ['A 1D array', 'A 2D labeled data structure', 'A Python dictionary', 'A SQL table'],
                'correct': 1,
                'explanation': 'A DataFrame is a 2D labeled data structure with columns of different types'
            },
            {
                'question': 'Which method is used to handle missing values?',
                'options': ['df.fix_nulls()', 'df.fillna() or df.dropna()', 'df.clean()', 'df.remove_nulls()'],
                'correct': 1,
                'explanation': 'fillna() fills missing values and dropna() removes rows/columns with nulls'
            },
            {
                'question': 'What does df.describe() return?',
                'options': ['The data type', 'Statistical summary', 'The shape', 'Column names'],
                'correct': 1,
                'explanation': 'describe() provides statistical summary (count, mean, std, min, max, quartiles)'
            },
            {
                'question': 'Which library is best for interactive visualizations?',
                'options': ['Pandas', 'NumPy', 'Plotly', 'Requests'],
                'correct': 2,
                'explanation': 'Plotly creates interactive, web-based visualizations'
            }
        ])
    )

    ml_quiz = Quiz(
        skill_id=ml_skill.id,
        title='Machine Learning Quiz',
        description='Test your ML fundamentals',
        difficulty='advanced',
        xp_reward=250,
        coin_reward=50,
        questions=json.dumps([
            {
                'question': 'What is supervised learning?',
                'options': ['Learning without labels', 'Learning from labeled data', 'Learning from rewards', 'Unsupervised clustering'],
                'correct': 1,
                'explanation': 'Supervised learning uses labeled training data to learn the mapping function'
            },
            {
                'question': 'What is the purpose of train_test_split?',
                'options': ['To train faster', 'To evaluate model on unseen data', 'To reduce data size', 'To sort data'],
                'correct': 1,
                'explanation': 'It separates data into training and testing sets to evaluate model performance'
            },
            {
                'question': 'What is overfitting?',
                'options': ['Model performs well on all data', 'Model memorizes training data but fails on new data', 'Model is too simple', 'Model has no errors'],
                'correct': 1,
                'explanation': 'Overfitting means the model learned noise in training data and generalizes poorly'
            },
            {
                'question': 'Which metric is used for classification accuracy?',
                'options': ['Mean Squared Error', 'R-squared', 'Accuracy Score', 'Root Mean Squared Error'],
                'correct': 2,
                'explanation': 'Accuracy score measures the percentage of correct predictions'
            }
        ])
    )

    stats_quiz = Quiz(
        skill_id=stats_skill.id,
        title='Statistics Quiz',
        description='Test your statistics knowledge',
        difficulty='intermediate',
        xp_reward=150,
        coin_reward=30,
        questions=json.dumps([
            {
                'question': 'What is the mean of [2, 4, 6, 8, 10]?',
                'options': ['4', '5', '6', '8'],
                'correct': 2,
                'explanation': 'Mean = (2+4+6+8+10)/5 = 30/5 = 6'
            },
            {
                'question': 'What does standard deviation measure?',
                'options': ['Average value', 'Data spread', 'Data type', 'Correlation'],
                'correct': 1,
                'explanation': 'Standard deviation measures how spread out data points are from the mean'
            },
            {
                'question': 'Which measure is NOT affected by outliers?',
                'options': ['Mean', 'Standard Deviation', 'Median', 'Variance'],
                'correct': 2,
                'explanation': 'The median is robust to outliers because it only considers the middle value'
            }
        ])
    )

    sql_quiz = Quiz(
        skill_id=sql_skill.id,
        title='SQL Quiz',
        description='Test your SQL knowledge',
        difficulty='beginner',
        xp_reward=150,
        coin_reward=30,
        questions=json.dumps([
            {
                'question': 'Which SQL command is used to retrieve data?',
                'options': ['GET', 'FETCH', 'SELECT', 'RETRIEVE'],
                'correct': 2,
                'explanation': 'SELECT is the standard SQL command for querying data'
            },
            {
                'question': 'What does WHERE clause do?',
                'options': ['Sorts data', 'Filters rows based on condition', 'Groups data', 'Joins tables'],
                'correct': 1,
                'explanation': 'WHERE filters rows based on specified conditions'
            },
            {
                'question': 'Which JOIN returns all rows from both tables?',
                'options': ['INNER JOIN', 'LEFT JOIN', 'RIGHT JOIN', 'FULL OUTER JOIN'],
                'correct': 3,
                'explanation': 'FULL OUTER JOIN returns all rows from both tables, with NULLs where no match'
            },
            {
                'question': 'What is the purpose of GROUP BY?',
                'options': ['Sort results', 'Aggregate rows by column values', 'Filter columns', 'Delete duplicates'],
                'correct': 1,
                'explanation': 'GROUP BY groups rows sharing the same values for aggregation'
            }
        ])
    )

    for q in [python_quiz_1, python_quiz_2, data_quiz, ml_quiz, stats_quiz, sql_quiz]:
        db.session.add(q)
    db.session.flush()

    # ==================== ACHIEVEMENTS ====================
    achievements = [
        Achievement(name='First Steps', description='Complete your first lesson', icon='\U0001f463', category='beginner',
                    requirement_type='lessons', requirement_value=1, xp_reward=100, coin_reward=20),
        Achievement(name='Quiz Rookie', description='Complete your first quiz', icon='\U0001f4dd', category='beginner',
                    requirement_type='quizzes', requirement_value=1, xp_reward=100, coin_reward=20),
        Achievement(name='Quiz Master', description='Complete 10 quizzes', icon='\U0001f3af', category='intermediate',
                    requirement_type='quizzes', requirement_value=10, xp_reward=300, coin_reward=75),
        Achievement(name='Scholar', description='Complete 10 lessons', icon='\U0001f4d6', category='intermediate',
                    requirement_type='lessons', requirement_value=10, xp_reward=300, coin_reward=75),
        Achievement(name='Streak Warrior', description='Maintain a 7-day streak', icon='\U0001f525', category='dedication',
                    requirement_type='streak', requirement_value=7, xp_reward=500, coin_reward=100),
        Achievement(name='Unstoppable', description='Maintain a 30-day streak', icon='\u2694\ufe0f', category='dedication',
                    requirement_type='streak', requirement_value=30, xp_reward=1000, coin_reward=200),
        Achievement(name='Rising Star', description='Reach Level 5', icon='\u2b50', category='progression',
                    requirement_type='level', requirement_value=5, xp_reward=400, coin_reward=80),
        Achievement(name='Legend', description='Reach Level 10', icon='\U0001f451', category='progression',
                    requirement_type='level', requirement_value=10, xp_reward=800, coin_reward=150),
    ]

    for a in achievements:
        db.session.add(a)

    # ==================== ADVENTURE ZONES ====================
    zones = [
        AdventureZone(
            name='Whispering Woods',
            description='A mysterious forest guarded by the Python Serpent. Learn Python to defeat it!',
            icon='\U0001f332', zone_number=1, required_level=1,
            required_bosses=0, skill_id=python_skill.id,
            boss_name='Python Serpent', boss_hp=80,
            xp_reward=300, coin_reward=50, background_color='#1a3a2a'
        ),
        AdventureZone(
            name='Crystal Caverns',
            description='Deep caves filled with data crystals. Master SQL to navigate them!',
            icon='\U0001f48e', zone_number=2, required_level=2,
            required_bosses=1, skill_id=sql_skill.id,
            boss_name='Crystal Golem', boss_hp=120,
            xp_reward=400, coin_reward=75, background_color='#1a2a3a'
        ),
        AdventureZone(
            name='Statistical Peaks',
            description='Treacherous mountains where numbers rule. Conquer statistics to climb!',
            icon='\U0001f3d4\ufe0f', zone_number=3, required_level=3,
            required_bosses=2, skill_id=stats_skill.id,
            boss_name='Number Wyvern', boss_hp=160,
            xp_reward=500, coin_reward=100, background_color='#2a1a3a'
        ),
        AdventureZone(
            name='Data Volcano',
            description='A fiery realm of data streams. Use Pandas to survive the eruption!',
            icon='\U0001f30b', zone_number=4, required_level=4,
            required_bosses=3, skill_id=data_skill.id,
            boss_name='Data Dragon', boss_hp=200,
            xp_reward=600, coin_reward=125, background_color='#3a1a1a'
        ),
        AdventureZone(
            name='AI Citadel',
            description='The final fortress of artificial intelligence. Only the strongest survive!',
            icon='\U0001f3f0', zone_number=5, required_level=6,
            required_bosses=4, skill_id=ml_skill.id,
            boss_name='Neural Overlord', boss_hp=300,
            xp_reward=1000, coin_reward=250, background_color='#1a1a3a'
        ),
    ]

    for z in zones:
        db.session.add(z)

    db.session.commit()
    print("Database seeded successfully with demo data!")
