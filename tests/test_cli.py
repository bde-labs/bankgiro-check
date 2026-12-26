import subprocess
import sys
import textwrap
import unittest

from bankgiro_check.cli import HELP


class CliTests(unittest.TestCase):
    def run_cli(self, *args, data=b"", module="bankgiro_check"):
        return subprocess.run(
            [sys.executable, "-B", "-m", module, *args],
            input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False,
        )

    def assert_result(self, args, data, code, stdout=b"", stderr=b""):
        result = self.run_cli(*args, data=data)
        self.assertEqual((result.returncode, result.stdout, result.stderr),
                         (code, stdout, stderr))

    def test_zero_arguments_is_usage(self):
        self.assert_usage()

    def test_extra_argument_is_usage(self):
        self.assert_usage("one", "two")

    def test_unknown_flag_is_usage(self):
        self.assert_usage("--unknown")

    def test_flag_shaped_path_is_usage(self):
        self.assert_usage("-file")

    def test_help_with_a_path_is_usage(self):
        self.assert_usage("--help", "file")

    def test_short_help_exits_0(self):
        self.assert_result(("-h",), b"", 0, HELP.encode())

    def test_long_help_exits_0(self):
        self.assert_result(("--help",), b"", 0, HELP.encode())

    def test_help_matches_at_columns_40_80_and_120(self):
        expected = ("usage: bankgiro-check <path> Check one saved Bankgiro number from a file. "
                    "Seven or eight digits, last digit modulus 10 from the right. One hyphen is "
                    "allowed after the third digit of a 7-digit number or after the fourth digit "
                    "of an 8-digit number. Exit 0 prints the digits. Exit 1 prints an error code. "
                    "Exit 2 is usage.")
        output = self.run_cli("--help").stdout.decode()
        for width in (40, 80, 120):
            self.assertEqual(" ".join(textwrap.fill(output, width).split()), expected)
        self.assertEqual(len(output.encode()), 320)

    def test_usage_does_not_echo_a_newline_argument(self):
        self.assert_usage("-bad\nargument")

    def assert_usage(self, *args):
        self.assert_result(args, b"", 2, stderr=b"usage: bankgiro-check <path>\n")

    def test_stdin_dash_reads_the_number(self):
        self.assert_pass(b"9912346", b"9912346")

    def test_missing_path_is_unreadable(self):
        self.assert_result(("missing-file",), b"", 1, stderr=b"error unreadable\n")

    def test_directory_is_unreadable(self):
        self.assert_result(("samples/",), b"", 1, stderr=b"error unreadable\n")

    def assert_failure(self, data, error):
        self.assert_result(("-",), data, 1, stderr=("error " + error + "\n").encode())

    def assert_pass(self, data, digits):
        self.assert_result(("-",), data, 0, b"bankgiro-check " + digits + b"\n")

    def test_success_writes_no_stderr(self):
        self.assert_pass(b"9912346\n", b"9912346")

    def test_failure_writes_no_stdout(self):
        self.assert_failure(b"9912345", "bad-check")

    def test_module_cli_entrypoint(self):
        result = self.run_cli("-", data=b"9912346", module="bankgiro_check.cli")
        self.assertEqual((result.returncode, result.stdout, result.stderr),
                         (0, b"bankgiro-check 9912346\n", b""))

    def test_package_entrypoint(self):
        self.assert_pass(b"9912346", b"9912346")

    def test_sample_clean(self):
        self.assert_result(("samples/clean.txt",), b"", 0, b"bankgiro-check 9912346\n")

    def test_sample_failing(self):
        self.assert_result(("samples/failing.txt",), b"", 1, stderr=b"error bad-check\n")


FAILURES = {
    "sixty_five_bytes_is_too_large": (b"1" * 65, "too-large"),
    "too_large_wins_over_a_bad_character": (b"1" * 64 + b" ", "too-large"),
    "too_large_wins_over_a_trailing_line_feed": (b"1" * 64 + b"\n", "too-large"),
    "sixty_four_digits_is_bad_length": (b"1" * 64, "bad-length"),
    "space_is_bad_char": (b" ", "bad-char"),
    "letter_is_bad_char": (b"991234a", "bad-char"),
    "non_ascii_digit_is_bad_char": ("９912346".encode(), "bad-char"),
    "carriage_return_is_bad_char": (b"9912346\r\n", "bad-char"),
    "two_trailing_line_feeds_is_bad_char": (b"9912346\n\n", "bad-char"),
    "empty_file_is_bad_length": (b"", "bad-length"),
    "only_a_line_feed_is_bad_length": (b"\n", "bad-length"),
    "six_digits_is_bad_length": (b"991234", "bad-length"),
    "nine_digits_is_bad_length": (b"991234600", "bad-length"),
    "five_digits_and_a_hyphen_is_bad_length": (b"12-345", "bad-length"),
    "lone_hyphen_is_bad_length": (b"-", "bad-length"),
    "hyphen_after_the_second_digit_is_bad_hyphen": (b"99-12346", "bad-hyphen"),
    "hyphen_after_the_fourth_of_seven_is_bad_hyphen": (b"9912-346", "bad-hyphen"),
    "hyphen_after_the_third_of_eight_is_bad_hyphen": (b"555-55551", "bad-hyphen"),
    "two_hyphens_is_bad_hyphen": (b"--", "bad-hyphen"),
    "bad_hyphen_wins_over_a_bad_digit": (b"9912-345", "bad-hyphen"),
    "seven_bad_check": (b"9912345", "bad-check"),
    "eight_bad_check": (b"55555550", "bad-check"),
    "multiple_of_ten_wrong_digit": (b"1000091", "bad-check"),
}
PASSES = {
    "sheet_seven_plain": (b"9912346", b"9912346"),
    "sheet_seven_hyphen": (b"991-2346", b"9912346"),
    "sheet_eight_plain": (b"55555551", b"55555551"),
    "sheet_eight_hyphen": (b"5555-5551", b"55555551"),
    "multiple_of_ten_is_digit_zero": (b"1000090", b"1000090"),
    "seven_zeros_pass": (b"0000000", b"0000000"),
    "eight_zeros_pass": (b"00000000", b"00000000"),
    "remainder_one_is_digit_nine": (b"0000059", b"0000059"),
}


def failure_test(data, error):
    def test(self):
        self.assert_failure(data, error)
    return test


def pass_test(data, digits):
    def test(self):
        self.assert_pass(data, digits)
    return test


for name, (data, error) in FAILURES.items():
    setattr(CliTests, "test_" + name, failure_test(data, error))
for name, (data, digits) in PASSES.items():
    setattr(CliTests, "test_" + name, pass_test(data, digits))
