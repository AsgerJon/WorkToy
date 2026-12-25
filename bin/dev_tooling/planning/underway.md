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
