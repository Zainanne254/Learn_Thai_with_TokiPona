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
    """Shows all sentences with an ID. Enter ID to play audio."""
    data = load_data()
    if not data: return print("Log is empty!")

    all_sentences = []
    print(f"\n{'ID' : <3} | {'TOKI PONA' : <15} | {'THAI SCRIPT'}")
    print("-" * 55)

    counter = 1
    for entry in data:
        for s in entry.get('sentences', []):
            print(f"{counter:<3} | {s['tp_s']:<15} | {s['th_s']}")
            all_sentences.append(s['th_s'])
            counter += 1

    choice = input("\nEnter ID to PLAY audio (or press Enter to go back): ")
    if choice.isdigit():
        idx = int(choice) - 1
        if 0 <= idx < len(all_sentences):
            print(f"🔊 Playing sentence #{choice}...")
            speak_thai(all_sentences[idx])
        else:
            print("❌ Number not found.")

def run_quiz():
    """The Elite Quiz: Records voice and uses AI to check pronunciation."""
    data = load_data()
    if not data: return print("Empty log!")
    
    word_entry = random.choice(data)
    if not word_entry.get('sentences'): return print("No sentences found.")
    s = random.choice(word_entry['sentences'])

    print(f"\n--- ELITE AUTO-GRADE QUIZ ---")
    print(f"English: {s['english']}")
    speak_thai(s['th_s'])
    
    filename = f"rec_{word_entry['toki_pona']}_{datetime.now().strftime('%H%M%S')}.wav"
    input("Press Enter to Record...")
    record_user(filename)
    
    print("\n🤖 AI is analyzing your pronunciation...")
    recognizer = sr.Recognizer()
    try:
        with sr.AudioFile(filename) as source:
            audio = recognizer.record(source)
            user_text = recognizer.recognize_google(audio, language='th-TH')
            print(f"AI heard: {user_text}")
            
            if user_text == s['th_s']:
                score = 100
                print("🏆 PERFECT!")
            else:
                score = 50 
                print(f"✅ AI understood, but try again for a perfect match.")
                print(f"Expected: {s['th_s']}")
    except:
        score = 0
        print("❌ AI could not understand. speak clearer!")

    if 'history' not in word_entry: word_entry['history'] = []
    word_entry['history'].append({"date": datetime.now().strftime("%Y-%m-%d"), "score": score})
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