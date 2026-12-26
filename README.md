[![wakatime](https://wakatime.com/badge/github/AsgerJon/WorkToy.svg)](https://wakatime.com/badge/github/AsgerJon/WorkToy)
[![Tokens](https://img.shields.io/badge/Tokens-24.9B-D97757)](https://claude.com/claude-code)
[![codecov](https://codecov.io/gh/AsgerJon/WorkToy/graph/badge.svg?token=FC0KFZJ7JK)](https://codecov.io/gh/AsgerJon/WorkToy)
[![PyPI version](https://img.shields.io/pypi/v/worktoy)](https://pypi.org/project/worktoy/)
[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](https://opensource.org/licenses/Apache-2.0)

# worktoy v1.3.0-dev16 (development build)

**worktoy** provides utilities for Python development focused on
reducing boilerplate while improving type safety and readability. Each
release is tested thoroughly on each supported Python version from 3.7*
to 3.15.

*Maybe it is time to consider updating if you are still using Python 3.7.

# Table of Contents

- [Installation](#installation)
- [Python Is Easy. Too Easy!](#python-is-easy-too-easy)
    - ['Trust-Me-Bro'-Typing](#trust-me-bro-typing)
    - [The Python Parsing Situation Is Crazy](#the-python-parsing-situation-is-crazy)
    - ["Show Don't Tell" Is for Stories, not for Code!](#show-dont-tell-is-for-stories-not-for-code)
    - [Abstract Classes That Check the Homework](#abstract-classes-that-check-the-homework)
    - [Static Discipline](#static-discipline)
- [Contributing](#contributing)
- [License](#license)

# Installation

Install with pip:

```bash
pip install worktoy
```

# Python Is Easy. Too Easy!

What enables effortless prototyping does not guarantee the scalable
structure serious applications demand.

Introducing worktoy.

A structural layer for Python that adds deliberate constraints without
sacrificing ergonomics. It brings the architectural discipline of
statically typed languages to dynamic Python.

Build the GUI. Build the logic. Build the architecture.
All in Python.

## 'Trust-Me-Bro'-Typing

```python
class Point:
  def __init__(self, x: float = 0.0, y: float = 0.0) -> None:
    self.x = x
    self.y = y
```

The above code is perfectly valid Python, it even includes types. Or does
it? Those `float` annotations are not there at runtime. Basically, it is
'trust-me-bro'-typing. `Point('breh', None)` will happily create a `Point`
object.

Instead:

```python
from worktoy.desc import AttriBox


class Point:
  x = AttriBox[float](0.0)
  y = AttriBox[float](0.0)

  def __init__(self, x: float = 0.0, y: float = 0.0) -> None:
    self.x = x
    self.y = y
```

When `AttriBox` says `float` it enforces `float` at runtime.
Attributes are declared explicitly at the class level. Despite this,
flexibility remains, for example:

```python
point = Point(69, 420)  # int, int
point.x == 69.0
point.y == 420.0
```

When types do not match, `AttriBox` converts what converts without loss,
as an `int` to a `float`, and refuses the rest: `Point(69, '420')` raises
`TypeException`, since no string is ever parsed. Same ergonomics. Stronger
guarantees.

Note that `Point` above is a plain class: both `AttriBox` and `Field`
are ordinary descriptors and work on any class. The `BaseObject` base
shown in the examples below is required only for the `@overload`
machinery, not for declarative attributes.

## The Python Parsing Situation Is Crazy

Python is not always easy though. Consider the `Point` implementation
under discussion. Suppose we wanted a flexible constructor. One that
supports instantiation on:

- a pair of `float` objects
- a complex number
- another `Point` object

That is possible in Python, for example:

```python

class Point:

  def __init__(self, *args, ) -> None:
    if len(args) == 2:
      self.x = float(args[0])
      self.y = float(args[1])
    elif len(args) == 1:
      if isinstance(args[0], complex):
        self.x = args[0].real
        self.y = args[0].imag
      elif isinstance(args[0], type(self)):
        self.x = args[0].x
        self.y = args[0].y
    else:
      raise TypeError('Invalid arguments')
```

Possible? Sure, but look at that syntactic broccoli! Conditional branches.
Growing complexity. Manual parsing. Long gone are those happy days of
effortless coding.

But it does not have to be like this. Introducing `@overload`:

```python
from __future__ import annotations

from typing import TYPE_CHECKING

from worktoy.mcls import BaseObject
from worktoy.core.sentinels import THIS
from worktoy.dispatch import overload
from worktoy.desc import AttriBox

if TYPE_CHECKING:  # pragma: no cover, no mutate
  from typing import Self


class Point(BaseObject):
  x = AttriBox[float](0.0)
  y = AttriBox[float](0.0)

  @overload(float, float)
  def __init__(self, x: float, y: float) -> None:
    self.x = x
    self.y = y

  @overload(complex)
  def __init__(self, z: complex) -> None:
    self.x = z.real
    self.y = z.imag

  @overload(THIS)  # THIS = the enclosing class (matches an instance of it)
  def __init__(self, other: Self) -> None:
    self.x = other.x
    self.y = other.y

  @overload()
  def __init__(self, ) -> None:
    pass

```

Each new signature requires one new overloaded function. No more painful
parsing of `*args`. All of this just works. Actually.

## "Show Don't Tell" Is for Stories, not for Code!

When reading code, you look for declarations.
For where symbols are defined. For where meaning begins.

Narrative storytelling is different. The method by which information is
conveyed is itself part of the artistic expression. The way
information is revealed is frequently as important as the information
itself. In *Clair Obscur: Expedition 33*, the horror of the *Gommage*
unfolds gradually until Sophie disappears from Gustave's arms. The
imperative subtlety grants the story its emotional impact.

In code, the declaration **is** the point! In matters of code, I want
declarations. I don't want foreshadowing. I don't want subtlety. I don't
want subversion of expectations. I want declarations.

Anyway, what were we talking about?
Right, figure out what `point.r` is from the code below:

```python
class Point:
  def __init__(self, *args, ) -> None:
    if len(args) == 2:
      self.x = float(args[0])
      self.y = float(args[1])
    elif len(args) == 1:
      if isinstance(args[0], complex):
        self.x = args[0].real
        self.y = args[0].imag
      elif isinstance(args[0], type(self)):
        self.x = args[0].x
        self.y = args[0].y
    else:
      raise TypeError('Invalid arguments')

  @property
  def r(self) -> float:
    return (self.x ** 2 + self.y ** 2) ** 0.5
```

Great, you found it. Well, you found what it does, and you inferred it.
This is *imperative* declaration. In Python, this is fine. It is much
worse in other languages. Anyway, here is the alternative provided by
**worktoy**: `Field`.

```python
from worktoy.desc import Field


class Point(BaseObject):
  x = AttriBox[float](0.0)
  y = AttriBox[float](0.0)

  r: Field[float] = Field()  # Straight up declaration!

  @overload(float, float)
  def __init__(self, x: float = 0.0, y: float = 0.0) -> None:
    self.x = x
    self.y = y

  @overload(complex)
  def __init__(self, z: complex) -> None:
    self.x = z.real
    self.y = z.imag

  @overload(THIS)  # THIS = the enclosing class (matches an instance of it)
  def __init__(self, other: Self) -> None:
    self.x = other.x
    self.y = other.y

  @overload()
  def __init__(self, ) -> None:
    pass

  @r.GET  # Straight up declaration of something called 'GET'.
  def _getR(self) -> float:
    return (self.x ** 2 + self.y ** 2) ** 0.5
```

The `r` attribute is declared first. Next, the `@r.GET` declares that the
method implementing the get operation comes next. The structure is
visible separately from the behaviour.

## Abstract Classes That Check the Homework

Python's `abc` lets a class leave methods for its subclasses to write:

```python
from abc import ABC, abstractmethod


class Model(ABC):
  @abstractmethod
  def rowCount(self) -> int:
    pass


class Names(Model):
  def rowCount(self, parent) -> int:  # one argument too many
    return 3
```

`abc` checks names, nothing else. `Names` has something called
`rowCount`, so `Names()` is created without a word, and the mistake waits
for the first call: `rowCount() missing 1 required positional argument`,
far from the class that made it. And `abc` has never heard of overloads,
so it cannot ask a subclass for one particular signature.

With **worktoy**, the base is `ABCObject` and the decorator is
`@abstract`:

```python
from worktoy.mcls import ABCObject
from worktoy.dispatch import abstract


class Model(ABCObject):
  @abstract
  def rowCount(self) -> int: ...


class Names(Model):  # WrongImplementation, right here
  def rowCount(self, parent) -> int:
    return 3
```

What a subclass writes is held to what was declared, as the class is
created: the same kind of method, taking what the abstract one takes.
`Names` fails at its class statement with `WrongImplementation`. Until
every abstract method is written, making an object is refused with
`MissingImplementation`, naming what is left to write. A subclass may
write some of them, all or none, and may declare abstract methods of its
own.

A base class can also demand particular type signatures of an
overloaded name, two or more of them, and a subclass has to write every
one:

```python
from worktoy.dispatch import overload


class Source(ABCObject):
  @overload(str, int)
  @abstract
  def data(self, index: str, role: int) -> object: ...

  @overload(bytes)
  @abstract
  def data(self, index: bytes) -> object: ...


class Text(Source):
  @overload(str, int)
  def data(self, index: str, role: int) -> object:
    return index * role
```

`Text` writes `data(str, int)` but not `data(bytes)`, so it is still
abstract: `Text()` is refused, and a subclass writing `data(bytes)`
completes it. One plain function at `data` taking `*args` would write
both signatures at once.

Where this pays off is a family of classes sharing one job. Take the
`Point` from above. Every transform must accept a `Point`, a pair of
floats or a complex number:

```python
class Transform(ABCObject):
  @overload(Point)
  @abstract
  def apply(self, point: Point) -> Point: ...

  @overload(float, float)
  @abstract
  def apply(self, x: float, y: float) -> Point: ...

  @abstract  # above '@overload' or below it, either works
  @overload(complex)
  def apply(self, z: complex) -> Point: ...


class PointTransform(Transform):
  @overload(float, float)
  def apply(self, x: float, y: float) -> Point:
    return self.apply(Point(x, y))

  @overload(complex)
  def apply(self, z: complex) -> Point:
    return self.apply(Point(z))


class Shift(PointTransform):
  dx = AttriBox[float](0.0)
  dy = AttriBox[float](0.0)

  @overload(Point)
  def apply(self, point: Point) -> Point:
    return Point(point.x + self.dx, point.y + self.dy)
```

`Transform` demands three signatures. `PointTransform` writes two of
them in terms of the third, once and for all, and is still abstract:
`PointTransform()` is refused, since `apply(Point)` is not implemented.
A concrete transform then has a single thing left to say, how it moves
a `Point`, and gets the other two for free:

```python
shift = Shift()
shift.dx, shift.dy = 1.0, 2.0
shift.apply(Point(0.0, 0.0)).y == 2.0
shift.apply(3.0, 4.0).x == 4.0
shift.apply(3 + 4j).y == 6.0
```

`ABCObject` is `BaseObject` built by worktoy's own `ABCMeta`, which is no
relative of the one in `abc`.

## Static Discipline

In plain Python, attributes assigned in `__init__` are closer to
dictionary entries than declared structure.

```python
class Point:
  def __init__(self, x: float = 0.0, y: float = 0.0) -> None:
    self.x = x
    self.y = y
```

Inspecting the class reveals nothing about `x` or `y`. They do not exist
at the class level. They are created at runtime on the instance. Two
common remedies are `__slots__` and annotations:

```python
class Point:
  __slots__ = ('x', 'y')

  def __init__(self, *args) -> None: ...
```

or

```python
class Point:
  x: float
  y: float

  def __init__(self, *args, ) -> None: ...  # Implementation as before
```

Both improve clarity, but neither makes `x` and `y` part of the class.
With annotations alone, `Point.x` raises `AttributeError`; with
`__slots__`, `Point.x` is a bare slot that knows nothing of the type.
Either way the values appear only once `__init__` sets them, as attributes
of the instance, and setting them there makes no difference compared to
setting them anywhere else. Structure remains implicit.

With **worktoy** attributes are an essential part of the class structure
on par with methods.

```python
class Point(BaseObject):
  x = AttriBox[float](0.0)
  y = AttriBox[float](0.0)

  #  Implementation as before
```

Now `x` and `y` are declared at the class level, making them visible,
inspectable and enforced. They are more than just keys in an instance
dictionary. They are structural elements of the class. In plain Python,
instances define structure. Here, the class does.

# Contributing

Contributions are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for
the style rules and development setup.

# License

worktoy is released under the Apache License 2.0 (Apache-2.0). See
[LICENSE](LICENSE) for the full text.
