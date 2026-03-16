import customtkinter as ctk
from PIL import Image
import os
from core.database import db

class DashboardFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, corner_radius=0, fg_color="transparent")
        
        # Grid layout
        self.grid_rowconfigure(0, weight=0)
        self.grid_rowconfigure(1, weight=1)
        self.grid_columnconfigure(0, weight=1)

        # Header
        self.header = ctk.CTkLabel(self, text="Dashboard Overview", font=ctk.CTkFont(size=28, weight="bold"))
        self.header.grid(row=0, column=0, padx=20, pady=(20, 10), sticky="w")

        # Cards Frame
        self.cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.cards_frame.grid(row=1, column=0, padx=20, pady=10, sticky="nsew")
        
        self.cards_frame.grid_columnconfigure((0, 1, 2), weight=1)

        # Total Products Card
        self.products_card = ctk.CTkFrame(self.cards_frame, corner_radius=15, fg_color=("#3a0ca3", "#3a0ca3"))
        self.products_card.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        
        ctk.CTkLabel(self.products_card, text="Total Products", font=ctk.CTkFont(size=18, weight="bold"), text_color="white").pack(pady=(20,5))
        self.lbl_total_products = ctk.CTkLabel(self.products_card, text="0", font=ctk.CTkFont(size=36, weight="bold"), text_color="white")
        self.lbl_total_products.pack(pady=(0,20))

        # Low Stock Card
        self.lowstock_card = ctk.CTkFrame(self.cards_frame, corner_radius=15, fg_color=("#d63031", "#d63031"))
        self.lowstock_card.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        
        ctk.CTkLabel(self.lowstock_card, text="Low Stock Alerts", font=ctk.CTkFont(size=18, weight="bold"), text_color="white").pack(pady=(20,5))
        self.lbl_low_stock = ctk.CTkLabel(self.lowstock_card, text="0", font=ctk.CTkFont(size=36, weight="bold"), text_color="white")
        self.lbl_low_stock.pack(pady=(0,20))

        # Recent Bills Card
        self.bills_card = ctk.CTkFrame(self.cards_frame, corner_radius=15, fg_color=("#00b894", "#00b894"))
        self.bills_card.grid(row=0, column=2, padx=10, pady=10, sticky="nsew")
        
        ctk.CTkLabel(self.bills_card, text="Total Bills Generated", font=ctk.CTkFont(size=18, weight="bold"), text_color="white").pack(pady=(20,5))
        self.lbl_bills = ctk.CTkLabel(self.bills_card, text="0", font=ctk.CTkFont(size=36, weight="bold"), text_color="white")
        self.lbl_bills.pack(pady=(0,20))
        
        self.refresh_data()

    def refresh_data(self):
        # Total products
        total_prod = db.fetch_one("SELECT COUNT(*) FROM inventory")
        if total_prod: self.lbl_total_products.configure(text=str(total_prod[0]))

        # Low stock
        low_stock = db.fetch_one("SELECT COUNT(*) FROM inventory WHERE CAST(product_stock AS INTEGER) <= 5")
        if low_stock: self.lbl_low_stock.configure(text=str(low_stock[0]))
        
        # Bills (if bill table exists, otherwise mock or read from invoices)
        bills = db.fetch_one("SELECT COUNT(*) FROM bill") if db.fetch_one("SELECT name FROM sqlite_master WHERE type='table' AND name='bill'") else (0,)
        if bills: self.lbl_bills.configure(text=str(bills[0]))
