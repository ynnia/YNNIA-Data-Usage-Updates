#!/usr/bin/env python3
"""Binds a license to a phone, or frees it. Run by the workflow "license".

    python3 tools/license.py activate 1 ABCDE-12345
    python3 tools/license.py release 1
"""
import hashlib, json, os, re, sys

APP = "YNNIA-Data-Usage"
FILE = os.environ.get("LICENSES", os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "licenses.json"))


def stop(text):
    print("::error::" + text)
    sys.exit(1)


def device_hash(text):
    d = re.sub(r"[^A-Z0-9]", "", text.upper())
    if not re.fullmatch(r"[A-HJ-NP-Z2-9]{10}", d):
        stop("رقم الجهاز غلط. لازم يكون بهالشكل: ABCDE-12345")
    return hashlib.sha256(f"{APP}|{d[:5]}-{d[5:]}".encode()).hexdigest()


def main(args):
    if len(args) < 2 or args[0] not in ("activate", "release"):
        stop("activate SLOT DEVICE / release SLOT")
    action, slot, device = args[0], args[1].strip(), args[2] if len(args) > 2 else ""
    with open(FILE, encoding="utf-8") as f:
        data = json.load(f)
    one = next((x for x in data["licenses"] if str(x["id"]) == slot), None)
    if one is None:
        stop("ما في لايسنس بهالرقم")
    if action == "activate":
        new = device_hash(device)
        if one["device"] == new:
            print(f"اللايسنس {slot} مفعّل أصلاً لهالجهاز")
            return
        if one["device"]:
            stop(f"اللايسنس {slot} مربوط بجهاز تاني. اعمل release أول")
        if any(x["device"] == new for x in data["licenses"]):
            stop("هالجهاز مفعّل بلايسنس تاني")
        one["device"] = new
        print(f"تفعّل اللايسنس {slot}")
    else:
        one["device"] = ""
        print(f"اللايسنس {slot} صار فاضي")
    with open(FILE + ".new", "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
        f.write("\n")
    os.replace(FILE + ".new", FILE)


main(sys.argv[1:])
