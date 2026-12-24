from database import db
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import UserMixin
from datetime import datetime, date, timezone
import json

# RPG Hero Classes
CHARACTER_CLASSES = {
    'pymancer': {
        'name': 'PyMancer',
        'title': 'Mage of Syntax',
        'icon': '🔮',
        'avatar': '🧙‍♂️',
        'description': 'Harnesses raw Python knowledge to unleash devastating spells. High magic power and accelerated XP gains.',
        'color': '#a855f7',
        'stats': {'attack': 10, 'defense': 8, 'magic': 20, 'speed': 10, 'hp': 100},
        'ability': 'Arcane Insight',
        'ability_desc': '+25% bonus XP on all solved coding quests',
        'bonus_xp': 1.25,
        'bonus_coins': 1.0,
    },
    'cyber_knight': {
        'name': 'Cyber Knight',
        'title': 'Iron Indentation Warrior',
        'icon': '🛡️',
        'avatar': '⚔️',
        'description': 'A fortress of sturdy logic who shrugs off bug attacks. Massive armor and superior starting health.',
        'color': '#ef4444',
        'stats': {'attack': 18, 'defense': 16, 'magic': 6, 'speed': 8, 'hp': 140},
        'ability': 'Iron Frame',
        'ability_desc': '+40 starting Max HP and reduces damage taken from bug counterattacks',
        'bonus_xp': 1.0,
        'bonus_coins': 1.0,
    },
    'syntax_ranger': {
        'name': 'Syntax Ranger',
        'title': 'Precision Indexer',
        'icon': '🏹',
        'avatar': '🧝',
        'description': 'Swift and razor-sharp. Hunts down glitches from afar with lethal precision and hoards rare treasure.',
        'color': '#22c55e',
        'stats': {'attack': 15, 'defense': 10, 'magic': 10, 'speed': 18, 'hp': 110},
        'ability': 'Eagle Eye',
        'ability_desc': '+40% bonus gold coins on all solved coding quests',
        'bonus_xp': 1.0,
        'bonus_coins': 1.4,
    },
    'bug_hunter': {
        'name': 'Bug Hunter',
        'title': 'Shadow Exception Catcher',
        'icon': '🗡️',
        'avatar': '🥷',
        'description': 'Dwells in runtime shadows. Strikes with deadly critical precision and easily exploits monster weaknesses.',
        'color': '#64748b',
        'stats': {'attack': 16, 'defense': 8, 'magic': 8, 'speed': 16, 'hp': 105},
        'ability': 'Critical Debug',
        'ability_desc': '25% chance to score a Critical Hit (Double Damage) on any spell',
        'bonus_xp': 1.0,
        'bonus_coins': 1.15,
    },
    'data_alchemist': {
        'name': 'Data Alchemist',
        'title': 'Sage of Clean Code',
        'icon': '🧪',
        'avatar': '🧚',
        'description': 'Synthesizes clean, elegant code. Purifies runtime corruptions and automatically recovers health.',
        'color': '#f59e0b',
        'stats': {'attack': 10, 'defense': 14, 'magic': 16, 'speed': 10, 'hp': 120},
        'ability': 'Refactor & Heal',
        'ability_desc': 'Automatically heals +15 HP whenever a quest is solved',
        'bonus_xp': 1.1,
        'bonus_coins': 1.1,
    }
}


class User(UserMixin, db.Model):
    """User and RPG Adventurer profile."""
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    avatar = db.Column(db.String(10), default='🧙‍♂️')
    character_class = db.Column(db.String(30), default='pymancer')
    python_skill_level = db.Column(db.String(20), default='beginner', nullable=True)
    python_onboarding_complete = db.Column(db.Boolean, default=False)
    character_selected = db.Column(db.Boolean, default=False)

    # RPG Stats
    attack = db.Column(db.Integer, default=12)
    defense = db.Column(db.Integer, default=10)
    magic = db.Column(db.Integer, default=15)
    speed = db.Column(db.Integer, default=10)
    max_hp = db.Column(db.Integer, default=100)
    health = db.Column(db.Integer, default=100)
    potions = db.Column(db.Integer, default=2)

    # Progression & Economy
    xp = db.Column(db.Integer, default=0)
    level = db.Column(db.Integer, default=1)
    coins = db.Column(db.Integer, default=150)
    gems = db.Column(db.Integer, default=15)
    streak = db.Column(db.Integer, default=1)
    last_login_date = db.Column(db.Date, nullable=True)

    # Quest Progress
    stages_cleared = db.Column(db.Integer, default=0)
    bosses_defeated = db.Column(db.Integer, default=0)
    total_damage_dealt = db.Column(db.Integer, default=0)

    # Timestamp
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))

    # Relationships
    stage_progress = db.relationship('UserStageProgress', backref='user', lazy=True)
    activity_log = db.relationship('ActivityLog', backref='user', lazy=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def get_class_info(self):
        return CHARACTER_CLASSES.get(self.character_class, CHARACTER_CLASSES['pymancer'])

    def get_xp_multiplier(self):
        return self.get_class_info().get('bonus_xp', 1.0)

    def get_coin_multiplier(self):
        return self.get_class_info().get('bonus_coins', 1.0)

    @property
    def total_xp(self):
        return sum(User.xp_for_level(i) for i in range(1, self.level)) + self.xp

    def add_xp(self, amount):
        self.xp += amount
        xp_needed = self.xp_for_level(self.level)
        leveled_up = False
        while self.xp >= xp_needed:
            self.xp -= xp_needed
            self.level += 1
            self.attack += 3
            self.defense += 2
            self.magic += 3
            self.speed += 1
            self.max_hp += 15
            self.health = self.max_hp
            self.coins += 75
            self.gems += 5
            leveled_up = True
            xp_needed = self.xp_for_level(self.level)
        return leveled_up

    @staticmethod
    def xp_for_level(level):
        return 200 + (level - 1) * 120

    def xp_progress_percent(self):
        needed = self.xp_for_level(self.level)
        return min(100, int((self.xp / needed) * 100))

    def heal(self, amount):
        self.health = min(self.max_hp, self.health + amount)
        return self.health

    def take_damage(self, amount):
        self.health = max(0, self.health - amount)
        return self.health

    def use_potion(self):
        if self.potions > 0 and self.health < self.max_hp:
            self.potions -= 1
            self.heal(50)
            return True
        return False

    def update_streak(self):
        today = date.today()
        if self.last_login_date is None:
            self.streak = 1
        elif self.last_login_date == today:
            return False
        elif self.last_login_date == date.fromordinal(today.toordinal() - 1):
            self.streak += 1
            if self.streak % 7 == 0:
                self.coins += 100
                self.gems += 10
        else:
            self.streak = 1
        self.last_login_date = today
        return True


class QuestStage(db.Model):
    """An adventure coding stage or monster encounter."""
    __tablename__ = 'quest_stages'

    id = db.Column(db.Integer, primary_key=True)
    chapter_id = db.Column(db.Integer, nullable=False)
    chapter_name = db.Column(db.String(100), nullable=False)
    chapter_icon = db.Column(db.String(10), default='🌲')
    stage_number = db.Column(db.Integer, nullable=False)  # 1, 2, 3...
    title = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text)

    # Narrative
    story_intro = db.Column(db.Text, nullable=False)
    objective = db.Column(db.Text, nullable=False)

    # Monster / Obstacle in this encounter
    monster_name = db.Column(db.String(100), nullable=False)
    monster_avatar = db.Column(db.String(10), default='👾')
    monster_hp = db.Column(db.Integer, default=100)
    monster_attack = db.Column(db.Integer, default=15)
    monster_quote = db.Column(db.String(255), default='A wild glitch appears!')

    # Python Code Challenge
    starter_code = db.Column(db.Text, nullable=False)
    solution_code = db.Column(db.Text)
    test_code = db.Column(db.Text, nullable=False)
    hints_json = db.Column(db.Text, default='[]')

    # Rewards & Flags
    xp_reward = db.Column(db.Integer, default=100)
    coin_reward = db.Column(db.Integer, default=25)
    is_boss = db.Column(db.Boolean, default=False)

    # Relationships
    progress = db.relationship('UserStageProgress', backref='stage', lazy=True)

    def get_hints(self):
        try:
            return json.loads(self.hints_json)
        except Exception:
            return []


class UserStageProgress(db.Model):
    """Track user completion and stars for each quest stage."""
    __tablename__ = 'user_stage_progress'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    stage_id = db.Column(db.Integer, db.ForeignKey('quest_stages.id'), nullable=False)
    completed = db.Column(db.Boolean, default=False)
    stars = db.Column(db.Integer, default=1)
    best_code = db.Column(db.Text)
    attempts = db.Column(db.Integer, default=1)
    completed_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))


class ShopItem(db.Model):
    """Items available in the Adventurer Town Shop."""
    __tablename__ = 'shop_items'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    price = db.Column(db.Integer, nullable=False)
    currency = db.Column(db.String(10), default='coins')  # 'coins' or 'gems'
    icon = db.Column(db.String(10), default='📦')
    item_type = db.Column(db.String(20), default='consumable')  # potion, weapon, armor, tome
    stat_bonus = db.Column(db.String(50), default='')  # e.g. "attack:+5", "hp:+30"


class ActivityLog(db.Model):
    """Hero chronicle activity log."""
    __tablename__ = 'activity_log'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    action = db.Column(db.String(200), nullable=False)
    icon = db.Column(db.String(10), default='⭐')
    xp_earned = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
