import customtkinter as ctk
import os
from ui.dashboard import DashboardFrame
from ui.inventory import InventoryFrame
from ui.employee import EmployeeFrame
from ui.invoice import InvoiceFrame
from ui.barcode import BarcodeFrame

ctk.set_appearance_mode("System")  # Modes: "System" (standard), "Dark", "Light"
ctk.set_default_color_theme("blue")  # Themes: "blue" (standard), "green", "dark-blue"

class App(ctk.CTkToplevel):
    def __init__(self, master, admin_mode=False, user_info=None):
        super().__init__(master)

        self.admin_mode = admin_mode
        self.user_info = user_info

        self.title("BilledIn v2 - Premium Billing App")
        self.geometry("1200x800")
        
        # Configure grid configuration
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=1)
        
        self.protocol("WM_DELETE_WINDOW", self.logout)

        # Create Navigation Frame (Sidebar)
        self.navigation_frame = ctk.CTkFrame(self, corner_radius=0)
        self.navigation_frame.grid(row=0, column=0, sticky="nsew")
        self.navigation_frame.grid_rowconfigure(6, weight=1)

        # Title Label in Sidebar
        self.navigation_frame_label = ctk.CTkLabel(self.navigation_frame, text="BilledIn  ",
                                                   font=ctk.CTkFont(size=24, weight="bold"))
        self.navigation_frame_label.grid(row=0, column=0, padx=20, pady=20)

        # Navigation Buttons
        self.btn_dashboard = ctk.CTkButton(self.navigation_frame, corner_radius=0, height=40, border_spacing=10, 
                                           text="Dashboard", fg_color="transparent", text_color=("gray10", "gray90"),
                                           hover_color=("gray70", "gray30"), anchor="w", command=self.show_dashboard)
        self.btn_dashboard.grid(row=1, column=0, sticky="ew")

        self.btn_inventory = ctk.CTkButton(self.navigation_frame, corner_radius=0, height=40, border_spacing=10, 
                                           text="Inventory", fg_color="transparent", text_color=("gray10", "gray90"), 
                                           hover_color=("gray70", "gray30"), anchor="w", command=self.show_inventory)
        self.btn_inventory.grid(row=2, column=0, sticky="ew")

        self.btn_employee = ctk.CTkButton(self.navigation_frame, corner_radius=0, height=40, border_spacing=10, 
                                           text="Employees", fg_color="transparent", text_color=("gray10", "gray90"), 
                                           hover_color=("gray70", "gray30"), anchor="w", command=self.show_employee)
        
        # Only admins see employee tab
        if self.admin_mode:
            self.btn_employee.grid(row=3, column=0, sticky="ew")

        self.btn_invoice = ctk.CTkButton(self.navigation_frame, corner_radius=0, height=40, border_spacing=10, 
                                           text="Invoices", fg_color="transparent", text_color=("gray10", "gray90"), 
                                           hover_color=("gray70", "gray30"), anchor="w", command=self.show_invoice)
        self.btn_invoice.grid(row=4, column=0, sticky="ew")

        self.btn_barcode = ctk.CTkButton(self.navigation_frame, corner_radius=0, height=40, border_spacing=10, 
                                           text="Barcode Gen", fg_color="transparent", text_color=("gray10", "gray90"), 
                                           hover_color=("gray70", "gray30"), anchor="w", command=self.show_barcode)
        self.btn_barcode.grid(row=5, column=0, sticky="ew")

        # Appearance mode menu
        self.appearance_mode_menu = ctk.CTkOptionMenu(self.navigation_frame, values=["System", "Light", "Dark"],
                                                      command=self.change_appearance_mode_event)
        self.appearance_mode_menu.grid(row=7, column=0, padx=20, pady=20, sticky="s")
        
        self.logout_btn = ctk.CTkButton(self.navigation_frame, text="Logout", command=self.logout, fg_color="#d63031", hover_color="#ff7675")
        self.logout_btn.grid(row=8, column=0, padx=20, pady=20, sticky="s")


        # Instantiate Frames
        self.home_frame = DashboardFrame(self)
        self.inventory_frame = InventoryFrame(self)
        self.employee_frame = EmployeeFrame(self) if self.admin_mode else None
        self.invoice_frame = InvoiceFrame(self)
        self.barcode_frame = BarcodeFrame(self)

        # Show default frame
        self.select_frame_by_name("dashboard")

    def change_appearance_mode_event(self, new_appearance_mode: str):
        ctk.set_appearance_mode(new_appearance_mode)

    def select_frame_by_name(self, name):
        # Update button colors
        self.btn_dashboard.configure(fg_color=("gray75", "gray25") if name == "dashboard" else "transparent")
        self.btn_inventory.configure(fg_color=("gray75", "gray25") if name == "inventory" else "transparent")
        if self.admin_mode:
            self.btn_employee.configure(fg_color=("gray75", "gray25") if name == "employee" else "transparent")
        self.btn_invoice.configure(fg_color=("gray75", "gray25") if name == "invoice" else "transparent")
        self.btn_barcode.configure(fg_color=("gray75", "gray25") if name == "barcode" else "transparent")

        # Hide all frames
        self.home_frame.grid_forget()
        self.inventory_frame.grid_forget()
        if self.admin_mode:
            self.employee_frame.grid_forget()
        self.invoice_frame.grid_forget()
        self.barcode_frame.grid_forget()

        # Place selected frame
        if name == "dashboard":
            self.home_frame.grid(row=0, column=1, sticky="nsew")
            self.home_frame.refresh_data()
        elif name == "inventory":
            self.inventory_frame.grid(row=0, column=1, sticky="nsew")
            self.inventory_frame.refresh_data()
        elif name == "employee" and self.admin_mode:
            self.employee_frame.grid(row=0, column=1, sticky="nsew")
            self.employee_frame.refresh_data()
        elif name == "invoice":
            self.invoice_frame.grid(row=0, column=1, sticky="nsew")
        elif name == "barcode":
            self.barcode_frame.grid(row=0, column=1, sticky="nsew")

    def show_dashboard(self): self.select_frame_by_name("dashboard")
    def show_inventory(self): self.select_frame_by_name("inventory")
    def show_employee(self): self.select_frame_by_name("employee")
    def show_invoice(self): self.select_frame_by_name("invoice")
    def show_barcode(self): self.select_frame_by_name("barcode")

    def logout(self):
        self.destroy()
        if self.master:
            self.master.password.delete(0, 'end')
            self.master.deiconify()
