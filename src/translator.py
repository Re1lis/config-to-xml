"""Parse variant 28 configurations and serialize their values to XML."""

import re
from pathlib import Path
from xml.etree import ElementTree as ET

from lark import Lark, Transformer, v_args
from lark.exceptions import UnexpectedInput, VisitError


GRAMMAR = Path(__file__).with_name("config.lark")
PARSER = Lark.open(GRAMMAR, parser="lalr", propagate_positions=True)
INVALID_XML = re.compile(
    r"[^\t\n\r\x20-\ud7ff\ue000-\ufffd\U00010000-\U0010ffff]"
)
BINARY_ARITY = 2
RESULT_COUNT = 1


class ConfigError(ValueError):
    """Report a configuration that cannot be translated."""


def apply_operator(operator, stack):
    """Pop two postfix operands and push the result."""
    if len(stack) < BINARY_ARITY:
        raise ConfigError(f"для {operator} нужны два операнда")
    right = stack.pop()
    left = stack.pop()
    if operator == "concat()":
        if not isinstance(left, str) or not isinstance(right, str):
            raise ConfigError("для concat() нужны две строки")
        stack.append(left + right)
        return
    if not isinstance(left, int) or not isinstance(right, int):
        raise ConfigError(f"для {operator} нужны два числа")
    stack.append(left + right if operator == "+" else left - right)


@v_args(inline=True)
class ConfigTransformer(Transformer):
    """Evaluate declarations in source order and build the XML tree."""

    def __init__(self):
        """Create an independent constant table for this input."""
        super().__init__()
        self.constants = {}

    def start(self, *entries):
        """Collect declarations and top-level values under one root."""
        root = ET.Element("config")
        for entry in entries:
            if not isinstance(entry, ET.Element):
                entry = value_element(entry)
            root.append(entry)
        return root

    def declaration(self, name, value):
        """Store a constant and emit its XML element."""
        if name in self.constants:
            raise ConfigError(
                f"строка {name.line}, столбец {name.column}: "
                f"константа «{name}» уже объявлена"
            )
        self.constants[name] = value
        element = ET.Element("constant", name=str(name))
        element.append(value_element(value))
        return element

    def number(self, token):
        """Convert a hexadecimal or expression-only decimal literal."""
        base = 0 if token.type == "HEX" else 10
        return int(token, base)

    def string(self, token):
        """Remove delimiters and validate the string for XML 1.0."""
        value = token[2:-2]
        if INVALID_XML.search(value):
            raise ConfigError(
                f"строка {token.line}, столбец {token.column}: "
                "строка содержит символ, недопустимый в XML 1.0"
            )
        return value

    def array(self, *values):
        """Keep array items in their original order."""
        return values

    def reference(self, name):
        """Resolve a previously declared constant."""
        try:
            return self.constants[name]
        except KeyError:
            raise ConfigError(
                f"строка {name.line}, столбец {name.column}: "
                f"неизвестная константа «{name}»"
            ) from None

    def operator(self, token):
        """Keep operators distinct from plain string operands."""
        return token

    @v_args(meta=True, inline=True)
    def expression(self, meta, *operands):
        """Evaluate postfix operands from left to right."""
        stack = []
        try:
            for operand in operands:
                if getattr(operand, "type", None) == "OPERATOR":
                    apply_operator(operand, stack)
                else:
                    stack.append(operand)
            if len(stack) != RESULT_COUNT:
                raise ConfigError("выражение должно вернуть одно значение")
        except ConfigError as error:
            raise ConfigError(
                f"строка {meta.line}, столбец {meta.column}: {error}"
            ) from None
        return stack[0]


def value_element(value):
    """Represent a number, string, or array as an XML element."""
    if isinstance(value, tuple):
        element = ET.Element("array")
        element.extend(value_element(item) for item in value)
        return element
    element = ET.Element("number" if isinstance(value, int) else "string")
    element.text = str(value)
    return element


def translate(source):
    """Return UTF-8 XML or raise ConfigError for invalid input."""
    try:
        tree = PARSER.parse(source)
        root = ConfigTransformer().transform(tree)
    except UnexpectedInput as error:
        context = error.get_context(source).rstrip()
        raise ConfigError(
            f"синтаксическая ошибка, строка {error.line}, "
            f"столбец {error.column}\n{context}"
        ) from None
    except VisitError as error:
        if isinstance(error.orig_exc, ValueError):
            raise ConfigError(str(error.orig_exc)) from None
        raise
    ET.indent(root, space="  ")
    xml = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    return xml.replace(b"\r", b"&#13;") + b"\n"
