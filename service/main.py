import os
import time
import sqlite3
from datetime import datetime

from plyer import notification


# --------------------------------------------------
# DATABASE LOCATION
# --------------------------------------------------

def get_database_path():

    android_private = os.environ.get("ANDROID_PRIVATE")

    if android_private:
        return os.path.join(
            android_private,
            "medicines.db"
        )

    return os.path.join(
        os.path.dirname(
            os.path.dirname(
                os.path.abspath(__file__)
            )
        ),
        "medicines.db"
    )


DB_NAME = get_database_path()


# --------------------------------------------------
# CHECK MEDICINES
# --------------------------------------------------

def check_medicines():

    try:

        if not os.path.exists(DB_NAME):
            return

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute(
            "SELECT name, dose, time FROM medicines"
        )

        medicines = cursor.fetchall()

        conn.close()

        current_time = datetime.now().strftime("%H:%M")

        for name, dose, medicine_time in medicines:

            if medicine_time == current_time:

                notification.notify(
                    title="Medicine Reminder",
                    message=f"Time to take {name} - {dose}",
                    timeout=10
                )

                print(
                    f"Reminder sent for {name}"
                )

    except Exception as e:

        print(
            "Service error:",
            e
        )


# --------------------------------------------------
# BACKGROUND LOOP
# --------------------------------------------------

while True:

    check_medicines()

    # Check every 30 seconds
    time.sleep(30)