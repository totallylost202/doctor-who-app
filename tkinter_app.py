import tkinter as tk
from tkinter import messagebox
import sqlite3
from search import search_db
import requests
from PIL import Image, ImageTk
from io import BytesIO

window = tk.Tk()
window.title("Doctor Who Episode Search")

label = tk.Label(window, text="Doctor Who Episode Search", font=("Arial", 18, "bold"))
label.pack(pady=10)

season_label = tk.Label(window, text="Season", font=("Arial", 16, "bold"))
season_entry = tk.Entry(window)
season_label.pack()
season_entry.pack()

image_references = []


def read_img(image_url):
    response = requests.get(image_url, timeout=10)
    response.raise_for_status()
    image_data = BytesIO(response.content)
    pil_img = Image.open(image_data)
    pil_img.thumbnail((150, 100))
    tk_image = ImageTk.PhotoImage(pil_img)
    return tk_image

def search(event=None):
    try:
        season = int(season_entry.get())
    except ValueError:
        messagebox.showerror("Error", "Please enter a number")
        return
    conn = sqlite3.connect("doctor_who.db")
    cursor = conn.cursor()
    rows = search_db(cursor, season)
    conn.close()
    result_text.delete("1.0", tk.END)
    image_references.clear()

    if not rows:
        messagebox.showinfo(
            "No Results",
            "No episodes found for this season."
        )
        return

    for row in rows:
        season_number, episode_number, title, rating, image = row
        result_text.insert(
            tk.END,
            f"Season {season_number}, Episode {episode_number}\n", "heading"
        )
        result_text.insert(
            tk.END,
            f"{title}\n"
            f"Rating: {rating}\n"
            f"{'-' * 30}\n", "normal"
        )
        if image:
            try:
                tk_image = read_img(image)
                image_references.append(tk_image)
                result_text.image_create(tk.END, image=tk_image)
                result_text.insert(
                    tk.END,
                    "\n\n\n\n"
                )
            except (requests.exceptions.RequestException, OSError):
                continue

season_entry.bind("<Return>", search)

def clear_results():
    season_entry.delete(0, tk.END)
    result_text.delete("1.0", tk.END)
    image_references.clear()
    season_entry.focus_set()

button_frame = tk.Frame(window)
button_frame.pack(pady=10)

search_button = tk.Button(
    button_frame,
    text="Search",
    command=search
)

clear_button = tk.Button(
    button_frame,
    text="Clear",
    command=clear_results
)

search_button.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
clear_button.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5)

frame = tk.Frame(window)
frame.pack(fill=tk.BOTH, expand=True)
result_text = tk.Text(frame)

result_text.tag_configure(
    "heading",
    font=("Arial", 14, "bold")
)

result_text.tag_configure(
    "normal",
    font=("Arial", 12)
)

result_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
scrollbar = tk.Scrollbar(frame)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
scrollbar.config(command=result_text.yview)
result_text.config(yscrollcommand=scrollbar.set)
window.mainloop()