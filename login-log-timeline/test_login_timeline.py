import unittest
from login_timeline import flag, parse


def line(time, result, ip="203.0.113.7", user="root"):
    return f"Dec 01 {time} server sshd[1]: {result} password for {user} from {ip} port 1 ssh2"


class LoginTests(unittest.TestCase):
    def test_guessing_then_login_gives_two_alerts(self):
        lines = [line(f"09:00:0{i}", "Failed") for i in range(5)]
        lines.append(line("09:00:30", "Accepted"))
        alerts = flag(parse(lines, 2026))
        self.assertEqual(len(alerts), 2)
        self.assertIn("accepted after", alerts[1]["note"])

    def test_slow_failures_are_not_flagged(self):
        lines = [line(f"1{i}:00:00", "Failed") for i in range(5)]
        self.assertEqual(flag(parse(lines, 2026)), [])

    def test_one_mistyped_password_is_not_flagged(self):
        lines = [line("09:00:00", "Failed"), line("09:00:05", "Accepted")]
        self.assertEqual(flag(parse(lines, 2026)), [])

    def test_invalid_user_and_unrelated_lines(self):
        lines = ["Dec 01 09:00:00 server cron[1]: job",
                 line("09:00:01", "Failed", user="invalid user admin")]
        events = parse(lines, 2026)
        self.assertEqual([event["user"] for event in events], ["admin"])


if __name__ == "__main__":
    unittest.main()
