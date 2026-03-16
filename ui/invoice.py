import customtkinter as ctk
from tkinter import ttk, messagebox
from core.database import db

class InvoiceFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, corner_radius=0, fg_color="transparent")

        self.cart_items = []  # list of dicts: {product_id, name, qty, price, gst}

        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=3)
        self.grid_columnconfigure(1, weight=1)

        # Header
        header = ctk.CTkLabel(self, text="Billing & Invoices", font=ctk.CTkFont(size=28, weight="bold"))
        header.grid(row=0, column=0, columnspan=2, padx=20, pady=(20,10), sticky="w")

        # --- Left: Cart table ---
        self.left = ctk.CTkFrame(self, fg_color="transparent")
        self.left.grid(row=1, column=0, padx=(20,5), pady=10, sticky="nsew")
        self.left.grid_rowconfigure(1, weight=1)
        self.left.grid_columnconfigure(0, weight=1)

        # Cart treeview
        style = ttk.Style()
        style.configure("Cart.Treeview.Heading", font=("Segoe UI", 12, "bold"), background="#4361ee", foreground="white")
        style.configure("Cart.Treeview", font=("Segoe UI", 11), rowheight=30)
        style.map("Cart.Treeview", background=[("selected","#4361ee")], foreground=[("selected","white")])

        self.cart_tree = ttk.Treeview(self.left, columns=("name","qty","price","total"), show="headings", style="Cart.Treeview")
        for col, text, w in [("name","Product",200),("qty","Qty",60),("price","MRP",90),("total","Total",100)]:
            self.cart_tree.heading(col, text=text)
            self.cart_tree.column(col, width=w)
        self.cart_tree.grid(row=1, column=0, sticky="nsew")

        vsb = ttk.Scrollbar(self.left, orient="vertical", command=self.cart_tree.yview)
        vsb.grid(row=1, column=1, sticky="ns")
        self.cart_tree.configure(yscrollcommand=vsb.set)

        # Totals bar
        self.totals_bar = ctk.CTkFrame(self.left)
        self.totals_bar.grid(row=2, column=0, columnspan=2, sticky="ew", pady=10)
        self.lbl_subtotal = ctk.CTkLabel(self.totals_bar, text="Subtotal: ₹0.00", font=ctk.CTkFont(size=14))
        self.lbl_subtotal.pack(side="left", padx=20)
        self.lbl_gst = ctk.CTkLabel(self.totals_bar, text="GST: ₹0.00", font=ctk.CTkFont(size=14))
        self.lbl_gst.pack(side="left", padx=10)
        self.lbl_total = ctk.CTkLabel(self.totals_bar, text="Total: ₹0.00", font=ctk.CTkFont(size=16, weight="bold"))
        self.lbl_total.pack(side="right", padx=20)

        # Action buttons
        act = ctk.CTkFrame(self.left, fg_color="transparent")
        act.grid(row=3, column=0, columnspan=2, sticky="ew")
        ctk.CTkButton(act, text="Remove Item", fg_color="#d63031", hover_color="#ff7675", command=self.remove_item).pack(side="left", padx=5)
        ctk.CTkButton(act, text="Clear Cart", fg_color="#636e72", hover_color="#b2bec3", command=self.clear_cart).pack(side="left", padx=5)
        ctk.CTkButton(act, text="Checkout", fg_color="#00b894", hover_color="#55efc4", font=ctk.CTkFont(weight="bold"), command=self.checkout).pack(side="right", padx=5)

        # --- Right: Customer + Add product ---
        self.right = ctk.CTkFrame(self)
        self.right.grid(row=1, column=1, padx=(5,20), pady=10, sticky="nsew")
        self.right.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(self.right, text="Customer Details", font=ctk.CTkFont(size=16, weight="bold")).grid(row=0, column=0, padx=15, pady=(15,5), sticky="w")
        self.cust_phone = ctk.CTkEntry(self.right, placeholder_text="Phone Number")
        self.cust_phone.grid(row=1, column=0, padx=15, pady=5, sticky="ew")
        self.cust_name = ctk.CTkEntry(self.right, placeholder_text="Customer Name")
        self.cust_name.grid(row=2, column=0, padx=15, pady=5, sticky="ew")

        ctk.CTkLabel(self.right, text="Add Product to Cart", font=ctk.CTkFont(size=16, weight="bold")).grid(row=3, column=0, padx=15, pady=(25,5), sticky="w")
        self.prod_id_entry = ctk.CTkEntry(self.right, placeholder_text="Product ID or Barcode")
        self.prod_id_entry.grid(row=4, column=0, padx=15, pady=5, sticky="ew")
        self.prod_id_entry.bind("<Return>", self.add_to_cart)
        self.qty_entry = ctk.CTkEntry(self.right, placeholder_text="Quantity (default 1)")
        self.qty_entry.grid(row=5, column=0, padx=15, pady=5, sticky="ew")
        ctk.CTkButton(self.right, text="Add to Cart", command=self.add_to_cart).grid(row=6, column=0, padx=15, pady=10, sticky="ew")

        ctk.CTkLabel(self.right, text="Payment Method", font=ctk.CTkFont(size=14, weight="bold")).grid(row=7, column=0, padx=15, pady=(20,5), sticky="w")
        self.payment_var = ctk.StringVar(value="Cash")
        self.pay_menu = ctk.CTkOptionMenu(self.right, variable=self.payment_var, values=["Cash","UPI","Card","Credit"])
        self.pay_menu.grid(row=8, column=0, padx=15, pady=5, sticky="ew")

    # ---- Logic ----

    def add_to_cart(self, event=None):
        pid = self.prod_id_entry.get().strip()
        qty_raw = self.qty_entry.get().strip()
        qty = int(qty_raw) if qty_raw.isdigit() and int(qty_raw) > 0 else 1

        # Fetch from DB
        row = db.fetch_one("SELECT * FROM inventory WHERE product_id=?", (pid,))
        if not row:
            messagebox.showerror("Not Found", f"No product with ID: {pid}")
            return

        # row: (0-id, 1-name, 2-hsn, 3-brand, 4-size, 5-color, 6-stock, 7-mrp, 8-disc_price, 9-gst, ...)
        name = row[1]
        price = float(row[8]) if row[8] else float(row[7])
        gst_pct = float(row[9]) if row[9] else 0.0
        total = round(price * qty, 2)

        # Add to cart tree and list
        self.cart_items.append({"id": pid, "name": name, "qty": qty, "price": price, "gst_pct": gst_pct, "total": total})
        self.cart_tree.insert("","end", values=(name, qty, f"₹{price:.2f}", f"₹{total:.2f}"))
        self.prod_id_entry.delete(0,"end")
        self.qty_entry.delete(0,"end")
        self.update_totals()

    def remove_item(self):
        sel = self.cart_tree.selection()
        if not sel: return
        idx = self.cart_tree.index(sel[0])
        self.cart_tree.delete(sel[0])
        self.cart_items.pop(idx)
        self.update_totals()

    def clear_cart(self):
        self.cart_tree.delete(*self.cart_tree.get_children())
        self.cart_items.clear()
        self.update_totals()

    def update_totals(self):
        subtotal = sum(i["total"] for i in self.cart_items)
        gst = sum(round(i["total"] * i["gst_pct"] / 100, 2) for i in self.cart_items)
        total = round(subtotal + gst, 2)
        self.lbl_subtotal.configure(text=f"Subtotal: ₹{subtotal:.2f}")
        self.lbl_gst.configure(text=f"GST: ₹{gst:.2f}")
        self.lbl_total.configure(text=f"Total: ₹{total:.2f}")

    def checkout(self):
        if not self.cart_items:
            messagebox.showwarning("Empty Cart", "Please add products to the cart first.")
            return

        phone = self.cust_phone.get().strip()
        name = self.cust_name.get().strip() or "Walk-in Customer"
        payment = self.payment_var.get()

        subtotal = sum(i["total"] for i in self.cart_items)
        gst = sum(round(i["total"] * i["gst_pct"] / 100, 2) for i in self.cart_items)
        net_total = round(subtotal + gst, 2)

        # Generate bill number
        result = db.fetch_one("SELECT bill_no FROM bill ORDER BY bill_no DESC LIMIT 1")
        if result:
            bill_no = 'RBF' + str(int(result[0][3:]) + 1).zfill(7)
        else:
            bill_no = 'RBF0000001'

        from datetime import datetime
        date_now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        # Fix: DB expects 11 columns: [bill_no, date, c_num, c_name, c_mail, bill_details, total, net_total, payment_method, payment_status, e_id]
        import json
        cart_info = json.dumps([{"name": i["name"], "qty": i["qty"], "price": i["price"]} for i in self.cart_items])
        
        emp_id = "Employee"
        app_root = self.master
        while app_root and not hasattr(app_root, "user_info"):
            app_root = app_root.master
        if app_root and hasattr(app_root, "user_info") and app_root.user_info:
            emp_id = app_root.user_info[1] # username

        db.execute_query(
            "INSERT INTO bill (bill_no, date, c_num, c_name, c_mail, bill_details, total, net_total, payment_method, payment_status, e_id) VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (bill_no, date_now, phone, name, "", cart_info, subtotal, net_total, payment, "Paid", emp_id)
        )

        # Update stock
        for item in self.cart_items:
            db.execute_query(
                "UPDATE inventory SET product_stock = product_stock - ? WHERE product_id=?",
                (item["qty"], item["id"])
            )

        # Print Bill (PDF)
        pdf_path = self.print_bill(bill_no, name, phone, self.cart_items, payment, subtotal, gst, net_total)

        messagebox.showinfo("Success", f"Bill {bill_no} generated!\nTotal: ₹{net_total:.2f}\nPDF saved at: {pdf_path}")
        self.clear_cart()
        self.cust_phone.delete(0,"end")
        self.cust_name.delete(0,"end")
        
        # Find the root App window to trigger dashboard refresh
        app_root = self.master
        while app_root and not hasattr(app_root, "home_frame"):
            app_root = app_root.master
            
        if app_root and hasattr(app_root, "home_frame"):
            app_root.home_frame.refresh_data()

    def print_bill(self, bill_no, cust_name, cust_phone, items, payment, subtotal, gst_total, net_total):
        try:
            import os
            import tempfile
            from reportlab.lib.pagesizes import A5
            from reportlab.lib import colors
            from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import cm

            pdf_path = os.path.join(tempfile.gettempdir(), f"{bill_no}.pdf")
            doc = SimpleDocTemplate(pdf_path, pagesize=A5,
                                    leftMargin=1*cm, rightMargin=1*cm,
                                    topMargin=1*cm, bottomMargin=1*cm)
            styles = getSampleStyleSheet()
            story = []

            title_style = ParagraphStyle("title", fontSize=18, alignment=1, fontName="Helvetica-Bold")
            sub_style   = ParagraphStyle("sub",   fontSize=10, alignment=1, fontName="Helvetica")
            body_style  = ParagraphStyle("body",  fontSize=10, fontName="Helvetica")

            story.append(Paragraph("BilledIn v2", title_style))
            story.append(Paragraph("Your Trusted Store", sub_style))
            story.append(Spacer(1, 0.3*cm))
            
            from datetime import datetime
            
            story.append(Paragraph(f"Bill No: {bill_no}", body_style))
            story.append(Paragraph(f"Date:    {datetime.now().strftime('%d-%m-%Y %H:%M')}", body_style))
            story.append(Paragraph(f"Customer: {cust_name} | {cust_phone}", body_style))
            story.append(Spacer(1, 0.3*cm))

            rows = [["Item", "Qty", "Price", "GST%", "Total"]]
            for it in items:
                rows.append([it["name"][:18], str(it["qty"]), f"{it['price']:.2f}", f"{it['gst_pct']}%", f"{it['total']:.2f}"])

            rows.append(["", "", "", "Subtotal:", f"{subtotal:.2f}"])
            rows.append(["", "", "", "GST:", f"{gst_total:.2f}"])
            rows.append(["", "", "", "TOTAL:", f"Rs.{net_total:.2f}"])
            rows.append(["", "", "", "Payment:", payment])

            t = Table(rows, colWidths=[6*cm, 1.2*cm, 1.8*cm, 1.5*cm, 2*cm])
            t.setStyle(TableStyle([
                ('BACKGROUND', (0,0), (-1,0), colors.HexColor("#4361ee")),
                ('TEXTCOLOR',  (0,0), (-1,0), colors.white),
                ('FONTNAME',   (0,0), (-1,0), 'Helvetica-Bold'),
                ('FONTSIZE',   (0,0), (-1,0), 10),
                ('ALIGN',      (0,0), (-1,-1), 'CENTER'),
                ('ROWBACKGROUNDS', (0,1), (-1,-4), [colors.whitesmoke, colors.white]),
                ('FONTNAME',   (-2,-3), (-1,-1), 'Helvetica-Bold'),
                ('LINEBELOW',  (0,-4), (-1,-4), 1, colors.grey),
                ('GRID',       (0,0), (-1,0), 0.5, colors.white),
            ]))
            story.append(t)
            story.append(Spacer(1, 0.5*cm))
            story.append(Paragraph("Thank you for shopping with us!", sub_style))

            doc.build(story)

            # Open with default PDF viewer (or send to printer)
            try:
                os.startfile(pdf_path) # Changed from 'print' to open normally so user can see it
            except:
                pass
                
            return pdf_path
        except Exception as e:
            print(f"PDF Error: {e}")
            return "Failed to print"
