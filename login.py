# login.py  (BLUE + BLACK THEME)
import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
import json
from patient_page import patient_window
from therapist_page import therapist_window

DB = "database.json"

def load_db():
    with open(DB, "r") as f:
        return json.load(f)

def main():
    root = tk.Tk()
    root.title("FormFit - Login")
    root.geometry("420x300")
    root.resizable(False, False)

    # -----------------------------
    # BLUE + BLACK CUSTOM THEME
    # -----------------------------
    style = ttk.Style(root)
    style.theme_use("clam")

    root.configure(bg="#0A0A12")  # Deep blackish background

    style.configure("TFrame", background="#0A0A12")
    style.configure("TLabel", background="#0A0A12", foreground="#cfe0ff")
    style.configure("TEntry",
                    fieldbackground="#1A1F2B",
                    foreground="white",
                    insertcolor="white")
    style.map("TEntry",
              fieldbackground=[("active", "#1F2433")])

    style.configure("TButton",
                    background="#0F1E36",
                    foreground="#9bc5ff",
                    borderwidth=0,
                    padding=6)
    style.map("TButton",
              background=[("active", "#13304f")],
              foreground=[("active", "white")])

    # -----------------------------
    # UI LAYOUT
    # -----------------------------
    frame = ttk.Frame(root, padding=18)
    frame.pack(fill="both", expand=True)

    title = ttk.Label(frame, text="FormFit", font=("Inter", 22, "bold"), foreground="#5EA1FF")
    title.pack(pady=(2,10))

    subtitle = ttk.Label(frame, text="Therapist & Patient Portal", font=("Inter", 10), foreground="#8FB6FF")
    subtitle.pack(pady=(0,14))

    form = ttk.Frame(frame)
    form.pack(pady=6, fill="x", padx=8)

    ttk.Label(form, text="Username").grid(row=0, column=0, sticky="w", pady=6)
    user_ent = ttk.Entry(form)
    user_ent.grid(row=0, column=1, sticky="ew", padx=(8,0))

    ttk.Label(form, text="Password").grid(row=1, column=0, sticky="w", pady=6)
    pass_ent = ttk.Entry(form, show="*")
    pass_ent.grid(row=1, column=1, sticky="ew", padx=(8,0))

    form.columnconfigure(1, weight=1)

    btn_frame = ttk.Frame(frame)
    btn_frame.pack(pady=14)

    def do_login():
        try:
            db = load_db()
        except Exception as e:
            messagebox.showerror("Error", f"Could not open database.json:\n{e}")
            return

        u = user_ent.get().strip()
        p = pass_ent.get().strip()

        if u in db.get("therapists", {}) and db["therapists"][u]["password"] == p:
            root.destroy()
            therapist_window(u, None)
            return

        if u in db.get("patients", {}) and db["patients"][u]["password"] == p:
            root.destroy()
            patient_window(u, None)
            return

        messagebox.showerror("Login failed", "Invalid username or password")

    login_btn = ttk.Button(btn_frame, text="Login", command=do_login, width=20)
    login_btn.pack()

    footer = ttk.Label(frame,
                       text="(Use therapistN / patientN from database.json)",
                       font=("Inter", 9),
                       foreground="#4E6A8F")
    footer.pack(side="bottom", pady=(12,0))

    root.mainloop()

if __name__ == "__main__":
    main()
