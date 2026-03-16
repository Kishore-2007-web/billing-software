import customtkinter as ctk
from tkinter import ttk
from tkinter import messagebox
from core.database import db

class InventoryFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, corner_radius=0, fg_color="transparent")
        
        self.grid_rowconfigure(2, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Header
        self.header = ctk.CTkLabel(self, text="Inventory Management", font=ctk.CTkFont(size=28, weight="bold"))
        self.header.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")

        # Top Bar (Search + Add)
        self.top_bar = ctk.CTkFrame(self, fg_color="transparent")
        self.top_bar.grid(row=1, column=0, padx=20, pady=10, sticky="ew")
        
        self.search_entry = ctk.CTkEntry(self.top_bar, placeholder_text="Search by ID or Name...", width=300)
        self.search_entry.pack(side="left", padx=(0, 10))
        self.search_entry.bind("<Return>", self.search_data)
        
        self.search_btn = ctk.CTkButton(self.top_bar, text="Search", command=self.search_data)
        self.search_btn.pack(side="left", padx=(0, 10))
        
        self.add_btn = ctk.CTkButton(self.top_bar, text="+ Add Product", fg_color="#00b894", hover_color="#55efc4", command=self.add_product)
        self.add_btn.pack(side="right")
        
        self.delete_btn = ctk.CTkButton(self.top_bar, text="Delete Selected", fg_color="#d63031", hover_color="#ff7675", command=self.delete_product)
        self.delete_btn.pack(side="right", padx=10)

        # Treeview (Data Grid) Wrapper Frame
        self.tree_frame = ctk.CTkFrame(self)
        self.tree_frame.grid(row=2, column=0, padx=20, pady=(0, 20), sticky="nsew")
        self.tree_frame.grid_rowconfigure(0, weight=1)
        self.tree_frame.grid_columnconfigure(0, weight=1)
        
        self.setup_treeview()

    def setup_treeview(self):
        # Configure Tkinter style to match customtkinter
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview.Heading", font=("Segoe UI", 12, "bold"), background="#3a0ca3", foreground="white")
        style.configure("Treeview", font=("Segoe UI", 11), rowheight=30, background="#f4f6f9", fieldbackground="#f4f6f9")
        style.map("Treeview", background=[("selected", "#4361ee")], foreground=[("selected", "white")])

        self.columns = ("product_id", "product_name", "product_brand", "product_size", "product_stock", "product_mrp")
        
        self.tree = ttk.Treeview(self.tree_frame, columns=self.columns, show="headings", selectmode="extended")
        
        # Scrollbars
        self.vsb = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        self.hsb = ttk.Scrollbar(self.tree_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=self.vsb.set, xscrollcommand=self.hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        self.vsb.grid(row=0, column=1, sticky="ns")
        self.hsb.grid(row=1, column=0, sticky="ew")

        self.tree.bind("<Double-Button-1>", self.update_product)

        # Headings
        self.tree.heading("product_id", text="ID")
        self.tree.heading("product_name", text="Product Name")
        self.tree.heading("product_brand", text="Brand")
        self.tree.heading("product_size", text="Size")
        self.tree.heading("product_stock", text="Stock")
        self.tree.heading("product_mrp", text="MRP")

        # Column widths
        self.tree.column("product_id", width=80)
        self.tree.column("product_name", width=200)
        self.tree.column("product_brand", width=150)
        self.tree.column("product_size", width=100)
        self.tree.column("product_stock", width=100)
        self.tree.column("product_mrp", width=120)

    def refresh_data(self):
        # Clear existing data
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # Fetch from DB
        data = db.get_inventory()
        for row in data:
            # We must map the exact row indices from the old DB schema. Let's grab important ones.
            # (id:0, name:1, hsn:2, brand:3, size:4, color:5, stock:6, mrp:7...)
            try:
                display_row = (row[0], row[1], row[3], row[4], row[6], row[7])
                self.tree.insert("", "end", values=display_row)
            except Exception as e:
                print(f"Row mapping error: {e}")

    def search_data(self, event=None):
        query = self.search_entry.get().strip()
        if not query:
            self.refresh_data()
            return

        for item in self.tree.get_children():
            self.tree.delete(item)
            
        data = db.get_inventory(query)
        for row in data:
            try:
                display_row = (row[0], row[1], row[3], row[4], row[6], row[7])
                self.tree.insert("", "end", values=display_row)
            except: pass

    def delete_product(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select a product to delete.")
            return
            
        confirm = messagebox.askyesno("Confirm", "Are you sure you want to delete selected product(s)?")
        if confirm:
            for item in selected:
                p_id = self.tree.item(item)["values"][0]
                db.execute_query("DELETE FROM inventory WHERE product_id=?", (p_id,))
            self.refresh_data()
            messagebox.showinfo("Success", "Products deleted.")

    def add_product(self):
        ProductDialog(self.master, mode="add", on_save=self.refresh_data)

    def update_product(self, event=None):
        selected = self.tree.selection()
        if not selected:
            return
            
        p_id = self.tree.item(selected[0])["values"][0]
        
        # Fetch full details
        row = db.fetch_one("SELECT * FROM inventory WHERE product_id=?", (p_id,))
        if row:
            ProductDialog(self.master, mode="edit", values=row, on_save=self.refresh_data)

class ProductDialog(ctk.CTkToplevel):
    def __init__(self, master, mode="add", values=None, on_save=None):
        super().__init__(master)
        self.on_save = on_save
        self.mode = mode
        self.title("Add Product" if mode=="add" else "Edit Product")
        self.geometry("600x600")
        self.resizable(False, False)
        
        self.grab_set()
        
        f = ctk.CTkFrame(self)
        f.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(f, text="Add Product" if mode=="add" else "Edit Product", font=ctk.CTkFont(size=24, weight="bold")).grid(row=0, column=0, columnspan=4, sticky="w", pady=(0, 20))
        
        fields = [
            ("Product ID", 0, 0), ("Product Name", 0, 2),
            ("HSN Code",   1, 0), ("Brand",         1, 2),
            ("Size",       2, 0), ("Color",          2, 2),
            ("Stock",      3, 0), ("MRP",            3, 2),
            ("Our Price",  4, 0), ("GST%",           4, 2),
            ("Gender",     5, 0), ("Cost Price",     5, 2),
            ("Supp. Phone",6, 0), ("Supp. Name",     6, 2),
            ("Supp. Email",7, 0),
        ]
        
        self.entries = {}
        for label, row, col in fields:
            ctk.CTkLabel(f, text=label).grid(row=row+1, column=col, sticky="w", pady=5, padx=5)
            e = ctk.CTkEntry(f, width=150)
            e.grid(row=row+1, column=col+1, sticky="w", pady=5, padx=5)
            self.entries[label] = e
            
        if mode == "add":
            r = db.fetch_all("SELECT product_id FROM inventory ORDER BY CAST(product_id AS INTEGER) DESC LIMIT 1")
            next_id = (int(r[0][0]) + 1) if r else 1
            self.entries["Product ID"].insert(0, str(next_id))
            self.entries["Product ID"].configure(state="disabled")
        elif mode == "edit" and values:
            val_list = list(values) + [""] * 15 # Padding in case of missing columns
            
            # (id:0, name:1, hsn:2, brand:3, size:4, color:5, stock:6, mrp:7, disc_price:8, gst:9, gender:10, cost:11, s_phone:12, s_name:13, s_mail:14)
            mapping = {
                "Product ID": val_list[0], "Product Name": val_list[1], "HSN Code": val_list[2],
                "Brand": val_list[3], "Size": val_list[4], "Color": val_list[5], 
                "Stock": val_list[6], "MRP": val_list[7], "Our Price": val_list[8], 
                "GST%": val_list[9], "Gender": val_list[10], "Cost Price": val_list[11],
                "Supp. Phone": val_list[12], "Supp. Name": val_list[13], "Supp. Email": val_list[14]
            }
            
            for key, val in mapping.items():
                if key in self.entries:
                    self.entries[key].insert(0, str(val) if val is not None else "")
                    
            self.entries["Product ID"].configure(state="disabled")
            
        btn_frame = ctk.CTkFrame(f, fg_color="transparent")
        btn_frame.grid(row=10, column=0, columnspan=4, pady=20)
        
        ctk.CTkButton(btn_frame, text="Save", fg_color="#00b894", hover_color="#55efc4", command=self.save).pack(side="left", padx=10)
        ctk.CTkButton(btn_frame, text="Cancel", fg_color="gray", command=self.destroy).pack(side="left", padx=10)
        
    def save(self):
        e = self.entries
        get = lambda k: e[k].get().strip()
        pid = get("Product ID")
        name = get("Product Name")
        if not name:
            messagebox.showerror("Error", "Product Name is required.")
            return
            
        params = (
            pid, name, get("HSN Code"), get("Brand"), get("Size"), get("Color"),
            get("Stock") or 0, get("MRP") or 0, get("Our Price") or 0,
            get("GST%") or 0, get("Gender"), get("Cost Price") or 0,
            get("Supp. Phone"), get("Supp. Name"), get("Supp. Email")
        )
        
        if self.mode == "add":
            db.execute_query(
                "INSERT INTO inventory (product_id, product_name, product_hsn, product_brand, product_size, product_color, product_stock, product_mrp, product_discounted_price, product_gst, gender, product_cost, supplier_phone, supplier_name, supplier_mail) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                params
            )
        elif self.mode == "edit":
            db.execute_query(
                "UPDATE inventory SET product_name=?, product_hsn=?, product_brand=?, product_size=?, product_color=?, product_stock=?, product_mrp=?, product_discounted_price=?, product_gst=?, gender=?, product_cost=?, supplier_phone=?, supplier_name=?, supplier_mail=? WHERE product_id=?",
                params[1:] + (params[0],)
            )
        
        if self.on_save: self.on_save()
        self.destroy()
