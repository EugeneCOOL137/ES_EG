import os
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.image import Image
from kivy.uix.widget import Widget
from kivy.graphics import Color, Rectangle, Line
from kivy.core.window import Window
from kivy.clock import Clock

from logic import EquationSolver
from translations import TEMPLATES
from flying_equations import FlyingEquationsManager
from cube import RotatingCube


class MainScreen(FloatLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size_hint = (1, 1)
        self.current_lang = 'ru'

        # Белый фон всего экрана
        with self.canvas:
            Color(1, 1, 1, 1)
            self.bg_rect = Rectangle(size=Window.size, pos=self.pos)
        self.bind(size=self._update_bg, pos=self._update_bg)

        # Основной контейнер по центру
        self.main_layout = BoxLayout(
            orientation='vertical',
            padding=20,
            spacing=15,
            size_hint=(0.85, 0.9),
            pos_hint={'center_x': 0.5, 'center_y': 0.5}
        )
        self.add_widget(self.main_layout)

        # --- ШАПКА (ES / EG) ---
        header = BoxLayout(orientation='vertical', size_hint=(1, 0.15), spacing=2)

        es_label = Label(text='ES', font_size='45sp', bold=True, color=(0, 0.33, 1, 1))
        header.add_widget(es_label)

        # Сплошная синяя линия
        line_widget = Widget(size_hint=(1, 0.1))
        with line_widget.canvas:
            Color(0, 0.33, 1, 1)
            self.line_rect = Rectangle(size=line_widget.size, pos=line_widget.pos)
        line_widget.bind(pos=self._update_line, size=self._update_line)
        header.add_widget(line_widget)

        eg_label = Label(text='EG', font_size='45sp', bold=True, color=(0, 0.33, 1, 1))
        header.add_widget(eg_label)

        self.main_layout.add_widget(header)

        # --- ПОЛЕ ВВОДА И КНОПКА ---
        input_row = BoxLayout(size_hint=(1, 0.1), spacing=10)

        self.input_field = TextInput(
            hint_text=TEMPLATES[self.current_lang]['placeholder'],
            font_size='18sp',
            multiline=False,
            background_color=(1, 1, 1, 1),
            foreground_color=(0, 0, 0, 1),
            cursor_color=(0, 0.33, 1, 1),
            padding=[10, 10, 10, 10]
        )
        self.input_field.background_normal = ''
        self.input_field.background_active = ''

        # Синяя линия под полем ввода
        with self.input_field.canvas.after:
            Color(0, 0.33, 1, 1)
            self.input_line = Line(points=[
                self.input_field.x, self.input_field.y,
                self.input_field.x + self.input_field.width, self.input_field.y
            ], width=2)
        self.input_field.bind(pos=self._update_input_line, size=self._update_input_line)

        # Обработка Enter
        self.input_field.bind(on_text_validate=self.solve_equation)

        # Маленькая кнопка-стрелка
        self.solve_btn = Button(
            text='->',
            font_size='28sp',
            bold=True,
            background_color=(0, 0.33, 1, 1),
            color=(1, 1, 1, 1)
        )
        self.solve_btn.background_normal = ''
        self.solve_btn.background_down = ''
        self.solve_btn.bind(on_press=self.solve_equation)

        input_row.add_widget(self.input_field)
        input_row.add_widget(self.solve_btn)
        self.main_layout.add_widget(input_row)

        # --- ОБЛАСТЬ ВЫВОДА (ТЕПЕРЬ TextInput для копирования) ---
        scroll = ScrollView(
            size_hint=(1, 0.65),
            bar_width=6,
            bar_color=(0, 0.33, 1, 0.5),
            scroll_type=['bars', 'content']
        )

        # Используем TextInput вместо Label — теперь текст можно выделять и копировать
        self.result_text = TextInput(
            text='',
            font_size='16sp',
            readonly=True,           # <-- только чтение
            background_color=(1, 1, 1, 1),
            foreground_color=(0, 0, 0, 1),
            cursor_color=(0, 0, 0, 0), # невидимый курсор
            padding=[10, 10, 10, 10],
            size_hint=(1, None),
            multiline=True
        )
        self.result_text.background_normal = ''
        self.result_text.background_active = ''
        # Автоматическая высота под содержимое
        self.result_text.bind(
            on_text=lambda *a: self._resize_result()
        )

        scroll.add_widget(self.result_text)
        self.main_layout.add_widget(scroll)

        # --- КНОПКА ЯЗЫКА ---
        self.lang_button = Button(
            text=TEMPLATES[self.current_lang]['lang_btn'],
            font_size='14sp',
            bold=True,
            size_hint=(0.1, 0.06),
            pos_hint={'right': 0.95, 'top': 0.95},
            background_color=(1, 1, 1, 1),
            color=(0, 0.33, 1, 1)
        )
        self.lang_button.background_normal = ''
        with self.lang_button.canvas.before:
            Color(0, 0.33, 1, 1)
            self.lang_border = Line(
                rectangle=self.lang_button.pos + self.lang_button.size, width=2
            )
        self.lang_button.bind(pos=self._update_lang_border, size=self._update_lang_border)
        self.lang_button.bind(on_press=self.toggle_language)
        self.add_widget(self.lang_button)

        # --- АРТ ---
        art_path = 'assets/sword_guy.png'
        if os.path.exists(art_path):
            print(f"Art: Файл найден, загружаем {art_path}")
            self.art = Image(
                source=art_path,
                size_hint=(0.2, 0.2),
                pos_hint={'right': 0.98, 'bottom': 0.02},
                allow_stretch=True,
                keep_ratio=True
            )
            self.add_widget(self.art)
        else:
            print(f"Art: ФАЙЛ НЕ НАЙДЕН! Путь: {os.path.abspath(art_path)}")

        # --- АНИМАЦИИ ---
        self.flying_manager = FlyingEquationsManager(self)

        self.cube = RotatingCube(
            size_hint=(None, None),
            size=(80, 80),
            pos_hint={'center_x': 0.5, 'center_y': 0.5}
        )
        self.cube.opacity = 0
        self.add_widget(self.cube)

    def _resize_result(self):
        # Пересчитываем высоту поля вывода под содержимое
        self.result_text.height = max(
            100,
            self.result_text.minimum_height
        )

    # --- Вспомогательные функции ---
    def _update_bg(self, instance, value):
        self.bg_rect.pos = instance.pos
        self.bg_rect.size = instance.size

    def _update_line(self, instance, value):
        self.line_rect.pos = instance.pos
        self.line_rect.size = instance.size

    def _update_input_line(self, instance, value):
        self.input_line.points = [
            instance.x, instance.y,
            instance.x + instance.width, instance.y
        ]

    def _update_lang_border(self, instance, value):
        self.lang_border.rectangle = instance.pos + instance.size

    # --- ЛОГИКА ---
    def toggle_language(self, instance):
        self.current_lang = 'en' if self.current_lang == 'ru' else 'ru'
        self.lang_button.text = TEMPLATES[self.current_lang]['lang_btn']
        self.input_field.hint_text = TEMPLATES[self.current_lang]['placeholder']

    def solve_equation(self, instance):
        # ВАЖНО: очищаем от переносов строк и лишних символов
        eq = self.input_field.text.strip().replace('\n', '').replace('\r', '')
        
        if not eq:
            return

        self.input_field.text = ''
        self.input_field.focus = False

        # Показываем кубик
        self.cube.opacity = 1
        self.cube.start_rotation()

        # Выводим уравнение
        self.result_text.text += f"> {eq}\n\n"

        # "Обработка..."
        Clock.schedule_once(lambda dt: self.show_processing(), 0.4)

        # Решаем
        result = EquationSolver.solve(eq)

        # Показываем результат
        Clock.schedule_once(lambda dt: self.show_result(result), 0.8)

    def show_processing(self):
        self.result_text.text += f"{TEMPLATES[self.current_lang]['processing']}\n"

    def show_result(self, result):
        self.cube.opacity = 0
        self.cube.stop_rotation()

        t = TEMPLATES[self.current_lang]

        if result['type'] == 'lang_command':
            self.toggle_language(None)
            self.result_text.text += f"{t['lang_changed']}\n\n"
        elif result['type'] == 'solved':
            self.result_text.text += "\n".join(result['steps']) + "\n\n"
            self.result_text.text += f"{t['answer_label']} {result['answer']}\n"
            self.result_text.text += f"{t['check_label']} {result['check']}\n\n"
        elif result['type'] == 'evaluated':
            self.result_text.text += f"{t['answer_label']} {result['answer']}\n\n"
        elif result['type'] == 'error':
            # Более понятное сообщение об ошибке
            msg = result['message']
            if 'EOF in multi-line' in msg:
                msg = "Незакрытая скобка или лишний символ. Проверь уравнение!"
            self.result_text.text += f"{t['error_label']} {msg}\n\n"