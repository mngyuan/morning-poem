#!/usr/bin/env python3
"""Print a minimal 黃曆 (Chinese almanac) entry for a date as JSON.

Usage: python3 tools/huangli.py YYYY-MM-DD

Every term comes with a pinyin reading, a Jyutping reading and an English
meaning from tools/huangli_glossary.json ("readings" there fixes characters
with more than one reading). A term missing from the glossary
gets "m": null; fill it in (and add it to the glossary) before publishing.
"""
import json
import os
import sys

import opencc
import pycantonese
from lunar_python import Solar
from pypinyin import Style, pinyin

HERE = os.path.dirname(os.path.abspath(__file__))
GLOSS = json.load(open(os.path.join(HERE, "huangli_glossary.json"), encoding="utf-8"))
S2T = opencc.OpenCC("s2t")

MAX_YI, MAX_JI = 6, 4
STEM = {"甲": "Wood", "乙": "Wood", "丙": "Fire", "丁": "Fire", "戊": "Earth",
        "己": "Earth", "庚": "Metal", "辛": "Metal", "壬": "Water", "癸": "Water"}
BRANCH = {"子": "Rat", "丑": "Ox", "寅": "Tiger", "卯": "Rabbit", "辰": "Dragon", "巳": "Snake",
          "午": "Horse", "未": "Goat", "申": "Monkey", "酉": "Rooster", "戌": "Dog", "亥": "Pig"}
ORD = {1: "1st", 2: "2nd", 3: "3rd", 21: "21st", 22: "22nd", 23: "23rd", 31: "31st"}


def ordinal(n):
    return ORD.get(n, f"{n}th")


def readings(simplified, traditional):
    fix = GLOSS.get("readings", {}).get(simplified, {})
    py = fix.get("py") or "".join(s[0] for s in pinyin(simplified, style=Style.TONE))
    jp = fix.get("jp") or " ".join(j for _, j in pycantonese.characters_to_jyutping(traditional) if j)
    return py, jp


def term(simplified, meaning=None):
    w = S2T.convert(simplified)
    py, jp = readings(simplified, w)
    m = meaning if meaning is not None else GLOSS["terms"].get(simplified)
    return {"w": w, "py": py, "jp": jp, "m": m}


def ganzhi(gz, unit):
    return f"{STEM[gz[0]]} {BRANCH[gz[1]]} {unit} in the 60-{unit} cycle"


def main(date):
    y, m, d = (int(x) for x in date.split("-"))
    lunar = Solar.fromYmd(y, m, d).getLunar()
    month = lunar.getMonth()
    leap = month < 0
    month_name = S2T.convert(("闰" if leap else "") + lunar.getMonthInChinese() + "月")
    day_name = lunar.getDayInChinese()
    jq = lunar.getPrevJieQi(True)
    jq_start = jq.getSolar()
    out = {
        "year": term(lunar.getYearInGanZhi() + "年", ganzhi(lunar.getYearInGanZhi(), "year")),
        "date": term(month_name + day_name, f"{ordinal(lunar.getDay())} day of the {'leap ' if leap else ''}{ordinal(abs(month))} lunar month"),
        "day": term(lunar.getDayInGanZhi() + "日", ganzhi(lunar.getDayInGanZhi(), "day")),
        "term": term(jq.getName(), f"{GLOSS['solar_terms'].get(jq.getName(), jq.getName())}, the solar term since {jq_start.getDay()} {['Jan','Feb','Mar','Apr','May','Jun','Jul','Aug','Sep','Oct','Nov','Dec'][jq_start.getMonth()-1]}"),
        "yi": [term(t) for t in lunar.getDayYi()[:MAX_YI]],
        "ji": [term(t) for t in lunar.getDayJi()[:MAX_JI]],
    }
    print(json.dumps(out, ensure_ascii=False, indent=1))
    missing = [t["w"] for t in out["yi"] + out["ji"] if not t["m"]]
    if missing:
        print("MISSING MEANINGS: " + " ".join(missing), file=sys.stderr)


if __name__ == "__main__":
    main(sys.argv[1])
