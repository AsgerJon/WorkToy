# Planned work: `UNDERWAY`

Brought up to date: 2026-12-25.

The items of planned work that stand at `UNDERWAY`: being built. It is
in the tree and in no build.

The items are written by `item_template.md`, beside this file, and
`planned_items.md` lists the files of the other statuses. An item that
changes its status is moved, whole, to the file of the new one, under
the heading of its area.

## The speed of the core

---

### Let a class inherit the dispatcher of its base

A class whose body declares nothing at an overloaded name answers as its
base does, and was given a dispatcher of its own all the same, one for
every overloaded name of every base. It inherits the dispatcher of the
base now, as Python inherits a method, so a class that adds nothing to
the overloads it inherits costs little more than one of a base without
any. A refused call then names the base. A class still gets a dispatcher
of its own where two bases that are not built on each other overload the
name, at `__eq__` and `__hash__`, and where a namespace class gathers
the overloads its own way.

- Status: UNDERWAY
- Level: micro
- Scale: small
- Release: 1.3.0
- Next: it goes out with the next dev build
- History:
  - 2026-12-25 UNDERWAY. Found as the core was searched for what slows
    down the projects built upon worktoy, and built the same day on the
    author's word, tests first. Two faults of 1.2.3 went with it: a
    class with two `EZData` bases took over the dispatcher of an
    overloaded `asDict`, and `a + b` asked the `__radd__` of a subclass
    that declares none before the `__add__` of its base.

---

### Gather the hooks of a namespace once for each class statement

Every line of a class body gathered the hooks of its namespace class
anew, which cost more than running them. They are gathered once for each
class statement now, so a class with boxes, fields and overloads is made
about 9 percent faster. A namespace class reimplementing `classGetHooks`
is still asked for each class, and a hook added to a namespace class
while a body runs serves the next one.

- Status: UNDERWAY
- Level: micro
- Scale: small
- Release: 1.3.0
- Next: it goes out with the next dev build
- History:
  - 2026-12-25 UNDERWAY. Found in the same search, and built on the
    author's word for `1.3.0-dev7`, tests first.
