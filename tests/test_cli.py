"""Tests for the command line interface."""

import io
import unittest
from contextlib import redirect_stdout

from minimization import cli


def run(*arguments):
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        code = cli.main(list(arguments))
    return code, buffer.getvalue()


class CommandTest(unittest.TestCase):
    def test_examples_lists_the_built_in_automata(self):
        code, output = run("examples")
        self.assertEqual(code, 0)
        self.assertIn("ends-with-ab", output)
        self.assertIn("nfa-ambiguous", output)

    def test_demo_shows_the_colouring(self):
        code, output = run("demo")
        self.assertEqual(code, 0)
        self.assertIn("Starting colours", output)
        self.assertIn("Result: 3 states instead of 4", output)

    def test_counterexample_compares_both_algorithms(self):
        code, output = run("counterexample", "3")
        self.assertEqual(code, 0)
        self.assertIn("Algorithm 1", output)
        self.assertIn("Algorithm 2", output)
        self.assertIn("Both answers agree: True", output)

    def test_run_reads_a_file(self):
        code, output = run("run", "examples/ends-with-ab.txt")
        self.assertEqual(code, 0)
        self.assertIn("States:", output)

    def test_signature_prints_the_words(self):
        code, output = run("signature", "examples/even-zeros.txt")
        self.assertEqual(code, 0)
        self.assertIn("smallest word it accepts", output)

    def test_no_command_prints_the_help(self):
        code, _output = run()
        self.assertEqual(code, 0)

    def test_an_unknown_command_is_rejected(self):
        code, _output = run("nonsense")
        self.assertEqual(code, 1)


if __name__ == "__main__":
    unittest.main()
