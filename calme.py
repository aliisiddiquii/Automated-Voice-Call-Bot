"""
AUTOMATED BOT CALLING SYSTEM - Computer Speaker Method

How it works:
1. Script makes call from your phone via ADB
2. Enables speakerphone on your phone
3. Plays bot audio from COMPUTER speakers
4. Phone microphone picks up computer audio
5. Receiver hears the bot message!

Setup: Place your phone near computer speakers for best audio quality.
"""

import pandas as pd
import subprocess
import time
import os
from gtts import gTTS
import pygame

# Configuration
CSV_FILE = "contact.csv"
COLUMN_NAME = "numbers"
AUDIO_FILE = "audio1.mp3"  # Your custom audio file (change filename here)
END_CALL_AFTER_MESSAGE = False  # Set True to auto hang up after bot message
POST_MESSAGE_HOLD_SECONDS = 30  # How long to keep the call alive after audio
DELAY_AFTER_PICKUP = 3  # Seconds to wait after receiver picks up before playing audio

# Configuration for ADB
ADB_PATH = "C:\\platform-tools-latest-windows\\platform-tools\\adb.exe"

def adb_command(cmd):
    """Execute ADB command safely"""
    try:
        # Replace 'adb' at the start with full path
        if cmd.startswith("adb "):
            cmd = ADB_PATH + " " + cmd[4:]
        return subprocess.check_output(cmd, shell=True, encoding="utf-8", errors="ignore")
    except Exception as e:
        print(f"⚠️ ADB command error: {e}")
        return ""

def get_call_state():
    """Return best-effort call state using telephony.registry and telecom dumpsys."""
    try:
        # Try telephony.registry first
        output = adb_command("adb shell dumpsys telephony.registry")
        if "mCallState=" in output:
            state_val = output.split("mCallState=")[1].split()[0]
            if state_val == "0":
                return "IDLE"
            if state_val == "1":
                return "RINGING"
            if state_val == "2":
                return "OFFHOOK"

        # Fallback to telecom
        tele_output = adb_command("adb shell dumpsys telecom")
        if "Call state:" in tele_output:
            # Look for lines like "Call state: ACTIVE" or "Call state: RINGING"
            for line in tele_output.splitlines():
                if "Call state:" in line:
                    val = line.split("Call state:")[-1].strip().upper()
                    if "ACTIVE" in val:
                        return "ACTIVE"
                    if "OFFHOOK" in val:
                        return "OFFHOOK"
                    if "RINGING" in val:
                        return "RINGING"
                    if "IDLE" in val:
                        return "IDLE"
        return "UNKNOWN"
    except Exception:
        return "UNKNOWN"

def is_device_on_call():
    """Check if device is currently on a call"""
    state = get_call_state()
    return state in ("OFFHOOK", "ACTIVE")

def is_call_picked_up():
    """Check if the outgoing call has been picked up/answered by the receiver"""
    # Check telephony.registry for both OFFHOOK and call duration to confirm receiver answered
    reg = adb_command("adb shell dumpsys telephony.registry")
    
    # First check: Call state must be OFFHOOK (2)
    if "mCallState=" in reg:
        try:
            call_state = reg.split("mCallState=")[1].split()[0]
            # State 2 = OFFHOOK, but this includes dialing/ringing
            if call_state != "2":
                return False  # Not even in call state
            
            # Second check: Foreground call must be ACTIVE (not just ringing)
            if "mForegroundCallState=" in reg:
                fg_state = reg.split("mForegroundCallState=")[1].split()[0]
                # State 1 = ACTIVE (call answered and connected)
                # State 3 = DIALING, State 4 = RINGING
                if fg_state == "1":
                    # Third check: Verify call has some duration (not just connected)
                    # This adds extra safety to ensure receiver has truly answered
                    telecom = adb_command("adb shell dumpsys telecom")
                    # Look for active call with duration
                    if "state=ACTIVE" in telecom or "STATE_ACTIVE" in telecom:
                        return True
                return False
        except Exception:
            pass
    
    return False

def generate_bot_audio():
    """Convert bot message text to speech audio file"""
    try:
        print(f"🎙️ Generating bot audio message...")
        tts = gTTS(text=BOT_MESSAGE, lang='en', slow=False)
        tts.save(AUDIO_FILE)
        print(f"✅ Audio generated: {AUDIO_FILE}")
        return True
    except Exception as e:
        print(f"❌ Error generating audio: {e}")
        return False

def enable_phone_speaker():
    """Enable speakerphone on the device during call"""
    try:
        print(f"📢 Enabling speakerphone on device...")
        # Toggle speaker mode using keyevent
        subprocess.call(f'{ADB_PATH} shell input keyevent 61', shell=True)  # Speaker toggle
        time.sleep(0.5)
        time.sleep(0.2)
        return True
    except Exception as e:
        print(f"⚠️ Could not enable speaker automatically: {e}")
        print("💡 Please manually enable speaker on your phone!")
        return False

def press_dtmf_keys(keys):
    """how are you  brother i am a bot"""
    try:
        for key in keys:
            print(f"📞 Pressing key: {key}")
            # DTMF keycodes: 0-9 use keycodes 7-16
            if key == 0:
                keycode = 7
            elif 1 <= key <= 9:
                keycode = key + 7  # 1=8, 2=9, 3=10, etc.
            elif key == '*':
                keycode = 17  # KEYCODE_STAR
            elif key == '#':
                keycode = 18  # KEYCODE_POUND
            else:
                print(f"⚠️ Invalid key: {key}")
                continue
            
            subprocess.call(f'{ADB_PATH} shell input keyevent {keycode}', shell=True)
            time.sleep(1)  # Wait between key presses
        
        return True
    except Exception as e:
        print(f"❌ Error pressing keys: {e}")
        return False

def play_audio_from_computer():
    """Play audio from computer speakers - phone mic will pick it up"""
    try:
        print(f"🔊 Playing bot message from COMPUTER speakers...")
        print(f"📱 Make sure phone is near computer speakers!")
        
        # Initialize pygame mixer
        pygame.mixer.init()
        pygame.mixer.music.load(AUDIO_FILE)
        pygame.mixer.music.play()
        
        # Wait for audio to finish playing, but monitor call state
        while pygame.mixer.music.get_busy():
            # Check if call is still active during playback
            if not is_call_picked_up():
                print("⚠️ Call was cut during audio playback - stopping...")
                pygame.mixer.music.stop()
                pygame.mixer.quit()
                return False  # Return False to indicate call was cut
            time.sleep(0.1)
        
        pygame.mixer.quit()
        
        print(f"✅ Audio playback completed")
        return True
    except Exception as e:
        print(f"❌ Error playing audio: {e}")
        pygame.mixer.quit()
        return False

def end_call():
    """End the current call"""
    print("📵 Ending call...")
    subprocess.call(f'{ADB_PATH} shell input keyevent KEYCODE_ENDCALL', shell=True)
    time.sleep(1)  # Wait for call to fully terminate

def make_phone_call(phone_number):
    """Initiate a phone call to the given number"""
    # Format phone number (add country code if needed)
    formatted_number = "+91" + str(phone_number)  # Change +91 to your country code
    print(f"\n📞 Calling {formatted_number}...")
    
    command = f'{ADB_PATH} shell am start -a android.intent.action.CALL -d tel:{formatted_number}'
    subprocess.call(command, shell=True)

# ==================== MAIN EXECUTION ====================

print("\n🤖 ===== AUTOMATED BOT CALLING SYSTEM =====\n")

# Step 1: Check if audio file exists
print(f"Step 1: Checking audio file: {AUDIO_FILE}...")
if not os.path.exists(AUDIO_FILE):
    print(f"❌ Audio file not found: {AUDIO_FILE}")
    print("Please make sure your audio file is in the same folder.")
    exit(1)
print(f"✅ Audio file found: {AUDIO_FILE}")

# Step 2: Read contacts from CSV
print(f"\nStep 2: Reading contacts from {CSV_FILE}...")
try:
    df = pd.read_csv(CSV_FILE)
    phone_numbers = df[COLUMN_NAME].tolist()
    print(f"✅ Found {len(phone_numbers)} contact(s) to call\n")
except Exception as e:
    print(f"❌ Error reading CSV: {e}")
    exit(1)

# Step 3: Instructions
print("\n" + "="*60)
print("⚠️  IMPORTANT SETUP:")
print("1. Place your phone NEAR computer speakers")
print("2. Turn UP your computer speaker volume")
print("3. Phone will auto-enable speaker when call connects")
print("="*60)
print("\n🚀 Starting automated calls in 3 seconds...")
time.sleep(0.5)

# Step 4: Make calls (auto-start without user prompt)
print("\nStep 4: Starting automated calls...\n")
for idx, phone_number in enumerate(phone_numbers, 1):
    print(f"{'='*50}")
    print(f"📋 Contact {idx}/{len(phone_numbers)}")
    
    # Ensure phone is idle before making next call
    if idx > 1:
        print("⏳ Waiting for phone to be fully idle...")
        time.sleep(3)
        # Verify phone is not on call before proceeding
        wait_count = 0
        while is_device_on_call() and wait_count < 10:
            time.sleep(1)
            wait_count += 1
        print("✅ Phone is idle, ready for next call")
    
    # Make the call
    make_phone_call(phone_number)
    time.sleep(3)  # Initial wait before checking
    
    audio_played = False
    call_connected = False
    call_start_time = time.time()
    connection_wait_time = 15  # Wait 20 seconds for call to be picked up
    
    # Monitor call status
    while True:
        current_time = time.time()
        elapsed_time = current_time - call_start_time
        
        # Debug: Show elapsed time every 2 seconds
        if int(elapsed_time) % 2 == 0 and elapsed_time > 0:
            print(f"⏳ Waiting for call to be picked up... ({int(elapsed_time)}s/{connection_wait_time}s)")
        
        # Check if call is actually picked up (answered)
        picked_up = is_call_picked_up()
        
        if picked_up:
            if not call_connected:
                print("✅ Call picked up by receiver!")
                call_connected = True
                print(f"⏳ Waiting {DELAY_AFTER_PICKUP} seconds before playing audio...")
                time.sleep(DELAY_AFTER_PICKUP)  # Wait before playing audio
            
            # Play bot message once from computer
            if not audio_played:
                # Press DTMF keys for IVR navigation (e.g., press 1 for English)
                
                
                enable_phone_speaker()  # Enable speaker on phone
                
                print("\n" + "="*50)
                print("🎵 PLAYING AUDIO FROM COMPUTER NOW")
                print("📱 Receiver will hear the bot message!")
                print("="*50 + "\n")
                
                # Play audio and check if it completed successfully
                playback_success = play_audio_from_computer()  # Play from PC speakers
                audio_played = True
                
                if not playback_success:
                    # Call was cut during audio playback
                    print("📴 Call cut during playback - moving to next number")
                    end_call()
                    break
                
                # Optionally keep the call alive after the message
                if END_CALL_AFTER_MESSAGE:
                    print("\n📵 Ending call after message...")
                    end_call()
                else:
                    hold_deadline = time.time() + POST_MESSAGE_HOLD_SECONDS
                    print(f"\n☎️ Keeping call open for up to {POST_MESSAGE_HOLD_SECONDS}s after audio (no hangup sent)...")
                    while time.time() < hold_deadline and is_device_on_call():
                        time.sleep(1)
                    print("✅ Post-message hold finished; call left open (you or receiver can end it).")
                break  # Exit the monitoring loop
            
            time.sleep(0.5)
        else:
            # Call not active
            if call_connected and audio_played:
                # Call was connected and audio played, normal completion
                print("📴 Call ended after message delivery")
                break
            elif call_connected and not audio_played:
                # Call was picked but cut before audio played
                print("📴 Call was cut by receiver before message - moving to next number")
                end_call()
                break
            elif elapsed_time >= connection_wait_time:
                # Call not picked up within timeout
                print(f"⏱️ Call not picked up within {connection_wait_time} seconds - moving to next number")
                end_call()
                break
            else:
                # Still waiting for call to be picked up
                time.sleep(0.5)
        
        # Safety timeout: end call after 60 seconds
        if elapsed_time > 60:
            print("⏱️ Call timeout reached (60s)")
            end_call()
            break
    
    # Wait before next call and ensure cleanup
    if idx < len(phone_numbers):
        print(f"⏳ Cleaning up and waiting before next call...\n")
        time.sleep(3)  # Increased wait time between calls

print("\n✅ ===== ALL CALLS COMPLETED =====")
print(f"📊 Total calls made: {len(phone_numbers)}")