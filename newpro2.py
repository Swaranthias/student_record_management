import tkinter as tk
from tkinter import ttk, messagebox
import csv, os, random
import matplotlib.pyplot as plt
import pandas as pd
from datetime import datetime

CSV_FILE = "students.csv"
running = True


# ----------------------------------------------------------
# INITIAL CSV SETUP
# ----------------------------------------------------------
def init_csv():
    if not os.path.exists(CSV_FILE):
        with open(CSV_FILE, "w", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Name", "Mobile", "Email", "Course", "Marks", "Gender"])


# ----------------------------------------------------------
# PARTICLE BACKGROUND
# ----------------------------------------------------------
class Particle:
    def __init__(self, canvas):
        self.canvas = canvas
        self.x = random.randint(0, 1200)
        self.y = random.randint(0, 800)
        self.size = random.randint(2, 5)
        self.speed = random.uniform(0.3, 1.0)
        self.color = random.choice(["#00eaff", "#7b2cbf", "#8a00d4"])
        self.id = canvas.create_oval(self.x, self.y, self.x + self.size, self.y + self.size,
                                     fill=self.color, outline="")

    def move(self):
        if not running:
            return
        dx = random.uniform(-0.5, 0.5) * self.speed
        dy = random.uniform(-0.5, 0.5) * self.speed
        self.canvas.move(self.id, dx, dy)

        self.x += dx
        self.y += dy

        if self.x < 0 or self.x > 1200 or self.y < 0 or self.y > 800:
            self.x = random.randint(0, 1200)
            self.y = random.randint(0, 800)
            self.canvas.coords(
                self.id, self.x, self.y,
                self.x + self.size, self.y + self.size
            )


# ----------------------------------------------------------
# BACKUP SYSTEM
# ----------------------------------------------------------
def backup_csv():
    if not os.path.exists("backup"):
        os.mkdir("backup")

    now = datetime.now().strftime("%Y_%m_%d_%H_%M")
    bname = f"backup/students_{now}.csv"

    with open(CSV_FILE, "r") as f:
        data = f.read()

    with open(bname, "w") as f:
        f.write(data)


# ----------------------------------------------------------
# AUTO ID
# ----------------------------------------------------------
def auto_id():
    if not os.path.exists(CSV_FILE):
        return "S001"

    with open(CSV_FILE, "r") as f:
        rows = list(csv.reader(f))

    if len(rows) <= 1:
        return "S001"

    last_id = rows[-1][0]
    num = int(last_id[1:]) + 1
    return f"S{num:03d}"


# ----------------------------------------------------------
# SAVE / UPDATE
# ----------------------------------------------------------
edit_index = None

def save_record():
    global edit_index

    name = entry_name.get().strip()
    mobile = entry_mobile.get().strip()
    email = entry_email.get().strip()
    course = entry_course.get().strip()
    marks = entry_marks.get().strip()
    gender = gender_var.get().strip()

    if not all([name, mobile, email, course, marks, gender]):
        messagebox.showerror("ERR", "Fill all fields!")
        return

    if not mobile.isdigit() or len(mobile) != 10:
        messagebox.showerror("ERR", "Mobile must be 10 digits!")
        return

    try:
        marks = float(marks)
    except:
        messagebox.showerror("ERR", "Marks must be a number!")
        return

    with open(CSV_FILE, "r") as f:
        rows = list(csv.reader(f))

    if edit_index is None:
        sid = auto_id()
        rows.append([sid, name, mobile, email, course, marks, gender])
    else:
        rows[edit_index+1] = [rows[edit_index+1][0], name, mobile, email, course, marks, gender]
        edit_index = None

    with open(CSV_FILE, "w", newline="") as f:
        csv.writer(f).writerows(rows)

    backup_csv()
    update_table()
    reset_form()
    messagebox.showinfo("OK!", "Record saved successfully!")


# ----------------------------------------------------------
# RESET
# ----------------------------------------------------------
def reset_form():
    entry_name.delete(0, tk.END)
    entry_mobile.delete(0, tk.END)
    entry_email.delete(0, tk.END)
    entry_course.delete(0, tk.END)
    entry_marks.delete(0, tk.END)
    gender_var.set("")


# ----------------------------------------------------------
# DELETE
# ----------------------------------------------------------
def delete_record():
    selected = table.selection()
    if not selected:
        messagebox.showerror("ERR", "Select a row!")
        return

    if not messagebox.askyesno("Confirm", "Delete record?"):
        return

    index = table.index(selected[0])

    with open(CSV_FILE, "r") as f:
        rows = list(csv.reader(f))

    del rows[index+1]

    with open(CSV_FILE, "w", newline="") as f:
        csv.writer(f).writerows(rows)

    update_table()


# ----------------------------------------------------------
# EDIT
# ----------------------------------------------------------
def edit_record():
    global edit_index

    selected = table.selection()
    if not selected:
        messagebox.showerror("ERR", "Select a row!")
        return

    edit_index = table.index(selected[0])
    values = table.item(selected[0], "values")

    entry_name.insert(0, values[1])
    entry_mobile.insert(0, values[2])
    entry_email.insert(0, values[3])
    entry_course.insert(0, values[4])
    entry_marks.insert(0, values[5])
    gender_var.set(values[6])


# ----------------------------------------------------------
# SEARCH
# ----------------------------------------------------------
def search():
    q = search_entry.get().lower()
    update_table(q)


# ----------------------------------------------------------
# SORT
# ----------------------------------------------------------
sort_state = {}

def sort_column(col):
    global sort_state
    rows = [table.item(child)["values"] for child in table.get_children()]
    reverse = sort_state.get(col, False)

    rows.sort(key=lambda r: str(r[col]).lower(), reverse=reverse)
    sort_state[col] = not reverse

    for c in table.get_children():
        table.delete(c)

    for r in rows:
        table.insert("", tk.END, values=r)


# ----------------------------------------------------------
# EXPORT EXCEL
# ----------------------------------------------------------
def export_excel():
    df = pd.read_csv(CSV_FILE)
    df.to_excel("students_export.xlsx", index=False)
    messagebox.showinfo("OK", "Excel exported!")


# ----------------------------------------------------------
# PIE CHART (BIG VERSION)
# ----------------------------------------------------------
def pie_chart():
    df = pd.read_csv(CSV_FILE)

    if df.empty:
        messagebox.showerror("Error", "No data!")
        return

    marks = pd.to_numeric(df["Marks"], errors="coerce").dropna().tolist()
    if len(marks) == 0:
        messagebox.showerror("Error", "Invalid marks!")
        return

    slices = [
        sum(1 for m in marks if m <= 40),
        sum(1 for m in marks if 41 <= m <= 60),
        sum(1 for m in marks if 61 <= m <= 80),
        sum(1 for m in marks if m >= 81)
    ]

    labels = ["0–40", "41–60", "61–80", "81–100"]
    colors = ["#ff0054", "#00eaff", "#7b2cbf", "#8a00d4"]

    plt.figure(figsize=(8, 8), dpi=100)
    plt.pie(slices, labels=labels, autopct="%1.1f%%", startangle=90, pctdistance=0.8, colors=colors)
    plt.title("Marks Distribution", fontsize=16)
    plt.tight_layout()
    plt.show()


# ----------------------------------------------------------
# DASHBOARD
# ----------------------------------------------------------
def update_dashboard():
    df = pd.read_csv(CSV_FILE)

    if df.empty:
        lbl_total.config(text="Total: 0")
        lbl_avg.config(text="Avg: 0")
        lbl_high.config(text="High: 0")
        lbl_pass.config(text="Pass: 0")
        return

    total = len(df)
    avg = df["Marks"].astype(float).mean()
    high = df["Marks"].astype(float).max()
    passed = len(df[df["Marks"].astype(float) >= 40])

    lbl_total.config(text=f"Total: {total}")
    lbl_avg.config(text=f"Avg: {avg:.2f}")
    lbl_high.config(text=f"High: {high}")
    lbl_pass.config(text=f"Pass: {passed}")


# ----------------------------------------------------------
# UPDATE TABLE
# ----------------------------------------------------------
def update_table(q=""):
    for r in table.get_children():
        table.delete(r)

    with open(CSV_FILE, "r") as f:
        reader = csv.reader(f)
        next(reader)

        for row in reader:
            if q in str(row).lower():
                table.insert("", tk.END, values=row)

    update_dashboard()


# ----------------------------------------------------------
# ANIMATION STOP
# ----------------------------------------------------------
def stop_animation():
    global running
    running = False


# ----------------------------------------------------------
# UI SETUP
# ----------------------------------------------------------
root = tk.Tk()
root.title("Dark Cyber Student Manager")

# CUSTOM WINDOW SIZE (FIX FOR CUT SCREEN)
WINDOW_WIDTH = 1350
WINDOW_HEIGHT = 750

screen_w = root.winfo_screenwidth()
screen_h = root.winfo_screenheight()

pos_x = int((screen_w - WINDOW_WIDTH) / 2)
pos_y = int((screen_h - WINDOW_HEIGHT) / 2)

root.geometry(f"{WINDOW_WIDTH}x{WINDOW_HEIGHT}+{pos_x}+{pos_y}")
root.configure(bg="#0d0d0d")

root.bind("<Escape>", lambda e: (stop_animation(), root.destroy()))

# background canvas
canvas = tk.Canvas(root, bg="#0d0d0d", highlightthickness=0)
canvas.place(relwidth=1, relheight=1)

particles = [Particle(canvas) for _ in range(50)]

def animate():
    if not running:
        return
    for p in particles:
        p.move()
    root.after(30, animate)

animate()


# ----------------------------------------------------------
# LEFT FORM PANEL
# ----------------------------------------------------------
panel = tk.Frame(root, bg="#0d0d0d")
panel.place(x=50, y=60)


def cyber_entry(label, font=None):
    tk.Label(panel, text=label, fg="#7b2cbf", bg="#0d0d0d",
             font=("Consolas", 14, "bold")).pack()

    entry = tk.Entry(panel, width=30, fg="#00eaff", bg="#121212",
                     font=font if font else ("Consolas", 14),
                     highlightcolor="#00eaff",
                     highlightbackground="#7b2cbf",
                     highlightthickness=2,
                     insertbackground="#00eaff")
    entry.pack(pady=6)
    return entry


entry_name = cyber_entry("Name", ("Comic Sans MS", 14, "bold"))
entry_mobile = cyber_entry("Mobile")
entry_email = cyber_entry("Email")
entry_course = cyber_entry("Course")
entry_marks = cyber_entry("Marks")

tk.Label(panel, text="Gender", fg="#7b2cbf", bg="#0d0d0d",
         font=("Consolas", 14, "bold")).pack()

gender_var = tk.StringVar()
gender_frame = tk.Frame(panel, bg="#0d0d0d")
gender_frame.pack()

for g in ["Male", "Female", "Other"]:
    tk.Radiobutton(gender_frame, text=g, variable=gender_var, value=g,
                   fg="#00eaff", bg="#0d0d0d", selectcolor="#121212").pack(side="left", padx=10)


def cyber_button(text, color, cmd):
    b = tk.Button(panel, text=text, bg=color, fg="white",
                  font=("Consolas", 14, "bold"),
                  width=22, pady=6, command=cmd)
    b.pack(pady=6)


cyber_button("💾 Save / Update", "#7b2cbf", save_record)
cyber_button("✏️ Edit Selected", "#9d4edd", edit_record)
cyber_button("🗑 Delete Selected", "#ff4d6d", delete_record)
cyber_button("📤 Export Excel", "#00eaff", export_excel)
cyber_button("📊 Pie Chart", "#8a00d4", pie_chart)


# ----------------------------------------------------------
# SEARCH
# ----------------------------------------------------------
search_entry = tk.Entry(root, width=40, bg="#121212", fg="#00eaff",
                        font=("Consolas", 14))
search_entry.place(x=480, y=20)

tk.Button(root, text="Search", bg="#7b2cbf", fg="white",
          font=("Consolas", 14), width=10,
          command=search).place(x=900, y=15)


# ----------------------------------------------------------
# TABLE LIST
# ----------------------------------------------------------
table_frame = tk.Frame(root, bg="#0d0d0d")
table_frame.place(x=430, y=60)

style = ttk.Style()
style.theme_use("clam")

style.configure("Cyber.Treeview",
                background="#121212",
                fieldbackground="#121212",
                foreground="#00eaff",
                rowheight=28)

style.configure("Cyber.Treeview.Heading",
                background="#7b2cbf",
                foreground="white",
                font=("Consolas", 14, "bold"))

table = ttk.Treeview(table_frame,
                     columns=("ID","Name","Mobile","Email","Course","Marks","Gender"),
                     show="headings", height=16,
                     style="Cyber.Treeview")
table.pack()

cols = ["ID","Name","Mobile","Email","Course","Marks","Gender"]

for i, c in enumerate(cols):
    table.heading(c, text=c, command=lambda col=i: sort_column(col))
    table.column(c, width=150, anchor="center")


# ----------------------------------------------------------
# DASHBOARD
# ----------------------------------------------------------
dash = tk.Frame(root, bg="#0d0d0d")
dash.place(x=430, y=550)

lbl_total = tk.Label(dash, text="Total: 0", fg="#00eaff",
                     bg="#0d0d0d", font=("Consolas", 14))
lbl_total.grid(row=0, column=0, padx=20)

lbl_avg = tk.Label(dash, text="Avg: 0", fg="#7b2cbf",
                   bg="#0d0d0d", font=("Consolas", 14))
lbl_avg.grid(row=0, column=1, padx=20)

lbl_high = tk.Label(dash, text="High: 0", fg="#8a00d4",
                    bg="#0d0d0d", font=("Consolas", 14))
lbl_high.grid(row=0, column=2, padx=20)

lbl_pass = tk.Label(dash, text="Pass: 0", fg="#00eaff",
                    bg="#0d0d0d", font=("Consolas", 14))
lbl_pass.grid(row=0, column=3, padx=20)


# ----------------------------------------------------------
# INIT SYSTEM
# ----------------------------------------------------------
init_csv()
update_table()
root.mainloop()
