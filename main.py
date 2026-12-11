import os
os.environ['KIVY_AUDIO'] = 'sdl2'
import math, struct, wave, threading
from kivy.app import App
from kivy.clock import Clock 
from kivy.core.audio import SoundLoader
from kivy.core.window import Window 
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button 
from kivy.uix.floatlayout import FloatLayout 
from kivy.uix.label import Label 

NAMES = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
LOW, COUNT, RATE = 60, 25, 22050          # C4 .. C6
WHITE = [0, 2, 4, 5, 7, 9, 11]
SONGS = {
    'Twinkle': 'C4 C4 G4 G4 A4 A4 G4 F4 F4 E4 E4 D4 D4 C4',
    "Mary's Lamb": 'E4 D4 C4 D4 E4 E4 E4 D4 D4 D4 E4 G4 G4 '
                   'E4 D4 C4 D4 E4 E4 E4 E4 D4 D4 E4 D4 C4',
    'Ode to Joy': 'E4 E4 F4 G4 G4 F4 E4 D4 C4 C4 D4 E4 E4 D4 D4',
    'Birthday': 'G4 G4 A4 G4 C5 B4 G4 G4 A4 G4 D5 C5 '
                'G4 G4 G5 E5 C5 B4 A4 F5 F5 E5 C5 D5 C5',
}


def midi(n):
    return NAMES.index(n[:-1]) + 12 * (int(n[-1]) + 1)
    
    
def name(m):
    return NAMES[m % 12] + str(m // 12 - 1)
    
    
def make_wav(path, m):
    f = 440 * 2 ** ((m - 69) / 12)
    n = int(RATE * 1.4)
    vals = []
    for i in range(n):
        t = i / RATE
        env = math.exp(-3 * t) * min(1, i / 200)
        s = (math.sin(6.2832 * f * t) + .4 * math.sin(12.5664 * f * t)
             + .15 * math.sin(18.8496 * f * t)) * env * .5
        vals.append(int(s * 20000))
    with wave.open(path, 'wb') as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(RATE)
        w.writeframes(struct.pack('<%dh' % n, *vals))
        
        
class Key(Button):
    def __init__(self, m, black, **kw):
        super().__init__(**kw)
        self.m = m
        self.base = (.1, .1, .1, 1) if black else (1, 1, 1, 1)
        self.background_normal = self.background_down = ''
        self.background_color = self.base 
        self.always_release = True
        self.text = name(m)
        self.color = (1, 1, 1, 1) if black else (0, 0, 0, 1)
        self.font_size = '15sp' if black else '20sp'
        self.halign, self.valign, self.padding_y = 'center', 'bottom', 12
        self.bind(size=lambda *a: setattr(self, 'text_size', self.size))
        
        
class PianoApp(App):
    def build(self):
        Window.clearcolor = (.1, .1, .12, 1)
        self.snd, self.keys, self.song, self.pos, self.idx = {}, {}, None, 0, 0
        self.order = [None] + list(SONGS)
        root = BoxLayout(orientation='vertical', padding=6, spacing=6)
        top = BoxLayout(size_hint_y=.22, spacing=8)
        self.btn = Button(text='Free play', size_hint_x=.18, on_press=self.next_song)
        self.lbl = Label(markup=True, font_size='20sp', halign='left', valign='middle')
        self.lbl.bind(size=lambda *a: setattr(self.lbl, 'text_size', self.lbl.size))
        top.add_widget(self.btn)
        top.add_widget(self.lbl)
        board = FloatLayout()
        whites = [m for m in range(LOW, LOW + COUNT) if m % 12 in WHITE]
        w = 1 / len(whites)
        blacks = []
        for i, m in enumerate(whites):
            self.add_key(board, m, False, (w - .003, 1), {'x': i * w + .0015, 'y': 0})
            if m + 1 < LOW + COUNT and (m + 1) % 12 not in WHITE:
                blacks.append((i, m + 1))
        for i, m in blacks:
            self.add_key(board, m, True, (w * .6, .6), {'x': (i + 1) * w - w * .3, 'y': .4})
        root.add_widget(top)
        root.add_widget(board)
        return root
        
    def add_key(self, board, m, black, size, pos):
        k = Key(m, black, size_hint=size, pos_hint=pos)
        k.bind(on_press=self.press, on_release=lambda k: self.refresh())
        self.keys[m] = k
        board.add_widget(k)
        
    def on_start(self):
        self.lbl.text = 'Preparing sounds...'
        threading.Thread(target=self.prep, daemon=True).start()
        
    def path(self, m):
        return os.path.join(self.user_data_dir, 'n%d.wav' % m)
        
    def prep(self):
        for m in range(LOW, LOW + COUNT):
            if not os.path.exists(self.path(m)):
                make_wav(self.path(m), m)
        Clock.schedule_once(self.load)
        
    def load(self, dt):
        for m in range(LOW, LOW + COUNT):
            self.snd[m] = SoundLoader.load(self.path(m))
        self.refresh()
        
    def next_song(self, *a):
        self.idx = (self.idx + 1) % len(self.order)
        self.set_song()
        
    def set_song(self):
        n = self.order[self.idx]
        self.btn.text = n or 'Free play'
        self.song = [midi(x) for x in SONGS[n].split()] if n else None
        self.pos = 0
        self.refresh()
        
    def press(self, k):
        s = self.snd.get(k.m)
        if s:
            s.stop()
            s.play()
        if self.song and self.pos < len(self.song) and k.m == self.song[self.pos]:
            self.pos += 1
            if self.pos == len(self.song):
                Clock.schedule_once(lambda dt: self.set_song(), 2)
        self.refresh()
        k.background_color = (.55, .75, 1, 1)
        
    def refresh(self):
        for k in self.keys.values():
            k.background_color = k.base 
        if not self.song:
            self.lbl.text = 'Tap any key, or pick a song with the button'
            return 
        if self.pos >= len(self.song):
            self.lbl.text = '[b]Well done![/b]'
            return 
        self.keys[self.song[self.pos]].background_color = (1, .8, .2, 1)
        parts = []
        for i, m in enumerate(self.song):
            n = name(m)
            if i < self.pos:
                parts.append('[color=666666]%s[/color]' % n)
            elif i == self.pos:
                parts.append('[b][color=ffd633]%s[/color][/b]' % n)
            else:
                parts.append(n)
        self.lbl.text = ' '.join(parts)
        
        
PianoApp().run()

