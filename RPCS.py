import tkinter as tk
from tkinter import ttk, messagebox
import math
import time
import numpy as np
from dataclasses import dataclass
from typing import Tuple, List, Optional

@dataclass
class Position:
    x: float
    y: float

class Robot:
    def __init__(self, name: str, initial_position: Position = Position(0, 0)):
        self.name = name
        self.current_position = initial_position
        self.target_position = initial_position
        self.velocity = 0.1  # скорость перемещения
        self.is_moving = False
        self.trajectory = []  # история перемещений
        self.reached_target = True  # флаг достижения цели
        
    def set_target(self, target: Position):
        self.target_position = target
        self.trajectory.append(Position(self.current_position.x, self.current_position.y))
        self.reached_target = False
        self.is_moving = True
        
    def calculate_distance(self) -> float:
        dx = self.target_position.x - self.current_position.x
        dy = self.target_position.y - self.current_position.y
        return math.sqrt(dx**2 + dy**2)
    
    def move_step(self) -> bool:
        if self.reached_target:
            return True
            
        distance = self.calculate_distance()
        
        if distance < self.velocity:
            self.current_position.x = self.target_position.x
            self.current_position.y = self.target_position.y
            self.is_moving = False
            self.reached_target = True
            return True
            
        dx = self.target_position.x - self.current_position.x
        dy = self.target_position.y - self.current_position.y
        
        if distance > 0:
            dx /= distance
            dy /= distance
            
        self.current_position.x += dx * self.velocity
        self.current_position.y += dy * self.velocity

        return False

class RobotController:
    def __init__(self):
        self.robots = {}
        self.obstacles = []
        
    def add_robot(self, name: str, position: Position) -> bool:
        if name in self.robots:
            return False
        self.robots[name] = Robot(name, position)
        return True
    
    def remove_robot(self, name: str) -> bool:
        if name in self.robots:
            del self.robots[name]
            return True
        return False
    
    def set_robot_target(self, name: str, target: Position) -> bool:
        if name in self.robots:
            self.robots[name].set_target(target)
            return True
        return False
    
    def update_positions(self):
        for robot in self.robots.values():
            if robot.is_moving:
                robot.move_step()

class RobotGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Система управления позиционированием роботов")
        self.root.geometry("800x600")
        self.root.resizable(False, False)
        self.root.iconbitmap('https://4.downloader.disk.yandex.ru/preview/acd390cc004892da2a8eed6baad5bf4dd5d4cee824917199fc2e4b20918dc347/inf/TkaDdPF4hesV1P5VGOuCCHWaVaUHYS88r-HOGwbwvc7ycRciqFkD9RSh_EMMc9oIexODbAH8bP20kA50lpT5IA%3D%3D?uid=912121722&filename=0cf739d0b0a1d.ico&disposition=inline&hash=&limit=0&content_type=image%2Fjpeg&owner_uid=912121722&tknv=v3&size=1303x648')
        
        self.controller = RobotController()
        self.setup_ui()
        
        self.update_loop()
    
    def setup_ui(self):
        # Основной фрейм
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Конфигурация сетки
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Панель управления
        control_frame = ttk.LabelFrame(main_frame, text="Управление роботами", padding="5")
        control_frame.grid(row=0, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 10))
        
        # Поля ввода для нового робота
        ttk.Label(control_frame, text="Имя робота:").grid(row=0, column=0, sticky=tk.W)
        self.robot_name_entry = ttk.Entry(control_frame, width=15)
        self.robot_name_entry.grid(row=0, column=1, padx=(5, 15))
        
        ttk.Label(control_frame, text="Начальная позиция X:").grid(row=0, column=2, sticky=tk.W)
        self.start_x_entry = ttk.Entry(control_frame, width=10)
        self.start_x_entry.insert(0, "0")
        self.start_x_entry.grid(row=0, column=3, padx=5)
        
        ttk.Label(control_frame, text="Y:").grid(row=0, column=4, sticky=tk.W)
        self.start_y_entry = ttk.Entry(control_frame, width=10)
        self.start_y_entry.insert(0, "0")
        self.start_y_entry.grid(row=0, column=5, padx=5)
        
        ttk.Button(control_frame, text="Добавить робота", 
                  command=self.add_robot).grid(row=0, column=6, padx=5)
        
        # Поля для установки цели
        ttk.Label(control_frame, text="Цель X:").grid(row=1, column=0, sticky=tk.W)
        self.target_x_entry = ttk.Entry(control_frame, width=10)
        self.target_x_entry.insert(0, "10")
        self.target_x_entry.grid(row=1, column=1, padx=5)
        
        ttk.Label(control_frame, text="Y:").grid(row=1, column=2, sticky=tk.W)
        self.target_y_entry = ttk.Entry(control_frame, width=10)
        self.target_y_entry.insert(0, "10")
        self.target_y_entry.grid(row=1, column=3, padx=5)
        
        ttk.Button(control_frame, text="Установить цель", 
                  command=self.set_target).grid(row=1, column=4, padx=5)
        
        # Кнопка для остановки всех роботов
        ttk.Button(control_frame, text="Остановить всех", 
                  command=self.stop_all_robots).grid(row=1, column=5, padx=5)
        
        # Список роботов
        robots_frame = ttk.LabelFrame(main_frame, text="Список роботов", padding="5")
        robots_frame.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), padx=(0, 10))
        
        self.robots_listbox = tk.Listbox(robots_frame, width=25)
        self.robots_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        button_frame = ttk.Frame(robots_frame)
        button_frame.grid(row=1, column=0, pady=5)
        
        ttk.Button(button_frame, text="Удалить робота", 
                  command=self.remove_robot).grid(row=0, column=0, padx=2)
        
        ttk.Button(button_frame, text="Информация", 
                  command=self.show_robot_info).grid(row=0, column=1, padx=2)
        
        # Холст для отображения
        self.canvas_frame = ttk.LabelFrame(main_frame, text="Визуализация", padding="5")
        self.canvas_frame.grid(row=1, column=1, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.canvas = tk.Canvas(self.canvas_frame, width=1000, height=900, bg='white') #500 400
        self.canvas.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Конфигурация размеров
        robots_frame.rowconfigure(0, weight=1)
        robots_frame.columnconfigure(0, weight=1)
        self.canvas_frame.rowconfigure(0, weight=1)
        self.canvas_frame.columnconfigure(0, weight=1)
        main_frame.rowconfigure(1, weight=1)
        main_frame.columnconfigure(1, weight=1)
    
    def validate_coordinates(self, x: float, y: float) -> bool:
        return -11 <= x <= 14 and -12 <= y <= 9
    
    def add_robot(self):
        name = self.robot_name_entry.get().strip()
        if not name:
            messagebox.showerror("Ошибка", "Введите имя робота")
            return
            
        try:
            x = float(self.start_x_entry.get())
            y = float(self.start_y_entry.get())
        except ValueError:
            messagebox.showerror("Ошибка", "Некорректные координаты")
            return
        
        if not self.validate_coordinates(x, y):
            messagebox.showerror("Ошибка", "Координаты вне допустимого диапазона:\nX: от -11 до 14\nY: от -12 до 9")
            return
        
        if self.controller.add_robot(name, Position(x, y)):
            self.robots_listbox.insert(tk.END, name)
            self.draw_robots()
            self.robot_name_entry.delete(0, tk.END)
        else:
            messagebox.showerror("Ошибка", "Робот с таким именем уже существует")
    
    def remove_robot(self):
        selection = self.robots_listbox.curselection()
        if selection:
            name = self.robots_listbox.get(selection[0])
            if self.controller.remove_robot(name):
                self.robots_listbox.delete(selection[0])
                self.draw_robots()
    
    def set_target(self):
        selection = self.robots_listbox.curselection()
        if not selection:
            messagebox.showerror("Ошибка", "Выберите робота")
            return
        
        try:
            x = float(self.target_x_entry.get())
            y = float(self.target_y_entry.get())
        except ValueError:
            messagebox.showerror("Ошибка", "Некорректные координаты цели")
            return
        
        if not self.validate_coordinates(x, y):
            messagebox.showerror("Ошибка", "Координаты вне допустимого диапазона:\nX: от -11 до 14\nY: от -12 до 9")
            return
        
        name = self.robots_listbox.get(selection[0])
        if self.controller.set_robot_target(name, Position(x, y)):
            self.draw_robots()
    
    def stop_all_robots(self):
        for robot in self.controller.robots.values():
            robot.is_moving = False
            robot.reached_target = True
    
    def show_robot_info(self):
        selection = self.robots_listbox.curselection()
        if not selection:
            messagebox.showerror("Ошибка", "Выберите робота")
            return
            
        name = self.robots_listbox.get(selection[0])
        robot = self.controller.robots[name]
        
        info = (f"Робот: {robot.name}\n"
                f"Текущая позиция: ({robot.current_position.x:.2f}, {robot.current_position.y:.2f})\n"
                f"Целевая позиция: ({robot.target_position.x:.2f}, {robot.target_position.y:.2f})\n"
                f"Расстояние до цели: {robot.calculate_distance():.2f}\n"
                f"Статус: {'Движется' if robot.is_moving else 'Остановлен'}")
        
        messagebox.showinfo("Информация о роботе", info)
    
    def draw_robots(self):
        self.canvas.delete("all")
        
        # Масштабирование координат для отображения
        scale = 20
        offset_x, offset_y = 250, 200
        
        # Отрисовка сетки для удобства
        for i in range(-12, 18):
            x = i * scale + offset_x
            self.canvas.create_line(x, 0, x, 900, fill='lightgray', dash=(1, 1))
            y = i * scale + offset_y
            self.canvas.create_line(0, y, 1000, y, fill='lightgray', dash=(1, 1))
        
        # Оси координат
        self.canvas.create_line(offset_x, 0, offset_x, 500, fill='black', arrow=tk.FIRST)
        self.canvas.create_line(0, offset_y, 550, offset_y, fill='black', arrow=tk.LAST)
        
        # Подписи осей
        self.canvas.create_text(offset_x + 10, 20, text="Y", font=("Arial", 10, "bold"))
        self.canvas.create_text(540, offset_y - 10, text="X", font=("Arial", 10, "bold"))
        
        for robot in self.controller.robots.values():
            display_x = robot.current_position.x * scale + offset_x
            display_y = -robot.current_position.y * scale + offset_y
            
            target_display_x = robot.target_position.x * scale + offset_x
            target_display_y = -robot.target_position.y * scale + offset_y
            
            # Отрисовка текущей позиции (робот)
            x1 = display_x - 8
            y1 = display_y - 8
            x2 = display_x + 8
            y2 = display_y + 8
            
            color = 'green' if not robot.is_moving else 'blue'
            self.canvas.create_oval(x1, y1, x2, y2, fill=color, tags="robot")
            self.canvas.create_text(x1, y1-15, text=robot.name, tags="label")
            
            # Отрисовка целевой позиции
            tx1 = target_display_x - 6
            ty1 = target_display_y - 6
            tx2 = target_display_x + 6
            ty2 = target_display_y + 6
            
            target_color = 'darkgreen' if robot.reached_target else 'red'
            self.canvas.create_rectangle(tx1, ty1, tx2, ty2, outline=target_color, fill='', width=2, tags="target")
            
            # Отрисовка линии от робота к цели
            self.canvas.create_line(
                display_x, display_y,
                target_display_x, target_display_y,
                fill='orange', dash=(2, 2), tags="direction"
            )
    
    def update_loop(self):
        self.controller.update_positions()
        self.draw_robots()
        self.root.after(25, self.update_loop)

def main():
    root = tk.Tk()
    app = RobotGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()