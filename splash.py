from kivy.uix.floatlayout import FloatLayout
from kivy.uix.label import Label
from kivy.uix.image import Image
from kivy.graphics import Color, Rectangle


class SplashScreen(FloatLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        # Белый фон на весь экран
        with self.canvas.before:
            Color(1, 1, 1, 1)
            self.bg_rect = Rectangle(pos=self.pos, size=self.size)
        self.bind(pos=self._update_bg, size=self._update_bg)

        # Логотип по центру (большой)
        try:
            logo = Image(
                source='assets/logo.png',
                size_hint=(0.85, 0.7),
                pos_hint={'center_x': 0.5, 'center_y': 0.55},
                allow_stretch=True,
                keep_ratio=True
            )
            print("Splash: Логотип загружен")
        except Exception as e:
            print(f"Splash: Ошибка логотипа: {e}")
            logo = Label(
                text='[ES_EG]',
                font_size='80sp',
                color=(0, 0.33, 1, 1),
                pos_hint={'center_x': 0.5, 'center_y': 0.55},
                markup=True
            )

        self.add_widget(logo)

        # Текст ES_EG внизу
        title = Label(
            text='ES_EG',
            font_size='60sp',
            bold=True,
            color=(0, 0.33, 1, 1),
            pos_hint={'center_x': 0.5, 'center_y': 0.2}
        )
        self.add_widget(title)

    def _update_bg(self, instance, value):
        self.bg_rect.pos = self.pos
        self.bg_rect.size = self.size