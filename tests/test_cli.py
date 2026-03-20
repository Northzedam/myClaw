import unittest

from openclaw_ollama.cli import indent_block, truncate_text


class CliHelpersTest(unittest.TestCase):
    def test_truncate_text_returns_original_for_short_input(self) -> None:
        self.assertEqual(truncate_text("hello", limit=10), "hello")

    def test_truncate_text_shortens_long_input(self) -> None:
        output = truncate_text("abcdefghij", limit=5)
        self.assertTrue(output.startswith("abcde"))
        self.assertTrue(output.endswith("...[truncated]"))

    def test_indent_block_prefixes_lines(self) -> None:
        self.assertEqual(indent_block("a\nb"), "  a\n  b")


if __name__ == "__main__":
    unittest.main()
