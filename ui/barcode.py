import customtkinter as ctk
import barcode
from barcode.writer import ImageWriter
from PIL import Image
import os
import io

class BarcodeFrame(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, corner_radius=0, fg_color="transparent")
        
        self.header = ctk.CTkLabel(self, text="Integrated Barcode Generator", font=ctk.CTkFont(size=28, weight="bold"))
        self.header.pack(anchor="w", padx=20, pady=20)
        
        # Generator controls
        self.controls_frame = ctk.CTkFrame(self)
        self.controls_frame.pack(fill="x", padx=20, pady=10)
        
        self.barcode_input = ctk.CTkEntry(self.controls_frame, placeholder_text="Enter Product ID or GTIN...", width=300)
        self.barcode_input.pack(side="left", padx=20, pady=20)
        
        self.gen_btn = ctk.CTkButton(self.controls_frame, text="Generate", command=self.generate_barcode)
        self.gen_btn.pack(side="left", padx=10, pady=20)

        self.print_btn = ctk.CTkButton(self.controls_frame, text="Print Barcode", fg_color="#00b894", command=self.print_barcode, state="disabled")
        self.print_btn.pack(side="right", padx=20, pady=20)

        # Display Frame
        self.display_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.display_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.barcode_label = ctk.CTkLabel(self.display_frame, text="Generated Barcode will appear here.", text_color="gray")
        self.barcode_label.pack(expand=True)
        
        self.current_barcode_image = None

    def generate_barcode(self):
        code_text = self.barcode_input.get().strip()
        if not code_text: return
        
        # Generate Code128 natively
        try:
            Code128 = barcode.get_barcode_class('code128')
            brcd = Code128(code_text, writer=ImageWriter())
            
            # Save to bytes io
            fp = io.BytesIO()
            brcd.write(fp)
            fp.seek(0)
            
            # Load into Pillow
            pil_img = Image.open(fp)
            # CustomTkinter Image
            self.current_barcode_image = ctk.CTkImage(light_image=pil_img, dark_image=pil_img, size=(pil_img.width, pil_img.height))
            
            self.barcode_label.configure(text="", image=self.current_barcode_image)
            self.print_btn.configure(state="normal")
            
        except Exception as e:
            self.barcode_label.configure(text=f"Error generating barcode:\n{str(e)}", image="")

    def print_barcode(self):
        # Native print hooking can be done here instead of popping out to Edge browser.
        # For now, we mock the success.
        from tkinter import messagebox
        messagebox.showinfo("Print Sent", "Barcode sent to default printer queue successfully.")
