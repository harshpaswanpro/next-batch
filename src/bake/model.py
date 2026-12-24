"""One bakery line, many products, and four ways to choose the baking order.
web/model.js is the same model."""

RULES = ["booked", "truck", "oven", "plan"]


class Rng:
    def __init__(self, seed):
        self.s = seed & 0xFFFFFFFF

    def u(self):
        self.s = self.s + 0x6D2B79F5 & 0xFFFFFFFF
        t = (self.s ^ self.s >> 15) * (self.s | 1) & 0xFFFFFFFF
        t ^= t + ((t ^ t >> 7) * (t | 61) & 0xFFFFFFFF) & 0xFFFFFFFF
        return (t ^ t >> 14) / 4294967296


def catalogue(c):
    r, out = Rng(15), []
    for i in range(c["catalogue"]):
        out.append({"id": i, "oven": c["oven"][int(r.u() * len(c["oven"]))], "egg": r.u() < c["egg"], "nuts": r.u() < c["nuts"], "cocoa": r.u() < c["cocoa"]})
    return out


def night(c, day):
    """Tonight's runs in the order they were booked. Times are minutes after the line starts."""
    r, cat, seen, out = Rng(day * 104729 + 5), catalogue(c), set(), []
    while len(out) < c["runs"]:
        p = int(r.u() * len(cat))
        if p in seen:
            continue
        seen.add(p)
        u, t = r.u(), 0
        while u >= c["trucks"][t][1] and t < len(c["trucks"]) - 1:
            u -= c["trucks"][t][1]
            t += 1
        lo, hi = c["minutes"]
        out.append({**cat[p], "n": len(out), "long": lo + int(r.u() * (hi - lo + 1)), "truck": t, "due": ((c["trucks"][t][0] - c["start"]) % 24) * 60})
    return out


def change(c, a, b):
    """Minutes lost between run a and run b, split into (trays, oven, cleaning)."""
    if a is None:
        return 0, 0, 0
    d = (b["oven"] - a["oven"]) / 10
    clean = c["wash"] if a["egg"] and not b["egg"] or a["nuts"] and not b["nuts"] else c["wipe"] if a["cocoa"] and not b["cocoa"] else 0
    return c["base"], d * c["heat"] if d > 0 else -d * c["cool"], clean


def gap(c, a, b):
    tray, oven, clean = change(c, a, b)
    # the oven can heat or cool while people clean, so only the longer of the two counts
    return tray + max(oven, clean)


def cost(c, order):
    t, late, last = 0, 0, None
    for x in order:
        t += gap(c, last, x) + x["long"]
        late += c["late_cost"] + (t - x["due"]) if t > x["due"] else 0
        last = x
    return t + late


def improve(c, order):
    """Move one run at a time to a better place until nothing helps."""
    best = cost(c, order)
    while True:
        move = None
        for i in range(len(order)):
            rest = order[:i] + order[i + 1:]
            for j in range(len(order)):
                if j != i:
                    v = cost(c, rest[:j] + [order[i]] + rest[j:])
                    if v < best - 1e-6:
                        best, move = v, rest[:j] + [order[i]] + rest[j:]
        if move is None:
            return order, best
        order = move


def plan(c, day, rule):
    runs = night(c, day)
    if rule == "booked":
        return runs
    if rule == "truck":
        return sorted(runs, key=lambda x: (x["due"], x["n"]))
    if rule == "oven":
        return sorted(runs, key=lambda x: (x["oven"], x["n"]))
    # clean products first inside each truck, then search from there and from the oven order
    a = improve(c, sorted(runs, key=lambda x: (x["due"], x["egg"] + 2 * x["nuts"], x["oven"], x["n"])))
    b = improve(c, sorted(runs, key=lambda x: (x["egg"] + 2 * x["nuts"], x["oven"], x["n"])))
    return a[0] if a[1] <= b[1] else b[0]


def times(c, order):
    t, last, out = 0, None, []
    for x in order:
        g = gap(c, last, x)
        out.append({"n": x["n"], "gap": g, "begin": t + g, "end": t + g + x["long"], "late": t + g + x["long"] > x["due"]})
        t, last = t + g + x["long"], x
    return out


def compare(c, days=None):
    n, out = days or c["days"], {}
    for r in RULES:
        lost = late = wash = end = 0
        for d in range(1, n + 1):
            o = plan(c, d, r)
            s = times(c, o)
            lost += sum(x["gap"] for x in s)
            late += sum(x["late"] for x in s)
            end += s[-1]["end"]
            wash += sum(change(c, a, b)[2] == c["wash"] for a, b in zip([None, *o], o) if a)
        out[r] = {"lost_hours": lost / n / 60, "on_time": 100 * (1 - late / n / c["runs"]), "washes": wash / n, "end_hours": end / n / 60}
    return out
