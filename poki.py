import tkinter as tk
from tkinter import messagebox
import requests
from PIL import Image, ImageTk
from io import BytesIO

class PokeAPI:
    """Class to handle all data retrieval from the API."""
    BASE_URL = "https://pokeapi.co/api/v2/pokemon/"

    @staticmethod
    def get_pokemon_data(name_or_id):
        try:
            response = requests.get(f"{PokeAPI.BASE_URL}{name_or_id.lower()}")
            response.raise_for_status() # Check for 404 errors
            return response.json()
        except requests.exceptions.RequestException:
            return None

class PokedexApp(tk.Tk):
    """Main Application Controller."""
    def __init__(self):
        super().__init__()
        self.title("Advanced PokéAPI Browser")
        self.geometry("500x600")

        # Container to hold all frames (pages)
        container = tk.Frame(self)
        container.pack(fill="both", expand=True)

        self.frames = {}
        
        # Initialize pages
        for F in (StartPage, DetailsPage):
            page_name = F.__name__
            frame = F(parent=container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("StartPage")

    def show_frame(self, page_name):
        """Switch to a specific page."""
        frame = self.frames[page_name]
        frame.tkraise()

class StartPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        tk.Label(self, text="Pokédex Search", font=("Helvetica", 18, "bold")).pack(pady=20)
        
        self.entry = tk.Entry(self, font=("Helvetica", 14))
        self.entry.pack(pady=10)
        
        search_btn = tk.Button(self, text="Search Pokémon", 
                               command=self.perform_search)
        search_btn.pack(pady=10)

    def perform_search(self):
        query = self.entry.get()
        if not query:
            messagebox.showwarning("Warning", "Please enter a name or ID!")
            return
            
        data = PokeAPI.get_pokemon_data(query)
        if data:
            # Pass data to the details page and switch
            self.controller.frames["DetailsPage"].update_data(data)
            self.controller.show_frame("DetailsPage")
        else:
            messagebox.showerror("Error", "Pokémon not found!")

class DetailsPage(tk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        
        self.name_label = tk.Label(self, text="", font=("Helvetica", 16, "bold"))
        self.name_label.pack(pady=10)
        
        self.img_label = tk.Label(self)
        self.img_label.pack(pady=10)
        
        self.stats_text = tk.Label(self, text="", justify="left")
        self.stats_text.pack(pady=10)

        tk.Button(self, text="Back to Search", 
                  command=lambda: controller.show_frame("StartPage")).pack(pady=20)

    def update_data(self, data):
        """Updates the page labels with API data."""
        self.name_label.config(text=data['name'].upper())
        
        # Get Image
        img_url = data['sprites']['front_default']
        response = requests.get(img_url)
        img_data = Image.open(BytesIO(response.content))
        img_data = img_data.resize((150, 150))
        photo = ImageTk.PhotoImage(img_data)
        
        self.img_label.config(image=photo)
        self.img_label.image = photo # Keep reference
        
        stats = f"Height: {data['height']}\nWeight: {data['weight']}\nType: {data['types'][0]['type']['name']}"
        self.stats_text.config(text=stats)

if __name__ == "__main__":
    app = PokedexApp()
    app.mainloop()