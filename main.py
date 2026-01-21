import json
import os
import random
import time
from datetime import datetime
import sounddevice as sd
from scipy.io.wavfile import write
from gtts import gTTS
import pygame
import shutil
import speech_recognition as sr
import numpy as np
import tkinter as tk
from tkinter import messagebox

# Initialize Speaker
pygame.mixer.init()
DATA_FILE = "my_language_log.json"

# --- 1. AUDIO & RECORDING TOOLS ---

def record_user(filename="user_attempt.wav", duration=4):
    """Records voice and converts to 16-bit PCM so the AI can read it."""
    fs = 44100  
    print(f"🎤 RECORDING... (Speak for {duration}s)")
    myrecording = sd.rec(int(duration * fs), samplerate=fs, channels=1)
    sd.wait()  
    
    # THE AI FIX: Scale and convert to int16 (Format 1)
    audio_int16 = (myrecording * 32767).astype(np.int16)
    write(filename, fs, audio_int16) 
    print("✅ Recording saved in AI-ready format.")

def speak_thai(text):
    """Plays native Thai audio using gTTS."""
    try:
        tts = gTTS(text=text, lang='th')
        tts.save("temp_voice.mp3")
        pygame.mixer.music.load("temp_voice.mp3")
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy(): time.sleep(0.1)
        pygame.mixer.music.unload()
    except Exception as e: print(f"🔊 Voice Error: {e}")

# --- 2. DATA MANAGEMENT ---

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        for entry in data:
            if 'timestamp' not in entry:
                entry['timestamp'] = datetime.now().strftime("%Y-%m-%d %H:%M")
            if 'sentences' not in entry:
                entry['sentences'] = []
        return data
    return []

def save_data(data):
    if os.path.exists(DATA_FILE):
        shutil.copy(DATA_FILE, "my_language_log_backup.json")
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# --- 3. MAIN FEATURES ---


def view_log():
    data = load_data()
    if not data: return print("Log is empty!")

    # 1. Create the Pop-up Window
    root = tk.Tk()
    root.title("Thai Language Lab - Speaker Log")
    root.geometry("500x600")
    root.configure(bg="#f0f0f0")

    # 2. Add a Title Label
    label = tk.Label(root, text="Click a 🔊 to hear the Thai pronunciation", 
                     font=("Arial", 12, "bold"), bg="#f0f0f0", pady=10)
    label.pack()

    # 3. Create a Scrollable Frame (in case you have many words)
    canvas = tk.Canvas(root, bg="#f0f0f0")
    scrollbar = tk.Scrollbar(root, orient="vertical", command=canvas.yview)
    scrollable_frame = tk.Frame(canvas, bg="#f0f0f0")

    scrollable_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )

    canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    # 4. Generate the "Speaker Buttons"
    for entry in data:
        for s in entry.get('sentences', []):
            row_frame = tk.Frame(scrollable_frame, bg="white", pady=5, padx=10, relief="groove", borderwidth=1)
            row_frame.pack(fill="x", pady=2, padx=5)

            # The Speaker Button
            # lambda is used so the function doesn't run immediately
            btn = tk.Button(row_frame, text="🔊", font=("Arial", 14),
                            command=lambda t=s['th_s']: speak_thai(t),
                            bg="#e1e1e1", cursor="hand2")
            btn.pack(side="left", padx=10)

            # The Text
            txt = tk.Label(row_frame, text=f"{s['tp_s']} \n {s['th_s']}", 
                           font=("Arial", 10), bg="white", justify="left")
            txt.pack(side="left")

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    # Keep the window open
    root.mainloop()

def run_quiz():
    data = load_data()
    if not data: return print("Empty log!")
    
    word_entry = random.choice(data)
    if not word_entry.get('sentences'): return
    s = random.choice(word_entry['sentences'])

    print(f"\n" + "★"*30)
    print(f"CHALLENGE: {s['english']}")
    print("★"*30)
    
    print("Choose your mode:")
    print("1. 🎤 Voice (AI Pronunciation)")
    print("2. ⌨️ Typing (Thai Script Mastery)")
    print("3. 👁️ Reading (Listen & Identify)")
    mode = input("Select (1-3): ")

    if mode == '1':
        # --- VOICE MODE ---
        speak_thai(s['th_s'])
        filename = f"rec_{int(time.time())}.wav"
        input("Press Enter to Record...")
        record_user(filename)
        
        print("🤖 AI Analyzing...")
        recognizer = sr.Recognizer()
        try:
            with sr.AudioFile(filename) as source:
                audio = recognizer.record(source)
                user_text = recognizer.recognize_google(audio, language='th-TH')
                print(f"AI Heard: {user_text}")
                if user_text == s['th_s']:
                    print("🏆 PERFECT!")
                else:
                    print(f"✅ Close! Expected: {s['th_s']}")
        except:
            print("❌ AI couldn't understand.")

    elif mode == '2':
        # TYPING MODE
        print(f"\nTP Context: {s['tp_s']}")
        print(f"English: {s['english']}")
        
        user_input = ""
        while not user_input: # This prevents the "empty" error
            print("\nType the Thai script (or type 'skip'):")
            user_input = input("> ").strip()
            if not user_input:
                print("⚠️ You didn't type anything! Switch to Thai and try again.")
        
        if user_input.lower() == 'skip':
            print("Skipped.")
            score = 0
        elif user_input == s['th_s']:
            print("🏆 Correct! Typing mastery increased.")
            score = 100
        else:
            print(f"❌ Not quite.")
            print(f"Expected: {s['th_s']}")
            print(f"You wrote: {user_input}")
            score = 0

    elif mode == '3':
        # --- READING/LISTENING MODE ---
        # It plays the sound, and you have to confirm you understood the breakdown
        speak_thai(s['th_s'])
        print(f"\nBreakdown: {s['breakdown']}")
        input("\nRead it aloud and press Enter when you've mastered the structure...")
        print("⭐ Mastery point added!")

    # Save progress regardless of mode
    if 'history' not in word_entry: word_entry['history'] = []
    word_entry['history'].append({"date": str(datetime.now()), "mode": mode})
    save_data(data)

# --- 4. MANAGEMENT TOOLS ---

def add_entry():
    tp_word = input("\n[Word] Toki Pona: ")
    th_word = input("[Word] Thai Script: ")
    rom = input("[Word] Romanization: ")
    sentences = []
    print(f"\n--- Enter 5 Sentences for '{tp_word}' ---")
    for i in range(1, 6):
        print(f"SENTENCE {i}:")
        tp_s = input("  Toki Pona: ")
        th_s = input("  Thai Script: ")
        breakdown = input("  Breakdown: ")
        eng = input("  English Meaning: ")
        sentences.append({"tp_s": tp_s, "th_s": th_s, "breakdown": breakdown, "english": eng})
    
    data = load_data()
    data.append({
        "toki_pona": tp_word, "thai": th_word, "romanization": rom, 
        "sentences": sentences, "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M")
    })
    save_data(data)

def edit_entry():
    data = load_data()
    word_to_find = input("\nWord to edit: ").strip().lower()
    for entry in data:
        if entry['toki_pona'].lower() == word_to_find:
            mode = input("1. Main Word | 2. Sentences: ")
            if mode == '1':
                entry['thai'] = input(f"New Thai [{entry['thai']}]: ") or entry['thai']
            elif mode == '2':
                for i, s in enumerate(entry['sentences']):
                    if input(f"Edit Sentence {i+1} ({s['tp_s']})? (y/n): ") == 'y':
                        s['tp_s'] = input("New TP: ") or s['tp_s']
                        s['th_s'] = input("New TH: ") or s['th_s']
                        s['english'] = input("New EN: ") or s['english']
            save_data(data)
            print("✅ Updated!")
            return
    print("❌ Word not found.")

def show_glossary():
    data = load_data()
    print(f"\n{'DATE':<12} | {'TOKI PONA':<12} | {'THAI'}")
    print("-" * 45)
    for entry in data:
        date = entry.get('timestamp', 'N/A').split(' ')[0]
        print(f"{date:<12} | {entry['toki_pona']:<12} | {entry['thai']}")

# --- 5. THE START BUTTON ---

def main():
    while True:
        print("\n" + "="*40)
        print("1. Add | 2. Quiz | 3. Log & Play | 4. Glossary | 5. Edit | 6. Exit")
        choice = input("Select: ")
        if choice == '1': add_entry()
        elif choice == '2': run_quiz()
        elif choice == '3': view_log()
        elif choice == '4': show_glossary()
        elif choice == '5': edit_entry()
        elif choice == '6': break

if __name__ == "__main__":
    main()