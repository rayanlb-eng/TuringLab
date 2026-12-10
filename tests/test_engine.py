import unittest

from turinglab.engine import INCREMENTER, PALINDROME, Machine, MachineRunner, Transition


class EngineTests(unittest.TestCase):
    def test_transition_writes_moves_right_and_updates_state(self):
        runner = MachineRunner(INCREMENTER, "1")
        result = runner.step()
        self.assertEqual((result["state"], result["head"], result["steps"]), ("scan", 1, 1))
        self.assertEqual(result["transition"], {"from_state": "scan", "read": "1", "write": "1",
                                                  "move": "R", "to_state": "scan", "from_head": 0})

    def test_reset_restores_initial_tape_state_and_head(self):
        runner = MachineRunner(INCREMENTER, "101")
        runner.step()
        runner.reset()
        self.assertEqual((runner.state, runner.head, runner.steps, runner.read()), ("scan", 0, 0, "1"))

    def test_incrementer_demo(self):
        examples = {"0": "1", "1": "10", "101": "110", "111": "1000"}
        for source, expected in examples.items():
            with self.subTest(source=source):
                runner = MachineRunner(INCREMENTER, source)
                result = runner.run()
                self.assertEqual(result["status"], "accepted")
                self.assertEqual("".join(runner.tape[i] for i in sorted(runner.tape)).strip("_"), expected)

    def test_incrementer_extends_left_for_all_ones(self):
        runner = MachineRunner(INCREMENTER, "111")
        result = runner.run()
        self.assertEqual(result["status"], "accepted")
        self.assertEqual(runner.tape[-1], "1")

    def test_palindrome_accepts_and_rejects(self):
        self.assertEqual(MachineRunner(PALINDROME, "1001").run()["status"], "accepted")
        self.assertEqual(MachineRunner(PALINDROME, "1010").run()["status"], "rejected")
        self.assertEqual(MachineRunner(PALINDROME, "").run()["status"], "accepted")

    def test_palindrome_matches_reverse_property_for_all_short_inputs(self):
        from itertools import product

        for length in range(7):
            for bits in product("01", repeat=length):
                value = "".join(bits)
                expected = "accepted" if value == value[::-1] else "rejected"
                with self.subTest(value=value):
                    self.assertEqual(MachineRunner(PALINDROME, value).run()["status"], expected)

    def test_left_movement(self):
        machine = Machine("left", "", frozenset(["s", "a"]), "s", frozenset(["a"]), frozenset(),
                          frozenset(["0", "1", "_"]), {("s", "0"): Transition("0", "L", "a")})
        result = MachineRunner(machine, "0").step()
        self.assertEqual(result["head"], -1)
        self.assertEqual(result["status"], "accepted")

    def test_blocked_and_step_limit(self):
        self.assertEqual(MachineRunner(PALINDROME, "0", 1).run()["status"], "limit")
        machine = Machine("blocked", "", frozenset(["s", "accept"]), "s", frozenset(["accept"]), frozenset(),
                          frozenset(["0", "1", "_"]), {})
        self.assertEqual(MachineRunner(machine, "0").run()["status"], "blocked")

    def test_invalid_input_and_limit(self):
        with self.assertRaises(ValueError):
            MachineRunner(INCREMENTER, "102")
        with self.assertRaises(ValueError):
            MachineRunner(INCREMENTER, "1", 0)
        with self.assertRaises(ValueError):
            MachineRunner(INCREMENTER, "0" * 513)

    def test_machine_rejects_invalid_transition_definition(self):
        with self.assertRaises(ValueError):
            Transition("0", "S", "accept")


if __name__ == "__main__":
    unittest.main()
