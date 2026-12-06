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


if __name__ == "__main__":
    unittest.main()
