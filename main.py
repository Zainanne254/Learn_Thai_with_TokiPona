import json
import os
import random
import time
from gtts import gTTS
import pygame

# 1. Initialize the "Stereo System"
pygame.mixer.init()

DATA_FILE = "my_language_log.json"

# 2. Basic Functions (The "Warehouse" handlers)
def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

# 3. The Voice Function
def speak_thai(text):
    """Turns Thai text into sound and plays it."""
    try:
        tts = gTTS(text=text, lang='th')
        tts.save("temp_voice.mp3")
        pygame.mixer.music.load("temp_voice.mp3")
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            time.sleep(0.1)
        pygame.mixer.music.unload() 
    except Exception as e:
        print(f"🔊 Voice Error: {e}")

# 4. Adding words with 5 sentences
def add_entry():
    tp_word = input("\n[Main Word] Toki Pona: ")
    th_word = input("[Main Word] Thai Script: ")
    rom = input("[Main Word] Romanization: ")
    
    sentences = []
    print(f"\n--- Enter 5 Sentences for '{tp_word}' ---")
    for i in range(1, 6):
        print(f"\nSENTENCE {i}:")
        tp_s = input("  Toki Pona: ")
        th_s = input("  Thai Script: ")
        breakdown = input("  Breakdown: ")
        eng = input("  English Meaning: ")
        
        sentences.append({
            "tp_s": tp_s,
            "th_s": th_s,
            "breakdown": breakdown,
            "english": eng
        })

    data = load_data()
    data.append({
        "toki_pona": tp_word,
        "thai": th_word,
        "romanization": rom,
        "sentences": sentences,
        "fails": 0
    })
    save_data(data)
    print("\n✅ Saved! Listening to main word...")
    speak_thai(th_word)

# 5. The Quiz
def run_quiz():
    data = load_data()
    if not data: return print("Empty log!")

    target = random.choice(data)
    print(f"\n--- QUIZ ---")
    print(f"THAI: {target['thai']} ({target['romanization']})")
    speak_thai(target['thai'])
    
    guess = input("What is this in Toki Pona? ").lower().strip()
    
    if guess == target['toki_pona'].lower():
        print("\n✨ PONA! Now let's study the 5 sentences:")
        for s in target.get('sentences', []):
            print(f"\nTP: {s['tp_s']}")
            print(f"TH: {s['th_s']}")
            print(f"BREAKDOWN: {s['breakdown']}")
            print(f"ENGLISH: {s['english']}")
            speak_thai(s['th_s'])
            time.sleep(0.5) 
    else:
        print(f"❌ PAKALA! The word was: {target['toki_pona']}")
        target['fails'] = target.get('fails', 0) + 1
        save_data(data)

# 6. The "Ignition" (The part that was missing!)
def main():
    while True:
        print("\n--- MENU ---")
        print("1. Add Word (5 Sentences)")
        print("2. Take Quiz")
        print("3. Exit")
        choice = input("Choice: ")
        
        if choice == '1':
            add_entry()
        elif choice == '2':
            run_quiz()
        elif choice == '3':
            print("Tawa pona! (Goodbye!)")
            break

if __name__ == "__main__":
    main()