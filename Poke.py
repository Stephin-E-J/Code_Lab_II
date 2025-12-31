import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
import requests
from io import BytesIO
import requests

class PokemonAPI:
    BASE_URL = "https://pokeapi.co/api/v2/pokemon/"

    def get_pokemon(self, query):
        try:
            response = requests.get(self.BASE_URL + str(query).lower())
            if response.status_code == 200:
                return response.json()
            return None
        except requests.exceptions.RequestException:
            return None

class PokemonApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PokéDex Explorer")
        self.geometry("600x550")
        self.resizable(False, False)

        self.api = PokemonAPI()
        self.frames = {}

        for F in (HomePage, SearchPage, DetailPage):
            frame = F(self)
            self.frames[F] = frame
            frame.place(x=0, y=0, width=600, height=550)

        self.show_frame(HomePage)

    def show_frame(self, page):
        self.frames[page].tkraise()

    def show_pokemon_details(self, data):
        detail_page = self.frames[DetailPage]
        detail_page.display_data(data)
        self.show_frame(DetailPage)

# ---------------- HOME PAGE ---------------- #

class HomePage(tk.Frame):
    def __init__(self, master):
        super().__init__(master)

        tk.Label(
            self,
            text="PokéDex Explorer",
            font=("Arial", 28, "bold")
        ).pack(pady=30)

        tk.Label(
            self,
            text="Search Pokémon by name or ID\nView stats, abilities and types",
            font=("Arial", 14),
            justify="center"
        ).pack(pady=10)

        tk.Button(
            self,
            text="Search Pokémon",
            font=("Arial", 14),
            width=20,
            command=lambda: master.show_frame(SearchPage)
        ).pack(pady=20)

        tk.Button(
            self,
            text="Instructions",
            font=("Arial", 12),
            command=self.show_instructions
        ).pack(pady=5)

        tk.Button(
            self,
            text="Exit",
            font=("Arial", 12),
            command=master.quit
        ).pack(pady=10)

    def show_instructions(self):
        messagebox.showinfo(
            "Instructions",
            "1. Click 'Search Pokémon'\n"
            "2. Enter a Pokémon name or ID\n"
            "3. View Pokémon details\n\n"
            "Example searches:\n- pikachu\n- 25"
        )

# ---------------- SEARCH PAGE ---------------- #

class SearchPage(tk.Frame):
    def __init__(self, master):
        super().__init__(master)

        tk.Label(
            self,
            text="Search Pokémon",
            font=("Arial", 22, "bold")
        ).pack(pady=20)

        self.entry = tk.Entry(self, font=("Arial", 16), justify="center")
        self.entry.pack(pady=10)

        tk.Button(
            self,
            text="Search",
            font=("Arial", 14),
            width=15,
            command=self.search_pokemon
        ).pack(pady=10)

        tk.Button(
            self,
            text="Back",
            font=("Arial", 12),
            command=lambda: master.show_frame(HomePage)
        ).pack(pady=5)

    def search_pokemon(self):
        query = self.entry.get().strip()

        if not query:
            messagebox.showwarning("Input Error", "Please enter a Pokémon name or ID")
            return

        data = self.master.api.get_pokemon(query)

        if data is None:
            messagebox.showerror("Not Found", "Pokémon not found. Try again.")
        else:
            self.entry.delete(0, tk.END)
            self.master.show_pokemon_details(data)

# ---------------- DETAIL PAGE ---------------- #

class DetailPage(tk.Frame):
    def __init__(self, master):
        super().__init__(master)

        self.image_label = tk.Label(self)
        self.image_label.pack(pady=10)

        self.info_label = tk.Label(
            self,
            font=("Arial", 14),
            justify="left"
        )
        self.info_label.pack(pady=10)

        tk.Button(
            self,
            text="Back to Search",
            font=("Arial", 12),
            command=lambda: master.show_frame(SearchPage)
        ).pack(pady=10)

    def display_data(self, data):
        # Load image
        sprite_url = data["sprites"]["front_default"]
        if sprite_url:
            response = requests.get(sprite_url)
            img_data = response.content
            img = Image.open(BytesIO(img_data))
            img = img.resize((150, 150))
            self.photo = ImageTk.PhotoImage(img)
            self.image_label.config(image=self.photo)

        # Extract data
        name = data["name"].capitalize()
        pokemon_id = data["id"]
        height = data["height"]
        weight = data["weight"]

        types = ", ".join([t["type"]["name"] for t in data["types"]])
        abilities = ", ".join([a["ability"]["name"] for a in data["abilities"]])

        stats = ""
        for stat in data["stats"]:
            stats += f"{stat['stat']['name'].capitalize()}: {stat['base_stat']}\n"

        info_text = (
            f"Name: {name}\n"
            f"ID: {pokemon_id}\n"
            f"Height: {height}\n"
            f"Weight: {weight}\n\n"
            f"Types: {types}\n"
            f"Abilities: {abilities}\n\n"
            f"Stats:\n{stats}"
        )

        self.info_label.config(text=info_text)

# ---------------- RUN APP ---------------- #

if __name__ == "__main__":
    app = PokemonApp()
    app.mainloop()