"""Rooms in the robot's own cleaning order (#8) and which rooms an interrupted
run resumes (#9).

Run: python tests/test_room_order.py   (no Home Assistant install needed)
"""
import importlib.util
import os
import sys

BASE = os.path.join(os.path.dirname(__file__), "..", "custom_components", "dreame_scheduler")


def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(BASE, name + ".py"))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


ro = load("room_order")
rr = load("run_resume")
fails = []


def check(label, cond):
    print(("PASS" if cond else "FAIL"), label)
    if not cond:
        fails.append(label)


# --- #8: poksh's X50. Room ids 1..6, app order differs from id order.
ids = {"1": "Living Room", "2": "Kitchen", "3": "Hallway", "4": "Office", "5": "Master Bedroom", "6": "Галерея"}
app = {"4": "1", "5": "2", "6": "3", "3": "4", "2": "5", "1": "6"}
names = lambda segs: [ids[s] for s in segs]
want = ["Office", "Master Bedroom", "Галерея", "Hallway", "Kitchen", "Living Room"]
check("order selects give the app order", names(ro.ordered(list(ids), None, app)) == want)
check("cleaning_sequence alone gives the app order",
      names(ro.ordered(list(ids), [4, 5, 6, 3, 2, 1], {})) == want)
check("no order at all keeps room-number order", ro.ordered(["3", "1", "2"]) == ["1", "2", "3"])
check("not_set rooms go after ordered ones",
      ro.ordered(["1", "2", "3"], None, {"3": "1", "1": "not_set", "2": "unavailable"}) == ["3", "1", "2"])
check("selects win over the sequence", ro.ordered(["1", "2"], [1, 2], {"2": "1", "1": "2"}) == ["2", "1"])
check("subset of rooms keeps relative order", names(ro.ordered(["1", "4", "2"], None, app)) == ["Office", "Kitchen", "Living Room"])
check("duplicates dropped", ro.ordered(["2", "2", "1"]) == ["1", "2"])
check("int ids come back as strings", ro.ordered([2, 1]) == ["1", "2"])

# --- #9: ibrikin. Kitchen ticked every day, cleaned Monday, Tuesday's run
# interrupted before Kitchen. The weekly filter dropped it; it must resume.
q = "2026-11-24T10:00:00+11:00"
cleaned = {"2": "2026-11-23T10:30:00+11:00", "5": "2026-11-24T10:20:00+11:00"}
keep, dropped = rr.resume_keep(["2", "5", "6"], cleaned, q, ["1", "2", "5", "6"])
check("room cleaned earlier in the week still resumes", "2" in keep)
check("room cleaned since the interruption is dropped", "5" in dropped and "5" not in keep)
check("never-cleaned room resumes", "6" in keep)
keep, dropped = rr.resume_keep(["2", "6"], {}, q, ["2"])
check("room no longer enabled is dropped", keep == ["2"] and dropped == ["6"])
keep, _ = rr.resume_keep(["2"], {"2": "2026-11-24T10:00:00+11:00"}, q, ["2"])
check("cleaned exactly at queue time counts as done", keep == [])
keep, _ = rr.resume_keep(["2"], {"2": "2026-11-24T10:30:00"}, q, ["2"])
check("naive vs aware timestamp keeps the room", keep == ["2"])
keep, _ = rr.resume_keep(["2"], {"2": "garbage"}, "also garbage", ["2"])
check("unparseable timestamps keep the room", keep == ["2"])
check("empty queue", rr.resume_keep(None, None, None, None) == ([], []))

print()
if fails:
    print(f"{len(fails)} FAILED")
    sys.exit(1)
print("all passed")
