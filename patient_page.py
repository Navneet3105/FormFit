# patient_page.py  (BLUE + BLACK THEME)
import tkinter as tk
from tkinter import messagebox, scrolledtext, simpledialog
from tkinter import ttk
import json
from exercise_tracker import start_exercise, OPTIMAL_RANGES, load_custom_exercises
from datetime import datetime
import os

DB = "database.json"
EX_FILE = "exercises.json"

# --- persistence helpers (unchanged logic) ---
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

# --- UI ---
def patient_window(username, login_window):
    try:
        if login_window:
            login_window.destroy()
    except:
        pass

    win = tk.Tk()
    win.title(f"Patient - {username}")
    win.geometry("900x780")
    win.minsize(780, 640)

    # -----------------------------
    # BLUE + BLACK THEME SETUP
    # -----------------------------
    style = ttk.Style(win)
    style.theme_use("clam")

    BG = "#0A0A12"         # main background
    PANEL = "#0F1722"      # panel background (slightly lighter)
    ENTRY_BG = "#1A1F2B"   # entry / text background
    FG_SOFT = "#9bc5ff"    # soft foreground (labels)
    FG_STRONG = "#cfe0ff"  # stronger foreground
    ACCENT = "#5EA1FF"     # accent blue

    win.configure(bg=BG)

    style.configure("TFrame", background=BG)
    style.configure("Panel.TFrame", background=PANEL)
    style.configure("TLabel", background=BG, foreground=FG_SOFT, font=("Inter", 11))
    style.configure("Heading.TLabel", background=BG, foreground=ACCENT, font=("Inter", 14, "bold"))
    style.configure("Sub.TLabel", background=BG, foreground="#8FB6FF", font=("Inter", 11))
    style.configure("Small.TLabel", background=BG, foreground="#8FB6FF", font=("Inter", 9))

    style.configure("TEntry",
                    fieldbackground=ENTRY_BG,
                    foreground="white",
                    insertcolor="white",
                    padding=6)
    style.map("TEntry",
              fieldbackground=[("active", "#1F2433")])

    style.configure("Primary.TButton",
                    background=ACCENT,
                    foreground="white",
                    font=("Inter", 11, "bold"),
                    padding=6)
    style.map("Primary.TButton",
              background=[("active", "#3e81d6")],
              foreground=[("active", "white")])

    style.configure("Ghost.TButton",
                    background=PANEL,
                    foreground=FG_SOFT,
                    font=("Inter", 10),
                    padding=6)
    style.map("Ghost.TButton",
              background=[("active", PANEL)],
              foreground=[("active", FG_STRONG)])

    # -----------------------------
    # Layout top frame
    # -----------------------------
    heading_font = ("Inter", 14, "bold")
    normal_font = ("Inter", 11)

    top_frame = ttk.Frame(win, style="TFrame", padding=(12,10))
    top_frame.pack(fill="x")

    title_lbl = ttk.Label(top_frame, text=f"Patient: {username}", style="Heading.TLabel")
    title_lbl.pack(side="left")

    view_progress_btn = ttk.Button(top_frame, text="View My Progress", style="Primary.TButton",
                                   command=lambda: view_my_progress(win, username))
    view_progress_btn.pack(side="right")

    # Split area: left = exercises, right = messages
    main_pane = ttk.Panedwindow(win, orient=tk.HORIZONTAL)
    main_pane.pack(fill="both", expand=True, padx=10, pady=8)

    # LEFT: exercises and controls
    left_frame = ttk.Frame(main_pane, padding=8, style="Panel.TFrame")
    main_pane.add(left_frame, weight=3)

    ttk.Label(left_frame, text="Assigned Exercises", style="Heading.TLabel").pack(anchor="w", pady=(0,6))

    # Scrollable list area for assigned & custom exercises
    canvas = tk.Canvas(left_frame, highlightthickness=0, height=340, bg=BG)
    scrollbar = ttk.Scrollbar(left_frame, orient="vertical", command=canvas.yview)
    list_frame = ttk.Frame(canvas, style="TFrame")

    list_frame.bind(
        "<Configure>",
        lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
    )
    canvas.create_window((0,0), window=list_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    built_in = ["squat", "pushup", "curl", "raise"]

    def refresh_assigned():
        for w in list_frame.winfo_children():
            w.destroy()
        db = load_db()
        _ensure_patient_structure(db, username)
        assigned = db["patients"][username].get("assigned", {})
        custom_opt = db["patients"][username].get("custom_optimal", {})
        assigned_sets = db["patients"][username].get("assigned_sets", {})
        sets_completed = db["patients"][username].get("sets_completed", {})
        ex_file = load_exercises_file()
        custom_exs = ex_file.get("custom_exercises", {})

        # built-ins
        for ex in built_in:
            row = ttk.Frame(list_frame, padding=(6,8), style="TFrame")
            row.pack(fill="x", expand=True, padx=6, pady=2)
            assigned_count = assigned.get(ex, 0)
            c = custom_opt.get(ex)
            if c and isinstance(c, list) and len(c) == 2:
                opt_min, opt_max = c
            else:
                opt_min, opt_max = OPTIMAL_RANGES.get(ex, (0,0))
            lbl = ttk.Label(row, text=f"{ex.capitalize()} — Assigned: {assigned_count} reps", font=normal_font, style="TLabel")
            lbl.pack(side="left")
            opt_lbl = ttk.Label(row, text=f"Optimal: {opt_min}° - {opt_max}°", font=("Inter",10), style="TLabel")
            opt_lbl.pack(side="right")
            start_btn = ttk.Button(row, text="Start", style="Primary.TButton", command=lambda e=ex: launch(e))
            start_btn.pack(side="right", padx=(6,0))

        # custom exercises
        if custom_exs:
            ttk.Separator(list_frame).pack(fill="x", pady=8)
            ttk.Label(list_frame, text="Custom Exercises", style="Heading.TLabel").pack(anchor="w", padx=6)
            for name, meta in custom_exs.items():
                row = ttk.Frame(list_frame, padding=(6,8), style="TFrame")
                row.pack(fill="x", expand=True, padx=6, pady=2)
                ds = meta.get("default_sets", 0)
                assigned_for_patient = assigned_sets.get(name, None)
                display_sets = assigned_for_patient if assigned_for_patient is not None else ds
                opt = meta.get("optimal_range")
                opt_txt = f"{opt['joint']}:{opt['min']}-{opt['max']}" if opt else "none"
                ttk.Label(row, text=f"{name} — Sets: {display_sets}", font=normal_font, style="TLabel").pack(side="left")
                ttk.Label(row, text=f"Optimal: {opt_txt}", font=("Inter",10), style="TLabel").pack(side="right")
                ttk.Button(row, text="Start", style="Primary.TButton", command=lambda n=name: launch(n)).pack(side="right", padx=(6,0))

    def launch(ex):
        db = load_db()
        _ensure_patient_structure(db, username)
        built = built_in
        if ex in built:
            target = db["patients"][username].get("assigned", {}).get(ex, 0)
            if target == 0:
                messagebox.showwarning("Not assigned", f"{ex.capitalize()} is not assigned by your therapist.")
                return
            reps_input = target
        else:
            reps_input = 10

        # determine opt_range precedence (patient override -> exercise meta -> fallback)
        db2 = load_db()
        per_patient_custom = db2["patients"][username].get("custom_optimal", {}).get(ex)
        ex_file = load_exercises_file()
        ex_meta = ex_file.get("custom_exercises", {}).get(ex, {})
        ex_opt = ex_meta.get("optimal_range")
        opt_range = None
        if per_patient_custom and isinstance(per_patient_custom, list) and len(per_patient_custom) == 2:
            opt_range = tuple(per_patient_custom)
        elif ex_opt and isinstance(ex_opt, dict) and "min" in ex_opt and "max" in ex_opt:
            opt_range = (float(ex_opt["min"]), float(ex_opt["max"]))
        else:
            if ex in OPTIMAL_RANGES:
                opt_range = OPTIMAL_RANGES.get(ex, (0,0))
            else:
                opt_range = (None, None)

        stats = start_exercise(ex, target_reps=reps_input, opt_range=opt_range)

        # save stats back to DB (same as before)
        db3 = load_db()
        _ensure_patient_structure(db3, username)
        comp = db3["patients"][username].setdefault("completed", {})
        comp[ex] = comp.get(ex, 0) + int(stats.get('reps', 0))

        if ex not in built:
            db3["patients"][username].setdefault("sets_completed", {})
            db3["patients"][username]["sets_completed"][ex] = db3["patients"][username]["sets_completed"].get(ex, 0) + 1

        ag = db3["patients"][username].setdefault("angle_stats", {})
        ex_hist = ag.setdefault(ex, [])

        patient_assigned_sets = db3["patients"][username].get("assigned_sets", {}).get(ex, None)
        exercise_default_sets = ex_meta.get("default_sets", None)
        sets_done = db3["patients"][username].get("sets_completed", {}).get(ex, 0)

        ex_hist.append({
            "timestamp": stats.get('timestamp'),
            "reps": int(stats.get('reps', 0)),
            "rep_averages": stats.get('rep_averages', []),
            "overall_avg": stats.get('overall_avg', 0.0),
            "angle_min": stats.get('angle_min', 0.0),
            "angle_max": stats.get('angle_max', 0.0),
            "range_avg_low": stats.get('range_avg_low', 0.0),
            "range_avg_high": stats.get('range_avg_high', 0.0),
            "rep_min": stats.get('rep_min', 0.0),
            "rep_max": stats.get('rep_max', 0.0),
            "rep_range": stats.get('rep_range', 0.0),
            "opt_range": stats.get('opt_range', (0,0)),
            "deviation_percent": stats.get('deviation_percent', 0.0),
            "assigned_reps_snapshot": None,
            "assigned_sets_snapshot": patient_assigned_sets,
            "exercise_default_sets_snapshot": exercise_default_sets,
            "sets_completed_snapshot": sets_done
        })
        save_db(db3)

        guidance = "No optimal range set."
        opt_min, opt_max = stats.get('opt_range', (None, None))
        if opt_min is not None and opt_max is not None and opt_min < opt_max:
            rep_min = stats.get('rep_min', 0.0)
            rep_max = stats.get('rep_max', 0.0)
            dev = stats.get('deviation_percent', 0.0)
            if rep_max < opt_min:
                guidance = "Try raising higher next time."
            elif rep_min > opt_max:
                guidance = "Try lowering your range next time."
            else:
                if dev < 15:
                    guidance = "Good and consistent motion!"
                elif dev < 50:
                    guidance = "Some inconsistency — try to control range more."
                else:
                    guidance = "High inconsistency — slow down and control your reps."

        # sets messaging
        assigned_sets_for_ex = db3["patients"][username].get("assigned_sets", {}).get(ex, None)
        exercise_default = ex_meta.get("default_sets", None)
        sets_done = db3["patients"][username].get("sets_completed", {}).get(ex, 0)
        sets_message = ""
        if assigned_sets_for_ex is not None:
            remaining = max(0, assigned_sets_for_ex - sets_done)
            sets_message = f"\nSets completed: {sets_done}/{assigned_sets_for_ex}. Sets remaining: {remaining}."
        elif exercise_default is not None:
            remaining = max(0, exercise_default - sets_done)
            sets_message = f"\nSets completed: {sets_done}/{exercise_default} (exercise default). Sets remaining: {remaining}."

        messagebox.showinfo("Saved", f"You completed {stats.get('reps',0)} reps for {ex.capitalize()}.\n"
                                     f"Working range (avg low - avg high): {stats.get('range_avg_low',0.0)}° - {stats.get('range_avg_high',0.0)}°\n"
                                     f"Rep-range: {stats.get('rep_min',0.0)}° - {stats.get('rep_max',0.0)}° (spread {stats.get('rep_range',0.0)}°)\n"
                                     f"Overall avg: {stats.get('overall_avg',0.0)}°\n"
                                     f"Deviation (rep consistency): {stats.get('deviation_percent',0.0)}%\n\n"
                                     f"{guidance}{sets_message}")
        refresh_assigned()
        load_messages_into_display()

    refresh_assigned()

    # Quick buttons for built-ins
    btn_frame = ttk.Frame(left_frame, style="TFrame")
    btn_frame.pack(fill="x", pady=8)
    for ex in built_in:
        ttk.Button(btn_frame, text=ex.capitalize(), style="Ghost.TButton", command=lambda e=ex: launch(e)).pack(side="left", padx=6, pady=6)

    # RIGHT: messaging
    right_frame = ttk.Frame(main_pane, padding=8, style="Panel.TFrame")
    main_pane.add(right_frame, weight=2)

    ttk.Label(right_frame, text="Messages", style="Heading.TLabel").pack(anchor="w")
    chat_display = scrolledtext.ScrolledText(right_frame, wrap=tk.WORD, width=48, height=22, state='disabled',
                                             bg=ENTRY_BG, fg="white", insertbackground="white")
    chat_display.pack(fill="both", expand=True, pady=(6,8))

    send_frame = ttk.Frame(right_frame, style="TFrame")
    send_frame.pack(fill="x", pady=(4,0))
    patient_msg_ent = ttk.Entry(send_frame, style="TEntry")
    patient_msg_ent.pack(side="left", fill="x", expand=True, padx=(0,6))
    ttk.Button(send_frame, text="Send", style="Primary.TButton", command=lambda: send_patient_message(username, patient_msg_ent, chat_display)).pack(side="right")

    def load_messages_into_display():
        chat_display.configure(state='normal')
        chat_display.delete('1.0', tk.END)
        db = load_db()
        _ensure_patient_structure(db, username)
        msgs_t = db["patients"][username]["messages"].get("from_therapist", [])
        msgs_p = db["patients"][username]["messages"].get("from_patient", [])
        combined = []
        for m in msgs_t:
            combined.append(("Therapist", m.get("timestamp", ""), m.get("text", "")))
        for m in msgs_p:
            combined.append(("You", m.get("timestamp", ""), m.get("text", "")))
        combined.sort(key=lambda x: x[1])
        for who, ts, text in combined:
            chat_display.insert(tk.END, f"{who} [{ts}]: {text}\n")
        chat_display.see(tk.END)
        chat_display.configure(state='disabled')

    def send_patient_message(username, ent, chat_display):
        text = ent.get().strip()
        if not text:
            return
        db = load_db()
        _ensure_patient_structure(db, username)
        entry = {"timestamp": datetime.utcnow().isoformat(), "text": text}
        db["patients"][username]["messages"]["from_patient"].append(entry)
        save_db(db)
        ent.delete(0, tk.END)
        load_messages_into_display()
        messagebox.showinfo("Sent", "Your message was sent to your therapist.")

    load_messages_into_display()

    def popup_view_messages():
        top = tk.Toplevel(win)
        top.title("All Messages (popup)")
        top.configure(bg=BG)
        text = scrolledtext.ScrolledText(top, width=80, height=24, bg=ENTRY_BG, fg="white", insertbackground="white")
        text.pack(fill="both", expand=True)
        db = load_db()
        _ensure_patient_structure(db, username)
        msgs_t = db["patients"][username]["messages"].get("from_therapist", [])
        msgs_p = db["patients"][username]["messages"].get("from_patient", [])
        combined = []
        for m in msgs_t:
            combined.append(("Therapist", m.get("timestamp", ""), m.get("text", "")))
        for m in msgs_p:
            combined.append(("You", m.get("timestamp", ""), m.get("text", "")))
        combined.sort(key=lambda x: x[1])
        for who, ts, text_msg in combined:
            text.insert(tk.END, f"{who} [{ts}]: {text_msg}\n")
        text.configure(state='disabled')

    ttk.Button(right_frame, text="View All Messages (popup)", style="Ghost.TButton", command=popup_view_messages).pack(pady=(6,0))

    # logout
    def logout():
        win.destroy()
        import login
        login.main()

    ttk.Button(win, text="Logout", style="Ghost.TButton", command=logout).pack(side="bottom", pady=8)

    # refresh periodically
    def periodic_refresh():
        try:
            load_messages_into_display()
        except:
            pass
        win.after(3000, periodic_refresh)
    periodic_refresh()

    win.mainloop()

def view_my_progress(win, username):
    db = load_db()
    _ensure_patient_structure(db, username)
    comp = db["patients"][username].get("completed", {})
    text = "Progress Summary:\n\n"
    for ex, c in comp.items():
        text += f"{ex}: Completed reps = {c}\n"
    ex_file = load_exercises_file()
    custom_exs = ex_file.get("custom_exercises", {})
    if custom_exs:
        text += "\nCustom Exercises:\n"
        for name, meta in custom_exs.items():
            s_done = db["patients"][username].get("sets_completed", {}).get(name, 0)
            assigned = db["patients"][username].get("assigned_sets", {}).get(name, "none")
            text += f"{name}: Sets done={s_done} | Assigned={assigned} | Default sets={meta.get('default_sets',0)}\n"
    messagebox.showinfo("Your Progress", text)
