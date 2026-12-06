import sqlite3
from datetime import datetime
import os

from kivy.app import App
from kivy.clock import Clock
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.uix.textinput import TextInput

from plyer import notification


# --------------------------------------------------
# DATABASE
# --------------------------------------------------

DB_NAME = "medicines.db"


def create_database():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS medicines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            dose TEXT NOT NULL,
            time TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            medicine_name TEXT NOT NULL,
            date TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# --------------------------------------------------
# MAIN APP
# --------------------------------------------------

class MedicineReminderApp(App):

    def build(self):

        create_database()

        layout = BoxLayout(
            orientation="vertical",
            padding=30,
            spacing=15
        )

        title = Label(
            text="Medicine Reminder",
            font_size=28,
            size_hint_y=None,
            height=70
        )

        layout.add_widget(title)

        add_button = Button(
            text="Add Medicine",
            size_hint_y=None,
            height=60
        )
        add_button.bind(on_press=self.add_medicine_popup)
        layout.add_widget(add_button)

        medicines_button = Button(
            text="My Medicines",
            size_hint_y=None,
            height=60
        )
        medicines_button.bind(on_press=self.show_medicines)
        layout.add_widget(medicines_button)

        history_button = Button(
            text="Medication History",
            size_hint_y=None,
            height=60
        )
        history_button.bind(on_press=self.show_history)
        layout.add_widget(history_button)

        exit_button = Button(
            text="Exit",
            size_hint_y=None,
            height=60
        )
        exit_button.bind(on_press=self.stop_app)
        layout.add_widget(exit_button)

        # Check reminders while app is open
        Clock.schedule_interval(self.check_medicines, 30)

        # Start Android background service
        self.start_background_service()

        return layout

    # --------------------------------------------------
    # START BACKGROUND SERVICE
    # --------------------------------------------------

    def start_background_service(self):

        try:
            from jnius import autoclass

            PythonActivity = autoclass(
                "org.kivy.android.PythonActivity"
            )

            ServiceMedicine = autoclass(
                "org.kivy.medicinereminder.ServiceMedicine"
            )

            activity = PythonActivity.mActivity

            ServiceMedicine.start(
                activity,
                ""
            )

        except Exception as e:
            print("Background service could not start:")
            print(e)

    # --------------------------------------------------
    # ADD MEDICINE
    # --------------------------------------------------

    def add_medicine_popup(self, instance):

        layout = BoxLayout(
            orientation="vertical",
            padding=15,
            spacing=10
        )

        name_input = TextInput(
            hint_text="Medicine name",
            multiline=False
        )

        dose_input = TextInput(
            hint_text="Dose (example: 1 tablet)",
            multiline=False
        )

        time_input = TextInput(
            hint_text="Time (HH:MM, example: 21:30)",
            multiline=False
        )

        save_button = Button(
            text="Save Medicine",
            size_hint_y=None,
            height=50
        )

        layout.add_widget(name_input)
        layout.add_widget(dose_input)
        layout.add_widget(time_input)
        layout.add_widget(save_button)

        popup = Popup(
            title="Add Medicine",
            content=layout,
            size_hint=(0.9, 0.7)
        )

        save_button.bind(
            on_press=lambda x: self.save_medicine(
                name_input,
                dose_input,
                time_input,
                popup
            )
        )

        popup.open()

    # --------------------------------------------------
    # SAVE MEDICINE
    # --------------------------------------------------

    def save_medicine(
        self,
        name_input,
        dose_input,
        time_input,
        popup
    ):

        name = name_input.text.strip()
        dose = dose_input.text.strip()
        time = time_input.text.strip()

        if not name or not dose or not time:
            self.show_message(
                "Error",
                "Please fill in all fields."
            )
            return

        try:
            datetime.strptime(time, "%H:%M")
        except ValueError:
            self.show_message(
                "Invalid Time",
                "Use 24-hour format.\nExample: 21:30"
            )
            return

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO medicines (name, dose, time)
            VALUES (?, ?, ?)
            """,
            (name, dose, time)
        )

        conn.commit()
        conn.close()

        popup.dismiss()

        self.show_message(
            "Saved",
            f"{name} has been added."
        )

    # --------------------------------------------------
    # SHOW MEDICINES
    # --------------------------------------------------

    def show_medicines(self, instance):

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute(
            "SELECT id, name, dose, time FROM medicines"
        )

        medicines = cursor.fetchall()

        conn.close()

        layout = BoxLayout(
            orientation="vertical",
            padding=15,
            spacing=10
        )

        if not medicines:

            layout.add_widget(
                Label(text="No medicines added yet.")
            )

        else:

            for medicine in medicines:

                medicine_id = medicine[0]
                name = medicine[1]
                dose = medicine[2]
                time = medicine[3]

                row = BoxLayout(
                    size_hint_y=None,
                    height=60,
                    spacing=5
                )

                info = Label(
                    text=f"{name}\n{dose} - {time}"
                )

                taken_button = Button(
                    text="Taken",
                    size_hint_x=0.3
                )

                missed_button = Button(
                    text="Missed",
                    size_hint_x=0.3
                )

                delete_button = Button(
                    text="Delete",
                    size_hint_x=0.3
                )

                taken_button.bind(
                    on_press=lambda x, n=name:
                    self.record_history(n, "Taken")
                )

                missed_button.bind(
                    on_press=lambda x, n=name:
                    self.record_history(n, "Missed")
                )

                delete_button.bind(
                    on_press=lambda x, i=medicine_id:
                    self.delete_medicine(i)
                )

                row.add_widget(info)
                row.add_widget(taken_button)
                row.add_widget(missed_button)
                row.add_widget(delete_button)

                layout.add_widget(row)

        close_button = Button(
            text="Close",
            size_hint_y=None,
            height=50
        )

        layout.add_widget(close_button)

        popup = Popup(
            title="My Medicines",
            content=layout,
            size_hint=(0.95, 0.9)
        )

        close_button.bind(
            on_press=popup.dismiss
        )

        popup.open()

    # --------------------------------------------------
    # DELETE MEDICINE
    # --------------------------------------------------

    def delete_medicine(self, medicine_id):

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute(
            "DELETE FROM medicines WHERE id=?",
            (medicine_id,)
        )

        conn.commit()
        conn.close()

        self.show_message(
            "Deleted",
            "Medicine deleted."
        )

    # --------------------------------------------------
    # HISTORY
    # --------------------------------------------------

    def record_history(self, medicine_name, status):

        today = datetime.now().strftime("%Y-%m-%d %H:%M")

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO history
            (medicine_name, date, status)
            VALUES (?, ?, ?)
            """,
            (medicine_name, today, status)
        )

        conn.commit()
        conn.close()

        self.show_message(
            "Saved",
            f"{medicine_name}: {status}"
        )

    def show_history(self, instance):

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT medicine_name, date, status
            FROM history
            ORDER BY id DESC
            """
        )

        records = cursor.fetchall()

        conn.close()

        text = ""

        if not records:

            text = "No medication history yet."

        else:

            for medicine, date, status in records:

                text += (
                    f"{medicine}\n"
                    f"{date} - {status}\n\n"
                )

        layout = BoxLayout(
            orientation="vertical",
            padding=15
        )

        layout.add_widget(
            Label(text=text)
        )

        close_button = Button(
            text="Close",
            size_hint_y=None,
            height=50
        )

        layout.add_widget(close_button)

        popup = Popup(
            title="Medication History",
            content=layout,
            size_hint=(0.9, 0.8)
        )

        close_button.bind(
            on_press=popup.dismiss
        )

        popup.open()

    # --------------------------------------------------
    # CHECK REMINDERS WHILE APP IS OPEN
    # --------------------------------------------------

    def check_medicines(self, dt):

        current_time = datetime.now().strftime("%H:%M")

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()

        cursor.execute(
            "SELECT name, dose, time FROM medicines"
        )

        medicines = cursor.fetchall()

        conn.close()

        for name, dose, time in medicines:

            if time == current_time:

                notification.notify(
                    title="Medicine Reminder",
                    message=f"Time to take {name} - {dose}",
                    timeout=10
                )

    # --------------------------------------------------
    # MESSAGE
    # --------------------------------------------------

    def show_message(self, title, message):

        popup = Popup(
            title=title,
            content=Label(text=message),
            size_hint=(0.8, 0.3)
        )

        popup.open()

    # --------------------------------------------------
    # EXIT
    # --------------------------------------------------

    def stop_app(self, instance):

        self.stop()


# --------------------------------------------------
# RUN
# --------------------------------------------------

if __name__ == "__main__":
    MedicineReminderApp().run()