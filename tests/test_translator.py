"""Verify the grammar, expression evaluation, and XML representation."""

import unittest
from xml.etree import ElementTree as ET

from src.translator import ConfigError, translate


class TranslatorTests(unittest.TestCase):
    """Exercise all variant 28 constructs and their nesting."""

    def test_comments_hex_and_strings(self):
        """Ignore both comments and preserve XML-sensitive string content."""
        source = '''*> ignore invalid tokens %%
{- another comment
   with multiple lines -}
key_2: 0XaF
text: [[<&> *> {- -}
кириллица]]
'''
        root = ET.fromstring(translate(source))
        self.assertEqual(
            root.findtext("constant[@name='key_2']/number"), "175"
        )
        self.assertEqual(
            root.findtext("constant[@name='text']/string"),
            "<&> *> {- -}\nкириллица",
        )

    def test_nested_and_empty_arrays(self):
        """Preserve value types, order, and array boundaries."""
        root = ET.fromstring(translate("'( 0xA '( [[x]] '( ) ) [[ ]] )"))
        array = root.find("array")
        self.assertEqual(
            [item.tag for item in array], ["number", "array", "string"]
        )
        self.assertEqual(array.findtext("number"), "10")
        self.assertEqual(array.findtext("array/string"), "x")
        self.assertEqual(len(array.find("array/array")), 0)
        self.assertEqual(array.findtext("string"), " ")

    def test_postfix_arithmetic_and_nested_expressions(self):
        """Evaluate expressions in arrays and preserve operand order."""
        source = "base: 0xA result: '( @{base 1 + @{0xF 1 +} -} )"
        root = ET.fromstring(translate(source))
        self.assertEqual(
            root.findtext("constant[@name='result']/array/number"), "-5"
        )

    def test_concat_and_array_reference(self):
        """Use concat with strings and resolve an array-valued constant."""
        source = "a: '( @{[[a]] [[b]] concat()} ) b: @{a}"
        root = ET.fromstring(translate(source))
        self.assertEqual(
            root.findtext("constant[@name='b']/array/string"), "ab"
        )

    def test_empty_config(self):
        """Allow empty input and empty strings."""
        self.assertEqual(len(ET.fromstring(translate("*> only comment"))), 0)
        root = ET.fromstring(translate("[[]]"))
        self.assertEqual(root.findtext("string"), "")

    def test_syntax_errors(self):
        """Include a source position for malformed configurations."""
        for source in ("Bad: 0x1", "x: 1", "0x1z", "'( 0x1", "[[unfinished",
                       "{- unfinished", "x: @{0x1 +"):
            with self.subTest(source=source):
                with self.assertRaisesRegex(ConfigError, "строка .*столбец"):
                    translate(source)

    def test_expression_errors(self):
        """Reject undefined names, duplicate names, and invalid operations."""
        cases = {
            "@{missing}": "неизвестная константа",
            "x: 0x1 x: 0x2": "уже объявлена",
            "@{0x1 +}": "два операнда",
            "@{0x1 0x2}": "одно значение",
            "@{[[x]] 0x2 -}": "два числа",
            "@{[[x]] 0x2 concat()}": "две строки",
            "[[\x00]]": "недопустимый",
        }
        for source, message in cases.items():
            with self.subTest(source=source):
                with self.assertRaisesRegex(ConfigError, message):
                    translate(source)
