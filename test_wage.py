import unittest

import wage


class WageTest(unittest.TestCase):
    def test_day_shift(self):
        self.assertEqual(wage.work_minutes("09:00", "13:00"), (240, 0))

    def test_night_shift(self):
        self.assertEqual(wage.work_minutes("20:00", "02:00"), (360, 240))

    def test_break(self):
        self.assertEqual(wage.work_minutes("09:00", "18:00", 60), (480, 0))

    def test_night_pay(self):
        r = wage.calc_shift({"start": "22:00", "end": "23:00", "break": 0}, 10000)
        self.assertEqual(r["pay"], 15000)

    def test_weekly_allowance(self):
        shifts = [{"date": f"2026-12-0{d}", "start": "09:00", "end": "13:00", "break": 0} for d in range(1, 6)]
        self.assertEqual(wage.weekly_allowance(shifts, 10000), 40000)

    def test_no_allowance_under_15h(self):
        shifts = [{"date": "2026-12-01", "start": "09:00", "end": "19:00", "break": 0}]
        self.assertEqual(wage.weekly_allowance(shifts, 10000), 0)

    def test_overtime(self):
        r = wage.calc_shift({"start": "09:00", "end": "19:00", "break": 0}, 10000, False, True)
        self.assertEqual(r["overtime_hours"], 2)
        self.assertEqual(r["pay"], 110000)

    def test_weekly_breakdown(self):
        shifts = [{"date": f"2026-12-0{d}", "start": "09:00", "end": "13:00", "break": 0} for d in range(1, 6)]
        weeks = wage.weekly_breakdown(shifts, 10000)
        self.assertEqual(len(weeks), 1)
        self.assertEqual(weeks[0]["pay"], 240000)

    def test_filter_month(self):
        shifts = [{"date": "2026-11-30"}, {"date": "2026-12-01"}]
        self.assertEqual(len(wage.filter_month(shifts, "2026-12")), 1)
        self.assertEqual(wage.months(shifts), ["2026-11", "2026-12"])


if __name__ == "__main__":
    unittest.main()
