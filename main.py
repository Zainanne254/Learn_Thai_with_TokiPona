import json
import os
from datetime import datetime

# File where your data will be saved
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
    toki_pona = input("Enter Toki Pona word/sentence: ")
    meaning = input("Enter English meaning: ")
    thai = input("Enter Thai translation: ")
    
    entry = {
        "date": datetime.now().strftime("%Y-%m-%d"),
        "toki_pona": toki_pona,
        "meaning": meaning,
        "thai": thai
    }
    
    data = load_data()
    data.append(entry)
    save_data(data)
    print("\n✅ Entry saved successfully!")

def view_log():
    data = load_data()
    if not data:
        print("\nYour log is empty. Start learning!")
        return
    
    print("\n--- YOUR LANGUAGE LOG ---")
    for item in data:
        print(f"[{item['date']}] {item['toki_pona']} -> {item['meaning']} (Thai: {item['thai']})")

def main():
    while True:
        print("\n1. Add New Entry")
        print("2. View All Entries")
        print("3. Exit")
        choice = input("Choose an option: ")
        
        if choice == '1':
            add_entry()
        elif choice == '2':
            view_log()
        elif choice == '3':
            break
        else:
            print("Invalid choice, try again.")

if __name__ == "__main__":
    main()