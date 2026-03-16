import customtkinter as ctk
from core.database import db
from ui.app_window import App
import hashlib

class LandingPage(ctk.CTk):
    def __init__(self):
        super().__init__()
        
        self.title("BilledIn v2")
        self.geometry("700x480")
        self.resizable(False, False)
        
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.main_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.main_frame.grid(row=0, column=0)
        
        ctk.CTkLabel(self.main_frame, text="BilledIn Pro", font=ctk.CTkFont(size=40, weight="bold")).pack(pady=(20, 5))
        ctk.CTkLabel(self.main_frame, text="Professional Retail Billing System", text_color="gray").pack(pady=(0, 30))
        
        ctk.CTkLabel(self.main_frame, text="Choose Login Mode", font=ctk.CTkFont(size=18)).pack(pady=(0, 20))
        
        btn_frame = ctk.CTkFrame(self.main_frame, fg_color="transparent")
        btn_frame.pack()
        
        ctk.CTkButton(btn_frame, text="🛡 Admin Panel", fg_color="#3a0ca3", hover_color="#4361ee", 
                      width=200, height=50, font=ctk.CTkFont(size=16), command=self.open_admin_login).pack(side="left", padx=20)
                      
        ctk.CTkButton(btn_frame, text="🧾 Billing Counter", fg_color="#06d6a0", text_color="black", hover_color="#55efc4", 
                      width=200, height=50, font=ctk.CTkFont(size=16), command=self.open_emp_login).pack(side="left", padx=20)

    def open_admin_login(self):
        self.withdraw()
        LoginWindow(self, "admin")

    def open_emp_login(self):
        self.withdraw()
        LoginWindow(self, "employee")

class LoginWindow(ctk.CTkToplevel):
    def __init__(self, master, role):
        super().__init__(master)
        
        self.role = role
        is_admin = (role == "admin")
        
        self.title("Admin Login" if is_admin else "Employee Login")
        self.geometry("460x540")
        self.resizable(False, False)
        
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)

        self.login_frame = ctk.CTkFrame(self, width=380, height=450, corner_radius=15)
        self.login_frame.grid(row=0, column=0)
        self.login_frame.grid_propagate(False)

        icon = "🛡" if is_admin else "🧾"
        lbl = "Admin Login" if is_admin else "Billing Counter"
        acc = "#3a0ca3" if is_admin else "#06d6a0"

        ctk.CTkLabel(self.login_frame, text=icon, font=ctk.CTkFont(size=42), text_color=acc).pack(pady=(30, 0))
        ctk.CTkLabel(self.login_frame, text=lbl, font=ctk.CTkFont(size=24, weight="bold")).pack(pady=(5, 5))
        ctk.CTkLabel(self.login_frame, text="Please sign in to continue", text_color="gray").pack(pady=(0, 20))

        self.username = ctk.CTkEntry(self.login_frame, placeholder_text="Username", width=280, height=40)
        self.username.pack(pady=(10, 10))
        self.username.bind("<Return>", lambda e: self.password.focus())

        self.password = ctk.CTkEntry(self.login_frame, placeholder_text="Password", show="*", width=280, height=40)
        self.password.pack(pady=(10, 20))
        self.password.bind("<Return>", self.login)

        self.btn_login = ctk.CTkButton(self.login_frame, text="Login →", width=280, height=45, fg_color=acc, command=self.login, font=ctk.CTkFont(size=15, weight="bold"))
        self.btn_login.pack(pady=10)
        
        self.btn_back = ctk.CTkButton(self.login_frame, text="← Back", width=280, height=35, fg_color="gray", command=self.on_close)
        self.btn_back.pack(pady=5)

        self.error_label = ctk.CTkLabel(self.login_frame, text="", text_color="red")
        self.error_label.pack()

    def login(self, event=None):
        user = self.username.get().strip()
        pwd = self.password.get().strip()
        
        if not user or not pwd:
            self.error_label.configure(text="Please fill all fields.")
            return

        hashed_pwd = hashlib.sha256(pwd.encode()).hexdigest()
        
        result = db.authenticate_user(user, hashed_pwd)
        
        # Hard bypass for dev mode
        if not result and user == "admin" and pwd == "admin":
            result = (0, "admin", "Admin", "admin@store.com", "000", "HQ", "Admin")

        if not result:
            self.error_label.configure(text="Invalid credentials.")
            self.password.delete(0, 'end')
            return
            
        designation = result[6] if len(result) > 6 else ""
        is_admin = designation.lower() == "admin"
        
        if self.role == "admin" and not is_admin:
            self.error_label.configure(text="Not an admin account.")
            self.password.delete(0, 'end')
            return

        self.withdraw() # Close login
        
        # Launch main app
        app = App(self.master, admin_mode=(self.role == "admin"), user_info=result)
        app.mainloop()

    def on_close(self):
        self.destroy()
        self.master.deiconify()

if __name__ == "__main__":
    app_login = LandingPage()
    app_login.mainloop()
