import tkinter as tk
from tkinter import Frame, Canvas, Scrollbar
import requests
import threading
import time

API_URL = "http://127.0.0.1:8000/ask"

# ChatGPT like colors
BG_COLOR = "#FFFFFF"
USER_BG = "#0B93F6"
ASSISTANT_BG = "#EAEAEA"
TEXT_COLOR = "#000000"
HEADER_BG = "#1E1E1E"
HEADER_FG = "#FFFFFF"

# ============================
# Send message logic
# ============================
def send_message(event=None):
    message = entry.get().strip()
    if not message:
        return

    entry.delete(0, tk.END)
    add_bubble(message, "user")
    show_typing_indicator()

    threading.Thread(target=process_reply, args=(message,), daemon=True).start()


def process_reply(msg):
    try:
        response = requests.get(API_URL, params={"question": msg})
        data = response.json()
        answer = data.get("answer", "No response received.")
    except Exception as e:
        answer = f"API Error: {e}"

    hide_typing_indicator()
    time.sleep(0.2)
    add_bubble(answer, "assistant")


# ============================
# Chat bubble creation
# ============================
def add_bubble(text, sender):
    bubble_frame = Frame(chat_frame, bg=BG_COLOR)

    # USER bubble
    if sender == "user":
        bubble = tk.Label(
            bubble_frame,
            text=text,
            bg=USER_BG,
            fg="white",
            padx=12,
            pady=8,
            wraplength=450,
            justify="left",
            font=("Segoe UI", 11),
        )
        bubble.pack(anchor="e", padx=10, pady=5)

    # ASSISTANT bubble
    else:
        bubble = tk.Label(
            bubble_frame,
            text=text,
            bg=ASSISTANT_BG,
            fg=TEXT_COLOR,
            padx=12,
            pady=8,
            wraplength=450,
            justify="left",
            font=("Segoe UI", 11),
        )
        bubble.pack(anchor="w", padx=10, pady=5)

    bubble_frame.pack(fill="x", pady=2)

    canvas.update_idletasks()
    canvas.yview_moveto(1)


# ============================
# Typing indicator
# ============================
typing_label = None

def show_typing_indicator():
    global typing_label
    if typing_label:
        return

    typing_label = tk.Label(
        chat_frame,
        text="Bot is typing...",
        bg=BG_COLOR,
        fg="#888888",
        font=("Segoe UI", 10, "italic")
    )
    typing_label.pack(anchor="w", padx=15, pady=5)

    canvas.update_idletasks()
    canvas.yview_moveto(1)


def hide_typing_indicator():
    global typing_label
    if typing_label:
        typing_label.destroy()
        typing_label = None


# ============================
# UI Setup
# ============================
root = tk.Tk()
root.title("ChatGPT-Style RAG Chatbot")
root.geometry("650x750")
root.configure(bg=BG_COLOR)

# Header
header = tk.Frame(root, bg=HEADER_BG, height=55)
header.pack(fill="x")

title = tk.Label(
    header,
    text="🤖 ChatGPT-Style RAG Chatbot",
    bg=HEADER_BG,
    fg=HEADER_FG,
    font=("Segoe UI", 15, "bold")
)
title.pack(pady=10)

# Chat container
container = Frame(root, bg=BG_COLOR)
container.pack(fill="both", expand=True)

canvas = Canvas(container, bg=BG_COLOR, highlightthickness=0)
canvas.pack(side="left", fill="both", expand=True)

scrollbar = Scrollbar(container, orient="vertical", command=canvas.yview)
scrollbar.pack(side="right", fill="y")

canvas.configure(yscrollcommand=scrollbar.set)

chat_frame = Frame(canvas, bg=BG_COLOR)
canvas.create_window((0, 0), window=chat_frame, anchor="nw")

chat_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

# Input area
input_frame = Frame(root, bg=BG_COLOR)
input_frame.pack(fill="x", pady=10)

entry = tk.Entry(
    input_frame,
    font=("Segoe UI", 12),
    bg="#F1F1F1",
    relief="flat",
    borderwidth=0,
)
entry.pack(side="left", fill="x", expand=True, padx=(15, 10), ipady=10)
entry.bind("<Return>", send_message)

send_button = tk.Button(
    input_frame,
    text="Send",
    bg="#0B93F6",
    fg="white",
    font=("Segoe UI", 12, "bold"),
    relief="flat",
    padx=20,
    pady=10,
    command=send_message
)
send_button.pack(side="right", padx=15)

root.mainloop()
