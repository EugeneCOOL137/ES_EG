import random
from kivy.uix.label import Label
from kivy.graphics import Color, PushMatrix, PopMatrix, Rotate
from kivy.clock import Clock
from kivy.core.window import Window

LEFT_EQUATIONS = [
    "2x + 5 = 15", "3(x - 2) = 9", "x / 4 + 1 = 3", "5x - 10 = 0",
    "2(x + 3) = 4x", "7 - 2x = 1", "4x + 8 = 20", "x/2 - 3 = 1"
]

RIGHT_EQUATIONS = [
    "x² - 5x + 6 = 0", "sin(x) = 0.5", "log₂(x) = 4", "√(x + 3) = 5",
    "eˣ - 2 = 0", "cos(2x) = 0", "x³ - 8 = 0", "tan(x) = 1"
]

BOTTOM_EQUATIONS = LEFT_EQUATIONS + RIGHT_EQUATIONS

class FlyingEquation(Label):
    def __init__(self, text, side, **kwargs):
        super().__init__(**kwargs)
        self.text = text
        self.side = side
        self.font_size = '14sp'
        self.bold = True
        self.size_hint = (None, None)
        
        # Обновляем текстуру для получения размера
        self.texture_update()
        
        if side == 'left':
            self.color = (0, 0.33, 1, 1)  # Синий
            self.x = random.randint(10, 80)
            self.y = Window.height + 50
            self.speed = 1.5
            # Поворот на 90 градусов
            with self.canvas.before:
                PushMatrix()
                self.rot = Rotate(angle=90, origin=self.center)
            with self.canvas.after:
                PopMatrix()
            # Меняем ширину и высоту для повёрнутого текста
            self.size = (self.texture.height + 10, self.texture.width + 10)
            self.bind(pos=self._update_rot_origin, size=self._update_rot_origin)
        elif side == 'right':
            self.color = (0, 0.33, 1, 1)  # Синий
            self.x = Window.width - random.randint(10, 120)
            self.y = -50
            self.speed = 1.5
            # Поворот на -90 градусов
            with self.canvas.before:
                PushMatrix()
                self.rot = Rotate(angle=-90, origin=self.center)
            with self.canvas.after:
                PopMatrix()
            self.size = (self.texture.height + 10, self.texture.width + 10)
            self.bind(pos=self._update_rot_origin, size=self._update_rot_origin)
        else:
            self.color = (0.53, 0.53, 0.53, 1)  # Серый
            self.x = random.randint(100, Window.width - 200)
            self.y = -50
            self.speed = 2.0
            self.size = (self.texture.width + 10, self.texture.height + 10)

    def _update_rot_origin(self, *args):
        self.rot.origin = self.center

class FlyingEquationsManager:
    def __init__(self, parent):
        self.parent = parent
        self.equations = []
        
        Clock.schedule_interval(self.spawn_left, 1.5)
        Clock.schedule_interval(self.spawn_right, 1.5)
        Clock.schedule_interval(self.spawn_bottom, 0.5)
        Clock.schedule_interval(self.update_all, 1/60)

    def spawn_left(self, dt):
        text = random.choice(LEFT_EQUATIONS)
        eq = FlyingEquation(text, 'left')
        self.parent.add_widget(eq)
        self.equations.append(eq)

    def spawn_right(self, dt):
        text = random.choice(RIGHT_EQUATIONS)
        eq = FlyingEquation(text, 'right')
        self.parent.add_widget(eq)
        self.equations.append(eq)

    def spawn_bottom(self, dt):
        text = random.choice(BOTTOM_EQUATIONS)
        eq = FlyingEquation(text, 'bottom')
        self.parent.add_widget(eq)
        self.equations.append(eq)

    def update_all(self, dt):
        alive = []
        for eq in self.equations:
            if eq.side == 'left':
                eq.y -= eq.speed
                if eq.y < -100:
                    self.parent.remove_widget(eq)
                    continue
            elif eq.side == 'right':
                eq.y += eq.speed
                if eq.y > Window.height + 100:
                    self.parent.remove_widget(eq)
                    continue
            else:
                eq.y += eq.speed
                if eq.y > Window.height + 50:
                    self.parent.remove_widget(eq)
                    continue
            alive.append(eq)
        self.equations = alive