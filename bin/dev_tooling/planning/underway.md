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

### Optimize the making of a class

A hook of a namespace runs only in the phases it takes part in, where
every name a class body bound or read went through all of them. The bases
that have a say at an overloaded name are worked out once as a class is
compiled and not eight times, and two signatures are compared in one
pass. A class with boxes, fields and overloads is made about a fifth
faster, and the 148 classes of a stand-in library in 0.28 s where they
took 0.45. Every hook runs in the order and with the namespace promised
in `design`, which was the author's condition.

- Status: UNDERWAY
- Level: micro
- Scale: small
- Release: 1.3.0
- Next: it goes out with the next dev build
- History:
  - 2026-12-25 UNDERWAY. Found in the first and the second search of that
    day, and built on the author's word, tests first.

---

### Skip empty hook phases in the full read

Every read but that of a stored box with no read callback runs both
read hook phases through the recursion guard, about 700 ns each, even
when nothing is registered. A computed attribute always pays it. The
plan is to skip a phase that has nothing to run, as the read of a box
does since 1.2.0.

- Status: UNDERWAY
- Level: micro
- Scale: medium
- Release: 1.3.0
- Next: it goes out with the next dev build
- History:
  - 2026-11-09 READY. One of two changes planned for the 1.2 line; the
    other, the read of a stored box, went out in 1.2.0.
  - 2026-12-25 READY. Prototyped with a shorter search for the accessor:
    the read of a computed attribute took 1154 ns where it took 2951.
  - 2026-12-25 UNDERWAY. Built on the author's word, tests first, for the
    writes as well. Either of the two hooks of an access is enough for
    both phases to run, so a hook reading its own attribute is refused as
    before.

---

### Load the packages a program does not use at first use

`import worktoy` loads `work_test`, and with it `unittest`, and
`lorem_ipsum` in every program. With both loaded at first use, and
`inspect` and `dis` where they are called, it takes 59 ms where it takes
106 on Python 3.15.

- Status: UNDERWAY
- Level: micro
- Scale: small
- Release: 1.3.0
- Next: it goes out with the next dev build
- History:
  - 2026-12-25 CONCEPTION. Prototyped and measured in the search of that
    day; kept in `tmp/speed_2026_12_25`.
  - 2026-12-25 UNDERWAY. Built on the author's word, tests first.

---

### Optimize Dispatcher calls on overloads

30 ns for a plain method against 937 ns.

- Status: UNDERWAY
- Level: micro
- Scale: unsized
- Release: 1.3.0
- Next: it goes out with the next dev build
- History:
  - 2026-11-09 CONCEPTION. Measured for the plan of the 1.2 line.
  - 2026-12-25 CONCEPTION. A prototype remembers the function a set of
    argument classes led to: 881 ns became 419, and 3340 became 426 for
    a subclass given to an inherited overload. It is kept with its
    measurements in `tmp/speed_2026_12_25`.
  - 2026-12-25 UNDERWAY. Built on the author's word, tests first. What a
    worktoy class changes of its bases or its instance check is noticed,
    and what was remembered is forgotten.

---

### Make a combination of flags when it is first asked for

A class of `KeeFlags` makes all its combinations as it is made, so each
flag more doubles the work: 16 flags take 876 ms. In a prototype that
makes a combination when it is first asked for they take 1.4 ms, and 30
flags about as much. All tests and promises hold for it unchanged. A
`_getValue` of the builder's own would run at that moment, and no longer
for every combination as the class is made.

- Status: UNDERWAY
- Level: micro
- Scale: medium
- Release: 1.3.0
- Next: it goes out with the next dev build
- History:
  - 2026-12-25 CONCEPTION. Found and prototyped in the second search of
    that day; kept in `tmp/speed_2026_12_25/b`.
  - 2026-12-25 UNDERWAY. The author ruled that a class makes its first
    eight combinations with itself, so a class of up to three flags is as
    it was and a value that cannot be had is mostly found at the class
    statement. Built on his word, tests first.

---

### Optimize writes of a box

A write through an `AttriBox` with no callback takes 1759 ns, against
227 in a prototype that stores the value at once, as a read has returned
it since 1.2.0.

- Status: UNDERWAY
- Level: micro
- Scale: small
- Release: 1.3.0
- Next: it goes out with the next dev build
- History:
  - 2026-12-25 CONCEPTION. Prototyped and measured in the search of that
    day; kept in `tmp/speed_2026_12_25`.
  - 2026-12-25 UNDERWAY. The reasons behind `AttriBox` were tested by
    taking each out on a copy. The record of the access on a read and the
    copy of a default each hold up promises and stay. A write that no code
    of the builder watches needs no record, and stores at once now, built
    on the author's word, tests first. The first read was part of this item
    and is left as it is, on his word.
