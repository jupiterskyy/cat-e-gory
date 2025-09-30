import tkinter as tk
from tkinter import messagebox
import random
import string

# --- Configuration ---
GRID_ROWS = 5
GRID_COLS = 6
PASTEL_COLORS = ['#FFB6C1', '#87CEFA', '#90EE90', '#FFDAB9', '#E6E6FA', '#F5FFFA', '#FFE4E1', '#D8BFD8']
CATEGORIES = [
    "Anything",
    "Names of animals",
    "Names of colors",
    "Song titles",
    "Movie titles",
    "Country names",
    "Fruits or foods",
    "Boy/Girl names",
]

class LetterGame:
    def __init__(self, root):
        self.root = root
        self.root.title("Letter Claim Game")

        self.players = []
        self.current_player = 0
        self.time_limit = 30
        self.timer = None
        self.remaining_time = 0
        self.buttons = []
        self.claimed_counts = {}
        self.selected_category = tk.StringVar(value="Anything")

        self.setup_screen()

    def setup_screen(self):
        self.setup_frame = tk.Frame(self.root)
        tk.Label(self.setup_frame, text="Enter player names (comma separated):").pack()
        self.player_entry = tk.Entry(self.setup_frame, width=50)
        self.player_entry.pack()

        tk.Label(self.setup_frame, text="Time per player (seconds):").pack()
        self.time_entry = tk.Entry(self.setup_frame, width=10)
        self.time_entry.insert(0, "30")
        self.time_entry.pack()

        tk.Label(self.setup_frame, text="Select a category/theme for this round:").pack(pady=(10, 0))
        self.category_menu = tk.OptionMenu(self.setup_frame, self.selected_category, *CATEGORIES)
        self.category_menu.config(width=30)
        self.category_menu.pack(pady=5)

        tk.Button(self.setup_frame, text="Start Game", command=self.start_game).pack(pady=10)
        self.setup_frame.pack(pady=30)

    def start_game(self):
        player_names = self.player_entry.get().split(",")
        self.players = [{
            "name": name.strip(),
            "color": PASTEL_COLORS[i % len(PASTEL_COLORS)]
        } for i, name in enumerate(player_names) if name.strip()]

        try:
            self.time_limit = int(self.time_entry.get())
        except ValueError:
            self.time_limit = 30

        if not self.players:
            tk.messagebox.showerror("Error", "Please enter at least one player.")
            return

        self.claimed_counts = {player["name"]: 0 for player in self.players}
        self.setup_frame.destroy()
        self.build_game_board()

    def build_game_board(self):
        self.board_frame = tk.Frame(self.root)
        self.board_frame.pack()

        self.category_label = tk.Label(self.root, text=f"🎯 Category: {self.selected_category.get()}", font=("Arial", 14, "italic"))
        self.category_label.pack(pady=(5, 0))

        self.info_label = tk.Label(self.root, text="", font=("Arial", 16))
        self.info_label.pack(pady=10)

        control_frame = tk.Frame(self.root)
        control_frame.pack(pady=5)
        self.skip_button = tk.Button(control_frame, text="⏭️ Skip Turn", command=self.skip_turn)
        self.skip_button.pack(side=tk.LEFT, padx=10)

        self.end_button = tk.Button(control_frame, text="🛑 End Game", command=self.display_winner)
        self.end_button.pack(side=tk.LEFT)

        letters = list(string.ascii_uppercase) * ((GRID_ROWS * GRID_COLS) // 26 + 1)
        random.shuffle(letters)
        self.buttons = []

        for r in range(GRID_ROWS):
            row = []
            for c in range(GRID_COLS):
                letter = letters.pop()
                btn = tk.Button(self.board_frame, text=letter, font=("Arial", 16, "bold"),
                                command=lambda r=r, c=c: self.claim_letter(r, c),
                                bg='white', fg='black', width=4, height=2,
                                relief="ridge", bd=3)
                btn.grid(row=r, column=c, padx=8, pady=8, ipadx=10, ipady=10)
                row.append({"button": btn, "claimed_by": None})
            self.buttons.append(row)

        self.start_turn()

    def start_turn(self):
        self.update_info()
        self.remaining_time = self.time_limit
        self.update_timer()

    def update_timer(self):
        current = self.players[self.current_player]
        self.info_label.config(
            text=f"{current['name']}'s Turn ({current['color']}) - Time Left: {self.remaining_time}s"
        )
        if self.remaining_time > 0:
            self.remaining_time -= 1
            self.timer = self.root.after(1000, self.update_timer)
        else:
            self.next_player()

    def stop_timer(self):
        if self.timer:
            self.root.after_cancel(self.timer)
            self.timer = None

    def update_info(self):
        current = self.players[self.current_player]
        self.info_label.config(text=f"{current['name']}'s Turn ({current['color']})")

    def claim_letter(self, r, c):
        cell = self.buttons[r][c]
        if cell["claimed_by"] is None:
            current = self.players[self.current_player]
            btn = cell["button"]
            btn.config(bg=current["color"], fg="black", state='disabled', relief="sunken")
            btn.update()
            cell["claimed_by"] = self.current_player
            self.claimed_counts[current["name"]] += 1
            self.stop_timer()
            self.check_game_over()
            self.next_player()

    def skip_turn(self):
        self.stop_timer()
        self.next_player()

    def next_player(self):
        self.current_player = (self.current_player + 1) % len(self.players)
        self.start_turn()

    def check_game_over(self):
        total_cells = GRID_ROWS * GRID_COLS
        claimed = sum(1 for row in self.buttons for cell in row if cell["claimed_by"] is not None)
        if claimed == total_cells:
            self.stop_timer()
            self.display_winner()

    def display_winner(self):
        self.stop_timer()
        results = sorted(self.claimed_counts.items(), key=lambda x: x[1], reverse=True)
        top_score = results[0][1]
        winners = [name for name, score in results if score == top_score]

        result_text = "\n".join([f"{name}: {score} letters" for name, score in results])
        winner_text = ", ".join(winners)
        messagebox.showinfo("🏁 Game Over", f"🎉 Winner: {winner_text}\n\nScores:\n{result_text}")
        self.root.destroy()


# --- Run the game ---
if __name__ == "__main__":
    root = tk.Tk()
    game = LetterGame(root)
    root.mainloop()
