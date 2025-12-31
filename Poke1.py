import tkinter as tk
from tkinter import ttk, messagebox
import requests
from PIL import Image, ImageTk
from io import BytesIO
import random

class PokedexApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Pokédex - Data Driven Application")
        self.geometry("800x600")
        self.resizable(False, False)
        self.config(bg="#f0f0f0")

        # Container for pages
        container = tk.Frame(self)
        container.pack(fill="both", expand=True)
        container.grid_rowconfigure(0, weight=1)
        container.grid_columnconfigure(0, weight=1)

        # Dictionary to hold frames
        self.frames = {}
        for F in (HomePage, SearchPage, DetailsPage):
            page_name = F.__name__
            frame = F(parent=container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("HomePage")

    def show_frame(self, page_name):
        frame = self.frames[page_name]
        frame.tkraise()

class HomePage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.config(bg="#ffcb05")  # Pokémon yellow

        title = tk.Label(self, text="Welcome to the Pokédex!", font=("Arial", 32, "bold"), bg="#ffcb05", fg="#3b4cca")
        title.pack(pady=50)

        instructions = tk.Label(self, text="Search for any Pokémon by name or ID.\n"
                                          "View details, stats, abilities, and more!\n"
                                          "Use the Search page to get started.",
                                font=("Arial", 16), bg="#ffcb05", fg="#000000", justify="center")
        instructions.pack(pady=20)

        start_btn = tk.Button(self, text="Go to Search", font=("Arial", 18), bg="#3b4cca", fg="white",
                              command=lambda: controller.show_frame("SearchPage"))
        start_btn.pack(pady=50)

class SearchPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.config(bg="#f0f0f0")

        tk.Label(self, text="Pokédex Search", font=("Arial", 28, "bold")).pack(pady=20)

        input_frame = tk.Frame(self, bg="#f0f0f0")
        input_frame.pack(pady=20)

        tk.Label(input_frame, text="Enter Pokémon name or ID:", font=("Arial", 14)).grid(row=0, column=0, padx=10)
        self.entry = tk.Entry(input_frame, font=("Arial", 14), width=30)
        self.entry.grid(row=0, column=1, padx=10)
        self.entry.bind("<Return>", lambda event: self.search_pokemon())

        btn_frame = tk.Frame(self, bg="#f0f0f0")
        btn_frame.pack(pady=20)

        tk.Button(btn_frame, text="Search", font=("Arial", 14), command=self.search_pokemon).grid(row=0, column=0, padx=10)
        tk.Button(btn_frame, text="Random Pokémon", font=("Arial", 14), command=self.random_pokemon).grid(row=0, column=1, padx=10)
        tk.Button(btn_frame, text="Home", font=("Arial", 14), command=lambda: controller.show_frame("HomePage")).grid(row=0, column=2, padx=10)

        self.current_pokemon = None  # To pass data to details page

    def search_pokemon(self):
        query = self.entry.get().strip()
        if not query:
            messagebox.showwarning("Input Required", "Please enter a Pokémon name or ID!")
            return

        data = self.fetch_pokemon_data(query)
        if data:
            self.current_pokemon = data
            self.controller.frames["DetailsPage"].display_pokemon(data)
            self.controller.show_frame("DetailsPage")
        else:
            messagebox.showerror("Not Found", f"Could not find Pokémon: {query}")

    def random_pokemon(self):
        random_id = random.randint(1, 1025)  # Covers most generations
        data = self.fetch_pokemon_data(random_id)
        if data:
            self.current_pokemon = data
            self.entry.delete(0, tk.END)
            self.entry.insert(0, str(random_id))
            self.controller.frames["DetailsPage"].display_pokemon(data)
            self.controller.show_frame("DetailsPage")

    def fetch_pokemon_data(self, query):
        url = f"https://pokeapi.co/api/v2/pokemon/{query.lower()}"
        response = requests.get(url)
        if response.status_code == 200:
            return response.json()
        return None

class DetailsPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.config(bg="#f0f0f0")

        top_frame = tk.Frame(self, bg="#f0f0f0")
        top_frame.pack(pady=10)

        tk.Button(top_frame, text="← Back to Search", font=("Arial", 14), command=lambda: controller.show_frame("SearchPage")).pack(side="left", padx=20)

        self.name_label = tk.Label(self, text="", font=("Arial", 28, "bold"))
        self.name_label.pack(pady=10)

        self.image_label = tk.Label(self, bg="white", bd=2, relief="sunken")
        self.image_label.pack(pady=20)

        stats_frame = tk.Frame(self, bg="#f0f0f0")
        stats_frame.pack(pady=10)

        self.info_text = tk.Text(stats_frame, height=15, width=80, font=("Arial", 12))
        self.info_text.pack()
        self.info_text.config(state="disabled")

    def display_pokemon(self, data):
        name = data["name"].capitalize()
        poke_id = data["id"]
        self.name_label.config(text=f"{name} #{poke_id}")

        # Load image (official artwork preferred)
        sprite_url = data["sprites"]["other"]["official-artwork"]["front_default"]
        if not sprite_url:
            sprite_url = data["sprites"]["front_default"]

        if sprite_url:
            response = requests.get(sprite_url)
            img_data = Image.open(BytesIO(response.content))
            img_data = img_data.resize((300, 300), Image.LANCZOS)
            photo = ImageTk.PhotoImage(img_data)
            self.image_label.config(image=photo)
            self.image_label.image = photo  # Keep reference
        else:
            self.image_label.config(image='', text="No Image")

        # Display info
        height = data["height"] / 10  # meters
        weight = data["weight"] / 10  # kg
        types = ", ".join([t["type"]["name"].capitalize() for t in data["types"]])
        abilities = ", ".join([a["ability"]["name"].capitalize() for a in data["abilities"]])

        stats = "\n".join([f"{stat['stat']['name'].capitalize()}: {stat['base_stat']}" for stat in data["stats"]])

        info = f"Height: {height} m\nWeight: {weight} kg\nTypes: {types}\nAbilities: {abilities}\n\nBase Stats:\n{stats}"

        self.info_text.config(state="normal")
        self.info_text.delete(1.0, tk.END)
        self.info_text.insert(tk.END, info)
        self.info_text.config(state="disabled")

if __name__ == "__main__":
    app = PokedexApp()
    app.mainloop()