# therapist_page.py (BLUE & BLACK THEME)
import tkinter as tk
from tkinter import messagebox, scrolledtext, simpledialog
from tkinter import ttk
import json
from datetime import datetime
from exercise_tracker import OPTIMAL_RANGES, record_custom_exercise, load_custom_exercises, pick_primary_joint_from_limits
import os

DB = "database.json"
EX_FILE = "exercises.json"


# --------------------------
# DATABASE FUNCTIONS
# --------------------------
def load_db():
    if not os.path.exists(DB):
        with open(DB, "w") as f:
            json.dump({"therapists": {}, "patients": {}}, f, indent=4)
    with open(DB, "r") as f:
        return json.load(f)


def save_db(db):
    with open(DB, "w") as f:
        json.dump(db, f, indent=4)


def _ensure_patient_structure(db, username):
    p = db["patients"].setdefault(username, {})
    p.setdefault("messages", {})
    p["messages"].setdefault("from_therapist", [])
    p["messages"].setdefault("from_patient", [])
    p.setdefault("assigned", {})
    p.setdefault("assigned_sets", {})
    p.setdefault("sets_completed", {})
    p.setdefault("completed", {})
    p.setdefault("angle_stats", {})
    p.setdefault("custom_optimal", {})
    return p


def load_exercises_file():
    if not os.path.exists(EX_FILE):
        with open(EX_FILE, "w") as f:
            json.dump({"custom_exercises": {}}, f, indent=4)
    with open(EX_FILE, "r") as f:
        return json.load(f)


def save_exercises_file(data):
    with open(EX_FILE, "w") as f:
        json.dump(data, f, indent=4)

    db = load_db()
    db.setdefault("exercises", {})
    for k, v in data.get("custom_exercises", {}).items():
        db["exercises"][k] = db["exercises"].get(k, {})
        db["exercises"][k]["joints"] = v.get("joints")
        if "default_sets" in v:
            db["exercises"][k]["default_sets"] = v.get("default_sets")
        if "optimal_range" in v:
            db["exercises"][k]["optimal_range"] = v.get("optimal_range")
        db["exercises"][k]["created"] = v.get("created")

    save_db(db)


# --------------------------
# THE MAIN THERAPIST WINDOW
# --------------------------
def therapist_window(username, login_window):
    try:
        if login_window:
            login_window.destroy()
    except:
        pass

    db = load_db()

    win = tk.Tk()
    win.title(f"Therapist - {username}")
    win.geometry("1100x860")
    win.minsize(860, 640)

    # --------------------------
    # APPLY BLUE & BLACK THEME
    # --------------------------
    style = ttk.Style(win)
    style.theme_use("clam")

    # COLORS
    BG = "#0B0F19"      # dark black/blue background
    FG = "#ECF2FF"      # light bluish text
    BLUE = "#3B82F6"    # accent blue
    DARK = "#111827"    # panel dark

    win.configure(bg=BG)

    # Frame styling
    style.configure("TFrame", background=BG)
    style.configure("TLabelframe", background=DARK, foreground=FG)
    style.configure("TLabelframe.Label", background=DARK, foreground=FG)

    # Label styling
    style.configure("TLabel", background=BG, foreground=FG, font=("Inter", 11))

    # Button styling
    style.configure(
        "TButton",
        background=BLUE,
        foreground="white",
        padding=6,
        font=("Inter", 10, "bold")
    )
    style.map("TButton", background=[("active", "#1D4ED8")])

    # Entry styling
    style.configure("TEntry", fieldbackground="#1F2937", foreground=FG, insertcolor=FG)

    # Notebook tabs
    style.configure("TNotebook", background=BG)
    style.configure("TNotebook.Tab", background=DARK, foreground=FG, padding=8)
    style.map("TNotebook.Tab", background=[("selected", BLUE)], foreground=[("selected", "white")])

    # --------------------------
    # HEADER
    # --------------------------
    header = ttk.Frame(win, padding=(12, 10))
    header.pack(fill="x")

    ttk.Label(header, text=f"Therapist: {username}", font=("Inter", 14, "bold")).pack(side="left")
    ttk.Button(header, text="View Patient Progress", command=lambda: view_progress(win, db)).pack(side="right")

    # --------------------------
    # NOTEBOOK
    # --------------------------
    nb = ttk.Notebook(win)
    nb.pack(fill="both", expand=True, padx=10, pady=8)

    # =====================================================
    # TAB 1: PATIENT MANAGEMENT
    # =====================================================
    tab_manage = ttk.Frame(nb, padding=10)
    nb.add(tab_manage, text="Patient Management")

    ttk.Label(tab_manage, text="Select Patient:").pack(anchor="w")

    patients = list(db["patients"].keys())
    if not patients:
        messagebox.showinfo("No patients", "No patients found in database.")
        win.destroy()
        return

    sel = tk.StringVar(value=patients[0])
    ttk.OptionMenu(tab_manage, sel, patients[0], *patients).pack(anchor="w", pady=(4, 8))

    exercises = ["squat", "pushup", "curl", "raise"]

    rep_entries = {}

    ranges_frame = ttk.LabelFrame(tab_manage, text="Assign Reps and Ranges", padding=8)
    ranges_frame.pack(fill="x", pady=8)

    for ex in exercises:
        row = ttk.Frame(ranges_frame)
        row.pack(fill="x", pady=6)

        ttk.Label(row, text=f"{ex.capitalize()}:", width=12).pack(side="left")

        # Entry for reps
        e = ttk.Entry(row, width=8)
        e.insert(0, "0")
        e.pack(side="left", padx=(6, 10))

        # Min/Max entries
        ttk.Label(row, text="Min").pack(side="left", padx=(8, 2))
        rmin = ttk.Entry(row, width=6)
        rmin.pack(side="left")

        ttk.Label(row, text="Max").pack(side="left", padx=(8, 2))
        rmax = ttk.Entry(row, width=6)
        rmax.pack(side="left")

        # --- NEW: Use Default Button ---
        def make_default_btn(ex_name, rmin_entry, rmax_entry):
            def _apply():
                dmin, dmax = OPTIMAL_RANGES.get(ex_name, (0, 0))
                rmin_entry.delete(0, tk.END)
                rmax_entry.delete(0, tk.END)
                rmin_entry.insert(0, str(dmin))
                rmax_entry.insert(0, str(dmax))
            return _apply

        ttk.Button(
            row,
            text="Use Default",
            command=make_default_btn(ex, rmin, rmax),
            width=12
        ).pack(side="left", padx=(12, 0))

        rep_entries[ex] = (e, rmin, rmax)


        '''ttk.Label(row, text="Min").pack(side="left", padx=(8, 2))
        rmin = ttk.Entry(row, width=6)
        rmin.pack(side="left")

        ttk.Label(row, text="Max").pack(side="left", padx=(8, 2))
        rmax = ttk.Entry(row, width=6)
        rmax.pack(side="left")

        rep_entries[ex] = (e, rmin, rmax)'''

    def load_patient_custom(*_):
        db2 = load_db()
        patient = sel.get()
        _ensure_patient_structure(db2, patient)
        assigned = db2["patients"][patient].get("assigned", {})
        custom = db2["patients"][patient].get("custom_optimal", {})

        for ex in exercises:
            e, rmin, rmax = rep_entries[ex]
            e.delete(0, tk.END); e.insert(0, str(assigned.get(ex, 0)))

            c = custom.get(ex)
            rmin.delete(0, tk.END); rmax.delete(0, tk.END)
            if c:
                rmin.insert(0, str(c[0]))
                rmax.insert(0, str(c[1]))

    sel.trace_add("write", load_patient_custom)
    load_patient_custom()

    def save_ranges_for_patient():
        db2 = load_db()
        patient = sel.get()
        _ensure_patient_structure(db2, patient)

        custom = db2["patients"][patient]["custom_optimal"]

        for ex in exercises:
            e, rmin, rmax = rep_entries[ex]
            val = e.get().strip()

            if not val.isdigit():
                messagebox.showwarning("Invalid", f"Invalid number for {ex}")
                return

            db2["patients"][patient]["assigned"][ex] = int(val)

            minv = rmin.get().strip()
            maxv = rmax.get().strip()

            if minv == "" or maxv == "":
                dmin, dmax = OPTIMAL_RANGES.get(ex, (0, 0))
                custom[ex] = [dmin, dmax]
            else:
                try:
                    mi = int(minv); ma = int(maxv)
                except:
                    messagebox.showwarning("Invalid", f"Invalid min/max for {ex}")
                    return

                if mi >= ma:
                    messagebox.showwarning("Invalid", "Min must be less than max")
                    return

                custom[ex] = [mi, ma]

        save_db(db2)
        messagebox.showinfo("Saved", "Assignments & ranges saved.")

    ttk.Button(tab_manage, text="Save Assignments & Ranges", command=save_ranges_for_patient).pack(pady=8)

    # =====================================================
    # TAB 2: CUSTOM EXERCISES
    # =====================================================
    tab_custom = ttk.Frame(nb, padding=10)
    nb.add(tab_custom, text="Custom Exercises")

    ttk.Label(tab_custom, text="Create a new custom exercise:").pack(anchor="w")

    def on_add_custom():
        name = simpledialog.askstring("Exercise name", "Enter a name:", parent=win)
        if not name:
            return

        messagebox.showinfo("Recording", "Recording starts after countdown. Press ESC to stop.")

        joint_limits = record_custom_exercise(name, countdown_seconds=3)
        if not joint_limits:
            messagebox.showerror("Failed", "No joint data collected.")
            return

        primary = pick_primary_joint_from_limits(joint_limits)

        default_sets = simpledialog.askinteger("Default Sets", "Enter default sets:", parent=win, minvalue=0)
        if default_sets is None:
            default_sets = 0

        optimal_obj = None

        if primary:
            yes = messagebox.askyesno("Optimal?", f"Set optimal angle range for {primary}?")
            if yes:
                while True:
                    minv = simpledialog.askstring("Min angle", f"Min angle for {primary}:", parent=win)
                    maxv = simpledialog.askstring("Max angle", f"Max angle for {primary}:", parent=win)
                    try:
                        if minv is None or maxv is None:
                            optimal_obj = None
                            break
                        mi = float(minv); ma = float(maxv)
                        if mi >= ma:
                            messagebox.showwarning("Invalid", "Min must be < Max")
                            continue
                        optimal_obj = {"joint": primary, "min": mi, "max": ma}
                        break
                    except:
                        messagebox.showwarning("Invalid", "Numbers only")

        data = load_exercises_file()
        data["custom_exercises"].setdefault(name, {})
        data["custom_exercises"][name] = {
            "joints": joint_limits,
            "created": datetime.utcnow().isoformat(),
            "default_sets": default_sets
        }

        if optimal_obj:
            data["custom_exercises"][name]["optimal_range"] = optimal_obj

        save_exercises_file(data)
        load_custom_for_sets()

        messagebox.showinfo("Saved", f"Custom exercise '{name}' saved.")

    ttk.Button(tab_custom, text="Add Custom Exercise (Record)", command=on_add_custom).pack(anchor="w", pady=6)

    sets_frame = ttk.LabelFrame(tab_custom, text="Assign Sets", padding=8)
    sets_frame.pack(fill="x", pady=8)

    sets_entries = {}

    def load_custom_for_sets():
        for w in sets_frame.winfo_children():
            w.destroy()

        ttk.Label(sets_frame, text="Enter sets for each custom exercise:").pack(anchor="w")

        custom_exs = load_custom_exercises()
        if not custom_exs:
            ttk.Label(sets_frame, text="(No custom exercises)").pack(anchor="w")
            return

        patient = sel.get()
        db2 = load_db()
        _ensure_patient_structure(db2, patient)

        assigned_sets = db2["patients"][patient].get("assigned_sets", {})

        for name, meta in custom_exs.items():
            row = ttk.Frame(sets_frame)
            row.pack(fill="x", pady=4)

            ttk.Label(row, text=name, width=34).pack(side="left")

            e = ttk.Entry(row, width=8)
            pre = assigned_sets.get(name, meta.get("default_sets", 0))
            e.insert(0, str(pre))
            e.pack(side="left")

            sets_entries[name] = e

    load_custom_for_sets()

    def save_assigned_sets():
        db2 = load_db()
        patient = sel.get()
        _ensure_patient_structure(db2, patient)

        for name, ent in sets_entries.items():
            val = ent.get().strip()
            if val and val.isdigit():
                db2["patients"][patient]["assigned_sets"][name] = int(val)
            else:
                messagebox.showwarning("Invalid", f"Invalid sets for {name}")
                return

        save_db(db2)
        messagebox.showinfo("Saved", "Assigned sets updated.")

    ttk.Button(tab_custom, text="Save Assigned Sets", command=save_assigned_sets).pack(pady=6)

    # =====================================================
    # TAB 3: MESSAGES
    # =====================================================
    tab_msgs = ttk.Frame(nb, padding=8)
    nb.add(tab_msgs, text="Messages")

    msg_frame = ttk.LabelFrame(tab_msgs, text="Messages", padding=8)
    msg_frame.pack(fill="both", expand=True)

    chat_display = scrolledtext.ScrolledText(msg_frame, wrap=tk.WORD, width=100, height=18, state='disabled',
                                             background="#1F2937", foreground=FG, insertbackground=FG)
    chat_display.pack(fill="both", expand=True, padx=6, pady=(6, 10))

    send_frame = ttk.Frame(msg_frame)
    send_frame.pack(fill="x", padx=6, pady=(0, 8))

    therapist_msg_ent = ttk.Entry(send_frame, width=80)
    therapist_msg_ent.pack(side="left", fill="x", expand=True, padx=(0, 6))
    ttk.Button(send_frame, text="Send",
               command=lambda: send_therapist_message(sel.get(), therapist_msg_ent, chat_display)).pack(side="right")

    def load_messages_into_display():
        chat_display.configure(state='normal')
        chat_display.delete('1.0', tk.END)

        db = load_db()
        patient = sel.get()
        _ensure_patient_structure(db, patient)

        msgs_t = db["patients"][patient]["messages"].get("from_therapist", [])
        msgs_p = db["patients"][patient]["messages"].get("from_patient", [])

        combined = []
        for m in msgs_t:
            combined.append(("Therapist", m.get("timestamp", ""), m.get("text", "")))
        for m in msgs_p:
            combined.append(("Patient", m.get("timestamp", ""), m.get("text", "")))

        combined.sort(key=lambda x: x[1])

        for who, ts, text in combined:
            chat_display.insert(tk.END, f"{who} [{ts}]: {text}\n")

        chat_display.see(tk.END)
        chat_display.configure(state='disabled')

    def send_therapist_message(patient, ent, display):
        text = ent.get().strip()
        if not text:
            return

        db = load_db()
        _ensure_patient_structure(db, patient)

        entry = {"timestamp": datetime.utcnow().isoformat(), "text": text}
        db["patients"][patient]["messages"]["from_therapist"].append(entry)
        save_db(db)

        ent.delete(0, tk.END)
        load_messages_into_display()
        messagebox.showinfo("Sent", f"Message sent to {patient}.")

    load_messages_into_display()

    ttk.Button(tab_msgs, text="View Messages (popup)",
               command=lambda: popup_view_messages(win, sel.get())).pack(pady=6)

    # --------------------------
    # LOGOUT BUTTON
    # --------------------------
    ttk.Button(win, text="Logout", command=lambda: logout_and_return(win)).pack(side="bottom", pady=8)

    # --------------------------
    # AUTO REFRESH
    # --------------------------
    def periodic_refresh():
        try:
            load_messages_into_display()
            load_custom_for_sets()
        except:
            pass
        win.after(3000, periodic_refresh)

    periodic_refresh()
    win.mainloop()


# --------------------------
# POPUP + PROGRESS + LOGOUT
# --------------------------
def popup_view_messages(win, patient):
    db = load_db()
    _ensure_patient_structure(db, patient)

    top = tk.Toplevel(win)
    top.title(f"All Messages - {patient}")
    txt = scrolledtext.ScrolledText(top, width=100, height=28,
                                    background="#1F2937", foreground="#ECF2FF", insertbackground="#ECF2FF")
    txt.pack(fill="both", expand=True)

    msgs_t = db["patients"][patient]["messages"]["from_therapist"]
    msgs_p = db["patients"][patient]["messages"]["from_patient"]

    combined = []
    for m in msgs_t:
        combined.append(("Therapist", m.get("timestamp", ""), m.get("text", "")))
    for m in msgs_p:
        combined.append(("Patient", m.get("timestamp", ""), m.get("text", "")))

    combined.sort(key=lambda x: x[1])

    for who, ts, text in combined:
        txt.insert(tk.END, f"{who} [{ts}]: {text}\n")

    txt.configure(state='disabled')


def logout_and_return(win):
    win.destroy()
    import login
    login.main()


def view_progress(win, db):
    patient = simpledialog.askstring("View Progress", "Enter patient username:", parent=win)
    if not patient:
        return

    if patient not in db.get("patients", {}):
        messagebox.showerror("Not found", f"Patient '{patient}' not found.")
        return

    _ensure_patient_structure(db, patient)

    comp = db["patients"][patient].get("completed", {})
    assigned = db["patients"][patient].get("assigned", {})
    assigned_sets = db["patients"][patient].get("assigned_sets", {})
    sets_completed = db["patients"][patient].get("sets_completed", {})

    text = ""
    exercises = ["squat", "pushup", "curl", "raise"]

    for ex in exercises:
        a = assigned.get(ex, 0)
        c = comp.get(ex, 0)
        text += f"{ex.capitalize()}: Assigned reps={a}, Completed reps={c}\n"

        hist = db["patients"][patient]["angle_stats"].get(ex, [])
        if hist:
            last = hist[-1]
            text += f"  Last session: reps={last.get('reps',0)}, deviation={last.get('deviation_percent',0.0)}%\n"
        else:
            dmin, dmax = OPTIMAL_RANGES.get(ex, (0, 0))
            text += f"  Optimal range: {dmin}° - {dmax}°\n"

    custom_exs = load_custom_exercises()

    if custom_exs:
        text += "\nCustom Exercises:\n"
        for name, meta in custom_exs.items():
            a_sets = assigned_sets.get(name, meta.get("default_sets", 0))
            s_comp = sets_completed.get(name, 0)
            text += f"{name}: Assigned sets={a_sets}, Completed sets={s_comp}\n"

            hist = db["patients"][patient]["angle_stats"].get(name, [])
            if hist:
                last = hist[-1]
                text += f"  Last set: reps={last.get('reps',0)}, deviation={last.get('deviation_percent',0.0)}%\n"
            else:
                text += f"  No sets yet. Optimal range: {meta.get('optimal_range')}\n"

    messagebox.showinfo(f"Progress - {patient}", text)
