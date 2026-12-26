# Planned work: `UNDERWAY`

Brought up to date: 2026-12-26.

The items of planned work that stand at `UNDERWAY`: being built. It is
in the tree and in no build.

The items are written by `item_template.md`, beside this file, and
`planned_items.md` lists the files of the other statuses. An item that
changes its status is moved, whole, to the file of the new one, under
the heading of its area.

## The speed of the core

---

### Read the values of a dataclass in one step

Comparing, ordering and hashing an `EZData` instance went through its
iteration, one value at a time, and a default was built anew where
nothing could change it. `a == b` takes 0.34 us where it took 1.26, a
hash 0.20 where it took 0.61, and an instance of three defaults 1.3
where it took 2.3. A project writing the iteration of its dataclasses
its own way is followed as before.

- Status: UNDERWAY
- Level: micro
- Scale: small
- Release: 1.3.0
- Next: it goes out with the next dev build
- History:
  - 2026-12-26 UNDERWAY. Found and prototyped in the third search, on
    2026-12-25, and built on the author's word, tests first.

---

### Look up the cast of an overloaded call

An overloaded call given an `int` where `float` is declared tried each
declaration in turn, and each refusal was an exception. The converter
for two builtin classes is looked up, and a pair that never converts is
passed over. Such a call takes 1.4 us where it took 2.0, and one with two
of them 2.0 where it took 3.1.

- Status: UNDERWAY
- Level: micro
- Scale: small
- Release: 1.3.0
- Next: it goes out with the next dev build
- History:
  - 2026-12-26 UNDERWAY. Found and prototyped in the third search, on
    2026-12-25, and built on the author's word, tests first.

---

### Go through a signature once as a late class is made

When a class named by a `WAIT` is made, every dispatcher of every class
built on a waiting one went through signatures its namespace had gone
through already. The 148 classes of a stand-in library are made in
218 ms where they took 284. A dispatcher holding signatures of its own,
as a copy does, is gone through as before.

- Status: UNDERWAY
- Level: micro
- Scale: small
- Release: 1.3.0
- Next: it goes out with the next dev build
- History:
  - 2026-12-26 UNDERWAY. Found and prototyped in the third search, on
    2026-12-25, and built on the author's word, tests first.

---

### Load enumerations and dataclasses at first use

`import worktoy` loaded `keenum`, `ezdata` and their exceptions in every
program. They are loaded when a program first uses them, as `work_test`
is, and the import takes 49 ms where it took 65.

- Status: UNDERWAY
- Level: micro
- Scale: small
- Release: 1.3.0
- Next: it goes out with the next dev build
- History:
  - 2026-12-26 UNDERWAY. Found and prototyped in the third search, on
    2026-12-25, and built on the author's word, tests first.

---

### Find a member of an enumeration by its name in one step

`Color['GREEN']` asked first whether the text is a member. It takes
0.36 us where it took 0.70.

- Status: UNDERWAY
- Level: micro
- Scale: small
- Release: 1.3.0
- Next: it goes out with the next dev build
- History:
  - 2026-12-26 UNDERWAY. Found and prototyped in the third search, on
    2026-12-25, and built on the author's word, tests first.

---

### Optimize instance creation

65 ns against 1244 ns. `BaseObject()` took 392 ns on 2026-11-09, and
why it tripled has not been looked into.

- Status: UNDERWAY
- Level: micro
- Scale: small
- Release: 1.3.0
- Next: it goes out with the next dev build
- History:
  - 2026-11-09 CONCEPTION. Measured for the plan of the 1.2 line.
  - 2026-11-12 CONCEPTION. Measured again, three times slower.
  - 2026-12-25 CONCEPTION. An object without arguments takes 1165 ns,
    and 914 in the prototype of that day, which looks at the arguments
    first.
  - 2026-12-26 UNDERWAY. Built on the author's word, tests first: the
    questions about lost arguments are asked only where arguments are
    given, and an object without any takes about 900 ns. What is left was
    measured step by step: about 320 ns go into `Object.__init__`, which
    keeps the arguments, 240 into the call through the metaclass and 160
    into Python's own.
