import customtkinter as ctk

class EmployeeFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, corner_radius=0, fg_color="transparent")
        
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.header = ctk.CTkLabel(self, text="Employee Management", font=ctk.CTkFont(size=28, weight="bold"))
        self.header.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")
        
        self.top_bar = ctk.CTkFrame(self, fg_color="transparent")
        self.top_bar.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        
        self.add_btn = ctk.CTkButton(self.top_bar, text="+ Add Employee", fg_color="#00b894", hover_color="#55efc4", command=self.add_employee)
        self.add_btn.pack(side="left")
        
        self.delete_btn = ctk.CTkButton(self.top_bar, text="Delete Selected", fg_color="#d63031", hover_color="#ff7675", command=self.delete_employee)
        self.delete_btn.pack(side="left", padx=10)

        self.tree_frame = ctk.CTkFrame(self)
        self.tree_frame.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.tree_frame.grid_rowconfigure(0, weight=1)
        self.tree_frame.grid_columnconfigure(0, weight=1)
        
        self.setup_treeview()

    def setup_treeview(self):
        from tkinter import ttk
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview.Heading", font=("Segoe UI", 12, "bold"), background="#3a0ca3", foreground="white")
        style.configure("Treeview", font=("Segoe UI", 11), rowheight=30, background="#f4f6f9", fieldbackground="#f4f6f9")
        style.map("Treeview", background=[("selected", "#4361ee")], foreground=[("selected", "white")])

        self.columns = ("emp_id", "emp_username", "emp_name", "emp_mail", "emp_phone", "emp_designation")
        self.tree = ttk.Treeview(self.tree_frame, columns=self.columns, show="headings", selectmode="extended")
        
        self.vsb = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=self.vsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        self.vsb.grid(row=0, column=1, sticky="ns")

        headings = ["ID", "Username", "Name", "Email", "Phone", "Designation"]
        for col, heading in zip(self.columns, headings):
            self.tree.heading(col, text=heading)
            self.tree.column(col, width=150)

    def refresh_data(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        from core.database import db
        data = db.fetch_all("SELECT emp_id, emp_username, emp_name, emp_mail, emp_phone, emp_designation FROM employee")
        if data:
            for row in data:
                self.tree.insert("", "end", values=row)

    def delete_employee(self):
        from tkinter import messagebox
        from core.database import db
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select an employee to delete.")
            return
            
        confirm = messagebox.askyesno("Confirm", "Are you sure you want to delete selected employee(s)?")
        if confirm:
            for item in selected:
                e_id = self.tree.item(item)["values"][0]
                db.execute_query("DELETE FROM employee WHERE emp_id=?", (e_id,))
            self.refresh_data()
            messagebox.showinfo("Success", "Employee(s) deleted.")

    def add_employee(self):
        EmployeeDialog(self.master, on_save=self.refresh_data)

class EmployeeDialog(ctk.CTkToplevel):
    def __init__(self, master, on_save=None):
        super().__init__(master)
        self.on_save = on_save
        self.title("Add Employee")
        self.geometry("400x500")
        self.resizable(False, False)
        
        self.grab_set()
        
        f = ctk.CTkFrame(self)
        f.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(f, text="Add Employee", font=ctk.CTkFont(size=24, weight="bold")).pack(anchor="w", pady=(0, 20))
        
        fields = ["Username", "Full Name", "Email", "Phone", "Address", "Designation", "Password"]
        self.entries = {}
        for field in fields:
            e = ctk.CTkEntry(f, placeholder_text=field, show="*" if field == "Password" else None)
            e.pack(fill="x", pady=5)
            self.entries[field] = e
            
        btn_frame = ctk.CTkFrame(f, fg_color="transparent")
        btn_frame.pack(pady=20)
        
        ctk.CTkButton(btn_frame, text="Save Employee", fg_color="#00b894", hover_color="#55efc4", command=self.save).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="Cancel", fg_color="gray", command=self.destroy).pack(side="left", padx=10)
        
    def save(self):
        from core.database import db
        import hashlib
        from tkinter import messagebox
        get = lambda k: self.entries[k].get().strip()
        
        u = get("Username")
        p = get("Password")
        if not u or not p:
            messagebox.showerror("Error", "Username and Password are required.")
            return
            
        h = hashlib.sha256(p.encode()).hexdigest()
        
        r = db.fetch_all("SELECT emp_id FROM employee ORDER BY CAST(emp_id AS INTEGER) DESC LIMIT 1")
        next_id = (int(r[0][0]) + 1) if r else 1
        
        db.execute_query(
            "INSERT INTO employee (emp_id, emp_username, emp_name, emp_mail, emp_phone, emp_address, emp_designation, emp_password) VALUES (?,?,?,?,?,?,?,?)",
            (next_id, u, get("Full Name"), get("Email"), get("Phone"), get("Address"), get("Designation"), h)
        )
        
        if self.on_save: self.on_save()
        self.destroy()

class InvoiceFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, corner_radius=0, fg_color="transparent")
        
        self.header = ctk.CTkLabel(self, text="Billing & Invoices", font=ctk.CTkFont(size=28, weight="bold"))
        self.header.pack(anchor="w", padx=20, pady=20)

        # Basic Layout for Billing
        self.split_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.split_frame.pack(fill="both", expand=True, padx=20, pady=10)
        
        self.left_panel = ctk.CTkFrame(self.split_frame, width=300)
        self.left_panel.pack(side="left", fill="y", padx=(0,10))
        
        self.right_panel = ctk.CTkFrame(self.split_frame)
        self.right_panel.pack(side="right", fill="both", expand=True)
        
        ctk.CTkLabel(self.left_panel, text="Customer Details", font=ctk.CTkFont(weight="bold")).pack(pady=10)
        ctk.CTkEntry(self.left_panel, placeholder_text="Phone Number...").pack(pady=10, padx=20, fill="x")
        ctk.CTkEntry(self.left_panel, placeholder_text="Name...").pack(pady=10, padx=20, fill="x")
        
        ctk.CTkLabel(self.left_panel, text="Add Product", font=ctk.CTkFont(weight="bold")).pack(pady=(30,10))
        ctk.CTkEntry(self.left_panel, placeholder_text="Scan Barcode or Enter ID...").pack(pady=10, padx=20, fill="x")
        ctk.CTkButton(self.left_panel, text="Add to Cart").pack(pady=10, padx=20, fill="x")

        ctk.CTkLabel(self.right_panel, text="Current Cart", font=ctk.CTkFont(weight="bold")).pack(pady=10)
        # Assuming ttk.Treeview goes here for the cart list
        
        self.checkout_btn = ctk.CTkButton(self.right_panel, text="Checkout & Print", fg_color="#00b894")
        self.checkout_btn.pack(side="bottom", pady=20, padx=20, fill="x")
