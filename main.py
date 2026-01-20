import json
import os
import random
from datetime import datetime

DATA_FILE = "my_language_log.json"

def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    return []

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def add_entry():
    tp = input("Toki Pona word: ")
    mean = input("English meaning: ")
    th = input("Thai script: ")
    rom = input("Thai Romanization/Pronunciation: ")
    
    entry = {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "toki_pona": tp,
        "meaning": mean,
        "thai": th,
        "romanization": rom,
        "fails": 0  # New pocket to track mistakes!
    }
    
    data = load_data()
    data.append(entry)
    save_data(data)
    print("\n✅ Saved! Pona tawa sina!")

def run_quiz():
    data = load_data()
    if not data:
        print("Log is empty! Add words first.")
        return

    # Pick a random word
    target = random.choice(data)
    
    print(f"\n--- QUIZ ---")
    print(f"Thai: {target['thai']} ({target['romanization']})")
    guess = input("What is the Toki Pona word? ").lower().strip()
    
    if guess == target['toki_pona'].lower().strip():
        print("✅ Pona! You got it.")
    else:
        print(f"❌ Pakala! It was '{target['toki_pona']}'.")
        # Update the mistake log
        target['fails'] += 1
        save_data(data)
        print(f"Mistake logged. Total fails for this word: {target['fails']}")

def view_log():
    data = load_data()
    print("\n--- YOUR LANGUAGE LOG ---")
    # Sort by fails so you see what you struggle with most
    for i in sorted(data, key=lambda x: x['fails'], reverse=True):
        fail_marker = f" [! Fails: {i['fails']}]" if i['fails'] > 0 else ""
        print(f"{i['toki_pona']} -> {i['thai']} ({i['romanization']}){fail_marker}")

def main():
    while True:
        print("\n1. Add Word  2. View Log  3. Quiz Me  4. Exit")
        choice = input("Choice: ")
        if choice == '1': add_entry()
        elif choice == '2': view_log()
        elif choice == '3': run_quiz()
        elif choice == '4': break

if __name__ == "__main__":
    main()