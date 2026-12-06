# Medicine Reminder App

A mobile medicine reminder application built with Python and Kivy to help users track medication schedules, receive timely reminders, and manage daily routines.

## Project Structure

- `main.py` — Main Kivy application interface and reminder logic.
- `service/` — Background service and reminder handling modules.
- `medicines.db` — Local database storing medicine schedules and records.

## Installation & Setup

1. Create and activate a virtual environment:
   ```bash
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
2. Install required dependencies (such as Kivy):
   ```bash
   pip install kivy
   ```
3. Run the app on desktop for testing:
   ```bash
   python main.py
   ```

## Installing the Android APK

1. Go to the **Releases** section on the GitHub repository page.
2. Download the latest `.apk` file.
3. Transfer it to your Android device (if needed) and open it to install (enable **Install unknown apps** if prompted by Android).
