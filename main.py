import os, json, random, time
from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.widget import Widget
from kivy.uix.textinput import TextInput
from kivy.graphics import Color, Rectangle
from kivy.metrics import dp, sp
from kivy.animation import Animation

# ============ CONSTANTS ============
SAFE_SITES = ["Wikipedia","DuckDuckGo","Gmail","Google","Bing","Yandex","Mail.ru","VK","OK.ru","Steam","GitHub","StackOverflow","Habr","Pikabu","Lenta","RBC","TASS","RIA","Kommersant","Izvestia","Avito","Ozon","Wildberries","Sberbank","Tinkoff"]
BLOCKED_SITES = ["TikTak","InstaChill","BookOfFaces","TorrentKing","PirateBay2","FreeMusic.io","ChatGPT Plus","Netflix Ultra","TwitterX","Discord Clone","ProtonMail","Reddit Clone","YouTube 4K","Spotify","Twitch","Telegram Web","Signal","MegaUpload","HBO Max","Disney+","BBC","CNN","Reuters","Bloomberg","DW","Notion","Figma","Slack","Zoom","Dropbox"]
HARD_SITES = ["DeepWeb","OnionShop","CryptoMixer","AnonMail","TorNode","SilkRoad3","BlackMarket","HiddenWiki","ZeroDay","DarkChat","PirateRadio","GhostNet","EncryptMe","NoTraceVPN","ShadowProxy"]
BOSS_SITES = ["Госуслуги","Сбер","Суд.ру","ФСБ-портал","Гознак","ЕГРН","Почта РФ","ЕМИАС","ГИБДД","Роскомнадзор","Налоговая"]
FUN_HACK = ["Брандмауэр в шоке","Пакеты просочились","TCP/IP доволен","Прокси мурлычет","Хэш совпал","SSL подделан","Хендшейк прошёл","DNS перехитрён"]
FUN_FAIL = ["Роутер задымился","Провайдер заметил","Слишком глубоко в блоке","VPN подавился трафиком","IP засветился"]

ACHIEVEMENTS = {
    "first_hack": ("Первый взлом","Взломай сайт",50),
    "hack_10": ("Новичок-хакер","10 взломов",200),
    "hack_100": ("Хакер-профи","100 взломов",2000),
    "hack_500": ("Легенда даркнета","500 взломов",20000),
    "fail_10": ("Неудачник","10 провалов",100),
    "money_1000": ("Первая тысяча","1000 руб",100),
    "money_10000": ("Бизнесмен","10 000 руб",1000),
    "money_100k": ("VPN-барон","100 000 руб",10000),
    "money_1m": ("Империя","1 000 000 руб",100000),
    "level_5": ("Опытный","5 уровень",300),
    "level_10": ("Ветеран","10 уровень",1000),
    "level_25": ("Мастер","25 уровень",5000),
    "level_50": ("Легенда","50 уровень",25000),
    "boss_1": ("Первая кровь","Победи босса",1000),
    "boss_10": ("Гроза РКН","10 боссов",10000),
    "prestige": ("Реинкарнация","Первый престиж",20000),
    "case_5": ("Лудоман","5 кейсов",500),
    "daily_5": ("Дисциплина","5 бонусов",500),
}

BG=(0.10,0.10,0.18,1); CARD=(0.086,0.129,0.243,1); GREEN=(0.18,0.80,0.44,1)
RED=(0.91,0.30,0.24,1); BLUE=(0.20,0.60,0.86,1); ORANGE=(0.95,0.61,0.07,1)
PURPLE=(0.56,0.27,0.68,1); GRAY=(0.5,0.5,0.5,1); WHITE=(0.93,0.94,0.95,1)

DIFFICULTIES = {
    'easy':   {'name':'Легко',  'reward':1.5,'traffic':0.7,'hack_help':1.3,'color':GREEN},
    'normal': {'name':'Норма',  'reward':1.0,'traffic':1.0,'hack_help':1.0,'color':BLUE},
    'hard':   {'name':'Сложно', 'reward':0.7,'traffic':1.3,'hack_help':0.7,'color':ORANGE},
    'insane': {'name':'Безумие','reward':0.5,'traffic':1.5,'hack_help':0.5,'color':RED},
}

class ColorBar(Widget):
    def __init__(self, color=(1,1,1,1), **kw):
        super().__init__(**kw)
        with self.canvas:
            Color(*color); self.rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._u, size=self._u)
    def _u(self, *a):
        self.rect.pos = self.pos; self.rect.size = self.size
    def set_value(self, v):
        v = max(0, min(1, v))
        self.rect.size = (self.width * v, self.height)

def mkbtn(text, color, **kw):
    fs = kw.pop('font_size', sp(13))
    return Button(text=text, background_normal='', background_color=color,
                  font_size=fs, bold=True, **kw)

def peek_save(path):
    if not os.path.exists(path): return None
    try:
        with open(path, 'r', encoding='utf-8') as f:
            d = json.load(f)
        return {'vpn_name': d.get('vpn_name','VPN'),
                'difficulty': d.get('difficulty','normal'),
                'level': d.get('level',1),
                'money': d.get('money',0),
                'prestige': d.get('prestige_level',0)}
    except Exception:
        return None

# ============ GAME LOGIC ============
class Game:
    def __init__(self, save_path, vpn_name='Мой VPN', difficulty='normal',
                 slot_index=0, load_from_disk=True):
        self.save_path = save_path
        self.vpn_name = vpn_name
        self.difficulty = difficulty
        self.slot_index = slot_index
        self.reset()
        if load_from_disk:
            self.load()
        if not self.sites:
            self.initial_sites()

    def reset(self):
        self.money = 0.0; self.vpn_power = 0; self.encryption = 0
        self.autopilot = 0; self.passive_income = 0; self.generator = 0
        self.level = 1; self.xp = 0; self.xp_needed = 100
        self.max_bandwidth = 100; self.bandwidth = 100.0
        self.sites = []; self.log = []; self.total_earned = 0.0
        self.checks_success = 0; self.checks_fail = 0; self.boss_defeated = 0
        self.last_auto = 0.0; self.last_spawn = 0.0; self.next_site_id = 0
        self.prestige_level = 0; self.paused = False; self.tutorial_done = False
        self.achievements = {}; self.daily_claims = 0; self.last_daily = 0.0
        self.cases_opened = 0; self.total_playtime = 0.0
        self.log_msg(f"{self.vpn_name} запущен!")

    def diff(self):
        return DIFFICULTIES.get(self.difficulty, DIFFICULTIES['normal'])

    def initial_sites(self):
        for name in random.sample(BLOCKED_SITES, 4): self.spawn_site(name, 'normal')
        for name in random.sample(SAFE_SITES, 2): self.spawn_site(name, 'safe')

    def spawn_site(self, name=None, kind=None):
        if name is None:
            r = random.random()
            if self.level >= 5 and r < 0.04: kind = 'boss'
            elif self.generator > 0 and r < 0.45: kind = 'safe'
            elif self.vpn_power >= 5 and r < 0.65: kind = 'hard'
            else: kind = 'normal'
            if kind == 'safe': name = random.choice(SAFE_SITES)
            elif kind == 'hard': name = random.choice(HARD_SITES)
            elif kind == 'boss': name = random.choice(BOSS_SITES)
            else: name = random.choice(BLOCKED_SITES)
        base = {'id': self.next_site_id, 'name': name, 'checked': False, 'checked_time': 0}
        if kind == 'safe':
            site = {**base,'difficulty':0,'reward':random.randint(5,15),'safe':True,'boss':False}
        elif kind == 'boss':
            site = {**base,'difficulty':random.randint(90,150),'reward':random.randint(500,1500),'safe':False,'boss':True}
        elif kind == 'hard':
            site = {**base,'difficulty':random.randint(60,100),'reward':random.randint(150,400),'safe':False,'boss':False}
        else:
            site = {**base,'difficulty':random.randint(10,60),'reward':random.randint(20,80),'safe':False,'boss':False}
        self.next_site_id += 1
        self.sites.append(site)

    def bandwidth_cost(self):
        base = max(1, int(12 / (1 + self.encryption * 0.3)))
        return max(1, int(base * self.diff()['traffic']))

    def hack_params(self, site):
        diff = site['difficulty']; help_ = self.diff()['hack_help']
        presses = max(6, int((10 + diff // 4 - self.vpn_power * 2) / help_))
        time_limit = max(4.0, (10.0 - diff / 30 + self.vpn_power * 0.3) * help_)
        return presses, time_limit

    def check_safe_site(self, site):
        if site['checked']: return None
        cost = self.bandwidth_cost()
        if self.bandwidth < cost: return None
        self.bandwidth -= cost
        reward = int(site['reward'] * self.diff()['reward'])
        self.money += reward; self.total_earned += reward
        self.checks_success += 1; self.add_xp(2)
        self.log_msg(f"[V] {site['name']} работает +{reward}р")
        site['checked'] = True; site['checked_time'] = time.time()
        self.check_achievements()
        return reward

    def hack_success(self, site):
        mult = (1 + self.level * 0.1 + self.prestige_level * 0.5) * self.diff()['reward']
        reward = int(site['reward'] * mult)
        self.money += reward; self.total_earned += reward
        self.checks_success += 1; self.add_xp(5 + site['difficulty'] // 10)
        self.log_msg(f"[V] {site['name']} взломан! +{reward}р ({random.choice(FUN_HACK)})")
        if site.get('boss'):
            self.boss_defeated += 1
            self.log_msg(f"БОСС {site['name']} побеждён!")
        site['checked'] = True; site['checked_time'] = time.time()
        self.check_achievements()
        return reward

    def hack_fail(self, site):
        self.checks_fail += 1; self.add_xp(1)
        self.log_msg(f"[X] {site['name']} не поддался ({random.choice(FUN_FAIL)})")
        site['checked'] = True; site['checked_time'] = time.time()
        self.check_achievements()
        return False

    def add_xp(self, amount):
        self.xp += amount
        while self.xp >= self.xp_needed:
            self.xp -= self.xp_needed; self.level += 1
            self.xp_needed = int(self.xp_needed * 1.15)
            self.max_bandwidth += 15; self.bandwidth = self.max_bandwidth
            self.log_msg(f"Уровень {self.level}!")

    def log_msg(self, msg):
        self.log.append((time.time(), msg))
        if len(self.log) > 200: self.log = self.log[-200:]

    def upgrade_costs(self):
        return {'vpn_power': int(50*(1.5**self.vpn_power)),
                'encryption': int(100*(1.6**self.encryption)),
                'autopilot': int(300*(2.0**self.autopilot)),
                'passive_income': int(200*(1.7**self.passive_income)),
                'generator': int(500*(2.2**self.generator))}

    def can_buy(self, key):
        if self.money < self.upgrade_costs()[key]: return False
        if key == 'generator' and self.vpn_power < 2: return False
        if key == 'autopilot' and self.level < 3: return False
        return True

    def buy_upgrade(self, key):
        if not self.can_buy(key): return False
        self.money -= self.upgrade_costs()[key]
        setattr(self, key, getattr(self, key) + 1)
        names = {'vpn_power':'Мощность VPN','encryption':'Шифрование','autopilot':'Автопилот',
                 'passive_income':'Партнёрка','generator':'Генератор'}
        self.log_msg(f"[UP] {names[key]} -> ур. {getattr(self, key)}")
        self.check_achievements(); return True

    def autopilot_interval(self):
        return 999 if self.autopilot == 0 else max(1.0, 8.0/self.autopilot)

    def update(self, dt):
        now = time.time(); self.total_playtime += dt
        self.bandwidth = min(self.max_bandwidth, self.bandwidth + self.max_bandwidth/15*dt)
        if self.passive_income > 0:
            inc = self.passive_income * 3 * self.level * dt * (1 + self.prestige_level*0.5)
            self.money += inc; self.total_earned += inc
        if self.autopilot > 0 and now - self.last_auto >= self.autopilot_interval():
            self.last_auto = now
            avail = [s for s in self.sites if not s['checked'] and not s['boss']]
            if avail and self.bandwidth >= self.bandwidth_cost():
                site = random.choice(avail); self.bandwidth -= self.bandwidth_cost()
                if site['safe']: self.hack_success(site)
                elif random.random() < (5 + self.vpn_power*10)/(site['difficulty'] + 5 + self.vpn_power*10): self.hack_success(site)
                else: self.hack_fail(site)
        if self.generator > 0:
            interval = max(1.5, 15/self.generator)
            if now - self.last_spawn >= interval and len(self.sites) < 20:
                self.last_spawn = now; self.spawn_site()
        self.sites = [s for s in self.sites if not (s['checked'] and now - s['checked_time'] > 4)]
        if len(self.sites) < 3 and now - self.last_spawn >= 2:
            self.last_spawn = now; self.spawn_site()
        self.check_achievements()

    def can_claim_daily(self): return time.time() - self.last_daily >= 300

    def claim_daily(self):
        if not self.can_claim_daily(): return None
        self.last_daily = time.time(); self.daily_claims += 1
        r = 500 + int(self.level * 100 * (1 + self.prestige_level*0.5))
        self.money += r; self.total_earned += r
        self.log_msg(f"Бонус: +{r}р"); self.check_achievements(); return r

    def case_cost(self): return 1000 + self.level * 200
    def can_open_case(self): return self.money >= self.case_cost()

    def open_case(self):
        if not self.can_open_case(): return None
        self.money -= self.case_cost(); self.cases_opened += 1
        roll = random.random()
        if roll < 0.5:
            r = random.randint(200,800); self.money += r; msg = f"Кейс: {r}р"
        elif roll < 0.75:
            r = random.randint(1500,4000); self.money += r; msg = f"Кейс: +{r}р"
        elif roll < 0.95:
            self.vpn_power += 1; msg = "Кейс: +1 VPN"
        else:
            r = random.randint(8000,15000); self.money += r; msg = f"Кейс: ДЖЕКПОТ {r}р!"
        self.log_msg(msg); self.check_achievements(); return msg

    def prestige_available(self): return self.level >= 20

    def do_prestige(self):
        if not self.prestige_available(): return False
        keep = {k: getattr(self, k) for k in ('prestige_level','total_earned','achievements',
                'tutorial_done','cases_opened','daily_claims','vpn_name','difficulty','slot_index')}
        keep['prestige_level'] += 1
        self.reset()
        for k, v in keep.items(): setattr(self, k, v)
        self.log_msg(f"Престиж {self.prestige_level}! +50%")
        self.check_achievements(); return True

    def check_achievements(self):
        checks = {"first_hack":self.checks_success>=1,"hack_10":self.checks_success>=10,
                  "hack_100":self.checks_success>=100,"hack_500":self.checks_success>=500,
                  "fail_10":self.checks_fail>=10,"money_1000":self.total_earned>=1000,
                  "money_10000":self.total_earned>=10000,"money_100k":self.total_earned>=100000,
                  "money_1m":self.total_earned>=1000000,"level_5":self.level>=5,
                  "level_10":self.level>=10,"level_25":self.level>=25,"level_50":self.level>=50,
                  "boss_1":self.boss_defeated>=1,"boss_10":self.boss_defeated>=10,
                  "prestige":self.prestige_level>=1,"case_5":self.cases_opened>=5,
                  "daily_5":self.daily_claims>=5}
        for key, ok in checks.items():
            if ok and not self.achievements.get(key, False):
                self.achievements[key] = True
                name, _, reward = ACHIEVEMENTS[key]
                self.money += reward
                self.log_msg(f"Достижение: {name}! +{reward}р")

    def to_dict(self):
        return {k: getattr(self, k) for k in ('money','vpn_power','encryption','autopilot',
                'passive_income','generator','level','xp','xp_needed','max_bandwidth',
                'bandwidth','sites','total_earned','checks_success','checks_fail',
                'boss_defeated','next_site_id','prestige_level','tutorial_done',
                'achievements','daily_claims','last_daily','cases_opened','total_playtime',
                'vpn_name','difficulty','slot_index')}

    def load(self):
        try:
            if os.path.exists(self.save_path):
                with open(self.save_path, 'r', encoding='utf-8') as f:
                    for k, v in json.load(f).items():
                        if hasattr(self, k): setattr(self, k, v)
            if self.difficulty not in DIFFICULTIES: self.difficulty = 'normal'
            if not self.vpn_name or not isinstance(self.vpn_name, str): self.vpn_name = 'Мой VPN'
        except Exception as e:
            print("Load error:", e)

    def save(self):
        try:
            with open(self.save_path, 'w', encoding='utf-8') as f:
                json.dump(self.to_dict(), f, ensure_ascii=False)
            return True
        except Exception as e:
            print("Save error:", e); return False

# ============ POPUPS ============
class HackPopup(Popup):
    def __init__(self, game, site, **kw):
        super().__init__(title=f"БОСС: {site['name']}" if site.get('boss') else f"Взлом: {site['name']}",
                         size_hint=(0.92, None), height=dp(340), auto_dismiss=False, **kw)
        self.game = game; self.site = site
        self.presses = 0
        self.needed, self.time_limit = game.hack_params(site)
        self.time_left = self.time_limit
        self.running = True
        self.last_tick = time.time()
        box = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(8))
        box.add_widget(Label(text="Время", color=WHITE, font_size=sp(12), size_hint_y=None, height=dp(20)))
        self.timer_bar = ColorBar(color=RED, size_hint_y=None, height=dp(14))
        box.add_widget(self.timer_bar)
        box.add_widget(Label(text="Прогресс", color=WHITE, font_size=sp(12), size_hint_y=None, height=dp(20)))
        self.prog_bar = ColorBar(color=GREEN, size_hint_y=None, height=dp(14))
        box.add_widget(self.prog_bar)
        self.stats = Label(text=f"0/{self.needed}", color=BLUE, font_size=sp(13), bold=True,
                          size_hint_y=None, height=dp(24))
        box.add_widget(self.stats)
        self.tap_btn = Button(text="ЖМИ!", background_normal='', background_color=RED,
                             font_size=sp(22), bold=True)
        self.tap_btn.bind(on_press=self.tap)
        box.add_widget(self.tap_btn)
        self.content = box
        self._tick_ev = Clock.schedule_interval(self.tick, 0.05)
        self.bind(on_dismiss=self._stop_tick)

    def _stop_tick(self, *a):
        self.running = False
        if self._tick_ev:
            self._tick_ev.cancel(); self._tick_ev = None

    def tap(self, *a):
        if not self.running: return
        self.presses += 1
        self.prog_bar.set_value(self.presses / self.needed)
        self.stats.text = f"{self.presses}/{self.needed} • {self.time_left:.1f}с"
        if self.presses >= self.needed:
            self.running = False
            if self._tick_ev: self._tick_ev.cancel(); self._tick_ev = None
            self.dismiss()
            reward = self.game.hack_success(self.site)
            try: App.get_running_app().show_float(f"+{reward}р", GREEN)
            except Exception: pass

    def tick(self, dt):
        if not self.running: return False
        now = time.time(); self.time_left -= now - self.last_tick; self.last_tick = now
        self.timer_bar.set_value(self.time_left / self.time_limit)
        self.stats.text = f"{self.presses}/{self.needed} • {max(0,self.time_left):.1f}с"
        if self.time_left <= 0:
            self.running = False
            if self._tick_ev: self._tick_ev.cancel(); self._tick_ev = None
            self.dismiss()
            self.game.hack_fail(self.site)
            try: App.get_running_app().show_float("Провал", RED)
            except Exception: pass
            return False

class TutorialPopup(Popup):
    STEPS = [
        ("Добро пожаловать!","Ты — владелец подпольного VPN-сервиса.\n\nЦель: обходить блокировки и богатеть."),
        ("Как взламывать","Нажми 'Взломать' у сайта.\nОткроется мини-игра: тапай большую красную кнопку.\nУспеешь заполнить шкалу — получишь деньги."),
        ("Прокачки","• VPN — легче взлом\n• Шифрование — меньше трафика\n• Автопилот (с 3 ур.)\n• Партнёрка — пассив\n• Генератор (с VPN 2)"),
        ("Трафик","Тратится на взломы, восстанавливается сам.\nНе хватает — качай шифрование."),
        ("Бонусы","Ежедневный (5 мин), кейсы, достижения, боссы с 5 ур."),
        ("Настройки","Сверху шестерёнка: автосохранение, удаление сейва, возврат в меню.\n\nУдачи!"),
    ]
    def __init__(self, app, **kw):
        super().__init__(title="Обучение", size_hint=(0.92, 0.75), auto_dismiss=False, **kw)
        self.app = app; self.step = 0
        box = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(10))
        self.title_lbl = Label(text="", color=ORANGE, font_size=sp(16), bold=True,
                              size_hint_y=None, height=dp(50))
        self.title_lbl.bind(size=lambda l,s: setattr(l,'text_size',s))
        self.text_lbl = Label(text="", color=WHITE, font_size=sp(13), halign='left', valign='top')
        self.text_lbl.bind(size=lambda l,s: setattr(l,'text_size',s))
        self.progress = Label(text="", color=GRAY, font_size=sp(10), size_hint_y=None, height=dp(20))
        row = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        skip = mkbtn("Пропустить", GRAY); skip.bind(on_press=lambda *a: self.skip())
        self.next_btn = mkbtn("Далее", GREEN); self.next_btn.bind(on_press=lambda *a: self.next())
        row.add_widget(skip); row.add_widget(self.next_btn)
        box.add_widget(self.title_lbl); box.add_widget(self.text_lbl)
        box.add_widget(self.progress); box.add_widget(row)
        self.content = box; self.show_step()

    def show_step(self):
        if self.step >= len(self.STEPS): self.skip(); return
        t, x = self.STEPS[self.step]
        self.title_lbl.text = t; self.text_lbl.text = x
        self.progress.text = f"{self.step+1}/{len(self.STEPS)}"
        self.next_btn.text = "Поехали!" if self.step == len(self.STEPS)-1 else "Далее"

    def next(self): self.step += 1; self.show_step()

    def skip(self):
        if self.app.game: self.app.game.tutorial_done = True
        try: self.dismiss()
        except Exception: pass

class SettingsPopup(Popup):
    def __init__(self, app, game=None, **kw):
        super().__init__(title="Настройки", size_hint=(0.9, 0.78), auto_dismiss=True, **kw)
        self.app = app; self.game = game
        box = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(8))
        row = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        row.add_widget(Label(text="Автосохранение:", color=WHITE, font_size=sp(13),
                            halign='left', size_hint_x=0.65))
        on = app.settings['autosave']
        self.autosave_btn = Button(text="ВКЛ" if on else "ВЫКЛ", background_normal='',
                                   background_color=GREEN if on else GRAY,
                                   font_size=sp(13), bold=True, size_hint_x=0.35)
        self.autosave_btn.bind(on_press=lambda *a: self.toggle_autosave())
        row.add_widget(self.autosave_btn)
        box.add_widget(row)
        if game:
            d = DIFFICULTIES.get(game.difficulty, DIFFICULTIES['normal'])
            for label, val, col in [("Сложность:", d['name'], d['color']),
                                     ("VPN:", game.vpn_name, GREEN),
                                     ("Слот:", f"#{game.slot_index+1}", BLUE)]:
                r = BoxLayout(size_hint_y=None, height=dp(34), spacing=dp(8))
                r.add_widget(Label(text=label, color=WHITE, font_size=sp(12),
                                  halign='left', size_hint_x=0.65))
                r.add_widget(Label(text=val, color=col, font_size=sp(13), bold=True,
                                  size_hint_x=0.35))
                box.add_widget(r)
        box.add_widget(Widget())
        if game:
            b1 = mkbtn("Сохранить сейчас", GREEN, size_hint_y=None, height=dp(48))
            b1.bind(on_press=lambda *a: self.save_now()); box.add_widget(b1)
            b2 = mkbtn("В главное меню", BLUE, size_hint_y=None, height=dp(48))
            b2.bind(on_press=lambda *a: self.return_to_menu()); box.add_widget(b2)
            b3 = mkbtn("Удалить сохранение", RED, size_hint_y=None, height=dp(48))
            b3.bind(on_press=lambda *a: self.confirm_delete()); box.add_widget(b3)
        b4 = mkbtn("Закрыть", GRAY, size_hint_y=None, height=dp(44))
        b4.bind(on_press=lambda *a: self.dismiss()); box.add_widget(b4)
        self.content = box

    def toggle_autosave(self):
        self.app.settings['autosave'] = not self.app.settings['autosave']
        self.app.save_settings()
        on = self.app.settings['autosave']
        self.autosave_btn.text = "ВКЛ" if on else "ВЫКЛ"
        self.autosave_btn.background_color = GREEN if on else GRAY

    def save_now(self):
        if self.game and self.game.save():
            self.app.show_float("Сохранено", GREEN)

    def return_to_menu(self):
        if self.game: self.game.save()
        self.dismiss()
        self.app.return_to_menu()

    def confirm_delete(self):
        if not self.game: return
        p = Popup(title="Удалить?", size_hint=(0.85, 0.35), auto_dismiss=False)
        b = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(8))
        b.add_widget(Label(text="Удалить сохранение?\nНельзя отменить!", color=WHITE,
                          font_size=sp(13), halign='center'))
        row = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        y = mkbtn("Да, удалить", RED); y.bind(on_press=lambda *a: self.do_delete(p))
        n = mkbtn("Отмена", GRAY); n.bind(on_press=lambda *a: p.dismiss())
        row.add_widget(y); row.add_widget(n)
        b.add_widget(row); p.content = b; p.open()

    def do_delete(self, p):
        try: os.remove(self.game.save_path)
        except Exception: pass
        p.dismiss(); self.dismiss(); self.app.return_to_menu()

# ============ SCREENS ============
class StartScreen(Screen):
    def __init__(self, app, **kw):
        super().__init__(**kw); self.app = app
        self.selected_difficulty = 'normal'
        root = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(6))
        root.add_widget(Label(text="VPN TYCOON", color=GREEN, font_size=sp(26), bold=True,
                             size_hint_y=None, height=dp(48)))
        root.add_widget(Label(text="Подпольный VPN-провайдер", color=GRAY, font_size=sp(11),
                             size_hint_y=None, height=dp(20)))
        root.add_widget(Label(text="Название VPN:", color=WHITE, font_size=sp(12),
                             size_hint_y=None, height=dp(24), halign='left'))
        self.name_input = TextInput(text='Мой VPN', multiline=False, font_size=sp(14),
                                    size_hint_y=None, height=dp(44),
                                    background_color=CARD, foreground_color=WHITE,
                                    cursor_color=GREEN, write_tab=False)
        root.add_widget(self.name_input)
        root.add_widget(Label(text="Сложность:", color=WHITE, font_size=sp(12),
                             size_hint_y=None, height=dp(24), halign='left'))
        diff_row = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(4))
        self.diff_btns = {}
        for key in ['easy','normal','hard','insane']:
            btn = Button(text=DIFFICULTIES[key]['name'], background_normal='',
                        background_color=GRAY, font_size=sp(10), bold=True)
            btn.bind(on_press=lambda *a, k=key: self.select_difficulty(k))
            diff_row.add_widget(btn); self.diff_btns[key] = btn
        root.add_widget(diff_row)
        self.select_difficulty('normal')
        root.add_widget(Label(text="Сохранения:", color=WHITE, font_size=sp(12),
                             size_hint_y=None, height=dp(24), halign='left'))
        scroll = ScrollView()
        self.slots_box = GridLayout(cols=1, spacing=dp(6), size_hint_y=None)
        self.slots_box.bind(minimum_height=self.slots_box.setter('height'))
        scroll.add_widget(self.slots_box)
        root.add_widget(scroll)
        set_row = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(6))
        settings_btn = mkbtn("Настройки", BLUE); settings_btn.bind(on_press=lambda *a: self.open_settings())
        set_row.add_widget(settings_btn)
        root.add_widget(set_row)
        self.add_widget(root)
        self.refresh()

    def select_difficulty(self, key):
        self.selected_difficulty = key
        for k, btn in self.diff_btns.items():
            c = DIFFICULTIES[k]['color']
            if k == key:
                btn.color = WHITE
                btn.background_color = (min(1,c[0]*1.15), min(1,c[1]*1.15), min(1,c[2]*1.15), 1)
            else:
                btn.color = (0.55,0.55,0.55,1)
                btn.background_color = (c[0]*0.45, c[1]*0.45, c[2]*0.45, 1)

    def refresh(self):
        self.slots_box.clear_widgets()
        for i in range(3):
            info = peek_save(self.app.get_slot_path(i))
            self.slots_box.add_widget(self.make_slot_row(i, info))

    def make_slot_row(self, i, info):
        row = BoxLayout(size_hint_y=None, height=dp(68), padding=dp(8), spacing=dp(6))
        with row.canvas.before:
            Color(*CARD); row._bg = Rectangle(pos=row.pos, size=row.size)
        row.bind(pos=lambda w,v: setattr(w._bg,'pos',v), size=lambda w,v: setattr(w._bg,'size',v))
        if info:
            ib = BoxLayout(orientation='vertical', size_hint_x=0.55)
            d = DIFFICULTIES.get(info['difficulty'], DIFFICULTIES['normal'])
            ib.add_widget(Label(text=f"Слот {i+1}: {info['vpn_name']}", color=WHITE,
                              font_size=sp(12), bold=True, halign='left', size_hint_y=0.5))
            prest = f" • P{info['prestige']}" if info['prestige'] else ""
            ib.add_widget(Label(text=f"{d['name']} • Ур.{info['level']}{prest} • {int(info['money'])}р",
                              color=BLUE, font_size=sp(10), halign='left', size_hint_y=0.5))
            row.add_widget(ib)
            play = mkbtn("Играть", GREEN, size_hint_x=0.3, font_size=sp(12))
            play.bind(on_press=lambda *a, s=i: self.app.start_game(s, load=True))
            row.add_widget(play)
            dl = Button(text="Удалить", background_normal='', background_color=(0.5,0.2,0.2,1),
                       font_size=sp(12), size_hint_x=0.15, bold=True)
            dl.bind(on_press=lambda *a, s=i: self.confirm_delete_slot(s))
            row.add_widget(dl)
        else:
            row.add_widget(Label(text=f"Слот {i+1}: пусто", color=GRAY,
                               font_size=sp(12), bold=True, size_hint_x=0.7, halign='left'))
            cr = mkbtn("Создать", ORANGE, size_hint_x=0.3, font_size=sp(12))
            cr.bind(on_press=lambda *a, s=i: self.app.start_game(s, load=False))
            row.add_widget(cr)
        return row

    def confirm_delete_slot(self, slot):
        p = Popup(title="Удалить?", size_hint=(0.85,0.35), auto_dismiss=False)
        b = BoxLayout(orientation='vertical', padding=dp(12), spacing=dp(8))
        b.add_widget(Label(text=f"Удалить сохранение слота {slot+1}?", color=WHITE,
                          font_size=sp(13), halign='center'))
        row = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(8))
        y = mkbtn("Да", RED)
        def do(*a):
            try: os.remove(self.app.get_slot_path(slot))
            except Exception: pass
            p.dismiss(); self.refresh()
        y.bind(on_press=do)
        n = mkbtn("Отмена", GRAY); n.bind(on_press=lambda *a: p.dismiss())
        row.add_widget(y); row.add_widget(n)
        b.add_widget(row); p.content = b; p.open()

    def open_settings(self, *a):
        SettingsPopup(app=self.app, game=None).open()

class SitesScreen(Screen):
    def __init__(self, game, **kw):
        super().__init__(**kw); self.game = game; self._sig = None
        root = BoxLayout(orientation='vertical', padding=dp(6), spacing=dp(6))
        action = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(6))
        self.daily_btn = mkbtn('Бонус', ORANGE); self.daily_btn.bind(on_press=self.claim_daily)
        self.case_btn = mkbtn('Кейс', PURPLE); self.case_btn.bind(on_press=self.open_case)
        action.add_widget(self.daily_btn); action.add_widget(self.case_btn)
        root.add_widget(action)
        scroll = ScrollView()
        self.layout = GridLayout(cols=1, spacing=dp(4), size_hint_y=None)
        self.layout.bind(minimum_height=self.layout.setter('height'))
        scroll.add_widget(self.layout); root.add_widget(scroll)
        self.add_widget(root)

    def claim_daily(self, *a):
        r = self.game.claim_daily()
        if r: App.get_running_app().show_float(f"+{r}р", ORANGE)

    def open_case(self, *a):
        msg = self.game.open_case()
        if msg: App.get_running_app().show_float(msg, PURPLE)

    def signature(self):
        g = self.game; sig = []
        for s in g.sites:
            if s['safe']:
                sig.append((s['id'], s['checked'], g.bandwidth_cost()))
            else:
                sig.append((s['id'], s['checked'], g.bandwidth_cost(), *g.hack_params(s)))
        return tuple(sig)

    def rebuild(self):
        self.layout.clear_widgets()
        for s in self.game.sites: self.layout.add_widget(self.row(s))

    def row(self, site):
        bg = (0.17,0.10,0.06,1) if site.get('boss') else CARD
        bd = ORANGE if site.get('boss') else (GREEN if site['safe'] else BLUE)
        prefix = "[БОСС] " if site.get('boss') else ("[OK] " if site['safe'] else "")
        r = BoxLayout(size_hint_y=None, height=dp(64), spacing=dp(6), padding=dp(8))
        with r.canvas.before:
            Color(*bg); r._bg = Rectangle(pos=r.pos, size=r.size)
            Color(*bd); r._bar = Rectangle(pos=r.pos, size=(dp(3), r.height))
        r.bind(pos=lambda w,v:(setattr(w._bg,'pos',v), setattr(w._bg,'size',w.size),
                               setattr(w._bar,'pos',v), setattr(r._bar,'size',(dp(3),w.height))))
        info = BoxLayout(orientation='vertical', size_hint_x=0.62)
        nc = ORANGE if site.get('boss') else (GREEN if site['safe'] else WHITE)
        n = Label(text=prefix+site['name'], color=nc, font_size=sp(14), bold=True,
                 halign='left', valign='middle', size_hint_y=0.55)
        n.bind(size=lambda l,s: setattr(l,'text_size',s)); info.add_widget(n)
        if site['safe']:
            mt = f"Без блокировки +{site['reward']}р"; mc = GREEN
        else:
            p,t = self.game.hack_params(site)
            mt = f"Слож.{site['difficulty']} • {site['reward']}р • {p} кликов / {t:.1f}с"
            mc = ORANGE if site.get('boss') else (0.6,0.6,0.6,1)
        m = Label(text=mt, color=mc, font_size=sp(10), halign='left', valign='middle', size_hint_y=0.45)
        m.bind(size=lambda l,s: setattr(l,'text_size',s)); info.add_widget(m)
        r.add_widget(info)
        if site['checked']:
            r.add_widget(Label(text='V', color=GREEN, font_size=sp(22), bold=True, size_hint_x=0.38))
        else:
            cost = self.game.bandwidth_cost(); can = self.game.bandwidth >= cost
            if site['safe']: txt="Открыть"; c=GREEN if can else GRAY
            elif site.get('boss'): txt="Взлом БОССА"; c=ORANGE if can else GRAY
            else: txt="Взломать"; c=RED if can else GRAY
            b = mkbtn(f"{txt}\n{cost} трафика", c, size_hint_x=0.38, font_size=sp(11), disabled=not can)
            b.bind(on_press=lambda *a, s=site: self.on_site(s)); r.add_widget(b)
        return r

    def on_site(self, site):
        if site['checked']: return
        cost = self.game.bandwidth_cost()
        if self.game.bandwidth < cost: return
        if site['safe']:
            reward = self.game.check_safe_site(site)
            if reward:
                App.get_running_app().show_float(f"+{reward}р", GREEN)
        else:
            self.game.bandwidth -= cost
            HackPopup(self.game, site).open()

    def update(self):
        sig = self.signature()
        if sig != self._sig:
            self.rebuild(); self._sig = sig
        if self.game.can_claim_daily():
            self.daily_btn.disabled = False; self.daily_btn.background_color = ORANGE
            self.daily_btn.text = 'Бонус'
        else:
            self.daily_btn.disabled = True; self.daily_btn.background_color = GRAY
            left = max(0, int(300 - (time.time() - self.game.last_daily)))
            self.daily_btn.text = f"Бонус ({left}с)"
        if self.game.can_open_case():
            self.case_btn.disabled = False; self.case_btn.background_color = PURPLE
            self.case_btn.text = f"Кейс {self.game.case_cost()}р"
        else:
            self.case_btn.disabled = True; self.case_btn.background_color = GRAY
            self.case_btn.text = f"Кейс {self.game.case_cost()}р"

class UpgradesScreen(Screen):
    def __init__(self, game, **kw):
        super().__init__(**kw); self.game = game; self.rows = {}
        root = BoxLayout(orientation='vertical', padding=dp(6))
        scroll = ScrollView()
        self.box = GridLayout(cols=1, spacing=dp(6), size_hint_y=None)
        self.box.bind(minimum_height=self.box.setter('height'))
        scroll.add_widget(self.box); root.add_widget(scroll); self.add_widget(root)
        specs = [('vpn_power','Мощность VPN','Меньше нажатий, больше времени'),
                 ('encryption','Шифрование','Меньше расход трафика'),
                 ('autopilot','Автопилот','Авто-взлом (с 3 ур.)'),
                 ('passive_income','Партнёрка','Пассивный доход/сек'),
                 ('generator','Генератор','Новые сайты (VPN 2+)')]
        for key, name, desc in specs:
            card = BoxLayout(size_hint_y=None, height=dp(80), padding=dp(10), spacing=dp(8))
            with card.canvas.before:
                Color(*CARD); card._bg = Rectangle(pos=card.pos, size=card.size)
            card.bind(pos=lambda w,v: setattr(w._bg,'pos',v), size=lambda w,v: setattr(w._bg,'size',v))
            info = BoxLayout(orientation='vertical', size_hint_x=0.62)
            info.add_widget(Label(text=name, color=WHITE, font_size=sp(14), bold=True,
                                halign='left', size_hint_y=0.4))
            info.add_widget(Label(text=desc, color=(0.6,0.6,0.6,1), font_size=sp(10),
                                halign='left', size_hint_y=0.3))
            lvl = Label(text="Ур. 0", color=BLUE, font_size=sp(11), bold=True,
                       halign='left', size_hint_y=0.3)
            info.add_widget(lvl); card.add_widget(info)
            btn = mkbtn("Купить", GREEN, size_hint_x=0.38, font_size=sp(12))
            btn.bind(on_press=lambda *a, k=key: self.buy(k)); card.add_widget(btn)
            self.rows[key] = {'lvl': lvl, 'btn': btn}
            self.box.add_widget(card)
        pc = BoxLayout(orientation='vertical', size_hint_y=None, height=dp(100),
                      padding=dp(10), spacing=dp(4))
        with pc.canvas.before:
            Color(0.17,0.10,0.24,1); pc._bg = Rectangle(pos=pc.pos, size=pc.size)
        pc.bind(pos=lambda w,v: setattr(w._bg,'pos',v), size=lambda w,v: setattr(w._bg,'size',v))
        pc.add_widget(Label(text="ПРЕСТИЖ", color=PURPLE, font_size=sp(14), bold=True, size_hint_y=0.4))
        pc.add_widget(Label(text="Сброс за +50% к наградам (20 ур.)", color=(0.6,0.6,0.6,1),
                          font_size=sp(10), size_hint_y=0.3))
        self.prestige_btn = mkbtn("Активировать", PURPLE, size_hint_y=0.5, font_size=sp(12))
        self.prestige_btn.bind(on_press=lambda *a: self.prestige()); pc.add_widget(self.prestige_btn)
        self.box.add_widget(pc)

    def buy(self, key):
        if not self.game.buy_upgrade(key):
            if key == 'generator' and self.game.vpn_power < 2: self.game.log_msg("Нужен VPN 2+")
            elif key == 'autopilot' and self.game.level < 3: self.game.log_msg("Нужен 3 ур.")

    def prestige(self):
        if self.game.do_prestige():
            App.get_running_app().show_float("ПРЕСТИЖ!", PURPLE)

    def update(self):
        costs = self.game.upgrade_costs()
        for key, w in self.rows.items():
            w['lvl'].text = f"Ур. {getattr(self.game, key)}"
            cost = costs[key]; can = self.game.can_buy(key)
            w['btn'].text = f"{cost}р"
            w['btn'].background_color = GREEN if can else GRAY
            w['btn'].disabled = not can
        self.prestige_btn.disabled = not self.game.prestige_available()
        self.prestige_btn.text = "Активировать" if self.game.prestige_available() else "Нужен 20 ур."

class AchievementsScreen(Screen):
    def __init__(self, game, **kw):
        super().__init__(**kw); self.game = game; self.icons = {}
        root = BoxLayout(orientation='vertical', padding=dp(6))
        scroll = ScrollView()
        box = GridLayout(cols=1, spacing=dp(4), size_hint_y=None)
        box.bind(minimum_height=box.setter('height'))
        scroll.add_widget(box); root.add_widget(scroll); self.add_widget(root)
        for key, (name, desc, reward) in ACHIEVEMENTS.items():
            card = BoxLayout(size_hint_y=None, height=dp(60), padding=dp(10), spacing=dp(8))
            with card.canvas.before:
                Color(*CARD); card._bg = Rectangle(pos=card.pos, size=card.size)
            card.bind(pos=lambda w,v: setattr(w._bg,'pos',v), size=lambda w,v: setattr(w._bg,'size',v))
            icon = Label(text="-", color=GRAY, font_size=sp(22), size_hint_x=0.15)
            info = BoxLayout(orientation='vertical', size_hint_x=0.7)
            info.add_widget(Label(text=name, color=WHITE, font_size=sp(13), bold=True,
                                halign='left', size_hint_y=0.55))
            info.add_widget(Label(text=desc, color=(0.6,0.6,0.6,1), font_size=sp(10),
                                halign='left', size_hint_y=0.45))
            rl = Label(text=f"+{reward}р", color=GREEN, font_size=sp(11), bold=True, size_hint_x=0.15)
            card.add_widget(icon); card.add_widget(info); card.add_widget(rl)
            self.icons[key] = icon; box.add_widget(card)

    def update(self):
        for key, icon in self.icons.items():
            if self.game.achievements.get(key):
                icon.text = "V"; icon.color = GREEN
            else:
                icon.text = "-"; icon.color = GRAY

class StatsScreen(Screen):
    def __init__(self, app, **kw):
        super().__init__(**kw); self.app = app
        root = BoxLayout(orientation='vertical', padding=dp(10))
        scroll = ScrollView()
        box = GridLayout(cols=1, spacing=dp(6), size_hint_y=None)
        box.bind(minimum_height=box.setter('height'))
        scroll.add_widget(box); root.add_widget(scroll); self.add_widget(root)
        self.labels = {}
        for key, name in [('total','Заработано'),('success','Взломов'),
                          ('fail','Провалов'),('boss','Боссов'),
                          ('ach','Достижений'),('cases','Кейсов'),
                          ('daily','Бонусов'),('prestige','Престижей'),
                          ('time','Время')]:
            row = BoxLayout(size_hint_y=None, height=dp(46), padding=dp(10))
            with row.canvas.before:
                Color(*CARD); row._bg = Rectangle(pos=row.pos, size=row.size)
            row.bind(pos=lambda w,v: setattr(w._bg,'pos',v), size=lambda w,v: setattr(w._bg,'size',v))
            row.add_widget(Label(text=name, color=WHITE, font_size=sp(13), halign='left', size_hint_x=0.6))
            v = Label(text="0", color=BLUE, font_size=sp(13), bold=True, halign='right', size_hint_x=0.4)
            row.add_widget(v); self.labels[key] = v; box.add_widget(row)
        btn_row = BoxLayout(size_hint_y=None, height=dp(48), spacing=dp(6))
        save_btn = mkbtn("Сохранить", GREEN); save_btn.bind(on_press=lambda *a: self.save())
        pause_btn = mkbtn("Пауза", ORANGE); pause_btn.bind(on_press=lambda *a: self.pause(pause_btn))
        tut_btn = mkbtn("Обучение", BLUE); tut_btn.bind(on_press=lambda *a: TutorialPopup(self.app).open())
        btn_row.add_widget(save_btn); btn_row.add_widget(pause_btn); btn_row.add_widget(tut_btn)
        box.add_widget(btn_row)

    def save(self):
        if self.app.game and self.app.game.save():
            self.app.game.log_msg("Сохранено")
            self.app.show_float("Сохранено", GREEN)

    def pause(self, btn):
        if not self.app.game: return
        self.app.game.paused = not self.app.game.paused
        btn.text = "Продолжить" if self.app.game.paused else "Пауза"
        btn.background_color = GREEN if self.app.game.paused else ORANGE

    def update(self):
        g = self.app.game
        if not g: return
        h = int(g.total_playtime // 3600); m = int((g.total_playtime % 3600) // 60)
        self.labels['total'].text = f"{int(g.total_earned):,}р".replace(',', ' ')
        self.labels['success'].text = str(g.checks_success)
        self.labels['fail'].text = str(g.checks_fail)
        self.labels['boss'].text = str(g.boss_defeated)
        self.labels['ach'].text = f"{sum(g.achievements.values())}/{len(ACHIEVEMENTS)}"
        self.labels['cases'].text = str(g.cases_opened)
        self.labels['daily'].text = str(g.daily_claims)
        self.labels['prestige'].text = str(g.prestige_level)
        self.labels['time'].text = f"{h}ч {m}м"

class GameScreen(Screen):
    def __init__(self, app, **kw):
        super().__init__(**kw); self.app = app
        root = BoxLayout(orientation='vertical')
        header = BoxLayout(size_hint_y=None, height=dp(56), padding=dp(8), spacing=dp(6))
        with header.canvas.before:
            Color(0.086, 0.129, 0.243, 1); header._bg = Rectangle(pos=header.pos, size=header.size)
        header.bind(pos=lambda w,v: setattr(w._bg,'pos',v), size=lambda w,v: setattr(w._bg,'size',v))
        self.money_lbl = Label(text="0р", color=GREEN, font_size=sp(15), bold=True, halign='left')
        self.money_lbl.bind(size=lambda l,s: setattr(l,'text_size',s))
        header.add_widget(self.money_lbl)
        self.lvl_lbl = Label(text="Ур.1", color=ORANGE, font_size=sp(12), bold=True)
        header.add_widget(self.lvl_lbl)
        self.bw_lbl = Label(text="100", color=BLUE, font_size=sp(12), bold=True)
        header.add_widget(self.bw_lbl)
        settings_hdr = Button(text="Настр.", background_normal='', background_color=BLUE,
                             font_size=sp(12), bold=True, size_hint_x=None, width=dp(56))
        settings_hdr.bind(on_press=self.open_settings); header.add_widget(settings_hdr)
        pause_hdr = Button(text="||", background_normal='', background_color=ORANGE,
                          font_size=sp(15), bold=True, size_hint_x=None, width=dp(44))
        pause_hdr.bind(on_press=lambda *a: self.toggle_pause(pause_hdr))
        header.add_widget(pause_hdr); self.pause_hdr = pause_hdr
        root.add_widget(header)
        self.tab_sm = ScreenManager()
        g = app.game
        self.sites_screen = SitesScreen(g, name='sites')
        self.upgrades_screen = UpgradesScreen(g, name='upgrades')
        self.ach_screen = AchievementsScreen(g, name='achievements')
        self.stats_screen = StatsScreen(app, name='stats')
        for s in [self.sites_screen, self.upgrades_screen, self.ach_screen, self.stats_screen]:
            self.tab_sm.add_widget(s)
        root.add_widget(self.tab_sm)
        nav = BoxLayout(size_hint_y=None, height=dp(58), spacing=dp(2))
        with nav.canvas.before:
            Color(0.086, 0.129, 0.243, 1); nav._bg = Rectangle(pos=nav.pos, size=nav.size)
        nav.bind(pos=lambda w,v: setattr(w._bg,'pos',v), size=lambda w,v: setattr(w._bg,'size',v))
        self.nav_btns = {}
        for key, label in [('sites','Сайты'),('upgrades','Прокачки'),
                           ('achievements','Ачивки'),('stats','Ещё')]:
            b = Button(text=f"{label}", background_normal='', background_color=(0,0,0,0),
                      color=GRAY, font_size=sp(10), bold=True)
            b.bind(on_press=lambda *a, k=key: self.switch_tab(k))
            nav.add_widget(b); self.nav_btns[key] = b
        root.add_widget(nav)
        self.switch_tab('sites')
        self.add_widget(root)

    def switch_tab(self, key):
        self.tab_sm.current = key
        for k, b in self.nav_btns.items():
            b.color = GREEN if k == key else GRAY

    def toggle_pause(self, btn):
        self.app.game.paused = not self.app.game.paused
        btn.text = ">" if self.app.game.paused else "||"
        btn.background_color = GREEN if self.app.game.paused else ORANGE

    def open_settings(self, *a):
        SettingsPopup(app=self.app, game=self.app.game).open()

    def update_ui(self):
        g = self.app.game
        if not g: return
        self.money_lbl.text = f"{int(g.money):,}р".replace(',', ' ')
        self.lvl_lbl.text = f"Ур.{g.level}" + (f" P{g.prestige_level}" if g.prestige_level else "")
        self.bw_lbl.text = f"{int(g.bandwidth)}/{g.max_bandwidth}"
        for s in [self.sites_screen, self.upgrades_screen, self.ach_screen, self.stats_screen]:
            try: s.update()
            except Exception as e: print("update err:", e)

class VPNTycoonApp(App):
    def build(self):
        self.title = "VPN Tycoon"
        self.game = None
        self._last_autosave = time.time()
        self.load_settings()
        self.sm = ScreenManager()
        self.start_screen = StartScreen(app=self, name='start')
        self.sm.add_widget(self.start_screen)
        Clock.schedule_interval(self.tick, 0.1)
        Clock.schedule_interval(self.update_ui, 0.1)
        return self.sm

    def get_slot_path(self, i):
        return os.path.join(self.user_data_dir, f"save_{i+1}.json")

    def load_settings(self):
        path = os.path.join(self.user_data_dir, 'settings.json')
        try:
            with open(path) as f: self.settings = json.load(f)
        except Exception:
            self.settings = {'autosave': True}
        self.settings.setdefault('autosave', True)

    def save_settings(self):
        path = os.path.join(self.user_data_dir, 'settings.json')
        try:
            with open(path, 'w') as f: json.dump(self.settings, f)
        except Exception as e: print("Settings save error:", e)

    def start_game(self, slot, load):
        path = self.get_slot_path(slot)
        if load:
            game = Game(path, slot_index=slot, load_from_disk=True)
        else:
            name = self.start_screen.name_input.text.strip() or 'Мой VPN'
            if len(name) > 20: name = name[:20]
            game = Game(path, vpn_name=name,
                       difficulty=self.start_screen.selected_difficulty,
                       slot_index=slot, load_from_disk=False)
            game.save()
        self.game = game
        if self.sm.has_screen('game'):
            if self.sm.current == 'game':
                self.sm.current = 'start'
            self.sm.remove_widget(self.sm.get_screen('game'))
        self.sm.add_widget(GameScreen(app=self, name='game'))
        self.sm.current = 'game'
        self._last_autosave = time.time()
        if not game.tutorial_done:
            Clock.schedule_once(lambda dt: TutorialPopup(self).open(), 0.5)

    def return_to_menu(self):
        if self.sm.has_screen('game') and self.sm.current == 'game':
            self.sm.current = 'start'
        if self.game:
            self.game.save()
            self.game = None
        if self.sm.has_screen('game'):
            self.sm.remove_widget(self.sm.get_screen('game'))
        self.start_screen.refresh()

    def tick(self, dt):
        if not self.game or self.game.paused: return
        self.game.update(dt)
        now = time.time()
        if self.settings['autosave'] and now - self._last_autosave > 30:
            self._last_autosave = now
            self.game.save()

    def update_ui(self, dt):
        if self.game and self.sm.current == 'game':
            s = self.sm.get_screen('game')
            if hasattr(s, 'update_ui'): s.update_ui()

    def show_float(self, text, color):
        try:
            target = self.sm.current_screen if self.sm and self.sm.current_screen else None
            if target is None: return
            lbl = Label(text=text, color=color, font_size=sp(18), bold=True,
                       size_hint=(None, None), size=(dp(240), dp(40)))
            lbl.pos = (Window.width // 2 - dp(120), Window.height * 0.6)
            target.add_widget(lbl)
            anim = Animation(y=lbl.y + dp(60), opacity=0, duration=0.8)
            def _cleanup(a, w):
                try:
                    if w.parent: w.parent.remove_widget(w)
                except Exception: pass
            anim.bind(on_complete=_cleanup)
            anim.start(lbl)
        except Exception as e:
            print("float error:", e)

    def on_pause(self):
        if self.game: self.game.save()
        self.save_settings()
        return True

    def on_resume(self): pass

    def on_stop(self):
        if self.game: self.game.save()
        self.save_settings()

if __name__ == '__main__':
    Window.clearcolor = BG
    VPNTycoonApp().run()