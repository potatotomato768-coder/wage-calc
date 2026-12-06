import os
import tkinter as tk
from datetime import date
from tkinter import ttk, messagebox, filedialog

import wage

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "my_shifts.csv")
SAMPLE_FILE = os.path.join(BASE_DIR, "sample_shifts.csv")

PRIMARY = "#4f46e5"
PRIMARY_DARK = "#3730a3"
BG = "#eef0f6"
CARD = "#ffffff"
TEXT = "#1f2937"
MUTED = "#6b7280"
ZEBRA = "#f6f7fb"
CARD_COLORS = ["#4f46e5", "#0ea5e9", "#f59e0b", "#10b981"]
FONT = "Segoe UI"


class WageApp:
    def __init__(self, root):
        self.root = root
        root.title("Part-time Wage Calculator")
        root.geometry("1120x730")
        root.minsize(1000, 660)
        root.configure(bg=BG)
        self.shifts = []
        self.edit_index = None
        self.setup_style()
        self.build_header()
        body = tk.Frame(root, bg=BG)
        body.pack(fill="both", expand=True, padx=16, pady=(12, 16))
        self.build_left(body)
        self.build_right(body)
        self.load_data()
        self.refresh()

    def setup_style(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TCheckbutton", background=CARD, foreground=TEXT, font=(FONT, 10))
        style.map("TCheckbutton", background=[("active", CARD)])
        style.configure("TEntry", padding=5)
        style.configure("Accent.TButton", background=PRIMARY, foreground="white", font=(FONT, 10, "bold"), padding=8, borderwidth=0)
        style.map("Accent.TButton", background=[("active", PRIMARY_DARK)])
        style.configure("Plain.TButton", background="#e5e7eb", foreground=TEXT, font=(FONT, 10), padding=7, borderwidth=0)
        style.map("Plain.TButton", background=[("active", "#d1d5db")])
        style.configure("Danger.TButton", background="#ef4444", foreground="white", font=(FONT, 10), padding=7, borderwidth=0)
        style.map("Danger.TButton", background=[("active", "#dc2626")])
        style.configure("Treeview", rowheight=30, font=(FONT, 10), background=CARD, fieldbackground=CARD, borderwidth=0)
        style.configure("Treeview.Heading", background=PRIMARY, foreground="white", font=(FONT, 10, "bold"), padding=6, borderwidth=0)
        style.map("Treeview.Heading", background=[("active", PRIMARY_DARK)])
        style.map("Treeview", background=[("selected", "#c7d2fe")], foreground=[("selected", TEXT)])
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", font=(FONT, 10, "bold"), padding=(16, 6), background="#dfe3ee")
        style.map("TNotebook.Tab", background=[("selected", CARD)], foreground=[("selected", PRIMARY)])
        style.configure("TCombobox", padding=4)

    def build_header(self):
        header = tk.Frame(self.root, bg=PRIMARY, height=70)
        header.pack(fill="x")
        header.pack_propagate(False)
        tk.Label(header, text="Part-time Wage Calculator", bg=PRIMARY, fg="white", font=(FONT, 18, "bold")).pack(side="left", padx=20)
        tk.Label(header, text="Base pay  ·  Night  ·  Overtime  ·  Weekly holiday pay  ·  Tax", bg=PRIMARY, fg="#c7d2fe", font=(FONT, 10)).pack(side="left", padx=10, pady=(8, 0))

    def card(self, parent, title):
        frame = tk.Frame(parent, bg=CARD, highlightbackground="#e5e7eb", highlightthickness=1)
        tk.Label(frame, text=title, bg=CARD, fg=PRIMARY, font=(FONT, 12, "bold")).pack(anchor="w", padx=14, pady=(12, 6))
        inner = tk.Frame(frame, bg=CARD)
        inner.pack(fill="both", expand=True, padx=14, pady=(0, 14))
        return frame, inner

    def field(self, parent, label, var, row):
        tk.Label(parent, text=label, bg=CARD, fg=MUTED, font=(FONT, 9)).grid(row=row, column=0, sticky="w", pady=(6, 0))
        entry = ttk.Entry(parent, textvariable=var, font=(FONT, 11))
        entry.grid(row=row + 1, column=0, sticky="ew")
        return entry

    def build_left(self, body):
        left = tk.Frame(body, bg=BG, width=290)
        left.pack(side="left", fill="y", padx=(0, 14))
        left.pack_propagate(False)

        settings, s = self.card(left, "Settings")
        settings.pack(fill="x")
        s.columnconfigure(0, weight=1)
        self.wage_var = tk.StringVar(value=str(wage.MIN_WAGE_2026))
        entry = self.field(s, "Hourly wage (KRW)", self.wage_var, 0)
        entry.bind("<Return>", lambda e: self.refresh())
        entry.bind("<FocusOut>", lambda e: self.refresh())
        self.night_var = tk.BooleanVar(value=True)
        self.overtime_var = tk.BooleanVar(value=False)
        self.weekly_var = tk.BooleanVar(value=True)
        self.tax_var = tk.BooleanVar(value=False)
        checks = [
            ("Night bonus +50% (22:00-06:00)", self.night_var),
            ("Overtime +50% (over 8h/day)", self.overtime_var),
            ("Weekly holiday pay (15h+/week)", self.weekly_var),
            ("Deduct 3.3% tax", self.tax_var),
        ]
        for i, (text, var) in enumerate(checks):
            ttk.Checkbutton(s, text=text, variable=var, command=self.refresh).grid(row=2 + i, column=0, sticky="w", pady=(8 if i == 0 else 2, 0))

        form, f = self.card(left, "Add shift")
        form.pack(fill="x", pady=(14, 0))
        f.columnconfigure(0, weight=1)
        self.date_var = tk.StringVar(value=date.today().isoformat())
        self.start_var = tk.StringVar(value="17:00")
        self.end_var = tk.StringVar(value="23:00")
        self.break_var = tk.StringVar(value="30")
        self.field(f, "Date (YYYY-MM-DD)", self.date_var, 0)
        self.field(f, "Start (HH:MM)", self.start_var, 2)
        self.field(f, "End (HH:MM)", self.end_var, 4)
        self.field(f, "Break (minutes)", self.break_var, 6)
        self.preview = tk.Label(f, text="", bg=CARD, fg=MUTED, font=(FONT, 9), justify="left")
        self.preview.grid(row=8, column=0, sticky="w", pady=(8, 0))
        for var in (self.start_var, self.end_var, self.break_var):
            var.trace_add("write", lambda *a: self.update_preview())
        btns = tk.Frame(f, bg=CARD)
        btns.grid(row=9, column=0, sticky="ew", pady=(10, 0))
        self.add_btn = ttk.Button(btns, text="+ Add shift", style="Accent.TButton", command=self.add_or_update)
        self.add_btn.pack(side="left", fill="x", expand=True)
        ttk.Button(btns, text="Clear", style="Plain.TButton", command=self.clear_form).pack(side="left", padx=(6, 0))
        tk.Label(f, text="Tip: double-click a row to edit it", bg=CARD, fg=MUTED, font=(FONT, 8)).grid(row=10, column=0, sticky="w", pady=(8, 0))

    def build_right(self, body):
        right = tk.Frame(body, bg=BG)
        right.pack(side="left", fill="both", expand=True)

        cards = tk.Frame(right, bg=BG)
        cards.pack(fill="x")
        self.card_values = []
        titles = ["Total hours", "Gross pay", "Extra pay", "Net pay"]
        for i, title in enumerate(titles):
            c = tk.Frame(cards, bg=CARD, highlightbackground="#e5e7eb", highlightthickness=1)
            c.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 10, 0))
            cards.columnconfigure(i, weight=1)
            tk.Frame(c, bg=CARD_COLORS[i], width=5).pack(side="left", fill="y")
            box = tk.Frame(c, bg=CARD)
            box.pack(side="left", fill="both", expand=True, padx=12, pady=10)
            tk.Label(box, text=title, bg=CARD, fg=MUTED, font=(FONT, 9)).pack(anchor="w")
            value = tk.Label(box, text="-", bg=CARD, fg=TEXT, font=(FONT, 17, "bold"))
            value.pack(anchor="w")
            sub = tk.Label(box, text="", bg=CARD, fg=MUTED, font=(FONT, 8))
            sub.pack(anchor="w")
            self.card_values.append((value, sub))

        toolbar = tk.Frame(right, bg=BG)
        toolbar.pack(fill="x", pady=(12, 8))
        tk.Label(toolbar, text="Month", bg=BG, fg=TEXT, font=(FONT, 10, "bold")).pack(side="left")
        self.month_var = tk.StringVar(value="All")
        self.month_box = ttk.Combobox(toolbar, textvariable=self.month_var, state="readonly", width=10, values=["All"])
        self.month_box.pack(side="left", padx=8)
        self.month_box.bind("<<ComboboxSelected>>", lambda e: self.refresh())
        ttk.Button(toolbar, text="Export CSV", style="Plain.TButton", command=self.export_csv).pack(side="right")
        ttk.Button(toolbar, text="Import CSV", style="Plain.TButton", command=self.import_csv).pack(side="right", padx=6)
        ttk.Button(toolbar, text="Delete selected", style="Danger.TButton", command=self.delete_shift).pack(side="right")

        notebook = ttk.Notebook(right)
        notebook.pack(fill="both", expand=True)

        table_tab = tk.Frame(notebook, bg=CARD)
        notebook.add(table_tab, text="Shifts")
        columns = ("date", "day", "time", "break", "hours", "night", "overtime", "pay")
        heads = ["Date", "Day", "Time", "Break", "Hours", "Night h", "Overtime h", "Pay (KRW)"]
        widths = [100, 50, 120, 60, 70, 70, 85, 110]
        self.tree = ttk.Treeview(table_tab, columns=columns, show="headings", selectmode="extended")
        for c, h, w in zip(columns, heads, widths):
            self.tree.heading(c, text=h)
            self.tree.column(c, width=w, anchor="center")
        self.tree.tag_configure("odd", background=ZEBRA)
        self.tree.tag_configure("night", foreground="#4338ca")
        scroll = ttk.Scrollbar(table_tab, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        self.tree.bind("<Double-1>", self.start_edit)
        self.tree.bind("<Delete>", lambda e: self.delete_shift())

        chart_tab = tk.Frame(notebook, bg=CARD)
        notebook.add(chart_tab, text="Weekly chart")
        self.canvas = tk.Canvas(chart_tab, bg=CARD, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=10, pady=10)
        self.canvas.bind("<Configure>", lambda e: self.draw_chart())

        self.detail = tk.Label(right, text="", bg=BG, fg=MUTED, font=(FONT, 9), justify="left", anchor="w")
        self.detail.pack(fill="x", pady=(8, 0))

    def get_wage(self):
        try:
            value = int(self.wage_var.get().replace(",", ""))
            if value <= 0:
                raise ValueError
            return value
        except ValueError:
            messagebox.showerror("Error", "Hourly wage must be a positive number")
            self.wage_var.set(str(wage.MIN_WAGE_2026))
            return wage.MIN_WAGE_2026

    def options(self):
        return self.night_var.get(), self.weekly_var.get(), self.overtime_var.get()

    def update_preview(self):
        try:
            work, night = wage.work_minutes(self.start_var.get(), self.end_var.get(), int(self.break_var.get() or 0))
            text = f"{work / 60:.1f}h of work"
            if night:
                text += f"  ·  {night / 60:.1f}h night"
            self.preview.config(text=text, fg=PRIMARY)
        except ValueError:
            self.preview.config(text="Enter times as HH:MM", fg="#ef4444")

    def read_form(self):
        try:
            wage.parse_date(self.date_var.get())
            wage.parse_time(self.start_var.get())
            wage.parse_time(self.end_var.get())
            br = int(self.break_var.get() or 0)
            if br < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Check the date (YYYY-MM-DD), time (HH:MM) and break (minutes)")
            return None
        return {
            "date": self.date_var.get().strip(),
            "start": self.start_var.get().strip(),
            "end": self.end_var.get().strip(),
            "break": br,
        }

    def add_or_update(self):
        shift = self.read_form()
        if shift is None:
            return
        if self.edit_index is None:
            self.shifts.append(shift)
        else:
            self.shifts[self.edit_index] = shift
        self.shifts.sort(key=lambda s: (s["date"], s["start"]))
        self.clear_form()
        self.refresh()

    def clear_form(self):
        self.edit_index = None
        self.add_btn.config(text="+ Add shift")
        self.date_var.set(date.today().isoformat())
        self.update_preview()

    def start_edit(self, event):
        item = self.tree.identify_row(event.y)
        if not item:
            return
        index = int(item)
        s = self.shifts[index]
        self.edit_index = index
        self.date_var.set(s["date"])
        self.start_var.set(s["start"])
        self.end_var.set(s["end"])
        self.break_var.set(str(s["break"]))
        self.add_btn.config(text="Save changes")

    def delete_shift(self):
        selected = self.tree.selection()
        if not selected:
            return
        if not messagebox.askyesno("Delete", f"Delete {len(selected)} shift(s)?"):
            return
        for index in sorted((int(i) for i in selected), reverse=True):
            del self.shifts[index]
        self.clear_form()
        self.refresh()

    def export_csv(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if path:
            wage.save_csv(path, self.shifts)
            messagebox.showinfo("Saved", f"Saved {len(self.shifts)} shifts")

    def import_csv(self):
        path = filedialog.askopenfilename(filetypes=[("CSV", "*.csv")])
        if not path:
            return
        try:
            self.shifts = wage.load_csv(path)
        except (KeyError, ValueError):
            messagebox.showerror("Error", "This CSV needs columns: date, start, end, break")
            return
        self.shifts.sort(key=lambda s: (s["date"], s["start"]))
        self.month_var.set("All")
        self.refresh()

    def load_data(self):
        path = DATA_FILE if os.path.exists(DATA_FILE) else SAMPLE_FILE
        if os.path.exists(path):
            try:
                self.shifts = wage.load_csv(path)
            except (KeyError, ValueError):
                self.shifts = []

    def save_data(self):
        try:
            wage.save_csv(DATA_FILE, self.shifts)
        except OSError:
            pass

    def visible(self):
        return [(i, s) for i, s in enumerate(self.shifts) if self.month_var.get() == "All" or s["date"].startswith(self.month_var.get())]

    def refresh(self):
        w = self.get_wage()
        night, weekly, overtime = self.options()
        self.month_box["values"] = ["All"] + wage.months(self.shifts)
        if self.month_var.get() not in self.month_box["values"]:
            self.month_var.set("All")

        rows = self.visible()
        self.tree.delete(*self.tree.get_children())
        for n, (i, s) in enumerate(rows):
            r = wage.calc_shift(s, w, night, overtime)
            day = wage.parse_date(s["date"]).strftime("%a")
            tags = ["odd"] if n % 2 else []
            if r["night_hours"] > 0:
                tags.append("night")
            self.tree.insert("", "end", iid=str(i), tags=tags, values=(
                s["date"], day, f"{s['start']} - {s['end']}", f"{s['break']}m",
                f"{r['hours']:.1f}", f"{r['night_hours']:.1f}", f"{r['overtime_hours']:.1f}", f"{round(r['pay']):,}",
            ))

        shifts = [s for _, s in rows]
        t = wage.summary(shifts, w, night, weekly, self.tax_var.get(), overtime)
        extra = t["night_pay"] + t["overtime_pay"] + t["allowance"]
        values = [
            (f"{t['hours']:.1f} h", f"{t['days']} shifts · {t['night_hours']:.1f} h night"),
            (f"₩{t['gross']:,}", f"hourly ₩{w:,}"),
            (f"₩{extra:,}", "night + overtime + weekly"),
            (f"₩{t['net']:,}", f"tax -₩{t['tax']:,}" if t["tax"] else "no tax deducted"),
        ]
        for (label, sub), (value, subtext) in zip(self.card_values, values):
            label.config(text=value)
            sub.config(text=subtext)
        self.detail.config(text=(
            f"Base ₩{t['base']:,}   +   Night ₩{t['night_pay']:,}   +   Overtime ₩{t['overtime_pay']:,}"
            f"   +   Weekly holiday ₩{t['allowance']:,}   =   Gross ₩{t['gross']:,}"
        ))
        self.weeks = wage.weekly_breakdown(shifts, w, night, weekly, overtime)
        self.draw_chart()
        self.update_preview()
        self.save_data()

    def draw_chart(self):
        c = self.canvas
        c.delete("all")
        weeks = getattr(self, "weeks", [])
        width = c.winfo_width()
        height = c.winfo_height()
        if width < 50 or height < 50:
            return
        c.create_text(20, 18, text="Pay per week (incl. weekly holiday pay)", anchor="w", fill=TEXT, font=(FONT, 11, "bold"))
        if not weeks:
            c.create_text(width / 2, height / 2, text="No shifts yet", fill=MUTED, font=(FONT, 12))
            return
        left, right, top, bottom = 60, 20, 60, height - 50
        max_pay = max(w["pay"] for w in weeks) or 1
        for k in range(5):
            y = bottom - (bottom - top) * k / 4
            c.create_line(left, y, width - right, y, fill="#eef0f4")
            c.create_text(left - 8, y, text=f"{max_pay * k / 4 / 1000:.0f}k", anchor="e", fill=MUTED, font=(FONT, 8))
        slot = (width - left - right) / len(weeks)
        bar = min(slot * 0.55, 70)
        for i, w in enumerate(weeks):
            x = left + slot * i + slot / 2
            h = (bottom - top) * w["pay"] / max_pay
            base_h = (bottom - top) * (w["pay"] - w["allowance"]) / max_pay
            c.create_rectangle(x - bar / 2, bottom - base_h, x + bar / 2, bottom, fill=PRIMARY, outline="")
            if w["allowance"]:
                c.create_rectangle(x - bar / 2, bottom - h, x + bar / 2, bottom - base_h, fill="#10b981", outline="")
            c.create_text(x, bottom - h - 10, text=f"₩{w['pay']:,}", fill=TEXT, font=(FONT, 9, "bold"))
            c.create_text(x, bottom + 14, text=f"{w['week']}~", fill=TEXT, font=(FONT, 9))
            c.create_text(x, bottom + 30, text=f"{w['hours']:.1f} h", fill=MUTED, font=(FONT, 8))
        lx = width - 260
        c.create_rectangle(lx, 12, lx + 12, 24, fill=PRIMARY, outline="")
        c.create_text(lx + 18, 18, text="Work pay", anchor="w", fill=MUTED, font=(FONT, 9))
        c.create_rectangle(lx + 100, 12, lx + 112, 24, fill="#10b981", outline="")
        c.create_text(lx + 118, 18, text="Weekly holiday pay", anchor="w", fill=MUTED, font=(FONT, 9))


if __name__ == "__main__":
    root = tk.Tk()
    WageApp(root)
    root.mainloop()
