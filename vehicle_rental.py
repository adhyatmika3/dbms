import tkinter as tk
from tkinter import ttk, messagebox
from tkcalendar import DateEntry
import os
from datetime import datetime, timedelta
import re
import csv
import pymysql

DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',
    'password': '12345',
    'database': 'vehicle_rental',
}

def validate_phone(phone):
    return re.match(r'^\d{10}$', phone) is not None

def validate_name(name):
    return re.match(r'^[A-Za-z\s]{2,50}$', name) is not None

def validate_dates(pickup, return_date):
    today = datetime.now().date()
    if pickup < today:
        return False, "Pickup date cannot be in the past"
    if return_date <= pickup:
        return False, "Return date must be after pickup date"
    return True, "Valid"

def calculate_cost(vehicle_type, days):
    rates = {
        "Sedan": 1500, "SUV": 2500, "Hatchback": 1200, "Van": 2000, "Truck": 3000,
    }
    base = rates.get(vehicle_type, 1500)
    discount = 0.15 if days >= 7 else (0.10 if days >= 3 else 0)
    return int(base * days * (1 - discount))

def get_next_id(csv_file_path):
    if not os.path.exists(csv_file_path):
        return 1
    with open(csv_file_path, 'r', encoding='utf-8') as file:
        reader = csv.DictReader(file)
        rows = list(reader)
        if rows:
            return int(rows[-1]['Reservation_ID']) + 1
        else:
            return 1

def save_to_csv(data):
    csv_file = data['csv_file']
    file_exists = os.path.isfile(csv_file)
    with open(csv_file, mode='a', newline='', encoding='utf-8') as f:
        fieldnames = ['Reservation_ID', 'Customer_Name', 'Vehicle_Type', 'Pickup_Date',
                      'Return_Date', 'Contact_Number', 'Duration_Days', 'Estimated_Cost',
                      'Status', 'Timestamp']
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        if not file_exists:
            writer.writeheader()
        writer.writerow({
            'Reservation_ID': data['reservation_id'],
            'Customer_Name': data['customer_name'],
            'Vehicle_Type': data['vehicle_type'],
            'Pickup_Date': data['pickup_date'],
            'Return_Date': data['return_date'],
            'Contact_Number': data['contact_number'],
            'Duration_Days': data['duration_days'],
            'Estimated_Cost': data['estimated_cost'],
            'Status': data['status'],
            'Timestamp': data['timestamp']
        })

def import_csv_to_mysql(csv_file):
    try:
        conn = pymysql.connect(**DB_CONFIG)
        cursor = conn.cursor()
        with open(csv_file, mode='r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            inserted = 0
            for row in reader:
                cursor.execute("SELECT COUNT(*) FROM reservations WHERE reservation_id = %s", (row['Reservation_ID'],))
                exists = cursor.fetchone()[0]
                if exists:
                    continue
                cursor.execute(
                    """INSERT INTO reservations (reservation_id, customer_name, vehicle_type, pickup_date, return_date,
                    contact_number, duration, estimated_cost, status, timestamp) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)""",
                    (
                        int(row['Reservation_ID']),
                        row['Customer_Name'],
                        row['Vehicle_Type'],
                        row['Pickup_Date'],
                        row['Return_Date'],
                        row['Contact_Number'],
                        int(row['Duration_Days']),
                        int(row['Estimated_Cost']),
                        row['Status'],
                        row['Timestamp']
                    )
                )
                inserted += 1
            conn.commit()
            cursor.close()
            conn.close()
        return inserted
    except Exception as e:
        messagebox.showerror("Error", f"Import to MySQL failed:\n{e}")
        return None

def submit_and_import():
    name = name_var.get().strip()
    vehicle = vehicle_var.get()
    contact = contact_var.get().strip()
    pickup = pickup_calendar.get_date()
    return_date = return_calendar.get_date()

    if not name or not validate_name(name):
        messagebox.showerror("Validation Error", "Please enter a valid customer name.")
        return
    if vehicle == "Select":
        messagebox.showerror("Validation Error", "Please select a vehicle type.")
        return
    if not contact or not validate_phone(contact):
        messagebox.showerror("Validation Error", "Please enter a valid 10-digit contact number.")
        return
    is_valid, msg = validate_dates(pickup, return_date)
    if not is_valid:
        messagebox.showerror("Date Validation Error", msg)
        return

    duration = (return_date - pickup).days
    cost = calculate_cost(vehicle, duration)

    confirm_msg = (
        f"Please confirm reservation details:\n\n"
        f"Name: {name}\nVehicle: {vehicle}\nPickup Date: {pickup}\nReturn Date: {return_date}\n"
        f"Duration: {duration} days\nEstimated Cost: ₹{cost}\nContact: {contact}"
    )
    if not messagebox.askyesno("Confirm Reservation", confirm_msg):
        return

    script_dir = os.path.dirname(os.path.abspath(__file__))
    csv_file_path = os.path.join(script_dir, "reservations.csv")
    reservation_id = get_next_id(csv_file_path)
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    data = {
        'csv_file': csv_file_path,
        'reservation_id': reservation_id,
        'customer_name': name,
        'vehicle_type': vehicle,
        'pickup_date': pickup,
        'return_date': return_date,
        'contact_number': contact,
        'duration_days': duration,
        'estimated_cost': cost,
        'status': 'Pending',
        'timestamp': timestamp
    }

    save_to_csv(data)
    inserted = import_csv_to_mysql(csv_file_path)
    if inserted is not None:
        messagebox.showinfo("Success", f"Reservation saved and {inserted} new records imported into MySQL!")
        clear_fields()
    else:
        messagebox.showerror("Error", "Reservation saved but importing into MySQL failed.")

def clear_fields():
    name_var.set("")
    vehicle_var.set("Select")
    contact_var.set("")
    pickup_calendar.set_date(datetime.now().date())
    return_calendar.set_date(datetime.now().date() + timedelta(days=1))

root = tk.Tk()
root.title("Vehicle Reservation System")
root.geometry("680x430")
root.configure(bg="#f0f4f7")

style = ttk.Style()
style.theme_use("clam")

name_var = tk.StringVar()
vehicle_var = tk.StringVar(value="Select")
contact_var = tk.StringVar()

title_frame = tk.Frame(root, bg="#2c3e50", height=80)
title_frame.pack(fill="x")
ttk.Label(title_frame, text="Vehicle Reservation System", background="#2c3e50", foreground="white", font=("Segoe UI", 22, "bold")).pack(pady=20)

main_frame = ttk.Frame(root, padding=20)
main_frame.pack(fill="both", expand=True)

form_frame = ttk.LabelFrame(main_frame, text="Reservation Details", padding=20)
form_frame.pack(pady=10, fill="both")

ttk.Label(form_frame, text="Customer Name *").grid(row=0, column=0, sticky="w", pady=5)
ttk.Entry(form_frame, textvariable=name_var, width=30).grid(row=0, column=1, pady=5)

ttk.Label(form_frame, text="Vehicle Type *").grid(row=1, column=0, sticky="w", pady=5)
vehicle_combo = ttk.Combobox(form_frame, textvariable=vehicle_var, values=["Sedan", "SUV", "Hatchback", "Van", "Truck"], state="readonly")
vehicle_combo.grid(row=1, column=1, pady=5)

ttk.Label(form_frame, text="Pickup Date *").grid(row=2, column=0, sticky="w", pady=5)
pickup_calendar = DateEntry(form_frame, width=27, background='darkblue', foreground='white', borderwidth=2, date_pattern="yyyy-mm-dd", mindate=datetime.now().date())
pickup_calendar.grid(row=2, column=1, pady=5)

ttk.Label(form_frame, text="Return Date *").grid(row=3, column=0, sticky="w", pady=5)
return_calendar = DateEntry(form_frame, width=27, background='darkblue', foreground='white', borderwidth=2, date_pattern="yyyy-mm-dd", mindate=datetime.now().date() + timedelta(days=1))
return_calendar.grid(row=3, column=1, pady=5)

ttk.Label(form_frame, text="Contact Number *").grid(row=4, column=0, sticky="w", pady=5)
ttk.Entry(form_frame, textvariable=contact_var, width=30).grid(row=4, column=1, pady=5)

button_frame = ttk.Frame(main_frame)
button_frame.pack(pady=18)

ttk.Button(button_frame, text="Submit & Import", command=submit_and_import).pack(side="left", padx=9)
ttk.Button(button_frame, text="Clear", command=clear_fields).pack(side="left", padx=9)

root.mainloop()
