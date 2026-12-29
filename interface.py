#Eugene Sidorov:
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
        self.typewriter_event = None

        # Белый фон
        with self.canvas:
            Color(1, 1, 1, 1)
            self.bg_rect = Rectangle(size=Window.size, pos=self.pos)
        self.bind(size=self._update_bg, pos=self._update_bg)

        # Основной контейнер
        self.main_layout = BoxLayout(
            orientation='vertical',
            padding=20,
            spacing=15,
            size_hint=(0.85, 0.9),
            pos_hint={'center_x': 0.5, 'center_y': 0.5}
        )
        self.add_widget(self.main_layout)

        # --- ШАПКА ---
        header = BoxLayout(orientation='vertical', size_hint=(1, 0.15), spacing=2)
        es_label = Label(text='ES', font_size='45sp', bold=True, color=(0, 0.33, 1, 1))
        header.add_widget(es_label)
        
        line_widget = Widget(size_hint=(1, 0.1))
        with line_widget.canvas:
            Color(0, 0.33, 1, 1)
            self.line_rect = Rectangle(size=line_widget.size, pos=line_widget.pos)
        line_widget.bind(pos=self._update_line, size=self._update_line)
        header.add_widget(line_widget)
        
        eg_label = Label(text='EG', font_size='45sp', bold=True, color=(0, 0.33, 1, 1))
        header.add_widget(eg_label)
        self.main_layout.add_widget(header)

        # --- ВВОД ---
        input_row = BoxLayout(size_hint=(1, 0.1), spacing=10)
        self.input_field = TextInput(
            hint_text=TEMPLATES[self.current_lang]['placeholder'],
            font_size='18sp', multiline=False,
            background_color=(1, 1, 1, 1), foreground_color=(0, 0, 0, 1),
            cursor_color=(0, 0.33, 1, 1), padding=[10, 10, 10, 10]
        )
        self.input_field.background_normal = ''
        self.input_field.background_active = ''
        with self.input_field.canvas.after:
            Color(0, 0.33, 1, 1)
            self.input_line = Line(points=[
                self.input_field.x, self.input_field.y,
                self.input_field.x + self.input_field.width, self.input_field.y
            ], width=2)
        self.input_field.bind(pos=self._update_input_line, size=self._update_input_line)
        self.input_field.bind(on_text_validate=self.solve_equation)

        self.solve_btn = Button(
            text='->', font_size='28sp', bold=True,
            background_color=(0, 0.33, 1, 1), color=(1, 1, 1, 1)
        )
        self.solve_btn.background_normal = ''
        self.solve_btn.background_down = ''
        self.solve_btn.bind(on_press=self.solve_equation)

        input_row.add_widget(self.input_field)
        input_row.add_widget(self.solve_btn)
        self.main_layout.add_widget(input_row)

        # --- ОБЛАСТЬ ВЫВОДА (с сохранением ссылки на ScrollView) ---
        self.scroll_view = ScrollView(
            size_hint=(1, 0.65), bar_width=6,
            bar_color=(0, 0.33, 1, 0.5), scroll_type=['bars', 'content']
        )
        self.result_text = TextInput(
            text='', font_size='16sp', readonly=True,
            background_color=(1, 1, 1, 1), foreground_color=(0, 0, 0, 1),
            cursor_color=(0, 0, 0, 0), padding=[10, 10, 10, 10],
            size_hint=(1, None), multiline=True
        )
        self.result_text.background_normal = ''
        self.result_text.background_ac

Eugene Sidorov:
tive = ''
        self.result_text.bind(on_text=lambda *a: self._resize_result())
        self.scroll_view.add_widget(self.result_text)
        self.main_layout.add_widget(self.scroll_view)

        # --- КНОПКА ЯЗЫКА ---
        self.lang_button = Button(
            text=TEMPLATES[self.current_lang]['lang_btn'], font_size='14sp', bold=True,
            size_hint=(0.1, 0.06), pos_hint={'right': 0.95, 'top': 0.95},
            background_color=(1, 1, 1, 1), color=(0, 0.33, 1, 1)
        )
        self.lang_button.background_normal = ''
        with self.lang_button.canvas.before:
            Color(0, 0.33, 1, 1)
            self.lang_border = Line(rectangle=self.lang_button.pos + self.lang_button.size, width=2)
        self.lang_button.bind(pos=self._update_lang_border, size=self._update_lang_border)
        self.lang_button.bind(on_press=self.toggle_language)
        self.add_widget(self.lang_button)

        # --- АРТ ---
        art_path = 'assets/sword_guy.png'
        if os.path.exists(art_path):
            self.art = Image(source=art_path, size_hint=(0.2, 0.2), pos_hint={'right': 0.98, 'bottom': 0.02})
            self.add_widget(self.art)

        # --- АНИМАЦИИ ---
        self.flying_manager = FlyingEquationsManager(self)
        self.cube = RotatingCube(size_hint=(None, None), size=(80, 80), pos_hint={'center_x': 0.5, 'center_y': 0.5})
        self.cube.opacity = 0
        self.add_widget(self.cube)

    def _resize_result(self):
        self.result_text.height = max(100, self.result_text.minimum_height)

    def _update_bg(self, instance, value):
        self.bg_rect.pos = instance.pos; self.bg_rect.size = instance.size
    def _update_line(self, instance, value):
        self.line_rect.pos = instance.pos; self.line_rect.size = instance.size
    def _update_input_line(self, instance, value):
        self.input_line.points = [instance.x, instance.y, instance.x + instance.width, instance.y]
    def _update_lang_border(self, instance, value):
        self.lang_border.rectangle = instance.pos + instance.size

    def toggle_language(self, instance):
        self.current_lang = 'en' if self.current_lang == 'ru' else 'ru'
        self.lang_button.text = TEMPLATES[self.current_lang]['lang_btn']
        self.input_field.hint_text = TEMPLATES[self.current_lang]['placeholder']

    def solve_equation(self, instance):
        eq = self.input_field.text.strip().replace('\n', '').replace('\r', '')
        if not eq: return
        self.input_field.text = ''
        self.input_field.focus = False

        if self.typewriter_event:
            self.typewriter_event.cancel()

        self.cube.opacity = 1
        self.cube.start_rotation()
        self.result_text.text += f"> {eq}\n\n"

        Clock.schedule_once(lambda dt: self.show_processing(), 0.4)
        result = EquationSolver.solve(eq)
        Clock.schedule_once(lambda dt: self.start_typewriter(result), 0.8)

    def show_processing(self):
        self.result_text.text += f"{TEMPLATES[self.current_lang]['processing']}\n"

    # --- ПЕЧАТНАЯ МАШИНКА (ИСПРАВЛЕНА) ---
    def start_typewriter(self, result):
        self.cube.opacity = 0
        self.cube.stop_rotation()
        
        t = TEMPLATES[self.current_lang]
        text_to_print = ""
        
        if result['type'] == 'lang_command':
            self.toggle_language(None)
            text_to_print = f"{t['lang_changed']}\n\n"
        elif result['type'] == 'solved':
            text_to_print = "\n".join(result['steps']) + "\n\n"
            text_to_print += f"{t['answer_label']} {result['answer']}\n"
            text_to_print += f"{t['check_label']} {result['check']}\n\n"
        elif result['type'] == 'evaluated':
            text_to_print = f"{t['answer_label']} {result['answer']}\n\n"
        elif result['type'] == 'error':
            msg = result['message']
            if 'EOF in multi-line' in msg:
                msg = "Незакрытая скобка или лишний символ. Проверь уравнение!"
            text_to_print

Eugene Sidorov:
= f"{t['error_label']} {msg}\n\n"

        self.typewriter_queue = text_to_print
        self.typewriter_index = 0
        # Скорость: 0.03 секунды на 1 символ (комфортное чтение)
        self.typewriter_event = Clock.schedule_interval(self.type_step, 0.03)

    def type_step(self, dt):
        if self.typewriter_index < len(self.typewriter_queue):
            # Печатаем по 1 символу
            chunk = self.typewriter_queue[self.typewriter_index]
            self.result_text.text += chunk
            self.typewriter_index += 1
            
            # Автопрокрутка вниз, чтобы видеть текущий шаг
            self.scroll_view.scroll_y = 0
        else:
            self.typewriter_event.cancel()
            self.typewriter_event = None
            return False
