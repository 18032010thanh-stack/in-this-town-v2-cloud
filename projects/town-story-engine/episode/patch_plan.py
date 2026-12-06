
"""Apply the fix groups to plan.json: adult cast, close-up coverage, expressions, new props, real sounds."""
import json

P = r"D:\New folder (3)\monster-build\projects\town-story-engine\episode\plan.json"
plan = json.load(open(P, encoding="utf-8"))
B = plan["beats"]


def sh(at, on, size, height, az, move="push"):
    return dict(at="w%d" % at, on=on, size=size, height=height, az=az, move=move)


SHOTS = {
    0: [sh(0, "bo", "medium", "high", 15), sh(5, {"x": 0, "y": 14}, "wide", "high", 0),
        sh(10, "bo", "close", "high", 25), sh(18, "bo", "xclose", "high", -20)],
    1: [sh(0, "bo", "medium", "chest", 20), sh(6, "prop:town_bin", "close", "ground", -20),
        sh(12, "bo", "xclose", "chest", 30)],
    2: [sh(0, "prop:town_car", "wide", "ground", 0), sh(4, "prop:town_car", "close", "ground", -30),
        sh(8, "bo", "close", "chest", 20), sh(12, "bo", "xclose", "chest", -15)],
    3: [sh(0, "bo", "wide", "chest", 10), sh(3, "bo", "close", "chest", -25),
        sh(6, "dad", "medium", "chest", 20), sh(8, "bo", "xclose", "chest", 15)],
    4: [sh(0, "prop:town_stall", "medium", "ground", 15), sh(3, "prop:town_stall", "close", "ground", -25),
        sh(6, "vendor", "close", "chest", 20), sh(10, "bo", "xclose", "chest", -20)],
    5: [sh(0, "prop:town_beacon", "wide", "high", 0), sh(3, "prop:town_beacon", "close", "high", 20),
        sh(6, "kid", "close", "chest", -20), sh(8, "bo", "xclose", "chest", 15)],
    6: [sh(0, "vendor", "medium", "chest", -15), sh(3, "prop:town_van", "medium", "chest", 10),
        sh(6, "bo", "close", "chest", 20), sh(9, "bo", "xclose", "chest", -20)],
    7: [sh(0, "neighbour", "medium", "chest", 20), sh(4, "prop:town_slipper", "close", "ground", -20),
        sh(8, "neighbour", "close", "chest", 25), sh(12, "bo", "xclose", "chest", -25)],
    8: [sh(0, "neighbour", "medium", "chest", 15), sh(4, "bo", "close", "chest", -20),
        sh(8, "neighbour", "close", "chest", 25), sh(12, "neighbour", "xclose", "chest", -15)],
    9: [sh(0, "bo", "medium", "high", 15), sh(5, "bo", "close", "chest", -25),
        sh(9, "dad", "medium", "chest", 20), sh(13, "bo", "xclose", "chest", 15)],
    10: [sh(0, "neighbour", "medium", "chest", 15), sh(4, "neighbour", "close", "high", -20),
         sh(8, "bo", "xclose", "chest", 25), sh(12, "neighbour", "wide", "chest", 10)],
    11: [sh(0, "neighbour", "medium", "chest", 10), sh(5, "neighbour", "close", "chest", -20),
         sh(10, "bo", "xclose", "chest", 25), sh(17, "neighbour", "wide", "chest", 0)],
    12: [sh(0, "bo", "wide", "chest", 0), sh(4, "bo", "close", "chest", -20),
         sh(6, {"x": 6, "y": 2}, "medium", "ground", 0), sh(8, "bo", "xclose", "chest", 20)],
    13: [sh(0, "prop:town_bin", "wide", "ground", 0), sh(3, "neighbour", "close", "chest", 15),
         sh(5, "bo", "xclose", "chest", -20), sh(7, "prop:town_bin", "medium", "chest", 20)],
    14: [sh(0, "prop:town_bin", "close", "chest", -20), sh(3, "bo", "medium", "chest", 25),
         sh(5, "bo", "xclose", "chest", -15), sh(7, "prop:town_bin", "wide", "chest", 0)],
    15: [sh(0, "prop:town_bin", "medium", "chest", 15), sh(3, "prop:town_lid", "close", "chest", -15),
         sh(6, "bo", "xclose", "chest", 20), sh(10, "prop:town_bin", "wide", "ground", 0)],
    16: [sh(0, "bo", "medium", "high", 20), sh(3, "prop:town_bin", "wide", "ground", -20),
         sh(5, "prop:town_bin", "close", "ground", 10), sh(7, "bo", "xclose", "chest", 25)],
    17: [sh(0, "bo", "medium", "chest", 15), sh(3, "bo", "close", "ground", -20),
         sh(6, "prop:town_bin", "close", "ground", 15), sh(10, "bo", "xclose", "chest", -25)],
    18: [sh(0, "neighbour", "medium", "chest", 20), sh(4, "bo", "close", "chest", -20),
         sh(6, "neighbour", "close", "chest", 15), sh(8, "bo", "xclose", "chest", 25)],
    19: [sh(0, "bo", "medium", "ground", 10), sh(3, "bo", "wide", "high", -25),
         sh(6, "prop:town_lid", "close", "ground", 20), sh(9, "bo", "xclose", "chest", -15)],
    20: [sh(0, "bo", "wide", "ground", 0), sh(4, "bo", "medium", "ground", -25),
         sh(7, "prop:town_lid", "close", "ground", 30), sh(10, "bo", "close", "chest", 20)],
    21: [sh(0, "bo", "medium", "high", 15), sh(4, {"x": 3, "y": 6}, "wide", "high", 0),
         sh(6, "bo", "close", "chest", -20), sh(8, "bo", "xclose", "chest", 25)],
    22: [sh(0, "bo", "close", "chest", 15), sh(3, "bo", "xclose", "chest", -20),
         sh(7, "prop:town_van", "wide", "chest", 10), sh(10, "bo", "medium", "chest", 0)],
    23: [sh(0, "dad", "medium", "chest", 15), sh(4, "prop:town_van", "wide", "chest", 0),
         sh(9, "bo", "close", "chest", -20), sh(12, "vendor", "close", "chest", 20),
         sh(15, "bo", "xclose", "chest", 15)],
    24: [sh(0, "bo", "medium", "chest", 20), sh(3, "bo", "wide", "chest", -35),
         sh(6, "prop:town_van", "close", "chest", 15), sh(8, "bo", "xclose", "chest", 20)],
    25: [sh(0, "prop:town_van", "wide", "chest", 0), sh(7, "bo", "medium", "chest", 25),
         sh(12, "bo", "close", "chest", -20), sh(18, {"x": 18, "y": 16}, "wide", "high", 180),
         sh(22, "bo", "xclose", "chest", 30)],
    26: [sh(0, "dad", "close", "chest", 20), sh(4, "bo", "close", "chest", -20),
         sh(7, "dad", "medium", "chest", 15), sh(9, "bo", "xclose", "chest", 25)],
    27: [sh(0, "prop:town_van", "medium", "chest", 10), sh(4, "dad", "close", "chest", 25),
         sh(8, "bo", "close", "chest", -25), sh(12, {"x": 14, "y": 12}, "wide", "high", 0),
         sh(16, "bo", "xclose", "chest", 15)],
    28: [sh(0, {"x": 8, "y": 10}, "wide", "ground", 0), sh(1, "bo", "medium", "chest", 15),
         sh(3, "bo", "xclose", "chest", -20), sh(4, "dad", "medium", "chest", 10)],
    29: [sh(0, "prop:town_car", "wide", "chest", 0), sh(4, "prop:town_car", "close", "ground", -20),
         sh(8, "dad", "medium", "chest", 15), sh(12, "bo", "xclose", "chest", 20)],
    30: [sh(0, "bo", "wide", "chest", 0), sh(4, "prop:town_car", "medium", "ground", 20),
         sh(9, "dad", "close", "chest", -15), sh(14, "bo", "xclose", "chest", 25),
         sh(18, "prop:town_car", "wide", "ground", 0)],
    31: [sh(0, "bo", "wide", "high", 10), sh(4, "bo", "close", "high", -20),
         sh(8, "dad", "close", "chest", 20), sh(11, {"x": 10, "y": 14}, "medium", "high", 0),
         sh(14, "bo", "xclose", "high", 15)],
    32: [sh(0, {"x": 10, "y": 12}, "wide", "chest", 0), sh(3, "bo", "medium", "high", 15),
         sh(6, "bo", "close", "high", -20), sh(9, "dad", "close", "chest", 20)],
    33: [sh(0, "bo", "medium", "chest", 15), sh(3, "neighbour", "medium", "chest", 20),
         sh(6, "bo", "close", "chest", -20), sh(9, "neighbour", "close", "chest", 25),
         sh(11, "bo", "xclose", "chest", 15)],
    34: [sh(0, "neighbour", "close", "chest", 10), sh(4, "bo", "medium", "chest", -15),
         sh(7, "neighbour", "xclose", "chest", 20), sh(10, "bo", "close", "chest", 25)],
    35: [sh(0, "bo", "medium", "chest", 15), sh(2, "dad", "medium", "chest", -20),
         sh(3, "bo", "xclose", "chest", 25)],
    36: [sh(0, "prop:town_bin_gift", "medium", "chest", 20), sh(3, "prop:town_bin_gift", "close", "chest", -25),
         sh(6, "prop:town_bin_gift", "close", "ground", 15), sh(9, "neighbour", "close", "chest", 20),
         sh(12, "bo", "xclose", "chest", -20), sh(15, "prop:town_bin_gift", "wide", "chest", 0)],
}

FACES = {
    0: [("bo", 3, "worried"), ("bo", 17, "sad")],
    1: [("bo", 2, "shock"), ("bo", 9, "terror")],
    2: [("bo", 3, "terror"), ("bo", 9, "terror")],
    3: [("bo", 4, "sus"), ("dad", 5, "smug")],
    4: [("vendor", 2, "happy"), ("bo", 9, "worried")],
    5: [("kid", 1, "happy"), ("bo", 7, "grin")],
    6: [("vendor", 1, "happy"), ("bo", 8, "happy")],
    7: [("neighbour", 2, "happy"), ("bo", 13, "sus")],
    8: [("neighbour", 2, "smug"), ("bo", 5, "worried"), ("neighbour", 13, "shock")],
    9: [("bo", 2, "happy"), ("dad", 10, "grin")],
    10: [("neighbour", 5, "pain"), ("bo", 9, "sus")],
    11: [("neighbour", 2, "smug"), ("bo", 11, "sus"), ("neighbour", 15, "shock")],
    12: [("bo", 2, "terror"), ("neighbour", 6, "terror")],
    13: [("neighbour", 1, "terror"), ("bo", 5, "shock")],
    14: [("bo", 5, "grin")],
    15: [("bo", 7, "shock")],
    16: [("bo", 2, "terror")],
    17: [("bo", 2, "angry")],
    18: [("neighbour", 2, "happy"), ("bo", 5, "angry")],
    19: [("bo", 1, "angry"), ("bo", 8, "angry")],
    20: [("bo", 6, "pain")],
    21: [("bo", 1, "terror"), ("bo", 7, "terror")],
    22: [("bo", 2, "shock"), ("bo", 9, "joy")],
    23: [("dad", 2, "grin"), ("bo", 10, "joy"), ("vendor", 13, "happy")],
    24: [("bo", 2, "joy"), ("bo", 8, "grin")],
    25: [("bo", 8, "joy"), ("dad", 16, "grin")],
    26: [("dad", 1, "talk"), ("bo", 5, "worried")],
    27: [("dad", 1, "terror"), ("bo", 6, "terror")],
    28: [("bo", 1, "terror"), ("dad", 4, "terror")],
    29: [("dad", 1, "grin"), ("bo", 8, "joy")],
    30: [("bo", 2, "grin"), ("dad", 14, "joy")],
    31: [("bo", 1, "terror"), ("dad", 9, "happy")],
    32: [("bo", 4, "joy"), ("dad", 8, "joy")],
    33: [("bo", 2, "happy"), ("neighbour", 7, "happy")],
    34: [("neighbour", 1, "smug"), ("bo", 6, "smug")],
    35: [("bo", 1, "blank"), ("dad", 2, "sus")],
    36: [("neighbour", 4, "cry"), ("neighbour", 10, "happy"), ("bo", 12, "happy")],
}

PROPS = {
    4: [dict(prop="town_stall", pos=[-6.5, -7.5, 0], yaw=0)],
    5: [dict(prop="town_beacon", pos=[-14, -2, 0], yaw=0)],
    6: [dict(prop="town_van", pos=[7, -9.5, 0], yaw=0),
        dict(prop="town_speaker", pos=[7, -7, 0], yaw=25)],
    7: [dict(prop="town_bin", pos=[4, 2, 0], yaw=10,
             path=[["w2", 4, 2, 10], ["w14", 4, 11, 10]]),
        dict(prop="town_slipper", pos=[3, 3, 0], yaw=0,
             path=[["w2", 3, 3, 0], ["w12", 3, 9.6, 0]])],
    36: [dict(prop="town_bin_gift", pos=[3, 5, 0], yaw=20)],
}

SFX = {
    7: [["fluff", "w5", 0.5]],
    15: [["metal_heavy", "w6", 0.7]],
    22: [["ice_jingle", "w2", 0.8]],
    23: [["ice_jingle", "w1", 0.5]],
    24: [["hit_soft", "w7", 0.7]],
    29: [["car_horn", "w2", 0.9], ["car_horn", "w6", 0.8], ["car_horn", "w10", 0.9]],
    30: [["car_horn", "w2", 0.9], ["car_horn", "w8", 0.8], ["car_horn", "w13", 0.9], ["car_horn", "w17", 0.7]],
}

for i, shots in SHOTS.items():
    B[i]["shots"] = shots

for i, faces in FACES.items():
    do = [d for d in B[i].get("do", []) if d.get("do") != "face"]
    for who, word, name in faces:
        do.append({"who": who, "do": "face", "face": name, "at": "w%d" % word})
    B[i]["do"] = do

for i, props in PROPS.items():
    B[i]["props"] = props

for i, sfx in SFX.items():
    B[i]["sfx"] = sfx

# the neighbour throws herself into the bin, and the beast never grows past three storeys
B[13].setdefault("do", []).append({"who": "neighbour", "do": "jump", "dx": 0, "dy": 0.8, "height": 3.4, "at": "w2"})
for i in (16, 25):
    for tk in B[i].get("turkeys", []):
        if tk.get("id") == "beast":
            tk["scale"] = 3.2

plan["cast"] = {"bo": "red", "dad": "dad", "neighbour": "gary", "vendor": "pizza_guy", "kid": "lily"}

json.dump(plan, open(P, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print("patched", len(B), "beats")
