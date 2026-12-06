import csv
from datetime import datetime, timedelta

MIN_WAGE_2026 = 10320
NIGHT_START = 22
NIGHT_END = 6
DAILY_LIMIT_MIN = 8 * 60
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


def calc_shift(shift, wage, night_bonus=True, overtime_bonus=False):
    work, night = work_minutes(shift["start"], shift["end"], shift.get("break", 0))
    overtime = max(work - DAILY_LIMIT_MIN, 0)
    base = work / 60 * wage
    night_pay = night / 60 * wage * 0.5 if night_bonus else 0
    overtime_pay = overtime / 60 * wage * 0.5 if overtime_bonus else 0
    return {
        "hours": work / 60,
        "night_hours": night / 60,
        "overtime_hours": overtime / 60,
        "base": base,
        "night_pay": night_pay,
        "overtime_pay": overtime_pay,
        "pay": base + night_pay + overtime_pay,
    }


def week_key(date_text):
    d = parse_date(date_text)
    return d - timedelta(days=d.weekday())


def weekly_hours(shifts):
    weeks = {}
    for s in shifts:
        key = week_key(s["date"])
        work, _ = work_minutes(s["start"], s["end"], s.get("break", 0))
        weeks[key] = weeks.get(key, 0) + work / 60
    return weeks


def allowance_for(hours, wage):
    if hours < 15:
        return 0
    return min(hours, 40) / 40 * 8 * wage


def weekly_allowance(shifts, wage):
    return sum(allowance_for(h, wage) for h in weekly_hours(shifts).values())


def weekly_breakdown(shifts, wage, night_bonus=True, weekly_bonus=True, overtime_bonus=False):
    weeks = {}
    for s in shifts:
        key = week_key(s["date"])
        r = calc_shift(s, wage, night_bonus, overtime_bonus)
        w = weeks.setdefault(key, {"hours": 0, "pay": 0})
        w["hours"] += r["hours"]
        w["pay"] += r["pay"]
    result = []
    for key in sorted(weeks):
        w = weeks[key]
        allowance = allowance_for(w["hours"], wage) if weekly_bonus else 0
        result.append({
            "week": key.strftime("%m/%d"),
            "hours": w["hours"],
            "allowance": round(allowance),
            "pay": round(w["pay"] + allowance),
        })
    return result


def months(shifts):
    return sorted({s["date"][:7] for s in shifts})


def filter_month(shifts, month):
    if not month or month == "All":
        return list(shifts)
    return [s for s in shifts if s["date"].startswith(month)]


def summary(shifts, wage, night_bonus=True, weekly_bonus=True, tax=False, overtime_bonus=False):
    totals = {"hours": 0, "night_hours": 0, "overtime_hours": 0, "base": 0, "night_pay": 0, "overtime_pay": 0}
    for s in shifts:
        r = calc_shift(s, wage, night_bonus, overtime_bonus)
        for k in totals:
            totals[k] += r[k]
    allowance = weekly_allowance(shifts, wage) if weekly_bonus else 0
    gross = totals["base"] + totals["night_pay"] + totals["overtime_pay"] + allowance
    tax_amount = gross * 0.033 if tax else 0
    return {
        "days": len(shifts),
        "hours": totals["hours"],
        "night_hours": totals["night_hours"],
        "overtime_hours": totals["overtime_hours"],
        "base": round(totals["base"]),
        "night_pay": round(totals["night_pay"]),
        "overtime_pay": round(totals["overtime_pay"]),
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
    with open(path, newline="", encoding="utf-8-sig") as f:
        for row in csv.DictReader(f):
            row["break"] = int(row.get("break") or 0)
            shifts.append({k: row[k] for k in FIELDS})
    return shifts
