"""The part of Onshape's language FeatureScript that goggle.fs is written in, turned into Python.

    run(text, library) -> a dictionary with everything that the text defines

`library` holds what the text calls and doesn't define: Onshape's standard functions, here from kernel.py. Lengths come out as plain numbers in mm,
angles in radians and masses in grams, because the units are only numbers that everything is multiplied by. Types are read and not checked: strict.py
does that, whose library says strict = True and then also gets every operator, condition, key and declared type to look at, and each line of the
Python ends with the number of the line that it comes from. What goggle.fs doesn't use isn't here: while, switch, throw, predicates of its own.
"""
import re

TOKEN = re.compile(r"""\s+|//[^\n]*|/\*.*?\*/|(?P<number>\d+\.?\d*(?:[eE][+-]?\d+)?|\.\d+)|(?P<string>"(?:\\.|[^"\\])*")|(?P<name>[A-Za-z_]\w*)
    |(?P<sign>==|!=|<=|>=|&&|\|\||\+=|-=|\*=|/=|~=|[-+*/%^~!<>=?:;,.(){}\[\]])""", re.S | re.X)
BINARY = [["||"], ["&&"], ["==", "!="], ["<", ">", "<=", ">=", "is"], ["~"], ["+", "-"], ["*", "/", "%"]]         # from the loosest to the tightest
PYTHON = {"||": "or", "&&": "and", "^": "**"}


class Vector(tuple):
    """An array that Onshape calculates with."""
    def __add__(self, o): return Vector(a + b for a, b in zip(self, o, strict=True))
    def __sub__(self, o): return Vector(a - b for a, b in zip(self, o, strict=True))
    def __mul__(self, k): return Vector(a * k for a in self)
    def __truediv__(self, k): return Vector(a / k for a in self)
    def __neg__(self): return Vector(-a for a in self)
    __rmul__ = __mul__


class Id(tuple):
    """What a feature is called by: a path of names."""
    def __add__(self, name): return Id((*self, name if isinstance(name, str) else words(name)))


def words(x):
    """As Onshape writes a value into a text."""
    return x if isinstance(x, str) else str(int(x)) if isinstance(x, (int, float)) and x == int(x) else str(x)


def member(x, key):
    """x.key and x[key]; undefined, here None, if a map has no such key."""
    return x.get(key) if isinstance(x, (dict, Names)) else x[int(key)]


def changed(x, path, value):
    """The array or map x with another value at the end of a path of keys. A copy, because Onshape never changes a value in two places at once."""
    if not path:
        return value
    x = dict(x) if isinstance(x, dict) else type(x)(x) if isinstance(x, Vector) else list(x)
    if isinstance(x, Vector):
        return Vector(changed(a, path[1:], value) if i == path[0] else a for i, a in enumerate(x))
    x[path[0]] = changed(member(x, path[0]) if len(path) > 1 else None, path[1:], value)
    return x


class Names:
    """An enumeration: Names("EntityType").EDGE is "EntityType.EDGE"."""
    def __init__(self, name): self.name = name
    def get(self, key): return f"{self.name}.{key}"


class Parser:
    def __init__(self, text, strict=False):
        self.at, self.tokens, self.lines, self.known, self.wanted, self.count, self.strict = 0, [], [], [{}], set(), 0, strict
        place, line = 0, 1
        while place < len(text):
            m = TOKEN.match(text, place)
            if not m:
                raise SyntaxError(f"{text[place:place + 40]!r} in line {line}")
            if m.lastgroup:
                self.tokens.append((m.lastgroup, m.group(), line))
            place, line = m.end(), line + m.group().count("\n")
        self.tokens.append(("end", "", 0))

    # ---- one token after the other
    def see(self, *what):
        return self.tokens[self.at][1] in what and self.tokens[self.at][0] != "string"

    def take(self, what=None):
        kind, word, line = self.tokens[self.at]
        if what is not None and not self.see(what):
            raise SyntaxError(f"line {line}: {word!r} where {what!r} is wanted")
        self.at += 1
        return word

    def got(self, what):
        if self.see(what):
            return self.take()

    def skip(self):
        """Over a pair of brackets with all that is between them."""
        depth = 0
        while True:
            word = self.take()
            depth += word in ("{", "(", "[")
            depth -= word in ("}", ")", "]")
            if not depth:
                return

    # ---- names: each gets one of its own in Python, so that a block may use a word again that means something else around it
    def fresh(self, word):
        self.count += 1
        return f"{word}_{self.count}"

    def name(self, word):
        if word in self.known[-1]:
            raise SyntaxError(f"line {self.tokens[self.at - 1][2]}: {word} is defined already")
        self.known[-1][word] = self.fresh(word)
        return self.known[-1][word]

    def find(self, word):
        for names in reversed(self.known):
            if word in names:
                return names[word]
        self.wanted.add(word)
        return f"_{word}"

    def put(self, depth, line):
        self.lines.append("    " * depth + line + (f"  # {self.tokens[self.at - 1][2]}" if self.strict else ""))

    def sure(self, x):
        """What has to be true or false."""
        return f"_sure({x})" if self.strict else x

    # ---- values
    def value(self, depth):
        x = self.binary(depth, 0)
        if self.got("?"):
            a = self.value(depth)
            self.take(":")
            return f"({a} if {self.sure(x)} else {self.value(depth)})"
        return x

    def binary(self, depth, level):
        if level == len(BINARY):
            return self.unary(depth)
        x = self.binary(depth, level + 1)
        while self.see(*BINARY[level]):
            sign = self.take()
            if sign == "is":
                kind = self.take()
                x = f'_isa({x}, "{kind}")' if self.strict else "True"
                continue
            y = self.binary(depth, level + 1)
            if sign in ("&&", "||"):
                x, y = self.sure(x), self.sure(y)
            elif self.strict and sign != "~":
                x = f'_do({x}, "{sign}", {y})'
                continue
            x = f"_words({x}) + _words({y})" if sign == "~" else f"{x} {PYTHON.get(sign, sign)} {y}"
            x = f"({x})"
        return x

    def unary(self, depth):
        if self.got("-"):
            return f'_do(0, "-1", {self.unary(depth)})' if self.strict else f"(-{self.unary(depth)})"
        if self.got("!"):
            return f"(not {self.sure(self.unary(depth))})"
        x = self.primary(depth)
        if self.got("^"):
            y = self.unary(depth)
            return f'_do({x}, "^", {y})' if self.strict else f"({x} ** {y})"
        return x

    def primary(self, depth):
        kind, word, line = self.tokens[self.at]
        self.at += 1
        if kind in ("number", "string"):
            x = word
        elif word in ("true", "false", "undefined"):
            x = {"true": "True", "false": "False", "undefined": "None"}[word]
        elif word == "function":
            x = self.function(depth, self.fresh("function"))
        elif kind == "name":
            x = self.find(word)
        elif word == "(":
            x = f"({self.value(depth)})"
            self.take(")")
        elif word == "[":
            x = f"[{', '.join(self.values(depth, ']'))}]"
        elif word == "{":
            pairs = []
            while not self.got("}"):
                bare = self.tokens[self.at][0] == "name" and self.tokens[self.at + 1][1] == ":"
                key = f'"{self.take()}"' if bare else self.value(depth)
                self.take(":")
                pairs.append(f"{key}: {self.value(depth)}")
                if not self.see("}"):
                    self.take(",")
            x = f"{{{', '.join(pairs)}}}"
        else:
            raise SyntaxError(f"line {line}: {word!r} isn't a value")
        while True:
            if self.got("("):
                x = f"{x}({', '.join(self.values(depth, ')'))})"
            elif self.got("["):
                x = f"_member({x}, {self.value(depth)})"
                self.take("]")
            elif self.got("."):
                x = f'_member({x}, "{self.take()}")'
            else:
                return x

    def values(self, depth, end):
        out = []
        while not self.got(end):
            out.append(self.value(depth))
            if not self.see(end):
                self.take(",")
        return out

    def function(self, depth, name):
        """After the word function: writes it down before the line that it stands in, and gives its name."""
        self.take("(")
        self.known.append({})
        names, kinds, back = [], [], None
        while not self.got(")"):
            names.append(self.name(self.take()))
            kinds.append(self.take() if self.got("is") else None)
            self.got(",")
        if self.got("returns"):
            back = self.take()
        if self.got("precondition"):
            self.skip()
        if self.strict:
            self.put(depth, f'@_typed("{name}", {kinds}, "{back or ""}")')
        self.put(depth, f"def {name}({', '.join(names)}):")
        self.block(depth + 1)
        self.known.pop()
        return name

    # ---- statements
    def block(self, depth):
        """One statement, or several between brackets."""
        start = len(self.lines)
        self.known.append({})
        if self.got("{"):
            while not self.got("}"):
                self.statement(depth)
        else:
            self.statement(depth)
        self.known.pop()
        if len(self.lines) == start:
            self.put(depth, "pass")

    def statement(self, depth):
        word, line = self.tokens[self.at][1:]
        if word == "{":
            return self.block(depth)
        if word in ("const", "var"):
            self.simple(depth)
            self.take(";")
        elif self.got("if"):
            self.take("(")
            self.put(depth, f"if {self.sure(self.value(depth))}:")
            self.take(")")
            self.block(depth + 1)
            if self.got("else"):
                self.put(depth, "else:")
                self.block(depth + 1)
        elif self.got("for"):
            self.loop(depth)
        elif self.got("try"):
            self.got("silent")
            self.put(depth, "try:")
            self.block(depth + 1)
            self.put(depth, "except _Failed:")
            self.put(depth + 1, "pass")
        elif self.got("return"):
            x = None if self.see(";") else self.value(depth)
            self.put(depth, f"return {x}")
            self.take(";")
        elif word in ("continue", "break"):
            self.put(depth, self.take())
            self.take(";")
        else:
            self.simple(depth)
            self.take(";")

    def simple(self, depth):
        """A declaration, an assignment, or a call."""
        if self.see("const", "var"):
            self.take()
            word = self.take()
            if self.got("is"):
                self.take()
            x = self.value(depth) if self.got("=") else "None"
            return self.put(depth, f"{self.name(word)} = {x}")
        start, word = self.at, self.take()
        path = []
        while self.see("["):                        # perhaps a[i][j] = x
            self.take()
            path.append(self.value(depth))
            self.take("]")
        if self.see("=", "+=", "-=", "*=", "/="):
            sign, name = self.take(), self.find(word)
            x = self.value(depth)
            old = name
            for key in path:
                old = f"_member({old}, {key})"
            x = x if sign == "=" else f'_do({old}, "{sign[0]}", {x})' if self.strict else f"{old} {sign[0]} {x}"
            return self.put(depth, f"{name} = _changed({name}, [{', '.join(path)}], {x})" if path else f"{name} = {x}")
        self.at = start
        self.put(depth, self.value(depth))

    def loop(self, depth):
        self.take("(")
        self.known.append({})
        if self.see("var") and self.tokens[self.at + 2][1] == "in":
            self.take()
            word = self.take()
            self.take()
            x = self.value(depth)
            self.take(")")
            self.put(depth, f"for {self.name(word)} in {x}:")
            self.block(depth + 1)
        else:
            self.simple(depth)
            self.take(";")
            end = self.value(depth)
            self.take(";")
            here = len(self.lines)
            self.simple(depth + 2)                  # what comes after each turn stands before the next one here, so that a "continue" can't miss it
            step = self.lines[here:]
            del self.lines[here:]
            self.take(")")
            first = self.fresh("first")
            self.put(depth, f"{first} = True")
            self.put(depth, "while True:")
            self.put(depth + 1, f"if not {first}:")
            self.lines += step
            self.put(depth + 1, f"{first} = False")
            self.put(depth + 1, f"if not {self.sure(end)}:")
            self.put(depth + 2, "break")
            self.block(depth + 1)
        self.known.pop()

    # ---- the whole text
    def everything(self):
        start = self.at
        while not self.see(""):                     # first the names of all that it defines, because a function may use one further down
            word = self.take()
            if word in ("const", "function", "enum"):
                _, name, line = self.tokens[self.at]
                if name in self.known[0]:
                    raise SyntaxError(f"line {line}: {name} is defined already")
                self.known[0][name] = name
                while not self.see(";", "{", "("):
                    self.take()
                if word == "const":
                    while not self.see(";"):
                        self.skip() if self.see("(", "[", "{") else self.take()
                else:
                    while not self.see("{"):
                        self.skip() if self.see("(") else self.take()
                    self.skip()
                    if self.see("{"):               # it was a precondition
                        self.skip()
            elif word in ("annotation", "import"):
                self.skip()
        self.at, later = start, []
        while not self.see(""):
            word = self.take()
            if word in ("annotation", "import"):
                self.skip()
            elif word == "enum":
                name = self.take()
                self.skip()
                self.put(0, f'{name} = _Names("{name}")')
            elif word == "function":
                self.function(0, self.take())
            elif word == "const":
                name, here = self.take(), len(self.lines)
                self.take("=")
                x = self.value(0)
                later += self.lines[here:] + [f"{name} = {x}"]
                del self.lines[here:]
        return "\n".join(self.lines + later) + "\n"


def run(text, library):
    parser = Parser(text, getattr(library, "strict", False))
    code = parser.everything()
    space = {"_words": words, "_member": member, "_changed": changed, "_Names": Names, "_Failed": library.Failed}
    if parser.strict:
        space |= {f"_{w}": getattr(library, w) for w in ("words", "member", "changed", "sure", "isa", "do", "typed")}
    missing = [w for w in sorted(parser.wanted) if not hasattr(library, w)]
    if missing:
        raise NameError("not here: " + ", ".join(missing))
    space |= {f"_{w}": getattr(library, w) for w in parser.wanted}
    exec(compile(code, "goggle.fs in Python", "exec"), space)
    space["code"] = code
    return space
