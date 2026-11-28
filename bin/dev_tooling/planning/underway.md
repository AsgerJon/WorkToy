# Planned work: `UNDERWAY`

Brought up to date: 2026-11-28.

The items of planned work that stand at `UNDERWAY`: being built. It is
in the tree and in no build.

The items are written by `item_template.md`, beside this file, and
`planned_items.md` lists the files of the other statuses. An item that
changes its status is moved, whole, to the file of the new one, under
the heading of its area.

## keenum

---

### Make `int` of a `KeeNum` member give its value

`int(member)` gave the position of the member in its class, and so did
a member used as an index. Both go by the value: `int(member)` gives it
where it is a whole number, as `typeCast` decides, a member whose value
is an `int` serves as an index, and any other member raises
`TypeError`. Neither gives a deprecation notice any longer. 1.2.0 had
deprecated both together with `index` and said they work through 1.x,
so the change breaks that word in a minor release: the changelog of
1.3.0 apologizes for it, and `design/confessions` holds the confession.
`member.index` is as it was, and so are `int` of a `KeeFlags` member
and of a `Kee`.

- Status: UNDERWAY
- Level: minor
- Scale: small
- Release: 1.3.0
- Next: the author commits it and presses `minor-dev`, which moves it
  to `DEV`
- History:
  - 2026-11-28 UNDERWAY. The author asked for it and had it built the
    same day, tests first, with the changelog section, the confession
    and a Cosmic Ray sweep of `worktoy.keenum`.
