import tkinter as tk
from tkinter import messagebox
import requests
from PIL import Image

class PokemonAPI:

    def __init__(poki):
        poki.title("Pokemon")
        poki.config(bg= "yellow")

class Homepg(tk.Frame):
    def __init__(poki, parent, controller):
        