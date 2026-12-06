import csv
from datetime import datetime, timedelta

MIN_WAGE_2026 = 10320
NIGHT_START = 22
NIGHT_END = 6
FIELDS = ["date", "start", "end", "break"]


def parse_time(text):
    return datetime.strptime(text.strip(), "%H:%M")


def parse_date(text):
    return datetime.strptime(text.strip(), "%Y-%m-%d").date()


def work_minutes(start, end, break_min=0):
    s = parse_time(start)
    e = parse_time(end)
    if e <= s:
        e += timedelta(days=1)
    total = 0
    night = 0
    t = s
    while t < e:
        total += 1
        if t.hour >= NIGHT_START or t.hour < NIGHT_END:
            night += 1
        t += timedelta(minutes=1)
    work = max(total - int(break_min), 0)
    night = min(night, work)
    return work, night


def calc_shift(shift, wage, night_bonus=True):
    work, night = work_minutes(shift["start"], shift["end"], shift.get("break", 0))
    base = work / 60 * wage
    night_pay = night / 60 * wage * 0.5 if night_bonus else 0
    return {
        "hours": work / 60,
        "night_hours": night / 60,
        "base": base,
        "night_pay": night_pay,
        "pay": base + night_pay,
    }


def weekly_hours(shifts):
    weeks = {}
    for s in shifts:
        year, week, _ = parse_date(s["date"]).isocalendar()
        work, _ = work_minutes(s["start"], s["end"], s.get("break", 0))
        weeks[(year, week)] = weeks.get((year, week), 0) + work / 60
    return weeks


def weekly_allowance(shifts, wage):
    total = 0
    for hours in weekly_hours(shifts).values():
        if hours >= 15:
            total += min(hours, 40) / 40 * 8 * wage
    return total


def summary(shifts, wage, night_bonus=True, weekly_bonus=True, tax=False):
    hours = 0
    night_hours = 0
    base = 0
    night_pay = 0
    for s in shifts:
        r = calc_shift(s, wage, night_bonus)
        hours += r["hours"]
        night_hours += r["night_hours"]
        base += r["base"]
        night_pay += r["night_pay"]
    allowance = weekly_allowance(shifts, wage) if weekly_bonus else 0
    gross = base + night_pay + allowance
    tax_amount = gross * 0.033 if tax else 0
    return {
        "hours": hours,
        "night_hours": night_hours,
        "base": round(base),
        "night_pay": round(night_pay),
        "allowance": round(allowance),
        "gross": round(gross),
        "tax": round(tax_amount),
        "net": round(gross - tax_amount),
    }


def save_csv(path, shifts):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=FIELDS)
        writer.writeheader()
        for s in shifts:
            writer.writerow({k: s.get(k, 0) for k in FIELDS})


def load_csv(path):
    shifts = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            row["break"] = int(row.get("break") or 0)
            shifts.append(row)
    return shifts
