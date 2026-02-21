import random
import time
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
import random

class BaseGame:
    def start(self):
        raise NotImplementedError

    def handle(self, text):
        raise NotImplementedError
    
class TicTacToeGame(BaseGame):
    def __init__(self):
        self.board = [" " for _ in range(9)]
        self.finished = False

    def start(self):
        return "🎮 Крестики-нолики!\nТы играешь ❌", self.get_markup()

    def get_markup(self):
        keyboard = []

        for row in range(3):
            row_buttons = []
            for col in range(3):
                index = row * 3 + col
                cell = self.board[index]

                text = cell if cell != " " else "⬜"
                row_buttons.append(
                    InlineKeyboardButton(text, callback_data=f"ttt_{index}")
                )
            keyboard.append(row_buttons)

        return InlineKeyboardMarkup(keyboard)

    def player_move(self, index):
        if self.finished:
            return "Игра уже завершена.", self.get_markup()

        if self.board[index] != " ":
            return "Эта клетка уже занята!", self.get_markup()

        self.board[index] = "❌"

        if self.check_winner("❌"):
            self.finished = True
            return "🎉 Ты победил!", self.get_markup()

        if " " not in self.board:
            self.finished = True
            return "🤝 Ничья!", self.get_markup()

        # Ход бота
        empty_cells = [i for i, v in enumerate(self.board) if v == " "]
        bot_move = random.choice(empty_cells)
        self.board[bot_move] = "⭕"

        if self.check_winner("⭕"):
            self.finished = True
            return "😈 Бот победил!", self.get_markup()

        if " " not in self.board:
            self.finished = True
            return "🤝 Ничья!", self.get_markup()

        return "Твой ход ❌", self.get_markup()

    def check_winner(self, symbol):
        win_patterns = [
            [0,1,2], [3,4,5], [6,7,8],
            [0,3,6], [1,4,7], [2,5,8],
            [0,4,8], [2,4,6]
        ]

        for pattern in win_patterns:
            if all(self.board[i] == symbol for i in pattern):
                return True
        return False


# ==========================================================
# УГАДАЙ ЧИСЛО
# ==========================================================

class GuessNumberGame(BaseGame):
    def __init__(self):
        self.number = random.randint(1, 100)
        self.attempts = 0

    def start(self):
        return "🎲 Я загадал число от 1 до 100.\nПопробуй угадать!"

    def handle(self, text):
        try:
            guess = int(text)
        except ValueError:
            return "Введи число."

        self.attempts += 1

        if guess < self.number:
            return "🔼 Больше!"
        elif guess > self.number:
            return "🔽 Меньше!"
        else:
            return f"🎉 Ты угадал за {self.attempts} попыток!", True


# ==========================================================
# ПРАВДА ИЛИ ЛОЖЬ
# ==========================================================

class TruthOrFalseGame(BaseGame):
    statements = [
        ("Столица Германии — Берлин", True),
        ("5 * 5 = 20", False),
        ("Вода кипит при 100°C", True),
        ("Python создан в 2015 году", False),
    ]

    def __init__(self):
        self.statement, self.correct_answer = random.choice(self.statements)

    def start(self):
        return f"❓ Правда или ложь?\n\n{self.statement}\n\nОтветь: правда или ложь"

    def handle(self, text):
        user_answer = text.lower().strip()

        if user_answer not in ["правда", "ложь"]:
            return "Напиши 'правда' или 'ложь'."

        correct = (
            (user_answer == "правда" and self.correct_answer) or
            (user_answer == "ложь" and not self.correct_answer)
        )

        if correct:
            return "✅ Верно!", True
        else:
            return "❌ Неверно!", True


# ==========================================================
# МАТЕМАТИЧЕСКИЙ ЧЕЛЛЕНДЖ
# ==========================================================

class MathChallengeGame(BaseGame):
    def __init__(self):
        self.a = random.randint(1, 20)
        self.b = random.randint(1, 20)
        self.correct_answer = self.a + self.b
        self.start_time = time.time()

    def start(self):
        return f"⏳ Реши как можно быстрее:\n\n{self.a} + {self.b} = ?"

    def handle(self, text):
        try:
            user_answer = int(text)
        except ValueError:
            return "Введи число."

        elapsed = round(time.time() - self.start_time, 2)

        if user_answer == self.correct_answer:
            return f"✅ Верно! Время: {elapsed} сек.", True
        else:
            return f"❌ Неверно! Ответ: {self.correct_answer}", True


# ==========================================================
# GAME MANAGER
# ==========================================================

class GameManager:
    def __init__(self):
        self.active_games = {}  # user_id -> Game instance

    def start_game(self, user_id, game_type):
        if game_type == "guess":
            game = GuessNumberGame()
        elif game_type == "truth":
            game = TruthOrFalseGame()
        elif game_type == "math":
            game = MathChallengeGame()
        elif game_type == "ttt":
            game = TicTacToeGame()
            self.active_games[user_id] = game
            return game.start()
        else:
            return "Неизвестная игра."

    def handle_message(self, user_id, text):
        if user_id not in self.active_games:
            return None

        game = self.active_games[user_id]
        result = game.handle(text)

        # Если игра возвращает кортеж — значит она завершена
        if isinstance(result, tuple):
            message, finished = result
            if finished:
                del self.active_games[user_id]
            return message

        return result

    def cancel_game(self, user_id):
        if user_id in self.active_games:
            del self.active_games[user_id]
            return "Игра отменена."
        return "У тебя нет активной игры."

    def handle_ttt_move(self, user_id, index):
        if user_id not in self.active_games:
            return None

        game = self.active_games[user_id]

        if not isinstance(game, TicTacToeGame):
            return None

        result = game.player_move(index)

        if game.finished:
            del self.active_games[user_id]

        return result
# создаём глобальный менеджер
game_manager = GameManager()