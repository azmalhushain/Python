import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import random
import threading
import platform
import time

# -------------------------------------------------------------------
# SOUND ENGINE
# -------------------------------------------------------------------

ON_WINDOWS = platform.system() == "Windows"
if ON_WINDOWS:
    import winsound


class SoundEngine:
    """Handles game audio & ambient soundtrack"""

    def __init__(self):
        self.enabled = ON_WINDOWS
        self.ambient_on = False
        self._ambient_stop = threading.Event()
        self._ambient_thread = None

    def _beep(self, freq, dur):
        if not self.enabled:
            return
        try:
            winsound.Beep(int(freq), int(dur))
        except:
            pass

    def move(self):
        self._beep(740, 60); time.sleep(0.02)
        self._beep(880, 40)

    def win(self):
        for f, d in [(660, 130), (880, 160), (1100, 240)]:
            self._beep(f, d); time.sleep(0.03)

    def tie(self):
        for f, d in [(520, 160), (440, 200)]:
            self._beep(f, d); time.sleep(0.02)

    def error(self):
        self._beep(300, 120)

    def _ambient_loop(self):
        pattern = [(300, 120), (360, 120), (420, 160), (360, 100)]
        i = 0
        while not self._ambient_stop.is_set():
            f, d = pattern[i % len(pattern)]
            self._beep(f, d)
            i += 1
            time.sleep(0.15)

    def start_ambient(self):
        if not self.enabled or self.ambient_on:
            return
        self.ambient_on = True
        self._ambient_stop.clear()
        self._ambient_thread = threading.Thread(target=self._ambient_loop, daemon=True)
        self._ambient_thread.start()

    def stop_ambient(self):
        if not self.ambient_on:
            return
        self.ambient_on = False
        self._ambient_stop.set()


sound = SoundEngine()

# -------------------------------------------------------------------
# TIC-TAC-TOE GAME UI & LOGIC
# -------------------------------------------------------------------

class TicTacToeApp:
    """Main game controller & UI"""

    def __init__(self, root):
        self.root = root
        self.root.title("🎮 Smart Tic-Tac-Toe Ultimate")
        self.root.geometry("520x640")
        self.root.config(bg="#1e1e2e")
        self.root.resizable(False, False)

        # Game states
        self.mode = tk.StringVar(value="Player")
        self.difficulty = tk.StringVar(value="Easy")
        self.board = [[""] * 3 for _ in range(3)]
        self.player_symbol = "X"
        self.start_time = None
        self.moves = []

        # Player names
        self.player1_name = tk.StringVar(value="Player 1")
        self.player2_name = tk.StringVar(value="Player 2")

        # UI helpers
        self.buttons = [[None] * 3 for _ in range(3)]
        self.ambient_enabled = tk.BooleanVar(value=False)

        self.create_main_menu()

    # --------------------------------------------------------------
    # UI SCREENS
    # --------------------------------------------------------------

    def create_main_menu(self):
        self.clear_root()

        frame = tk.Frame(self.root, bg="#1e1e2e")
        frame.pack(expand=True, fill="both")

        tk.Label(frame, text="🎮 Smart Tic-Tac-Toe", font=("Helvetica", 28, "bold"),
                 fg="#00ffff", bg="#1e1e2e").pack(pady=20)

        # Player names
        name_frame = tk.Frame(frame, bg="#1e1e2e")
        name_frame.pack(pady=8)

        self._add_label_entry(name_frame, "Player 1 (X):", self.player1_name, 0)
        self._add_label_entry(name_frame, "Player 2 / Computer (O):", self.player2_name, 1)

        # Mode select
        mode_frame = tk.Frame(frame, bg="#1e1e2e")
        mode_frame.pack(pady=5)

        for text, value in [("Play vs Player", "Player"), ("Play vs Computer", "Computer")]:
            tk.Radiobutton(mode_frame, text=text, value=value, variable=self.mode,
                           font=("Helvetica", 12), bg="#1e1e2e", fg="#00ffff",
                           selectcolor="#1e1e2e").pack(side="left", padx=10)

        # Difficulty
        diff_frame = tk.Frame(frame, bg="#1e1e2e")
        diff_frame.pack(pady=5)

        tk.Label(diff_frame, text="Difficulty:", bg="#1e1e2e", fg="#ffcc00",
                 font=("Helvetica", 12, "bold")).pack(side="left")

        ttk.Combobox(diff_frame, textvariable=self.difficulty, state="readonly",
                     values=["Easy", "Medium", "Hard"], width=10).pack(side="left", padx=5)

        tk.Checkbutton(frame, text="Ambient background sound", variable=self.ambient_enabled,
                       command=self.toggle_ambient, bg="#1e1e2e", fg="#00ffff").pack(pady=10)

        # Buttons
        self._add_menu_button(frame, "▶ Start Game", "#00ffff", self.start_game)
        self._add_menu_button(frame, "🚪 Exit", "#ff6b6b", self.exit_game)

    def build_board(self):
        self.clear_root()

        # Player title
        tk.Label(self.root, text=f"{self.player1_name.get()} 🆚 {self.player2_name.get()}",
                 font=("Helvetica", 20, "bold"), fg="#00ffff", bg="#1e1e2e").pack(pady=10)

        # Clock + status
        top = tk.Frame(self.root, bg="#1e1e2e"); top.pack()
        self.clock_lbl = tk.Label(top, font=("Helvetica", 12), fg="#ccc", bg="#1e1e2e")
        self.clock_lbl.grid(row=0, column=0, padx=8)

        self.status_lbl = tk.Label(top, font=("Helvetica", 14, "bold"),
                                   fg="#ffcc00", bg="#1e1e2e")
        self.status_lbl.grid(row=0, column=1, padx=8)

        self._update_clock()
        self._set_turn_text()

        # Game board
        board_frame = tk.Frame(self.root, bg="#1e1e2e")
        board_frame.pack(pady=10)

        for r in range(3):
            for c in range(3):
                btn = tk.Button(board_frame, text="", font=("Helvetica", 30, "bold"),
                                width=4, height=2, bg="#2c2c54", fg="white",
                                command=lambda rr=r, cc=c: self.handle_click(rr, cc))
                btn.grid(row=r, column=c, padx=6, pady=6)
                self._add_hover(btn, "#2c2c54", "#3944ff")
                self.buttons[r][c] = btn

        # Control bar
        ctrl = tk.Frame(self.root, bg="#1e1e2e"); ctrl.pack(pady=10)
        self._add_control_button(ctrl, "🔁 Restart", "#00ffff", self.restart)
        self._add_control_button(ctrl, "🏠 Menu", "#ffcc00", self.back_to_menu)
        self._add_control_button(ctrl, "🚪 Quit", "#ff6b6b", self.exit_game)

    # --------------------------------------------------------------
    # UI UTILS
    # --------------------------------------------------------------

    def clear_root(self):
        for w in self.root.winfo_children(): w.destroy()

    def _add_label_entry(self, frame, text, var, row):
        tk.Label(frame, text=text, bg="#1e1e2e", fg="#ffcc00",
                 font=("Helvetica", 12, "bold")).grid(row=row, column=0, padx=5, pady=5)
        tk.Entry(frame, textvariable=var, font=("Helvetica", 12)).grid(row=row, column=1, padx=5)

    def _add_hover(self, widget, base, glow):
        widget.bind("<Enter>", lambda e: widget.config(bg=glow))
        widget.bind("<Leave>", lambda e: widget.config(bg=base))

    def _add_menu_button(self, parent, text, color, cmd):
        b = tk.Button(parent, text=text, font=("Helvetica", 14, "bold"),
                      bg=color, fg="#000", width=18, relief="flat", command=cmd)
        b.pack(pady=5); self._add_hover(b, color, "#ffffff")

    def _add_control_button(self, frame, text, bg, cmd):
        b = tk.Button(frame, text=text, bg=bg, fg="#000",
                      width=12, font=("Helvetica", 12, "bold"), command=cmd)
        b.grid(padx=5); self._add_hover(b, bg, "#ffffff")

    def _update_clock(self):
        self.clock_lbl.config(text="🕒 " + datetime.now().strftime("%H:%M:%S"))
        self.root.after(500, self._update_clock)

    def _set_turn_text(self):
        player = self.player1_name.get() if self.player_symbol == "X" else self.player2_name.get()
        self.status_lbl.config(text=f"⏳ {player} ({self.player_symbol})'s Turn")

    # --------------------------------------------------------------
    # GAME LOGIC
    # --------------------------------------------------------------

    def start_game(self):
        if not self.player1_name.get().strip():
            return messagebox.showwarning("Name", "Enter name for Player 1")

        if self.mode.get() == "Player" and not self.player2_name.get().strip():
            return messagebox.showwarning("Name", "Enter name for Player 2")

        self.reset_board()
        if self.ambient_enabled.get():
            sound.start_ambient()
        self.build_board()

    def reset_board(self):
        self.board = [[""] * 3 for _ in range(3)]
        self.player_symbol = "X"
        self.moves.clear()
        self.start_time = datetime.now()

    def handle_click(self, r, c):
        if self.board[r][c] or self.get_winner():
            return sound.error()

        self.make_move(r, c)

        if winner := self.get_winner():
            return self.finish_game(winner)

        if self.is_tie():
            return self.finish_game(None)

        self.switch_turn()

        # AI move
        if self.mode.get() == "Computer" and self.player_symbol == "O":
            self.root.after(350, self.ai_move)

    def make_move(self, r, c):
        self.board[r][c] = self.player_symbol
        self.buttons[r][c].config(text=self.player_symbol)
        self.moves.append((self.player_symbol, r, c, datetime.now().strftime("%H:%M:%S")))
        sound.move()

    def switch_turn(self):
        self.player_symbol = "O" if self.player_symbol == "X" else "X"
        self._set_turn_text()

    # Game rule helpers
    def get_winner(self):
        b = self.board
        lines = (
            b[0], b[1], b[2],                         # rows
            [b[i][0] for i in range(3)],             # col 1
            [b[i][1] for i in range(3)],             # col 2
            [b[i][2] for i in range(3)],             # col 3
            [b[i][i] for i in range(3)],             # diag
            [b[i][2 - i] for i in range(3)]          # anti diag
        )
        for line in lines:
            if line == ["X"] * 3: return "X"
            if line == ["O"] * 3: return "O"
        return None

    def is_tie(self):
        return all(cell for row in self.board for cell in row)

    # AI
    def ai_move(self):
        empty = [(r, c) for r in range(3) for c in range(3) if not self.board[r][c]]
        lvl = self.difficulty.get()

        if lvl == "Easy":
            move = random.choice(empty)
        elif lvl == "Medium":
            move = self.find_best_move(block_only=True) or random.choice(empty)
        else:
            move = self.minimax_move()

        self.handle_click(*move)

    def find_best_move(self, block_only=False):
        for sym in ("O", "X"):
            for r in range(3):
                for c in range(3):
                    if not self.board[r][c]:
                        self.board[r][c] = sym
                        if self.get_winner() == sym:
                            self.board[r][c] = ""
                            return (r, c)
                        self.board[r][c] = ""
        return None

    # Minimax
    def minimax_move(self):
        best, move = -999, None
        for r in range(3):
            for c in range(3):
                if not self.board[r][c]:
                    self.board[r][c] = "O"
                    score = self.minimax(0, False)
                    self.board[r][c] = ""
                    if score > best:
                        best, move = score, (r, c)
        return move

    def minimax(self, depth, is_max):
        winner = self.get_winner()
        if winner == "O": return 10 - depth
        if winner == "X": return depth - 10
        if self.is_tie(): return 0

        best = -999 if is_max else 999
        for r in range(3):
            for c in range(3):
                if not self.board[r][c]:
                    self.board[r][c] = "O" if is_max else "X"
                    score = self.minimax(depth + 1, not is_max)
                    self.board[r][c] = ""
                    best = (max if is_max else min)(best, score)
        return best

    # --------------------------------------------------------------
    # END GAME & LOGGING
    # --------------------------------------------------------------

    def finish_game(self, winner):
        for row in self.buttons:
            for b in row:
                b["state"] = "disabled"

        if winner:
            player = self.player1_name.get() if winner == "X" else self.player2_name.get()
            sound.win()
            self.status_lbl.config(text=f"🏆 {player} Wins!", fg="#00ff99")
            messagebox.showinfo("Game Over", f"{player} Wins!")
        else:
            sound.tie()
            self.status_lbl.config(text="🤝 Tie Game", fg="#ffaa00")
            messagebox.showinfo("Game Over", "It's a Tie!")

        self.save_log(winner)

    def save_log(self, winner):
        duration = (datetime.now() - self.start_time).seconds
        with open("game_history.txt", "a", encoding="utf-8") as f:
            f.write(f"\n{'='*50}\nMode: {self.mode.get()} | Difficulty: {self.difficulty.get()}\n")
            f.write(f"{self.player1_name.get()} (X) vs {self.player2_name.get()} (O)\n")
            f.write(f"Result: {'Tie' if not winner else winner}\nDuration: {duration}s\nMoves:\n")
            for m in self.moves:
                f.write(f" {m}\n")
            f.write("="*50 + "\n")

    # --------------------------------------------------------------
    # CONTROL BUTTONS
    # --------------------------------------------------------------

    def restart(self):
        self.reset_board()
        for r in range(3):
            for c in range(3):
                b = self.buttons[r][c]
                b.config(text="", bg="#2c2c54", state="normal")
        self._set_turn_text()

    def back_to_menu(self):
        sound.stop_ambient()
        if messagebox.askyesno("Menu", "Return to menu? Current game will reset."):
            self.create_main_menu()

    def exit_game(self):
        sound.stop_ambient()
        self.root.destroy()

    def toggle_ambient(self):
        sound.start_ambient() if self.ambient_enabled.get() else sound.stop_ambient()


# -------------------------------------------------------------------
# START PROGRAM
# -------------------------------------------------------------------
if __name__ == "__main__":
    root = tk.Tk()
    TicTacToeApp(root)
    root.mainloop()
