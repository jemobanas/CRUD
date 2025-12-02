import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

class StudentProfilingApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Admin Panel")
        self.root.geometry("800x500")

        # --- Database Setup ---
        # We create a table if it doesn't exist yet
        self.conn = sqlite3.connect("student_data.db")
        self.cursor = self.conn.cursor()
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                id INTEGER PRIMARY KEY,
                name TEXT,
                course TEXT,
                section TEXT,
                status TEXT
            )
        ''')
        self.conn.commit()

        # --- UI Layout ---
        
        # 1. The Form Frame (Left Side - for input)
        self.frame_form = tk.Frame(self.root, bg="#f0f0f0", padx=20, pady=20)
        self.frame_form.pack(side=tk.LEFT, fill=tk.Y)

        tk.Label(self.frame_form, text="Student ID (Auto)", bg="#f0f0f0").pack(anchor="w")
        self.entry_id = tk.Entry(self.frame_form, state="readonly") # ID is auto-generated usually
        self.entry_id.pack(fill=tk.X, pady=5)

        tk.Label(self.frame_form, text="Name", bg="#f0f0f0").pack(anchor="w")
        self.entry_name = tk.Entry(self.frame_form)
        self.entry_name.pack(fill=tk.X, pady=5)

        tk.Label(self.frame_form, text="Course", bg="#f0f0f0").pack(anchor="w")
        self.entry_course = tk.Entry(self.frame_form)
        self.entry_course.pack(fill=tk.X, pady=5)

        tk.Label(self.frame_form, text="Section", bg="#f0f0f0").pack(anchor="w")
        self.entry_section = tk.Entry(self.frame_form)
        self.entry_section.pack(fill=tk.X, pady=5)

        tk.Label(self.frame_form, text="Status", bg="#f0f0f0").pack(anchor="w")
        self.combo_status = ttk.Combobox(self.frame_form, values=["Enrolled", "Graduated", "Dropped"])
        self.combo_status.pack(fill=tk.X, pady=5)

        # Buttons
        tk.Button(self.frame_form, text="Add Student", command=self.add_student, bg="#4CAF50", fg="white").pack(fill=tk.X, pady=10)
        tk.Button(self.frame_form, text="Update Selected", command=self.update_student, bg="#2196F3", fg="white").pack(fill=tk.X, pady=5)
        tk.Button(self.frame_form, text="Delete Selected", command=self.delete_student, bg="#f44336", fg="white").pack(fill=tk.X, pady=5)
        tk.Button(self.frame_form, text="Clear Form", command=self.clear_form).pack(fill=tk.X, pady=5)

        # 2. The Table Frame (Right Side - The "Read" part)
        self.frame_table = tk.Frame(self.root)
        self.frame_table.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Treeview Configuration
        columns = ("id", "name", "course", "section", "status")
        self.tree = ttk.Treeview(self.frame_table, columns=columns, show="headings")
        
        # Define Headings
        self.tree.heading("id", text="ID")
        self.tree.heading("name", text="Name")
        self.tree.heading("course", text="Course")
        self.tree.heading("section", text="Section")
        self.tree.heading("status", text="Status")

        # Define Columns size
        self.tree.column("id", width=50)
        self.tree.column("name", width=150)
        self.tree.column("course", width=80)
        self.tree.column("section", width=80)
        self.tree.column("status", width=100)

        self.tree.pack(fill=tk.BOTH, expand=True)

        # Bind Click Event (To select a row)
        self.tree.bind("<<TreeviewSelect>>", self.on_row_select)

        # Load initial data
        self.view_students()

    # --- CRUD Functions ---

    def add_student(self):
        """CREATE: Add a new record"""
        try:
            self.cursor.execute("INSERT INTO students (name, course, section, status) VALUES (?, ?, ?, ?)",
                                (self.entry_name.get(), self.entry_course.get(), self.entry_section.get(), self.combo_status.get()))
            self.conn.commit()
            self.view_students()
            self.clear_form()
            messagebox.showinfo("Success", "Student Added!")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def view_students(self):
        """READ: Fetch all data and put it in the table"""
        # Clear current list
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Fetch new data
        self.cursor.execute("SELECT * FROM students")
        rows = self.cursor.fetchall()
        for row in rows:
            self.tree.insert("", tk.END, values=row)

    def on_row_select(self, event):
        """Helper: When clicking a row, fill the form boxes"""
        selected_item = self.tree.selection()
        if selected_item:
            row = self.tree.item(selected_item)['values']
            self.clear_form()
            
            # Repopulate
            self.entry_id.configure(state="normal")
            self.entry_id.insert(0, row[0])
            self.entry_id.configure(state="readonly")
            
            self.entry_name.insert(0, row[1])
            self.entry_course.insert(0, row[2])
            self.entry_section.insert(0, row[3])
            self.combo_status.set(row[4])

    def update_student(self):
        """UPDATE: Change details of existing ID"""
        try:
            student_id = self.entry_id.get()
            if not student_id:
                messagebox.showwarning("Warning", "Select a student to update first.")
                return
            
            self.cursor.execute("""
                UPDATE students SET name=?, course=?, section=?, status=? WHERE id=?
            """, (self.entry_name.get(), self.entry_course.get(), self.entry_section.get(), self.combo_status.get(), student_id))
            
            self.conn.commit()
            self.view_students()
            self.clear_form()
            messagebox.showinfo("Success", "Student Updated!")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def delete_student(self):
        """DELETE: Remove a record"""
        try:
            student_id = self.entry_id.get()
            if not student_id:
                messagebox.showwarning("Warning", "Select a student to delete first.")
                return

            confirm = messagebox.askyesno("Confirm", "Are you sure you want to delete this student?")
            if confirm:
                self.cursor.execute("DELETE FROM students WHERE id=?", (student_id,))
                self.conn.commit()
                self.view_students()
                self.clear_form()
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def clear_form(self):
        """Helper: Empty the text boxes"""
        self.entry_id.configure(state="normal")
        self.entry_id.delete(0, tk.END)
        self.entry_id.configure(state="readonly")
        self.entry_name.delete(0, tk.END)
        self.entry_course.delete(0, tk.END)
        self.entry_section.delete(0, tk.END)
        self.combo_status.set('')

# Run the Application
if __name__ == "__main__":
    root = tk.Tk()
    app = StudentProfilingApp(root)
    root.mainloop()