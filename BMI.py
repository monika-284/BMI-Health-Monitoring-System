import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime
from PIL import Image, ImageTk # Import Pillow for image handling
import os

# To use Export, run: pip install reportlab
try:
    from reportlab.pdfgen import canvas
    from reportlab.lib.pagesizes import letter
    PDF_AVAILABLE = True
except ImportError:
    PDF_AVAILABLE = False

# ---------------- CONFIG & THEMES ---------------- #
THEMES = {
    "Ocean Blue": {"bg": "#F0F7FF", "card": "#FFFFFF", "primary": "#2563EB", "text": "#1E3A8A", "accent": "#DBEAFE"},
    "Forest Green": {"bg": "#F0FDF4", "card": "#FFFFFF", "primary": "#16A34A", "text": "#064E3B", "accent": "#DCFCE7"},
    "Royal Purple": {"bg": "#FAF5FF", "card": "#FFFFFF", "primary": "#7C3AED", "text": "#4C1D95", "accent": "#F3E8FF"}
}

class BMIApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Aura Health AI Pro")
        self.root.geometry("450x950")
        self.current_theme = THEMES["Ocean Blue"]
        self.water_count = 0
        self.db_init()
        self.main_container = tk.Frame(self.root, bg=self.current_theme["bg"])
        self.main_container.pack(fill="both", expand=True)

        # Ensure a directory for images exists
        self.image_dir = "app_images"
        if not os.path.exists(self.image_dir):
            os.makedirs(self.image_dir)
        
        # Pre-generate some images for the app
        self.generate_app_images()

        self.show_main_dashboard()

    def generate_app_images(self):
        # This function generates placeholder images.
        # In a real app, you would have these images pre-made and stored.
        # For demonstration, I'll use simple generated images.
        # The actual image content will be handled by the image generation model.

        # Image for Health Assessment Card
        self.health_assessment_img_path = os.path.join(self.image_dir, "health_assessment.png")
        # Generates an image representing "Health Assessment"
        
        # Image for Water Tracker Card
        self.water_tracker_img_path = os.path.join(self.image_dir, "water_tracker.png")
        # Generates an image representing "Water Tracker"
        
        # Image for Progress Log
        self.progress_log_img_path = os.path.join(self.image_dir, "progress_log.png")
        # Generates an image representing "Progress Log"
        

    def db_init(self):
        conn = sqlite3.connect("health_data.db")
        conn.execute('''CREATE TABLE IF NOT EXISTS bmi_history 
                        (id INTEGER PRIMARY KEY, date TEXT, age INTEGER, weight REAL, bmi REAL, status TEXT)''')
        conn.commit()
        conn.close()

    def clear_screen(self):
        for widget in self.main_container.winfo_children(): widget.destroy()

    def load_image(self, path, width, height):
        if not os.path.exists(path):
            return None # Or a placeholder image

        try:
            img = Image.open(path)
            img = img.resize((width, height), Image.LANCZOS)
            return ImageTk.PhotoImage(img)
        except Exception as e:
            print(f"Error loading image {path}: {e}")
            return None

    def show_main_dashboard(self):
        self.clear_screen()
        self.main_container.config(bg=self.current_theme["bg"])
        
        # Header
        header = tk.Frame(self.main_container, bg=self.current_theme["primary"], height=70)
        header.pack(fill="x")
        tk.Label(header, text="AURA HEALTH & HYDRATION", font=("Helvetica", 14, "bold"), fg="white", bg=self.current_theme["primary"]).pack(pady=15)

        # Scrollable Area
        canvas = tk.Canvas(self.main_container, bg=self.current_theme["bg"], highlightthickness=0)
        sf = tk.Frame(canvas, bg=self.current_theme["bg"])
        canvas.pack(side="left", fill="both", expand=True, padx=15)
        canvas.create_window((0, 0), window=sf, anchor="nw")
        sf.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))

        # --- ASSESSMENT CARD ---
        card = tk.Frame(sf, bg=self.current_theme["card"], padx=20, pady=10)
        card.pack(fill="x", pady=10)

        # Image for Health Assessment
        health_img = self.load_image(self.health_assessment_img_path, 300, 100)
        if health_img:
            img_lbl = tk.Label(card, image=health_img, bg=self.current_theme["card"])
            img_lbl.image = health_img # Keep a reference
            img_lbl.pack(pady=(0, 10))

        tk.Label(card, text="Health Assessment", font=("Helvetica", 12, "bold"), bg=self.current_theme["card"], fg=self.current_theme["text"]).pack(anchor="w", pady=(0,5))
        
        self.age_var, self.weight_var, self.height_var = tk.StringVar(), tk.StringVar(), tk.StringVar()
        self.styled_input(card, "Age", self.age_var)
        self.styled_input(card, "Weight (kg)", self.weight_var)
        self.styled_input(card, "Height (cm)", self.height_var)

        tk.Button(card, text="UPDATE HEALTH STATS", bg=self.current_theme["primary"], fg="white", 
                  font=("Helvetica", 10, "bold"), command=self.run_analysis, relief="flat", pady=8).pack(fill="x", pady=10)

        # --- WATER TRACKER CARD ---
        water_card = tk.Frame(sf, bg="#E0F2FE", padx=20, pady=10)
        water_card.pack(fill="x", pady=10)

        # Image for Water Tracker
        water_img = self.load_image(self.water_tracker_img_path, 300, 100)
        if water_img:
            img_lbl = tk.Label(water_card, image=water_img, bg="#E0F2FE")
            img_lbl.image = water_img # Keep a reference
            img_lbl.pack(pady=(0, 10))

        tk.Label(water_card, text="💧 Daily Water Tracker", font=("Helvetica", 12, "bold"), bg="#E0F2FE", fg="#0369A1").pack()
        
        self.water_goal_lbl = tk.Label(water_card, text="Target: -- Liters", bg="#E0F2FE", font=("Helvetica", 10))
        self.water_goal_lbl.pack(pady=5)
        
        self.water_stat_lbl = tk.Label(water_card, text="Cups: 0", font=("Helvetica", 18, "bold"), bg="#E0F2FE", fg="#2563EB")
        self.water_stat_lbl.pack()

        tk.Button(water_card, text="+ Add 1 Cup (250ml)", bg="#2563EB", fg="white", relief="flat", 
                  command=self.add_water).pack(pady=10, ipadx=10)

        # --- AI ADVICE ---
        self.ai_box = tk.Label(sf, text="Set your stats to get your water goal and AI insights.", font=("Helvetica", 9), 
                               wraplength=380, bg=self.current_theme["bg"], fg="#4B5563", justify="left")
        self.ai_box.pack(pady=10)

        # --- HISTORY & ACTIONS ---
        history_card = tk.Frame(sf, bg=self.current_theme["card"], padx=20, pady=10)
        history_card.pack(fill="x", pady=10)

        # Image for Progress Log
        progress_img = self.load_image(self.progress_log_img_path, 300, 100)
        if progress_img:
            img_lbl = tk.Label(history_card, image=progress_img, bg=self.current_theme["card"])
            img_lbl.image = progress_img # Keep a reference
            img_lbl.pack(pady=(0, 10))

        tk.Label(history_card, text="Progress Log", font=("Helvetica", 12, "bold"), bg=self.current_theme["card"], fg=self.current_theme["text"]).pack(anchor="w", pady=(0,5))
        self.h_frame = tk.Frame(history_card, bg="white", padx=10, pady=10)
        self.h_frame.pack(fill="x", pady=5)
        self.load_history()

        # Action Buttons
        btn_frame = tk.Frame(history_card, bg=self.current_theme["card"])
        btn_frame.pack(fill="x", pady=10)
        tk.Button(btn_frame, text="📄 Export PDF", command=self.export_pdf, bg="#4B5563", fg="white", relief="flat").pack(side="left", padx=5, expand=True, fill="x")
        tk.Button(btn_frame, text="🗑️ Clear All", command=self.clear_history, bg="#EF4444", fg="white", relief="flat").pack(side="right", padx=5, expand=True, fill="x")


    def styled_input(self, parent, label, var):
        tk.Label(parent, text=label, bg="white", fg="#6B7280", font=("Helvetica", 8)).pack(anchor="w")
        tk.Entry(parent, textvariable=var, font=("Helvetica", 11), bg="#F3F4F6", relief="flat").pack(fill="x", pady=2)

    def add_water(self):
        self.water_count += 1
        self.water_stat_lbl.config(text=f"Cups: {self.water_count}")

    def run_analysis(self):
        try:
            age = int(self.age_var.get())
            w = float(self.weight_var.get())
            h_cm = float(self.height_var.get())
            h_m = h_cm / 100
            bmi = round(w / (h_m**2), 1)
            
            # Ideal Weight Logic (Target BMI 22)
            ideal_w = round(22 * (h_m**2), 1)
            diff = round(w - ideal_w, 1)

            if diff > 0: goal_text = f"🎯 Target: {ideal_w}kg (Lose {diff}kg)"
            elif diff < 0: goal_text = f"🎯 Target: {ideal_w}kg (Gain {abs(diff)}kg)"
            else: goal_text = "🎯 You are at your Ideal Weight!"

            # Age-based AI advice (Simplified for brevity, can be expanded)
            if age < 18: advice = "Growth Phase: Focus on vitamins, minerals, and posture."
            elif age < 50: advice = "Active Phase: Maintain muscle mass with balanced strength and cardio."
            else: advice = "Maintenance Phase: Prioritize bone density, flexibility, and lean protein."

            # Water calculation
            liters = round(w * 0.033, 1)
            cups = round((liters * 1000) / 250)
            
            self.water_goal_lbl.config(text=f"Target: {liters}L ({cups} Cups)")
            
            full_ai_advice = (
                f"Your Goal: {goal_text}\n"
                f"BMI: {bmi}\n"
                f"AI Insight ({age}yo): {advice}\n"
                f"Hydration Tip: Aim for {liters}L daily. Proper hydration supports metabolism and energy."
            )
            self.ai_box.config(text=full_ai_advice)

            # DB Save
            conn = sqlite3.connect("health_data.db")
            conn.execute("INSERT INTO bmi_history (date, age, weight, bmi, status) VALUES (?, ?, ?, ?, ?)", 
                         (datetime.now().strftime("%Y-%m-%d"), age, w, bmi, goal_text))
            conn.commit()
            conn.close()
            self.load_history()
        except Exception as e: 
            messagebox.showerror("Error", f"Check your inputs! {e}")

    def load_history(self):
        for w in self.h_frame.winfo_children(): w.destroy()
        conn = sqlite3.connect("health_data.db")
        rows = conn.execute("SELECT date, age, weight, bmi FROM bmi_history ORDER BY id DESC LIMIT 3").fetchall()
        for r in rows:
            tk.Label(self.h_frame, text=f"{r[0]} | Age: {r[1]} | {r[2]}kg | BMI: {r[3]}", bg="white", font=("Helvetica", 8)).pack(anchor="w")
        conn.close()

    def clear_history(self):
        if messagebox.askyesno("Confirm", "Delete all health records?"):
            conn = sqlite3.connect("health_data.db")
            conn.execute("DELETE FROM bmi_history")
            conn.commit()
            conn.close()
            self.load_history()
            self.ai_box.config(text="All history cleared. Set your stats to get your water goal and AI insights.")
            self.water_goal_lbl.config(text="Target: -- Liters")
            self.water_count = 0
            self.water_stat_lbl.config(text="Cups: 0")

    def export_pdf(self):
        if not PDF_AVAILABLE:
            messagebox.showwarning("Warning", "Please install reportlab: pip install reportlab")
            return
        
        conn = sqlite3.connect("health_data.db")
        last_entry = conn.execute("SELECT * FROM bmi_history ORDER BY id DESC LIMIT 1").fetchone()
        conn.close()

        if not last_entry:
            messagebox.showerror("Error", "No data to export!")
            return

        file_name = f"Health_Report_{datetime.now().strftime('%Y%m%d')}.pdf"
        c = canvas.Canvas(file_name, pagesize=letter)
        c.setFont("Helvetica-Bold", 20)
        c.drawString(100, 750, "AURA AI HEALTH REPORT")
        c.setFont("Helvetica", 12)
        c.drawString(100, 720, f"Date: {last_entry[1]}")
        c.drawString(100, 700, f"Age: {last_entry[2]}")
        c.drawString(100, 680, f"Weight: {last_entry[3]} kg")
        c.drawString(100, 660, f"BMI Score: {last_entry[4]}")
        c.drawString(100, 640, f"Goal: {last_entry[5]}")
        
        # Include current water goal in PDF
        try:
            w = float(self.weight_var.get())
            liters = round(w * 0.033, 1)
            c.drawString(100, 620, f"Daily Water Goal: {liters} L")
        except:
            c.drawString(100, 620, "Daily Water Goal: N/A")

        c.setFont("Helvetica-Oblique", 11)
        c.drawString(100, 590, "AI INSIGHT:")
        
        # This part could be enhanced to store the full AI advice in DB
        if last_entry[2] < 18: advice = "Growth Phase: Focus on vitamins, minerals, and posture."
        elif last_entry[2] < 50: advice = "Active Phase: Maintain muscle mass with balanced strength and cardio."
        else: advice = "Maintenance Phase: Prioritize bone density, flexibility, and lean protein."
        
        c.drawString(100, 570, advice) # Simplified for PDF
        c.save()
        messagebox.showinfo("Success", f"Report saved as {file_name}")

if __name__ == "__main__":
    root = tk.Tk()
    app = BMIApp(root)
    root.mainloop()