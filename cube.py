from kivy.uix.widget import Widget
from kivy.graphics import Color, Line
from kivy.clock import Clock
import math

class RotatingCube(Widget):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.size = (100, 100)
        self.pos_hint = {'center_x': 0.1, 'center_y': 0.5}
        self.angle = 0
        self.rotation_event = None
    
    def start_rotation(self):
        self.rotation_event = Clock.schedule_interval(self.rotate, 1/60)
    
    def stop_rotation(self):
        if self.rotation_event:
            self.rotation_event.cancel()
    
    def rotate(self, dt):
        self.angle += 5
        if self.angle >= 360:
            self.angle = 0
        self.canvas.clear()
        self.draw_cube()
    
    def draw_cube(self):
        with self.canvas:
            Color(0, 0.33, 1, 1)
            
            cx = self.center_x
            cy = self.center_y
            size = 25
            
            angle_x = math.radians(self.angle)
            angle_y = math.radians(self.angle * 0.7)
            
            vertices = [
                (-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1),
                (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)
            ]
            edges = [
                (0, 1), (1, 2), (2, 3), (3, 0),
                (4, 5), (5, 6), (6, 7), (7, 4),
                (0, 4), (1, 5), (2, 6), (3, 7)
            ]
            
            projected = []
            for x, y, z in vertices:
                y1 = y * math.cos(angle_x) - z * math.sin(angle_x)
                z1 = y * math.sin(angle_x) + z * math.cos(angle_x)
                x2 = x * math.cos(angle_y) + z1 * math.sin(angle_y)
                z2 = -x * math.sin(angle_y) + z1 * math.cos(angle_y)
                
                scale = 200 / (200 + z2)
                px = x2 * scale * size
                py = y1 * scale * size
                projected.append((cx + px, cy + py))
            
            for edge in edges:
                p1 = projected[edge[0]]
                p2 = projected[edge[1]]
                Line(points=[p1[0], p1[1], p2[0], p2[1]], width=2)