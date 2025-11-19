import tkinter as tk
from tkinter import simpledialog, messagebox, filedialog
import random
import time
from datetime import datetime
import json

# -----------------------------
# Advanced Hangman - Tkinter GUI with Categories & Hints
# -----------------------------

WORDS = [
    {"word": "DANGAL", "category": "Hindi Movie", "hints": ["Based on wrestling", "Aamir Khan played the lead"]},
    {"word": "SHOLAY", "category": "Hindi Movie", "hints": ["Classic Bollywood", "Features Veeru & Jai"]},
    {"word": "SRK", "category": "Actor", "hints": ["King of Bollywood", "Starred in Dilwale Dulhania Le Jayenge"]},
    {"word": "KATRINA KAIF", "category": "Actor", "hints": ["Famous actress", "Starred in Tiger Zinda Hai"]},
    {"word": "FERRARI", "category": "Car", "hints": ["Italian sports car", "Expensive luxury brand"]},
    {"word": "ROYAL ENFIELD", "category": "Bike", "hints": ["Famous cruiser bike", "Originated in UK"]},
    {"word": "TAJ MAHAL", "category": "Place", "hints": ["Wonder of the world", "Located in Agra"]},
    {"word": "MESSI", "category": "Sports", "hints": ["Famous footballer", "Played for Barcelona & PSG"]},
    # Add more words here
]

HISTORY_FILE = "hangman_history.json"

class HangmanGame(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("🎯 Advanced Hangman")
        self.geometry("900x650")
        self.minsize(800, 600)
        self.configure(bg="#0b1020")

        self.bind_all("<Key>", self.key_input)

        self.word_info = None
        self.guessed = set()
        self.wrong = 0
        self.max_wrong = 6
        self.round_start_time = None
        self.moves = []
        self.history = self.load_history()

        self.build_ui()
        self.ask_player_and_start()

    def build_ui(self):
        self.columnconfigure(0, weight=3)
        self.columnconfigure(1, weight=2)
        self.rowconfigure(1, weight=1)

        # Header
        header = tk.Frame(self, bg="#081026", height=80)
        header.grid(row=0, column=0, columnspan=2, sticky="ew")
        header.grid_propagate(False)

        self.title_label = tk.Label(header, text="🎯 Advanced Hangman", font=("Segoe UI", 20, "bold"), fg="#ffd86b", bg="#081026")
        self.title_label.grid(row=0, column=0, padx=20, pady=20, sticky="w")

        self.player_label = tk.Label(header, text="Player: -", font=("Segoe UI", 12), fg="#e6eef8", bg="#081026")
        self.player_label.grid(row=0, column=1, padx=10)

        self.timer_label = tk.Label(header, text="Time: 00:00", font=("Segoe UI", 12), fg="#c6ffd8", bg="#081026")
        self.timer_label.grid(row=0, column=2, padx=10)

        self.reset_btn = tk.Button(header, text="⟲ New Game", command=self.reset_game, bg="#2b6cb0", fg="white", relief="flat", padx=10, pady=5)
        self.reset_btn.grid(row=0, column=3, padx=10)

        self.export_btn = tk.Button(header, text="⬇ Export History", command=self.export_history, bg="#2b6cb0", fg="white", relief="flat", padx=10, pady=5)
        self.export_btn.grid(row=0, column=4, padx=10)

        # Left Panel (canvas + word + hints)
        left = tk.Frame(self, bg="#071021")
        left.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")

        self.canvas = tk.Canvas(left, bg="#071021", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, pady=10)

        self.word_var = tk.StringVar(value="_ _ _ _ _")
        self.word_label = tk.Label(left, textvariable=self.word_var, font=("Consolas", 28, "bold"), fg="#e6faff", bg="#071021")
        self.word_label.pack(pady=10)

        self.info_var = tk.StringVar(value="Guess letters using keyboard or buttons.")
        self.info_label = tk.Label(left, textvariable=self.info_var, font=("Segoe UI", 11), fg="#b9c6d9", bg="#071021")
        self.info_label.pack(pady=4)

        self.category_var = tk.StringVar(value="Category: -")
        self.category_label = tk.Label(left, textvariable=self.category_var, font=("Segoe UI", 11, "italic"), fg="#7fffd4", bg="#071021")
        self.category_label.pack(pady=4)

        self.hint_var = tk.StringVar(value="Hints will appear here")
        self.hint_label = tk.Label(left, textvariable=self.hint_var, font=("Segoe UI", 11, "italic"), fg="#ffd86b", bg="#071021")
        self.hint_label.pack(pady=4)

        # Right Panel (stats and history)
        right = tk.Frame(self, bg="#061020")
        right.grid(row=1, column=1, padx=10, pady=10, sticky="nsew")

        tk.Label(right, text="Stats", font=("Segoe UI", 14, "bold"), fg="#ffd86b", bg="#061020").pack(anchor="w", padx=10, pady=6)
        self.score_var = tk.StringVar(value="Wins: 0 | Losses: 0")
        tk.Label(right, textvariable=self.score_var, font=("Segoe UI", 11), fg="#dfefff", bg="#061020").pack(anchor="w", padx=10)

        tk.Label(right, text="Moves", font=("Segoe UI", 12, "bold"), fg="#ffd86b", bg="#061020").pack(anchor="w", padx=10, pady=(10,0))
        self.moves_box = tk.Listbox(right, bg="#071428", fg="#e6f7ff", width=40, height=12, bd=0, highlightthickness=0)
        self.moves_box.pack(padx=10, pady=6)

        tk.Label(right, text="History", font=("Segoe UI", 12, "bold"), fg="#ffd86b", bg="#061020").pack(anchor="w", padx=10, pady=(10,0))
        self.history_box = tk.Listbox(right, bg="#071428", fg="#e6f7ff", width=40, height=6, bd=0, highlightthickness=0)
        self.history_box.pack(padx=10, pady=6)

    def ask_player_and_start(self):
        name = simpledialog.askstring("Player Name", "Enter your name:", parent=self)
        if not name:
            name = "Anonymous"
        self.player = name
        self.player_label.config(text=f"Player: {self.player}")
        self.reset_board()
        self.update_timer()

    def key_input(self, event):
        key = event.char.upper()
        if key.isalpha() and len(key) == 1:
            self.guess_letter(key)

    def reset_game(self):
        if messagebox.askyesno("New Game", "Start a new game?"):
            self.reset_board()

    def reset_board(self):
        self.word_info = random.choice(WORDS)
        self.guessed.clear()
        self.wrong = 0
        self.moves.clear()
        self.round_start_time = time.time()
        self.category_var.set(f"Category: {self.word_info['category']}")
        self.info_var.set("Good luck! Use keyboard or buttons to guess.")
        self.hint_var.set(f"Main hint: {self.word_info['hints'][0]}")
        self.update_word_display()
        self.clear_canvas()
        self.draw_gallows()
        self.moves_box.delete(0, tk.END)

    def update_word_display(self):
        display = ' '.join([ch if ch in self.guessed else '_' for ch in self.word_info['word'].upper()])
        self.word_var.set(display)

    def guess_letter(self, ch):
        if ch in self.guessed:
            return
        timestamp = datetime.now().strftime('%H:%M:%S')
        self.guessed.add(ch)
        self.moves.insert(0, (ch, timestamp))
        self.moves_box.insert(0, f"{timestamp} - {ch}")

        if ch in self.word_info['word'].upper():
            self.info_var.set(f"✅ '{ch}' is correct!")
            self.flash_label(True)
            self.update_word_display()
            if all(letter in self.guessed or letter==' ' for letter in self.word_info['word'].upper()):
                self.end_round(True)
        else:
            self.wrong += 1
            self.info_var.set(f"❌ '{ch}' is wrong! ({self.wrong}/{self.max_wrong})")
            self.flash_label(False)
            self.animate_wrong()
            # Show next hint related to word
            if self.wrong < len(self.word_info['hints']):
                self.hint_var.set(f"Hint: {self.word_info['hints'][self.wrong]}")
            if self.wrong > self.max_wrong:
                self.end_round(False)

    # --- Flash label, draw_gallows, animate_wrong, draw parts, end_round, history functions ---
    # Keep same as previous UI version

    def flash_label(self, correct=True):
        orig = self.word_label.cget('fg')
        color = '#7fffd4' if correct else '#ff7f7f'
        self.word_label.config(fg=color)
        self.after(300, lambda: self.word_label.config(fg=orig))

    def clear_canvas(self):
        self.canvas.delete('all')

    def draw_gallows(self):
        c = self.canvas
        c.delete('all')
        w, h = c.winfo_width(), c.winfo_height()
        if w == 1:
            w, h = 520, 360
        c.create_line(w*0.1, h*0.9, w*0.4, h*0.9, fill='#8b5e3c', width=6)
        c.create_line(w*0.2, h*0.9, w*0.2, h*0.1, fill='#caa472', width=6)
        c.create_line(w*0.2, h*0.1, w*0.6, h*0.1, fill='#caa472', width=6)
        c.create_line(w*0.6, h*0.1, w*0.6, h*0.2, fill='#f8f3d4', width=3)

    def animate_wrong(self):
        parts = [self.draw_head, self.draw_body, self.draw_left_arm, self.draw_right_arm, self.draw_left_leg, self.draw_right_leg]
        if self.wrong <= len(parts):
            parts[self.wrong - 1]()

    def draw_head(self):
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
        self.canvas.create_oval(w*0.55, h*0.25, w*0.65, h*0.35, outline='#ffe6d1', width=3)

    def draw_body(self):
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
        self.canvas.create_line(w*0.6, h*0.35, w*0.6, h*0.55, fill='#ffe6d1', width=3)

    def draw_left_arm(self):
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
        self.canvas.create_line(w*0.6, h*0.38, w*0.52, h*0.48, fill='#ffe6d1', width=3)

    def draw_right_arm(self):
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
        self.canvas.create_line(w*0.6, h*0.38, w*0.68, h*0.48, fill='#ffe6d1', width=3)

    def draw_left_leg(self):
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
        self.canvas.create_line(w*0.6, h*0.55, w*0.52, h*0.7, fill='#ffe6d1', width=3)

    def draw_right_leg(self):
        w, h = self.canvas.winfo_width(), self.canvas.winfo_height()
        self.canvas.create_line(w*0.6, h*0.55, w*0.68, h*0.7, fill='#ffe6d1', width=3)

    def end_round(self, win):
        duration = time.time() - self.round_start_time
        result = 'Win' if win else 'Lose'
        if win:
            messagebox.showinfo('You Won', f'{self.player}, the word was {self.word_info["word"]}!')
        else:
            messagebox.showinfo('Game Over', f'Sorry {self.player}, the word was {self.word_info["word"]}.')

        record = {
            'player': self.player,
            'word': self.word_info['word'],
            'result': result,
            'duration_seconds': round(duration, 1),
            'moves': [{'letter': m[0], 'time': m[1]} for m in self.moves],
            'timestamp': datetime.now().isoformat()
        }
        self.history.insert(0, record)
        self.save_history()
        self.refresh_history_list()
        self.update_scores()
        self.reset_board()

    def update_scores(self):
        wins = sum(1 for r in self.history if r['player'] == self.player and r['result'] == 'Win')
        losses = sum(1 for r in self.history if r['player'] == self.player and r['result'] == 'Lose')
        self.score_var.set(f"Wins: {wins} | Losses: {losses}")

    def load_history(self):
        try:
            with open(HISTORY_FILE, 'r') as f:
                return json.load(f)
        except FileNotFoundError:
            return []

    def save_history(self):
        with open(HISTORY_FILE, 'w') as f:
            json.dump(self.history, f, indent=2)

    def refresh_history_list(self):
        self.history_box.delete(0, tk.END)
        for rec in self.history[:8]:
            self.history_box.insert(tk.END, f"{rec['player']} - {rec['result']} ({rec['word']})")

    def export_history(self):
        path = filedialog.asksaveasfilename(defaultextension='.json', filetypes=[('JSON files','*.json')])
        if not path:
            return
        with open(path, 'w') as f:
            json.dump(self.history, f, indent=2)
        messagebox.showinfo('Exported', f'History saved to {path}')

    def update_timer(self):
        if self.round_start_time:
            elapsed = int(time.time() - self.round_start_time)
            self.timer_label.config(text=f"Time: {elapsed//60:02d}:{elapsed%60:02d}")
        self.after(1000, self.update_timer)

if __name__ == '__main__':
    app = HangmanGame()
    app.mainloop()
