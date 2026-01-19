# Automated-Voice-Call-Bot
Designed and implemented an automated bulk voice calling system using Python and Android ADB to place calls and deliver pre-recorded or AI-generated voice messages, enabling scalable voice-based notifications with minimal manual intervention.

## 🚀 Features
- Automated bulk calling using a contact list
- Plays pre-recorded voice message during calls
- Reads phone numbers directly from a CSV file
- Simple and lightweight Python implementation
- Easy to modify for different audio messages or contact lists

## 📂 Project Structure
callss/
│── calme.py # Main Python script
│── contact.csv # CSV file containing phone numbers
│── audio1.mp3 # Pre-recorded voice message

## 🛠 Technologies Used
- Python
- CSV file handling
- Audio playback
- Automation logic

## ⚙️ How It Works
1. The system reads phone numbers from `contact.csv`
2. The Python script initiates calls sequentially
3. A pre-recorded audio file (`audio1.mp3`) is played during each call
4. The process continues automatically for all contacts in the list

▶️ How to Run
1. Enable USB Debugging on your Android phone and connect it to the PC
2. Verify ADB connection: "adb devices"
3. Update phone numbers in contact.csv
4. Ensure audio1.mp3 is present in the project folder
5. Run the script: "python calme.py"
6. Keep the phone unlocked during execution
