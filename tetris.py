#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Консольная игра "Тетрис" с использованием библиотеки Curses
Разработано согласно техническому заданию
"""

import curses
import random
import time
import math

# Настройка цветов для фигур
COLORS = {
    'I': 1,  # Голубой
    'O': 2,  # Желтый
    'T': 3,  # Фиолетовый
    'S': 4,  # Зеленый
    'Z': 5,  # Красный
    'J': 6,  # Синий
    'L': 7   # Оранжевый
}

# Определения всех фигур и их поворотов
PIECES = {
    'I': [
        [['I', 'I', 'I', 'I']],
        [['I'], ['I'], ['I'], ['I']]
    ],
    'O': [
        [['O', 'O'], ['O', 'O']]
    ],
    'T': [
        [[' ', 'T', ' '], ['T', 'T', 'T']],
        [['T', ' '], ['T', 'T'], ['T', ' ']],
        [['T', 'T', 'T'], [' ', 'T', ' ']],
        [[' ', 'T'], ['T', 'T'], [' ', 'T']]
    ],
    'S': [
        [[' ', 'S', 'S'], ['S', 'S', ' ']],
        [['S', ' '], ['S', 'S'], [' ', 'S']]
    ],
    'Z': [
        [['Z', 'Z', ' '], [' ', 'Z', 'Z']],
        [[' ', 'Z'], ['Z', 'Z'], ['Z', ' ']]
    ],
    'J': [
        [['J', ' ', ' '], ['J', 'J', 'J']],
        [['J', 'J'], ['J', ' '], ['J', ' ']],
        [['J', 'J', 'J'], [' ', ' ', 'J']],
        [[' ', 'J'], [' ', 'J'], ['J', 'J']]
    ],
    'L': [
        [[' ', ' ', 'L'], ['L', 'L', 'L']],
        [['L', ' '], ['L', ' '], ['L', 'L']],
        [['L', 'L', 'L'], ['L', ' ', ' ']],
        [['L', 'L'], [' ', 'L'], [' ', 'L']]
    ]
}

class TetrisGame:
    def __init__(self):
        # Игровое поле 20x10
        self.GRID_WIDTH = 10
        self.GRID_HEIGHT = 20
        self.GRID = [[None for _ in range(self.GRID_WIDTH)] for _ in range(self.GRID_HEIGHT)]
        
        # Игровые переменные
        self.CURRENT_PIECE = None
        self.NEXT_PIECE = None
        self.SCORE = 0
        self.LINES_CLEARED = 0
        self.LEVEL = 1
        self.GAME_OVER = False
        self.FALL_SPEED = 1.0  # секунды между падениями
        self.last_fall_time = time.monotonic()
        
        # Настройка экрана
        self.stdscr = None
        self.setup_curses()
        
    def setup_curses(self):
        """Настройка окружения Curses"""
        self.stdscr = curses.initscr()
        curses.noecho()
        curses.cbreak()
        curses.start_color()
        curses.use_default_colors()
        
        # Настройка цветовых пар
        for piece_type, color_id in COLORS.items():
            if piece_type == 'I':
                curses.init_pair(color_id, curses.COLOR_CYAN, -1)
            elif piece_type == 'O':
                curses.init_pair(color_id, curses.COLOR_YELLOW, -1)
            elif piece_type == 'T':
                curses.init_pair(color_id, curses.COLOR_MAGENTA, -1)
            elif piece_type == 'S':
                curses.init_pair(color_id, curses.COLOR_GREEN, -1)
            elif piece_type == 'Z':
                curses.init_pair(color_id, curses.COLOR_RED, -1)
            elif piece_type == 'J':
                curses.init_pair(color_id, curses.COLOR_BLUE, -1)
            elif piece_type == 'L':
                curses.init_pair(color_id, curses.COLOR_WHITE, -1)
        
        # Отключение блокировки ввода
        self.stdscr.nodelay(True)
        self.stdscr.keypad(True)
        
        # Скрытие курсора
        curses.curs_set(0)
        
    def generate_new_piece(self):
        """Генерация новой фигуры"""
        if self.NEXT_PIECE is None:
            self.NEXT_PIECE = random.choice(list(PIECES.keys()))
        
        piece_type = self.NEXT_PIECE
        self.NEXT_PIECE = random.choice(list(PIECES.keys()))
        
        # Начальная позиция (центр верхней части)
        x = self.GRID_WIDTH // 2 - 1
        y = 0
        
        # Проверка на Game Over
        if self.check_collision(piece_type, x, y, 0):
            self.GAME_OVER = True
            return
        
        self.CURRENT_PIECE = {
            'type': piece_type,
            'x': x,
            'y': y,
            'rotation': 0
        }
        
    def check_collision(self, piece_type, x, y, rotation):
        """Проверка столкновений"""
        piece_data = PIECES[piece_type][rotation]
        
        for row_idx, row in enumerate(piece_data):
            for col_idx, cell in enumerate(row):
                if cell != ' ':
                    new_x = x + col_idx
                    new_y = y + row_idx
                    
                    # Проверка границ
                    if (new_x < 0 or new_x >= self.GRID_WIDTH or 
                        new_y >= self.GRID_HEIGHT):
                        return True
                    
                    # Проверка столкновения с другими фигурами
                    if new_y >= 0 and self.GRID[new_y][new_x] is not None:
                        return True
        
        return False
    
    def move_piece(self, dx, dy):
        """Перемещение фигуры"""
        if self.CURRENT_PIECE is None:
            return
            
        new_x = self.CURRENT_PIECE['x'] + dx
        new_y = self.CURRENT_PIECE['y'] + dy
        
        if not self.check_collision(self.CURRENT_PIECE['type'], new_x, new_y, self.CURRENT_PIECE['rotation']):
            self.CURRENT_PIECE['x'] = new_x
            self.CURRENT_PIECE['y'] = new_y
            return True
        return False
    
    def rotate_piece(self):
        """Поворот фигуры"""
        if self.CURRENT_PIECE is None:
            return
            
        piece_type = self.CURRENT_PIECE['type']
        current_rotation = self.CURRENT_PIECE['rotation']
        next_rotation = (current_rotation + 1) % len(PIECES[piece_type])
        
        if not self.check_collision(piece_type, self.CURRENT_PIECE['x'], self.CURRENT_PIECE['y'], next_rotation):
            self.CURRENT_PIECE['rotation'] = next_rotation
    
    def lock_piece(self):
        """Закрепление фигуры на поле"""
        if self.CURRENT_PIECE is None:
            return
            
        piece_data = PIECES[self.CURRENT_PIECE['type']][self.CURRENT_PIECE['rotation']]
        
        for row_idx, row in enumerate(piece_data):
            for col_idx, cell in enumerate(row):
                if cell != ' ':
                    grid_x = self.CURRENT_PIECE['x'] + col_idx
                    grid_y = self.CURRENT_PIECE['y'] + row_idx
                    
                    if 0 <= grid_x < self.GRID_WIDTH and 0 <= grid_y < self.GRID_HEIGHT:
                        self.GRID[grid_y][grid_x] = self.CURRENT_PIECE['type']
        
        self.CURRENT_PIECE = None
        self.clear_lines()
        self.generate_new_piece()
    
    def clear_lines(self):
        """Очистка заполненных линий"""
        lines_to_clear = []
        
        for y in range(self.GRID_HEIGHT):
            if all(cell is not None for cell in self.GRID[y]):
                lines_to_clear.append(y)
        
        if lines_to_clear:
            # Удаление заполненных линий
            for y in sorted(lines_to_clear, reverse=True):
                del self.GRID[y]
                self.GRID.insert(0, [None for _ in range(self.GRID_WIDTH)])
            
            # Обновление счета
            cleared_count = len(lines_to_clear)
            self.LINES_CLEARED += cleared_count
            
            # Подсчет очков (классическая система Тетрис)
            if cleared_count == 1:
                self.SCORE += 100 * self.LEVEL
            elif cleared_count == 2:
                self.SCORE += 300 * self.LEVEL
            elif cleared_count == 3:
                self.SCORE += 500 * self.LEVEL
            elif cleared_count == 4:
                self.SCORE += 800 * self.LEVEL  # Тетрис!
            
            # Повышение уровня каждые 10 линий
            self.LEVEL = (self.LINES_CLEARED // 10) + 1
            self.FALL_SPEED = max(0.1, 1.0 - (self.LEVEL - 1) * 0.1)
    
    def draw_grid(self):
        """Отрисовка игрового поля"""
        try:
            # Рамка игрового поля
            self.stdscr.addstr(0, 0, "+" + "--" * self.GRID_WIDTH + "+")
            
            for y in range(self.GRID_HEIGHT):
                self.stdscr.addstr(y + 1, 0, "|")
                for x in range(self.GRID_WIDTH):
                    cell = self.GRID[y][x]
                    if cell is not None:
                        self.stdscr.addstr(y + 1, x * 2 + 1, "[]", curses.color_pair(COLORS[cell]))
                    else:
                        self.stdscr.addstr(y + 1, x * 2 + 1, "  ")
                self.stdscr.addstr(y + 1, self.GRID_WIDTH * 2 + 1, "|")
            
            self.stdscr.addstr(self.GRID_HEIGHT + 1, 0, "+" + "--" * self.GRID_WIDTH + "+")
        except curses.error:
            # Игнорируем ошибки отрисовки для совместимости
            pass
    
    def draw_piece(self):
        """Отрисовка текущей фигуры"""
        if self.CURRENT_PIECE is None:
            return
            
        try:
            piece_data = PIECES[self.CURRENT_PIECE['type']][self.CURRENT_PIECE['rotation']]
            
            for row_idx, row in enumerate(piece_data):
                for col_idx, cell in enumerate(row):
                    if cell != ' ':
                        screen_x = (self.CURRENT_PIECE['x'] + col_idx) * 2 + 1
                        screen_y = self.CURRENT_PIECE['y'] + row_idx + 1
                        
                        if 0 <= screen_y <= self.GRID_HEIGHT:
                            self.stdscr.addstr(screen_y, screen_x, "[]", curses.color_pair(COLORS[self.CURRENT_PIECE['type']]))
        except curses.error:
            # Игнорируем ошибки отрисовки для совместимости
            pass
    
    def draw_next_piece(self):
        """Отрисовка следующей фигуры"""
        if self.NEXT_PIECE is None:
            return
            
        try:
            # Позиция для отображения следующей фигуры
            start_x = self.GRID_WIDTH * 2 + 5
            start_y = 2
            
            self.stdscr.addstr(start_y, start_x, "Следующая фигура:")
            
            piece_data = PIECES[self.NEXT_PIECE][0]  # Первый поворот
            
            for row_idx, row in enumerate(piece_data):
                for col_idx, cell in enumerate(row):
                    if cell != ' ':
                        self.stdscr.addstr(start_y + row_idx + 2, start_x + col_idx * 2, "[]", curses.color_pair(COLORS[self.NEXT_PIECE]))
        except curses.error:
            # Игнорируем ошибки отрисовки для совместимости
            pass
    
    def draw_score(self):
        """Отрисовка счета и уровня"""
        try:
            start_x = self.GRID_WIDTH * 2 + 5
            start_y = 10
            
            self.stdscr.addstr(start_y, start_x, f"Счет: {self.SCORE}")
            self.stdscr.addstr(start_y + 1, start_x, f"Уровень: {self.LEVEL}")
            self.stdscr.addstr(start_y + 2, start_x, f"Линии: {self.LINES_CLEARED}")
            
            # Управление
            self.stdscr.addstr(start_y + 5, start_x, "Управление:")
            self.stdscr.addstr(start_y + 6, start_x, "← → - движение")
            self.stdscr.addstr(start_y + 7, start_x, "↑ - поворот")
            self.stdscr.addstr(start_y + 8, start_x, "↓ - быстрое падение")
            self.stdscr.addstr(start_y + 9, start_x, "Пробел - мгновенное падение")
            self.stdscr.addstr(start_y + 10, start_x, "Q - выход")
        except curses.error:
            # Игнорируем ошибки отрисовки для совместимости
            pass
    
    def handle_input(self, char):
        """Обработка ввода пользователя"""
        if char == ord('q') or char == ord('Q') or char == 27:  # Q или ESC
            self.GAME_OVER = True
        elif char == curses.KEY_LEFT:
            self.move_piece(-1, 0)
        elif char == curses.KEY_RIGHT:
            self.move_piece(1, 0)
        elif char == curses.KEY_UP:
            self.rotate_piece()
        elif char == curses.KEY_DOWN:
            self.move_piece(0, 1)
        elif char == ord(' '):  # Пробел - hard drop
            while self.move_piece(0, 1):
                pass
            self.lock_piece()
    
    def main_loop(self):
        """Основной игровой цикл"""
        self.generate_new_piece()
        
        while not self.GAME_OVER:
            # Обработка ввода
            try:
                char = self.stdscr.getch()
                if char != -1:  # -1 означает отсутствие ввода
                    self.handle_input(char)
            except:
                pass
            
            # Автоматическое падение
            current_time = time.monotonic()
            if current_time - self.last_fall_time >= self.FALL_SPEED:
                if not self.move_piece(0, 1):
                    self.lock_piece()
                self.last_fall_time = current_time
            
            # Отрисовка
            self.stdscr.clear()
            self.draw_grid()
            self.draw_piece()
            self.draw_next_piece()
            self.draw_score()
            self.stdscr.refresh()
            
            # Небольшая задержка для плавности
            time.sleep(0.05)
        
        # Game Over
        try:
            self.stdscr.clear()
            self.stdscr.addstr(self.GRID_HEIGHT // 2 - 1, self.GRID_WIDTH - 2, "GAME OVER")
            self.stdscr.addstr(self.GRID_HEIGHT // 2, self.GRID_WIDTH - 2, f"Финальный счет: {self.SCORE}")
            self.stdscr.addstr(self.GRID_HEIGHT // 2 + 1, self.GRID_WIDTH - 2, "Нажмите любую клавишу для выхода...")
            self.stdscr.refresh()
        except curses.error:
            # Игнорируем ошибки отрисовки для совместимости
            pass
        
        # Ожидание нажатия клавиши
        self.stdscr.nodelay(False)
        self.stdscr.getch()
    
    def cleanup(self):
        """Завершение игры"""
        if self.stdscr:
            curses.endwin()

def main():
    """Главная функция"""
    game = TetrisGame()
    try:
        game.main_loop()
    except KeyboardInterrupt:
        pass
    finally:
        game.cleanup()

if __name__ == "__main__":
    main()
