# Dark Cyber Student Manager

A stylish **Student Record Management** application built using **Python (Tkinter)** with a glowing **dark cyber / neon theme**.  
It lets you store, view and analyse student details with a cool UI and basic data analytics.

---

## 🎯 Features

- Add / Update student records
- Auto-generated **Student ID** (S001, S002, …)
- Fields stored:
  - ID  
  - Name  
  - Mobile  
  - Email  
  - Course  
  - Marks  
  - Gender  
- **Edit selected** record
- **Delete selected** record (with confirmation)
- **Search bar** (filters table by any text – name, course, etc.)
- **Sortable table columns** (click on column heading to sort)
- Data stored in **CSV file** (`students.csv`)
- **Auto backup** of CSV into `backup/` folder
- **Export to Excel** (`students_export.xlsx` using pandas)
- **Pie Chart** of marks distribution using matplotlib
- **Dashboard stats**:
  - Total students  
  - Average marks  
  - Highest marks  
  - Number of students passed (marks ≥ 40)
- Animated **cyber particle background**
- Fixed window size so UI doesn’t get cut on any screen

---

## 🛠️ Technologies Used

- **Python 3**
- **Tkinter** – GUI
- **ttk.Treeview** – table widget
- **csv** – reading/writing records
- **pandas** – export data to Excel and numeric handling
- **matplotlib** – pie chart for marks analysis
- **os, datetime, random** – file handling, backups and animation

---

## 📦 Installation & Setup

1. **Install Python 3** (if not already installed).

2. Install required Python libraries:

   ```bash
   pip install matplotlib pandas
