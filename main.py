from kivy.app import App
from kivy.core.window import Window
from kivy.clock import Clock
from kivy.uix.screenmanager import ScreenManager, Screen

from splash import SplashScreen
from interface import MainScreen


class SplashWrapper(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'splash'
        self.add_widget(SplashScreen())


class MainWrapper(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.name = 'main'
        self.add_widget(MainScreen())


class ESAEGApp(App):
    def build(self):
        self.title = 'ES_EG'
        Window.clearcolor = (1, 1, 1, 1)

        # Создаём менеджер экранов
        sm = ScreenManager()
        sm.add_widget(SplashWrapper())
        sm.add_widget(MainWrapper())

        # Через 3 секунды переключаемся на главный экран
        Clock.schedule_once(lambda dt: self._switch(sm), 3)

        return sm

    def _switch(self, sm):
        print("Switch: переключаемся на главный экран")
        sm.current = 'main'  # <-- ПРАВИЛЬНЫЙ СПОСОБ


if __name__ == '__main__':
    ESAEGApp().run()