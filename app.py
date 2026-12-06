import tkinter as tk
from datetime import date
from tkinter import ttk, messagebox, filedialog

import wage


class WageApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Part-time Wage Calculator")
        self.root.geometry("760x560")
        self.shifts = []

        top = ttk.LabelFrame(root, text="Settings")
        top.pack(fill="x", padx=10, pady=5)
        ttk.Label(top, text="Hourly wage (KRW)").grid(row=0, column=0, padx=5, pady=5)
        self.wage_var = tk.StringVar(value=str(wage.MIN_WAGE_2026))
        ttk.Entry(top, textvariable=self.wage_var, width=10).grid(row=0, column=1)
        self.night_var = tk.BooleanVar(value=True)
        self.weekly_var = tk.BooleanVar(value=True)
        self.tax_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(top, text="Night bonus +50% (22:00-06:00)", variable=self.night_var, command=self.refresh).grid(row=0, column=2, padx=5)
        ttk.Checkbutton(top, text="Weekly holiday pay (15h+)", variable=self.weekly_var, command=self.refresh).grid(row=0, column=3, padx=5)
        ttk.Checkbutton(top, text="3.3% tax", variable=self.tax_var, command=self.refresh).grid(row=0, column=4, padx=5)

        form = ttk.LabelFrame(root, text="Add shift")
        form.pack(fill="x", padx=10, pady=5)
        self.date_var = tk.StringVar(value=date.today().isoformat())
        self.start_var = tk.StringVar(value="17:00")
        self.end_var = tk.StringVar(value="23:00")
        self.break_var = tk.StringVar(value="0")
        labels = [("Date (YYYY-MM-DD)", self.date_var, 12), ("Start", self.start_var, 7), ("End", self.end_var, 7), ("Break (min)", self.break_var, 5)]
        for i, (text, var, w) in enumerate(labels):
            ttk.Label(form, text=text).grid(row=0, column=i * 2, padx=5, pady=5)
            ttk.Entry(form, textvariable=var, width=w).grid(row=0, column=i * 2 + 1)
        ttk.Button(form, text="Add", command=self.add_shift).grid(row=0, column=8, padx=5)

        columns = ("date", "start", "end", "break", "hours", "night", "pay")
        self.tree = ttk.Treeview(root, columns=columns, show="headings", height=12)
        heads = ["Date", "Start", "End", "Break", "Hours", "Night h", "Pay (KRW)"]
        for c, h in zip(columns, heads):
            self.tree.heading(c, text=h)
            self.tree.column(c, width=100, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=10, pady=5)

        buttons = ttk.Frame(root)
        buttons.pack(fill="x", padx=10)
        ttk.Button(buttons, text="Delete selected", command=self.delete_shift).pack(side="left")
        ttk.Button(buttons, text="Save CSV", command=self.save).pack(side="left", padx=5)
        ttk.Button(buttons, text="Load CSV", command=self.load).pack(side="left")
        ttk.Button(buttons, text="Recalculate", command=self.refresh).pack(side="right")

        self.result = tk.StringVar()
        ttk.Label(root, textvariable=self.result, font=("Arial", 12), justify="left").pack(anchor="w", padx=10, pady=10)
        self.refresh()

    def get_wage(self):
        try:
            return int(self.wage_var.get())
        except ValueError:
            messagebox.showerror("Error", "Hourly wage must be a number")
            return wage.MIN_WAGE_2026

    def add_shift(self):
        try:
            wage.parse_date(self.date_var.get())
            wage.parse_time(self.start_var.get())
            wage.parse_time(self.end_var.get())
            br = int(self.break_var.get())
        except ValueError:
            messagebox.showerror("Error", "Check the date (YYYY-MM-DD), time (HH:MM) and break (number)")
            return
        self.shifts.append({
            "date": self.date_var.get().strip(),
            "start": self.start_var.get().strip(),
            "end": self.end_var.get().strip(),
            "break": br,
        })
        self.shifts.sort(key=lambda s: (s["date"], s["start"]))
        self.refresh()

    def delete_shift(self):
        selected = self.tree.selection()
        if not selected:
            return
        indexes = sorted((self.tree.index(i) for i in selected), reverse=True)
        for i in indexes:
            del self.shifts[i]
        self.refresh()

    def save(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", filetypes=[("CSV", "*.csv")])
        if path:
            wage.save_csv(path, self.shifts)

    def load(self):
        path = filedialog.askopenfilename(filetypes=[("CSV", "*.csv")])
        if path:
            self.shifts = wage.load_csv(path)
            self.refresh()

    def refresh(self):
        w = self.get_wage()
        self.tree.delete(*self.tree.get_children())
        for s in self.shifts:
            r = wage.calc_shift(s, w, self.night_var.get())
            self.tree.insert("", "end", values=(
                s["date"], s["start"], s["end"], s["break"],
                f"{r['hours']:.2f}", f"{r['night_hours']:.2f}", f"{round(r['pay']):,}",
            ))
        t = wage.summary(self.shifts, w, self.night_var.get(), self.weekly_var.get(), self.tax_var.get())
        self.result.set(
            f"Total hours: {t['hours']:.2f}h  (night {t['night_hours']:.2f}h)\n"
            f"Base pay: {t['base']:,} KRW   Night bonus: {t['night_pay']:,} KRW   Weekly holiday pay: {t['allowance']:,} KRW\n"
            f"Gross: {t['gross']:,} KRW   Tax: -{t['tax']:,} KRW   Net pay: {t['net']:,} KRW"
        )


if __name__ == "__main__":
    root = tk.Tk()
    WageApp(root)
    root.mainloop()
