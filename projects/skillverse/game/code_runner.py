"""Safe-ish Python challenge runner with a Python -> SkillVerse action bridge.

The player's Python still runs in a subprocess, but game-control calls are captured as
structured actions. The browser can then animate those actions in the 3D arena.
"""
import ast
import inspect
import json
import os
import subprocess
import sys
import tempfile


SAFE_BUILTINS = {
    'abs': abs, 'all': all, 'any': any, 'bool': bool, 'dict': dict,
    'enumerate': enumerate, 'float': float, 'int': int, 'len': len,
    'list': list, 'max': max, 'min': min, 'range': range, 'reversed': reversed,
    'round': round, 'set': set, 'sorted': sorted, 'str': str, 'sum': sum,
    'tuple': tuple, 'zip': zip, 'print': print, 'True': True, 'False': False,
    'None': None, 'Exception': Exception, 'ValueError': ValueError, 'TypeError': TypeError,
    'ZeroDivisionError': ZeroDivisionError, 'IndexError': IndexError, 'KeyError': KeyError,
}

BLOCKED_NAMES = {
    'open', 'eval', 'exec', 'compile', '__import__', 'input',
    'globals', 'locals', 'vars', 'getattr', 'setattr', 'delattr',
    'breakpoint', 'help', 'dir', 'exit', 'quit',
    'os', 'sys', 'subprocess', 'socket', 'requests', 'pathlib', 'shutil',
}


def _validate_code(source: str):
    """Reject imports and obvious host-access primitives before execution."""
    tree = ast.parse(source)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            raise ValueError('Imports are disabled in SkillVerse missions. Use the provided game API.')
        if isinstance(node, ast.Name) and node.id in BLOCKED_NAMES:
            raise ValueError(f'`{node.id}` is not available in the SkillVerse sandbox.')
        if isinstance(node, ast.Attribute) and node.attr.startswith('__'):
            raise ValueError('Dunder attributes are disabled in the SkillVerse sandbox.')
    return tree


class ActionRecorder:
    def __init__(self):
        self.actions = []

    def add(self, kind, **payload):
        # The API method's caller is normally the player's function. This gives the UI
        # the exact source line that caused the action.
        try:
            caller = inspect.currentframe().f_back.f_back
            line = caller.f_lineno
        except Exception:
            line = None
        item = {'type': kind, 'line': line}
        item.update(payload)
        self.actions.append(item)
        return item


class HeroAPI:
    def __init__(self, recorder):
        self._r = recorder
        self.health = 100
        self.max_health = 100
        self.mana = 100
        self.stamina = 100

    def move(self, direction='forward', distance=1):
        distance = max(0, min(float(distance), 10))
        return self._r.add('move', direction=str(direction), distance=distance,
                           label=f'Move {direction} {distance:g}m')

    def attack(self, weapon='basic_strike', damage=30):
        damage = max(1, min(int(float(damage)), 60))
        return self._r.add('attack', weapon=str(weapon), damage=damage,
                           label=f'Attack with {weapon} ({damage} damage)')

    def use_weapon(self, weapon='energy_blade'):
        return self._r.add('weapon', weapon=str(weapon), label=f'Equip {weapon}')

    def use_ability(self, name='python_ability', power=40):
        power = max(1, min(int(float(power)), 60))
        return self._r.add('ability', ability=str(name), damage=power,
                           label=f'Activate {name} ({power} power)')

    def defend(self):
        return self._r.add('defend', label='Hero raises the Python shield')

    def dodge(self):
        return self._r.add('dodge', label='Hero performs a dodge roll')

    def heal(self, amount=25):
        amount = max(1, min(int(float(amount)), 50))
        return self._r.add('heal', amount=amount, label=f'Heal +{amount} HP')


class MonsterAPI:
    def __init__(self, recorder):
        self._r = recorder
        self.health = 100
        self.max_health = 100
        self.phase = 1
        self.element = 'unknown'
        self.name = 'Monster'

    def scan(self):
        return self._r.add('scan', label='Scan monster state')


class EnvironmentAPI:
    def __init__(self, recorder):
        self._r = recorder

    def repair_bridge(self, strength=10):
        return self._r.add('environment', action='repair_bridge', value=float(strength),
                           label=f'Repair bridge (strength {float(strength):g})')

    def activate_runes(self, chant=''):
        return self._r.add('environment', action='activate_runes', value=str(chant),
                           label='Activate ancient runes')

    def open_gate(self):
        return self._r.add('environment', action='open_gate', label='Open energy gate')

    def create_step(self, step):
        return self._r.add('environment', action='create_step', value=int(step),
                           label=f'Create staircase step {int(step)}')

    def collect(self, item='energy_crystal'):
        return self._r.add('environment', action='collect', value=str(item),
                           label=f'Collect {item}')


def _runner_source(user_code: str, test_code: str) -> str:
    # JSON markers let us separate structured game actions from normal print() output.
    return f'''\nimport json as _json\nimport builtins as _builtins\n\n# Player-facing safe API objects\n_recorder = ActionRecorder()\nhero = HeroAPI(_recorder)\nmonster = MonsterAPI(_recorder)\nenvironment = EnvironmentAPI(_recorder)\n\n# Player code\n{user_code}\n\n# Trusted stage assertions\n{test_code}\n\nprint("__SKILLVERSE_ACTIONS__" + _json.dumps(_recorder.actions, ensure_ascii=False))\n'''


def execute_code(user_code: str, test_code: str, timeout_seconds: int = 3, require_actions: bool = True) -> dict:
    """Execute a stage and return test status plus structured game actions."""
    try:
        _validate_code(user_code)
    except (SyntaxError, ValueError) as exc:
        return {'success': False, 'stdout': '', 'stderr': str(exc), 'timed_out': False, 'actions': []}

    # Keep the trusted test code outside the player validation path, but still execute
    # everything in the same subprocess and with restricted builtins.
    script = f'''# --- SKILLVERSE SAFE RUNTIME ---
import json as _json
import inspect

_bi = __import__('builtins')
SAFE_BUILTINS = {{name: getattr(_bi, name) for name in ['abs','all','any','bool','dict','enumerate','float','int','len','list','max','min','range','reversed','round','set','sorted','str','sum','tuple','zip','print','True','False','None','Exception','ValueError','TypeError','ZeroDivisionError','IndexError','KeyError']}}

class ActionRecorder:
    def __init__(self): self.actions = []
    def add(self, kind, **payload):
        try: line = inspect.currentframe().f_back.f_back.f_lineno
        except Exception: line = None
        item = {{'type': kind, 'line': line}}; item.update(payload); self.actions.append(item); return item

class HeroAPI:
    def __init__(self, r): self._r=r; self.health=100; self.max_health=100; self.mana=100; self.stamina=100
    def move(self,direction='forward',distance=1): return self._r.add('move',direction=str(direction),distance=max(0,min(float(distance),10)),label=f'Move {{direction}} {{float(distance):g}}m')
    def attack(self,weapon='basic_strike',damage=30):
        damage=max(1,min(int(float(damage)),60)); return self._r.add('attack',weapon=str(weapon),damage=damage,label=f'Attack with {{weapon}} ({{damage}} damage)')
    def use_weapon(self,weapon='energy_blade'): return self._r.add('weapon',weapon=str(weapon),label=f'Equip {{weapon}}')
    def use_ability(self,name='python_ability',power=40):
        power=max(1,min(int(float(power)),60)); return self._r.add('ability',ability=str(name),damage=power,label=f'Activate {{name}} ({{power}} power)')
    def defend(self): return self._r.add('defend',label='Hero raises the Python shield')
    def dodge(self): return self._r.add('dodge',label='Hero performs a dodge roll')
    def heal(self,amount=25):
        amount=max(1,min(int(float(amount)),50)); return self._r.add('heal',amount=amount,label=f'Heal +{{amount}} HP')
class MonsterAPI:
    def __init__(self,r): self._r=r; self.health=100; self.max_health=100; self.phase=1; self.element='unknown'; self.name='Monster'
    def scan(self): return self._r.add('scan',label='Scan monster state')
class EnvironmentAPI:
    def __init__(self,r): self._r=r
    def repair_bridge(self,strength=10): return self._r.add('environment',action='repair_bridge',value=float(strength),label=f'Repair bridge (strength {{float(strength):g}})')
    def activate_runes(self,chant=''): return self._r.add('environment',action='activate_runes',value=str(chant),label='Activate ancient runes')
    def open_gate(self): return self._r.add('environment',action='open_gate',label='Open energy gate')
    def create_step(self,step): return self._r.add('environment',action='create_step',value=int(step),label=f'Create staircase step {{int(step)}}')
    def collect(self,item='energy_crystal'): return self._r.add('environment',action='collect',value=str(item),label=f'Collect {{item}}')
_recorder=ActionRecorder(); hero=HeroAPI(_recorder); monster=MonsterAPI(_recorder); environment=EnvironmentAPI(_recorder)
__builtins__=SAFE_BUILTINS
# --- PLAYER PYTHON ---
{user_code}
# --- QUEST VERIFICATION ---
{test_code}
print('__SKILLVERSE_ACTIONS__' + _json.dumps(_recorder.actions, ensure_ascii=False))
'''

    temp_path = None
    try:
        with tempfile.NamedTemporaryFile('w', suffix='.py', delete=False, encoding='utf-8') as f:
            f.write(script)
            temp_path = f.name
        env = dict(os.environ)
        env['PYTHONIOENCODING'] = 'utf-8'
        env['PYTHONUTF8'] = '1'
        proc = subprocess.run(
            [sys.executable, temp_path], capture_output=True, encoding='utf-8', errors='replace',
            env=env, timeout=timeout_seconds
        )
        stdout = proc.stdout.strip()
        stderr = proc.stderr.strip()
        actions = []
        marker = '__SKILLVERSE_ACTIONS__'
        if marker in stdout:
            normal, payload = stdout.rsplit(marker, 1)
            stdout = normal.strip()
            try: actions = json.loads(payload)
            except Exception: actions = []
        # Convert subprocess source line numbers back to the player's editor line numbers.
        try:
            player_start_line = script[:script.index(user_code)].count('\n') + 1
            for action in actions:
                if isinstance(action.get('line'), int):
                    action['line'] = max(1, action['line'] - player_start_line + 1)
        except Exception:
            pass
        if not proc.returncode and not actions and require_actions:
            stderr = stderr or 'Your code passed the tests but did not control the game. Use hero.* or environment.* commands.'
            success = False
        else:
            success = proc.returncode == 0
        if not success and stderr:
            stderr = stderr.replace(temp_path, 'spell_cast.py')
        return {'success': success, 'stdout': stdout, 'stderr': stderr, 'timed_out': False, 'actions': actions}
    except subprocess.TimeoutExpired:
        return {'success': False, 'stdout': '', 'stderr': f'⏳ Execution timed out ({timeout_seconds}s limit). Check your loop condition.', 'timed_out': True, 'actions': []}
    except Exception as exc:
        return {'success': False, 'stdout': '', 'stderr': str(exc), 'timed_out': False, 'actions': []}
    finally:
        if temp_path and os.path.exists(temp_path):
            try: os.remove(temp_path)
            except Exception: pass
