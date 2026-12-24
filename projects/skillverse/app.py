from flask import Flask, render_template, request, redirect, url_for, flash, jsonify, session
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from database import db
from database.models import (
    User, QuestStage, UserStageProgress, ShopItem, ActivityLog, CHARACTER_CLASSES
)
from game.code_runner import execute_code
from utils.tutorial_data import TUTORIALS
from datetime import datetime, date
from sqlalchemy import text
import json
import random
import os
import secrets

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SKILLVERSE_SECRET_KEY') or secrets.token_hex(32)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///skillverse.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'
login_manager.login_message_category = 'info'


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))


@app.before_request
def update_user_daily_status():
    """Ensure daily streak and login date are updated on daily visits."""
    if current_user.is_authenticated:
        today = date.today()
        if current_user.last_login_date != today:
            current_user.update_streak()
            db.session.commit()


# ==================== AUTHENTICATION ====================

# ==================== MENTOR DEMO (NO LOGIN REQUIRED) ====================
@app.route('/mentor-demo')
def mentor_demo():
    """Standalone presentation mode for project reviews."""
    return render_template('mentor_demo.html')

@app.route('/brand-intro')
@login_required
def brand_intro():
    """Animated SkillVerse identity screen shown after login and before the learning recommendation."""
    return render_template('brand_intro.html', user=current_user)


@app.route('/story')
@login_required
def story():
    """Cinematic opening sequence shown after login/character selection."""
    if not current_user.character_selected:
        return redirect(url_for('select_character_page'))
    if not current_user.python_onboarding_complete:
        return redirect(url_for('python_level'))
    return render_template('story.html', user=current_user)


@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('story'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        confirm = request.form.get('confirm_password', '')
        if not username or not email or not password:
            flash('All fields are required.', 'error')
            return render_template('signup.html')
        if password != confirm:
            flash('Passwords do not match.', 'error')
            return render_template('signup.html')
        if len(password) < 6:
            flash('Password must be at least 6 characters.', 'error')
            return render_template('signup.html')
        if User.query.filter_by(username=username).first():
            flash('Hero name already taken. Choose another!', 'error')
            return render_template('signup.html')
        if User.query.filter_by(email=email).first():
            flash('Email already registered.', 'error')
            return render_template('signup.html')

        user = User(username=username, email=email, character_selected=False, python_skill_level=None, python_onboarding_complete=False)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        # Keep signup and login as separate steps so users always see the login screen after registration.
        flash('Account created successfully. Please log in to choose your hero and begin!', 'success')
        return redirect(url_for('login'))
    return render_template('signup.html')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('adventure'))
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            login_user(user)
            user.update_streak()
            db.session.commit()
            flash(f'Welcome back, {user.username}!', 'success')
            if not user.character_selected:
                return redirect(url_for('select_character_page'))
            return redirect(url_for('story'))
        else:
            flash('Invalid hero name or password.', 'error')
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('login'))


# ==================== CHARACTER SELECTION ====================

@app.route('/select-character', methods=['GET'])
@login_required
def select_character_page():
    return render_template('character_select.html', classes=CHARACTER_CLASSES, user=current_user)


@app.route('/select-character', methods=['POST'])
@login_required
def select_character():
    character_class = request.form.get('character_class', '')
    if character_class not in CHARACTER_CLASSES:
        flash('Invalid character class selected!', 'error')
        return redirect(url_for('select_character_page'))

    cls = CHARACTER_CLASSES[character_class]
    current_user.character_class = character_class
    current_user.character_selected = True
    current_user.avatar = cls['avatar']
    current_user.attack = cls['stats']['attack']
    current_user.defense = cls['stats']['defense']
    current_user.magic = cls['stats']['magic']
    current_user.speed = cls['stats']['speed']
    current_user.max_hp = cls['stats']['hp']
    current_user.health = cls['stats']['hp']
    current_user.potions = max(current_user.potions, 2)

    # Starting bonus
    current_user.add_xp(100)
    activity = ActivityLog(
        user_id=current_user.id,
        action=f'Began journey as a {cls["name"]} ({cls["title"]})!',
        icon=cls['icon'],
        xp_earned=100
    )
    db.session.add(activity)
    db.session.commit()

    flash(f'Hail, {cls["name"]}! SkillVerse will now prepare your learning recommendation.', 'success')
    return redirect(url_for('brand_intro'))


# ==================== ADVENTURE MAP / DASHBOARD ====================

@app.route('/')
def index():
    return redirect(url_for('adventure' if current_user.is_authenticated else 'login'))

# ==================== AI MENTOR / PRACTICE / SKILL LEVEL ====================

PYTHON_TOPICS = [
    ('variables', 'Variables & Output', 1),
    ('strings', 'Strings & Text', 2),
    ('data-types', 'Data Types', 3),
    ('conditions', 'if / elif / else', 4),
    ('boolean', 'Boolean Logic', 5),
    ('loops', 'for / range Loops', 7),
    ('lists', 'Lists & Indexing', 8),
    ('while', 'while Loops', 9),
    ('dictionaries', 'Dictionaries', 11),
    ('functions', 'Functions & Parameters', 13),
    ('debugging', 'Errors & Debugging', 14),
    ('problem-solving', 'Problem Solving', 15),
]

YOUTUBE_RESOURCES = {
    'beginner': {
        'title': 'Learn Python - Full Course for Beginners',
        'channel': 'freeCodeCamp.org',
        'video_id': 'rfscVS0vtbw',
        'url': 'https://www.youtube.com/watch?v=rfscVS0vtbw',
        'channel_url': 'https://www.youtube.com/@freecodecamp',
        'description': 'A full beginner-friendly Python course covering variables, strings, lists, functions, conditions, loops, dictionaries, classes and more.'
    },
    'hindi': {
        'title': 'Introduction to Programming & Python | Python Tutorial - Day #1',
        'channel': 'CodeWithHarry',
        'video_id': '7wnove7K-ZQ',
        'url': 'https://www.youtube.com/watch?v=7wnove7K-ZQ',
        'channel_url': 'https://www.youtube.com/@CodeWithHarry',
        'description': 'A Hindi beginner lesson that starts Python from the ground up.'
    }
}

TOPIC_STARTS = {
    'variables': 906, 'strings': 1627, 'data-types': 2298, 'conditions': 6006,
    'loops': 9164, 'lists': 378, 'while': 8413, 'dictionaries': 8053,
    'functions': 5055, 'debugging': 10818
}

@app.route('/python-level', methods=['GET', 'POST'])
@login_required
def python_level():
    valid = {'beginner', 'medium', 'pro', 'ultra_pro'}
    if request.method == 'POST':
        data = request.get_json() if request.is_json else request.form
        level = (data.get('level') or '').strip().lower()
        if level not in valid:
            return jsonify({'success': False, 'error': 'Choose Beginner, Medium, Pro, or Ultra Pro.'}), 400
        current_user.python_skill_level = level
        current_user.python_onboarding_complete = True
        db.session.commit()
        choice = (data.get('choice') or '').strip().lower()
        topic = (data.get('topic') or '').strip().lower()
        if choice in {'tutorial', 'start_tutorial'}:
            first_stage = QuestStage.query.order_by(QuestStage.stage_number).first()
            return jsonify({'success': True, 'level': level, 'redirect': url_for('stage_tutorial', stage_id=first_stage.id if first_stage else 1)}) if request.is_json else redirect(url_for('stage_tutorial', stage_id=first_stage.id if first_stage else 1))
        if choice == 'topic' and topic in {x[0] for x in PYTHON_TOPICS}:
            return jsonify({'success': True, 'level': level, 'redirect': url_for('python_topic', topic=topic)}) if request.is_json else redirect(url_for('python_topic', topic=topic))
        if choice in {'arena', 'max_arena'}:
            first_stage = QuestStage.query.order_by(QuestStage.stage_number).first()
            return jsonify({'success': True, 'level': level, 'redirect': url_for('battle_arena', stage_id=first_stage.id, direct=1)}) if request.is_json else redirect(url_for('battle_arena', stage_id=first_stage.id, direct=1))
        return jsonify({'success': True, 'level': level, 'redirect': url_for('ai_mentor')}) if request.is_json else redirect(url_for('ai_mentor'))
    # Existing users keep their current experience; brand-new users get the onboarding gate.
    return render_template('python_level.html', current_level=current_user.python_skill_level or '', onboarding_complete=bool(current_user.python_onboarding_complete))

@app.route('/python-topic/<topic>')
@login_required
def python_topic(topic):
    item = next((x for x in PYTHON_TOPICS if x[0] == topic), None)
    if not item:
        flash('Python topic not found.', 'error')
        return redirect(url_for('python_level'))
    _, title, stage_number = item
    tutorial = TUTORIALS.get(stage_number, TUTORIALS[1])
    return render_template('topic_learning.html', topic_key=topic, topic_title=title, tutorial=tutorial, skill_level=current_user.python_skill_level or 'beginner')

@app.route('/ai-mentor')
@login_required
def ai_mentor():
    return render_template('ai_mentor.html', skill_level=current_user.python_skill_level or 'beginner')

@app.route('/api/ai-mentor', methods=['POST'])
@login_required
def ai_mentor_chat():
    data = request.get_json() or {}
    message = (data.get('message') or '').strip()
    if not message:
        return jsonify({'success': False, 'error': 'Ask ARIKA a Python question.'}), 400
    q = message.lower()
    level = current_user.python_skill_level or 'beginner'
    topic_key = 'variables'
    if any(k in q for k in ['youtube', 'video', 'tutorial', 'learn from', 'channel']):
        topic_key = next((k for k in TOPIC_STARTS if k in q), 'variables')
    else:
        for k, keys in {
            'variables':['variable','value'], 'strings':['string','text','f-string'], 'conditions':['if','elif','else','condition'],
            'loops':['loop','for','range'], 'while':['while'], 'functions':['function','def','return','parameter'],
            'lists':['list','index','slice'], 'dictionaries':['dictionary','dict','key value'], 'debugging':['error','debug','syntax','exception'],
            'data-types':['data type','integer','float','boolean','type conversion']
        }.items():
            if any(x in q for x in keys): topic_key=k; break
    answers = {
        'variables': ('Variables store a value under a name.', 'Example: health = 100. The name is health and the value is 100.', 'Change 100 to 40 and print health to see the new value.'),
        'strings': ('Strings are text values written inside quotes.', 'Example: name = "SkillVerse"', 'Try changing the text and printing it.'),
        'conditions': ('Conditions let Python choose what happens next.', 'Example: if health < 50: print("heal")', 'Try changing the health value and predict which branch runs.'),
        'loops': ('A loop repeats instructions.', 'Example: for i in range(5): print(i)', 'Change range(5) to range(10) and observe the output.'),
        'while': ('A while loop repeats while a condition is true.', 'Example: while hp > 0: hp -= 10', 'Always change the loop state so the loop can finish.'),
        'functions': ('A function packages reusable instructions.', 'Example: def add(a, b): return a + b', 'Change the arguments and see how the returned value changes.'),
        'lists': ('A list stores multiple ordered values.', 'Example: items = ["sword", "shield"]', 'Try append(), indexing, and slicing in the Practice Lab.'),
        'dictionaries': ('A dictionary stores key/value pairs.', 'Example: stats = {"attack": 50, "speed": 30}', 'Change one value and read it using its key.'),
        'debugging': ('Debugging means finding and fixing why code does not behave as intended.', 'Start with the first error line, then check spelling, brackets and indentation.', 'Paste a short error here and ARIKA will break it into steps.'),
        'data-types': ('Python has common types such as str, int, float and bool.', 'Example: age = 20, price = 5.5, active = True', 'Ask ARIKA what happens when two different types are combined.')
    }
    chosen = answers.get(topic_key, answers['variables'])
    video = dict(YOUTUBE_RESOURCES['hindi' if any(x in q for x in ['hindi','hindi me','हिंदी']) else 'beginner'])
    start = TOPIC_STARTS.get(topic_key, 0)
    video['embed_url'] = f"https://www.youtube.com/embed/{video['video_id']}?rel=0&modestbranding=1&autoplay=1&mute=1" + (f"&start={start}" if start else '')
    video['topic'] = topic_key
    mode = level.replace('_',' ').upper()
    return jsonify({
        'success': True,
        'reply': f'ARIKA · {mode} MODE — {chosen[0]}',
        'explanation': chosen[1],
        'next_step': chosen[2],
        'topic': topic_key,
        'learn_options': ['Step-by-step explanation', 'YouTube tutorial', 'Separate practice problem', 'Enter the arena'],
        'youtube': video
    })

@app.route('/practice-lab')
@login_required
def practice_lab():
    level=current_user.python_skill_level or 'beginner'
    bank={
      'beginner':[('Variables','Create a variable called name and print it.',"name = 'Arun'\\nprint(name)"),('Rectangle Area','Store length and width and print the area.',"length = 10\\nwidth = 5\\nprint(length * width)")],
      'medium':[('Even or Odd','Use if/else to check a number.',"n = 17\\n# write your condition"),('Loop Sum','Use a loop to sum 1 to 10.',"total = 0\\n# write your loop\\nprint(total)")],
      'pro':[('Word Counter','Write a function that counts words.',"def word_count(text):\\n    # write logic\\n    pass"),('List Filter','Keep only values greater than 10.',"numbers = [4,12,7,25,3,18]\\n# write solution")],
      'ultra_pro':[('Frequency Map','Return a frequency dictionary for a list.',"def frequency(items):\\n    # advanced solution\\n    pass"),('Safe Parser','Convert numeric strings and handle invalid values.',"def parse_number(value):\\n    # handle errors\\n    pass")]
    }
    return render_template('practice_lab.html', level=level, problems=bank[level])


@app.route('/adventure')
@login_required
def adventure():
    if not current_user.character_selected:
        return redirect(url_for('select_character_page'))
    if not current_user.python_onboarding_complete:
        return redirect(url_for('python_level'))

    all_stages = QuestStage.query.order_by(QuestStage.chapter_id, QuestStage.stage_number).all()
    user_progress = {p.stage_id: p for p in UserStageProgress.query.filter_by(user_id=current_user.id).all()}
    chapters = {}
    completed_stage_ids = {p.stage_id for p in user_progress.values() if p.completed}
    completed_stage_numbers = {s.stage_number for s in all_stages if s.id in completed_stage_ids}
    for stage in all_stages:
        cid = stage.chapter_id
        if cid not in chapters:
            chapters[cid] = {'id': cid, 'name': stage.chapter_name, 'icon': stage.chapter_icon, 'stages': []}
        unlocked = (stage.stage_number == 1) or ((stage.stage_number - 1) in completed_stage_numbers)
        prog = user_progress.get(stage.id)
        chapters[cid]['stages'].append({'stage': stage, 'unlocked': unlocked, 'completed': prog.completed if prog else False, 'stars': prog.stars if prog else 0})
    for ch in chapters.values():
        ch['all_completed'] = bool(ch['stages']) and all(x['completed'] for x in ch['stages'])
        ch['any_unlocked'] = any(x['unlocked'] for x in ch['stages'])
    recent_activities = ActivityLog.query.filter_by(user_id=current_user.id).order_by(ActivityLog.created_at.desc()).limit(8).all()
    featured_stage = None
    for ch in chapters.values():
        for item in ch['stages']:
            if item['unlocked'] and not item['completed']:
                featured_stage = item['stage']; break
        if featured_stage: break
    # The demo account remains replayable, but new users never inherit cleared stages.
    if not featured_stage and current_user.username.lower() == 'arun' and all_stages:
        featured_stage = all_stages[0]
    return render_template('adventure.html', chapters=list(chapters.values()), user=current_user, recent_activities=recent_activities, total_stages=len(all_stages), cleared_count=len(completed_stage_ids), featured_stage=featured_stage)


# ==================== PYTHON TUTORIAL GATE ====================
@app.route('/tutorial/<int:stage_id>')
@login_required
def stage_tutorial(stage_id):
    """Python fundamentals briefing shown before every battlefield."""
    if not current_user.character_selected:
        return redirect(url_for('select_character_page'))

    stage = db.session.get(QuestStage, stage_id)
    if not stage:
        flash('Encounter not found.', 'error')
        return redirect(url_for('adventure'))

    # Tutorials are a gate, not a replacement for the real battle.
    completed_stages = UserStageProgress.query.filter_by(
        user_id=current_user.id, completed=True
    ).all()
    completed_stage_numbers = {
        s.stage_number for s in QuestStage.query.filter(
            QuestStage.id.in_([p.stage_id for p in completed_stages])
        ).all()
    } if completed_stages else set()

    unlocked = (stage.stage_number == 1) or ((stage.stage_number - 1) in completed_stage_numbers)
    if not unlocked:
        flash(f'Complete Stage {stage.stage_number - 1} before entering this tutorial.', 'error')
        return redirect(url_for('adventure'))

    tutorial = TUTORIALS.get(stage.stage_number, TUTORIALS[1])
    next_stage = QuestStage.query.filter(
        QuestStage.stage_number > stage.stage_number
    ).order_by(QuestStage.stage_number).first()

    return render_template(
        'python_tutorial.html',
        stage=stage,
        tutorial=tutorial,
        next_stage=next_stage,
        user=current_user
    )


# ==================== INTERACTIVE PYTHON TUTORIAL CHAMBER ====================

@app.route('/api/tutorial-run/<int:stage_id>', methods=['POST'])
@login_required
def tutorial_run(stage_id):
    """Run beginner Python safely inside the Tutorial Chamber.

    Tutorial execution is intentionally separate from battle completion:
    learners can experiment, make errors, inspect output, and see game actions
    without spending HP, XP, coins, or clearing a battlefield.
    """
    stage = db.session.get(QuestStage, stage_id)
    if not stage:
        return jsonify({'success': False, 'error': 'Tutorial stage not found.'}), 404

    if not current_user.character_selected:
        return jsonify({'success': False, 'error': 'Choose a hero first.'}), 403

    data = request.get_json() or {}
    code = (data.get('code') or '').strip()
    if not code:
        return jsonify({'success': False, 'error': 'Write some Python code first.'}), 400

    # Tutorial code is executed with the same restricted SkillVerse runtime as battles,
    # but a learner is NOT required to produce a game action just to practice Python.
    result = execute_code(code, 'pass', timeout_seconds=3, require_actions=False)

    return jsonify({
        'success': bool(result.get('success')),
        'stdout': result.get('stdout', ''),
        'stderr': result.get('stderr', ''),
        'actions': result.get('actions', []),
        'timed_out': result.get('timed_out', False),
        'stage': stage.stage_number,
        'monster': stage.monster_name
    })


# ==================== BATTLE ARENA ====================

@app.route('/battle/<int:stage_id>')
@login_required
def battle_arena(stage_id):
    if not current_user.character_selected:
        return redirect(url_for('select_character_page'))

    stage = db.session.get(QuestStage, stage_id)
    if not stage:
        flash('Encounter not found.', 'error')
        return redirect(url_for('adventure'))

    # Beginners are guided through the tutorial gate. Medium/Pro/Ultra Pro can
    # intentionally choose the arena during onboarding and skip the review screen.
    direct_arena = request.args.get('direct') == '1' and (current_user.python_skill_level or 'beginner') in {'medium','pro','ultra_pro'}
    if request.args.get('tutorial') != 'complete' and not direct_arena:
        return redirect(url_for('stage_tutorial', stage_id=stage.id))

    # Check unlock condition
    completed_stages = UserStageProgress.query.filter_by(user_id=current_user.id, completed=True).all()
    completed_stage_ids = {p.stage_id for p in completed_stages}
    completed_stage_numbers = {
        s.stage_number for s in QuestStage.query.filter(QuestStage.id.in_(completed_stage_ids)).all()
    } if completed_stage_ids else set()
    unlocked = (stage.stage_number == 1) or ((stage.stage_number - 1) in completed_stage_numbers)
    if not unlocked:
        flash(f'You must clear Stage {stage.stage_number - 1} before entering this encounter!', 'error')
        return redirect(url_for('adventure'))

    progress = UserStageProgress.query.filter_by(user_id=current_user.id, stage_id=stage.id).first()
    initial_code = progress.best_code if (progress and progress.best_code) else stage.starter_code

    return render_template(
        'battle.html',
        stage=stage,
        user=current_user,
        initial_code=initial_code,
        progress=progress,
        hints=stage.get_hints()
    )


@app.route('/api/cast-spell/<int:stage_id>', methods=['POST'])
@login_required
def cast_spell(stage_id):
    stage = db.session.get(QuestStage, stage_id)
    if not stage:
        return jsonify({'success': False, 'error': 'Quest stage not found.'}), 404

    # Verify stage is unlocked
    completed_stages = UserStageProgress.query.filter_by(user_id=current_user.id, completed=True).all()
    completed_stage_ids = {p.stage_id for p in completed_stages}
    completed_stage_numbers = {
        s.stage_number for s in QuestStage.query.filter(QuestStage.id.in_(completed_stage_ids)).all()
    } if completed_stage_ids else set()
    unlocked = (stage.stage_number == 1) or ((stage.stage_number - 1) in completed_stage_numbers)
    if not unlocked:
        return jsonify({'success': False, 'error': f'Stage {stage.stage_number} is locked! Clear Stage {stage.stage_number - 1} first.'}), 403

    data = request.get_json() or {}
    user_code = data.get('code', '').strip()

    if not user_code:
        return jsonify({'success': False, 'error': 'Your spellbook is empty! Write some Python code to cast a spell.'}), 400

    # Execute code in sandbox
    result = execute_code(user_code, stage.test_code, timeout_seconds=3)

    if result['success']:
        # Python-controlled gameplay: a stage is only a victory when the submitted
        # Python actually produced one or more combat/game actions.
        actions = result.get('actions') or []
        combat_damage = sum(int(a.get('damage', 0) or 0) for a in actions
                            if a.get('type') in ('attack', 'ability'))
        if combat_damage <= 0:
            return jsonify({
                'success': False,
                'error': 'Your Python passed the logic tests, but it did not control the battle. Use a hero.attack(...) or hero.use_ability(...) command to make your code affect the monster.',
                'stdout': result.get('stdout', ''),
                'actions': actions,
                'hero_hp': current_user.health,
                'hero_max_hp': current_user.max_hp,
                'monster_damage': max(5, stage.monster_attack - current_user.defense // 3),
                'timed_out': False,
                'gameplay_required': True
            }), 400

        # Damage is derived from the player's Python actions, not a fixed button reward.
        is_crit = (current_user.character_class == 'bug_hunter' and random.random() < 0.25) or (random.random() < current_user.speed / 100.0)
        damage_dealt = min(stage.monster_hp, int(combat_damage * (2.0 if is_crit else 1.0)))

        # Reward calculations
        xp_earned = int(stage.xp_reward * current_user.get_xp_multiplier())
        coins_earned = int(stage.coin_reward * current_user.get_coin_multiplier())

        # Class perk: Data Alchemist heals +15 HP on each success
        healed_amount = 0
        if current_user.character_class == 'data_alchemist':
            old_hp = current_user.health
            current_user.heal(15)
            healed_amount = current_user.health - old_hp

        # Update stage progress
        prog = UserStageProgress.query.filter_by(user_id=current_user.id, stage_id=stage.id).first()
        is_first_clear = False
        if not prog:
            is_first_clear = True
            prog = UserStageProgress(
                user_id=current_user.id,
                stage_id=stage.id,
                completed=True,
                best_code=user_code,
                attempts=1
            )
            db.session.add(prog)
        else:
            if not prog.completed:
                is_first_clear = True
            prog.completed = True
            prog.best_code = user_code
            prog.attempts += 1

        # Calculate stars based on hero HP remaining (never decrease on replay)
        hp_ratio = current_user.health / current_user.max_hp
        earned_stars = 3 if hp_ratio >= 0.75 else (2 if hp_ratio >= 0.4 else 1)
        prog.stars = max(prog.stars or 0, earned_stars)

        # Update user stats
        leveled_up = current_user.add_xp(xp_earned)
        current_user.coins += coins_earned
        current_user.total_damage_dealt += damage_dealt
        if is_first_clear:
            current_user.stages_cleared += 1
            if stage.is_boss:
                current_user.bosses_defeated += 1

        action_text = f'Cast Python spell and defeated {stage.monster_name} in {stage.title}!'
        if is_crit:
            action_text += ' (💥 Critical Hit!)'
        activity = ActivityLog(
            user_id=current_user.id,
            action=action_text,
            icon='✨',
            xp_earned=xp_earned
        )
        db.session.add(activity)
        db.session.commit()

        next_stage = QuestStage.query.filter(
            QuestStage.stage_number > stage.stage_number
        ).order_by(QuestStage.stage_number).first()

        return jsonify({
            'success': True,
            'message': f'🎉 Python executed {len(actions)} game action(s) and dealt {damage_dealt} damage to {stage.monster_name}!',
            'stdout': result['stdout'],
            'actions': actions,
            'damage_dealt': damage_dealt,
            'is_crit': is_crit,
            'monster_defeated': True,
            'xp_earned': xp_earned,
            'coins_earned': coins_earned,
            'hero_hp': current_user.health,
            'hero_max_hp': current_user.max_hp,
            'hero_level': current_user.level,
            'leveled_up': leveled_up,
            'healed_amount': healed_amount,
            'stars': prog.stars,
            'next_stage_id': next_stage.id if next_stage else None
        })

    else:
        # Spell failed / threw an error! Monster strikes back!
        raw_enemy_dmg = max(5, stage.monster_attack - current_user.defense // 3)
        if current_user.character_class == 'cyber_knight':
            raw_enemy_dmg = max(3, raw_enemy_dmg - 4)  # Cyber Knight armor absorbs damage

        current_user.take_damage(raw_enemy_dmg)
        knocked_out = False
        if current_user.health == 0:
            current_user.health = 15  # Auto-revive
            knocked_out = True

        db.session.commit()

        return jsonify({
            'success': False,
            'error': result['stderr'],
            'stdout': result['stdout'],
            'actions': result.get('actions', []),
            'monster_damage': raw_enemy_dmg,
            'hero_hp': current_user.health,
            'hero_max_hp': current_user.max_hp,
            'knocked_out': knocked_out,
            'timed_out': result.get('timed_out', False)
        })


# ==================== POTION QUICK USE ====================

@app.route('/api/use-potion', methods=['POST'])
@login_required
def use_potion():
    if current_user.potions <= 0:
        return jsonify({'success': False, 'message': 'You have no Health Potions left! Visit the Shop to buy more.'}), 400
    if current_user.health >= current_user.max_hp:
        return jsonify({'success': False, 'message': 'Your health is already at maximum!'}), 400

    old_hp = current_user.health
    current_user.use_potion()
    healed = current_user.health - old_hp
    db.session.commit()

    return jsonify({
        'success': True,
        'message': f'🧪 Drank Health Potion! Restored +{healed} HP.',
        'hero_hp': current_user.health,
        'hero_max_hp': current_user.max_hp,
        'potions': current_user.potions
    })


# ==================== SHOP ====================

@app.route('/shop')
@login_required
def shop():
    items = ShopItem.query.all()
    return render_template('shop.html', items=items, user=current_user)


@app.route('/shop/buy/<int:item_id>', methods=['POST'])
@login_required
def buy_shop_item(item_id):
    item = db.session.get(ShopItem, item_id)
    if not item:
        flash('Item not found.', 'error')
        return redirect(url_for('shop'))

    # Balance check
    if item.currency == 'coins':
        if current_user.coins < item.price:
            flash(f"Not enough coins! You have {current_user.coins} coins, need {item.price}.", 'error')
            return redirect(url_for('shop'))
        current_user.coins -= item.price
    elif item.currency == 'gems':
        if current_user.gems < item.price:
            flash(f"Not enough gems! You have {current_user.gems} gems, need {item.price}.", 'error')
            return redirect(url_for('shop'))
        current_user.gems -= item.price

    # Apply item effect
    effect_msg = ''
    if 'hp:+50' in item.stat_bonus:
        current_user.potions += 1
        effect_msg = 'Added +1 Health Potion to your belt!'
    elif 'hp:+100' in item.stat_bonus:
        current_user.heal(100)
        effect_msg = f'Fully rejuvenated! (HP: {current_user.health}/{current_user.max_hp})'
    elif 'xp:+250' in item.stat_bonus:
        current_user.add_xp(250)
        effect_msg = 'Absorbed ancient wisdom: +250 XP gained!'
    elif 'attack:+5' in item.stat_bonus:
        current_user.attack += 5
        effect_msg = f'Equipped Mithril Blade: Attack is now {current_user.attack}!'
    elif 'defense:+5' in item.stat_bonus:
        current_user.defense += 5
        effect_msg = f'Equipped Aegis Shield: Defense is now {current_user.defense}!'
    elif 'speed:+3' in item.stat_bonus:
        current_user.speed += 3
        effect_msg = f'Laced Hermes Swift Boots: Speed is now {current_user.speed}!'
    elif 'magic:+6' in item.stat_bonus:
        current_user.magic += 6
        effect_msg = f'Studied Archmage Tome: Magic is now {current_user.magic}!'
    elif 'avatar:👑' in item.stat_bonus:
        current_user.avatar = '👑'
        current_user.health = current_user.max_hp
        effect_msg = 'Crowned with the Phoenix Avatar and fully healed!'

    activity = ActivityLog(
        user_id=current_user.id,
        action=f'Bought {item.name} from the Town Shop',
        icon=item.icon,
        xp_earned=0
    )
    db.session.add(activity)
    db.session.commit()

    flash(f'🎉 Purchase complete! {effect_msg}', 'success')
    return redirect(url_for('shop'))


# ==================== LEADERBOARD ====================

@app.route('/leaderboard')
@login_required
def leaderboard():
    users = User.query.all()
    ranked = []
    for u in users:
        ranked.append({
            'user': u,
            'total_xp': u.total_xp,
            'stages_cleared': u.stages_cleared,
            'is_current': u.id == current_user.id
        })
    ranked.sort(key=lambda x: (x['stages_cleared'], x['total_xp']), reverse=True)
    return render_template('leaderboard.html', ranked=ranked, user=current_user)


def ensure_arun_demo_progress():
    """Keep the Arun demo account ready for mentor presentations."""
    arun = User.query.filter_by(username='Arun').first()
    if not arun:
        return

    arun.character_selected = True
    stages = QuestStage.query.order_by(QuestStage.stage_number).all()
    for stage in stages:
        prog = UserStageProgress.query.filter_by(
            user_id=arun.id, stage_id=stage.id
        ).first()
        if not prog:
            prog = UserStageProgress(
                user_id=arun.id,
                stage_id=stage.id,
                completed=True,
                stars=3,
                best_code=stage.solution_code or stage.starter_code,
                attempts=1
            )
            db.session.add(prog)
        else:
            prog.completed = True
            prog.stars = max(prog.stars or 0, 3)
            if not prog.best_code:
                prog.best_code = stage.solution_code or stage.starter_code

    arun.stages_cleared = len(stages)
    arun.bosses_defeated = sum(1 for s in stages if s.is_boss)
    arun.health = arun.max_hp
    arun.potions = max(arun.potions or 0, 3)
    # Give the demo account enough XP to visibly represent an advanced player.
    arun.level = max(arun.level or 1, 10)
    db.session.commit()


# ==================== INIT ====================


def add_column_if_missing(table, column, definition):
    try:
        rows = db.session.execute(text(f"PRAGMA table_info({table})")).fetchall()
        existing = {r[1] for r in rows}
        if column not in existing:
            db.session.execute(text(f"ALTER TABLE {table} ADD COLUMN {column} {definition}"))
            db.session.commit()
            return True
        return False
    except Exception:
        db.session.rollback()
        return False

with app.app_context():
    db.create_all()
    added_skill = add_column_if_missing('users', 'python_skill_level', "VARCHAR(20) DEFAULT 'beginner'")
    added_onboarding = add_column_if_missing('users', 'python_onboarding_complete', "BOOLEAN DEFAULT 0")
    # Existing accounts are treated as already onboarded; new signups explicitly start at False.
    if added_onboarding:
        db.session.execute(text("UPDATE users SET python_onboarding_complete = 1"))
        db.session.commit()
    if QuestStage.query.count() == 0:
        from utils.adventure_data import seed_quest_stages
        seed_quest_stages(db)

    # Upgrade existing installations so Python commands become real 3D gameplay actions.
    from utils.gameplay_upgrade import apply_gameplay_upgrade
    apply_gameplay_upgrade(db, QuestStage)
    ensure_arun_demo_progress()


if __name__ == '__main__':
    app.run(host="127.0.0.1", debug=False)
