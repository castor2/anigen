#!/usr/bin/env python3
"""Assign speakers (리브, 메이, PD) to whisper transcript and write script_01.md."""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "transcript_raw.json"
OUT = ROOT / "script_01.md"

# ── split merged utterances ──────────────────────────────────────────────

SPLIT_BEFORE = [
    r"안녕하세요\.?\s*저는",
    r"안녕하세요",
    r"저는\s+(?:리브|메이|네이|매이)",
    r"자기소개",
    r"처음\s+뵙",
    r"오케이",
    r"됐습니다",
    r"분발하세요",
    r"맞죠\?",
    r"아시(?:죠|세요)\?",
    r"하셨(?:어)?(?:요|죠)\?",
    r"해\s*주세요",
    r"찾을\s+수\s+있",
    r"혹시",
    r"근데\s+",
    r"아니\s+",
    r"그럼\s+",
    r"그리고\s+",
    r"네\s+",
    r"음[!?]",
]

SPLIT_RE = re.compile(
    r"(?<=[.!?…])\s+(?=" + "|".join(SPLIT_BEFORE) + r")",
    re.IGNORECASE,
)


def split_text(text: str) -> list[str]:
    parts = [text]
    for _ in range(5):
        new: list[str] = []
        for p in parts:
            new.extend(x.strip() for x in SPLIT_RE.split(p) if x.strip())
        if len(new) == len(parts):
            break
        parts = new
    # hard split on known intro boundary
    out: list[str] = []
    for p in parts:
        m = re.search(
            r"(.+?자기소개\s+한\s+번\s+해\s*주세요\.?\s*)(.+)",
            p,
        )
        if m:
            out.append(m.group(1).strip())
            out.extend(split_text(m.group(2)))
        else:
            m2 = re.search(r"(.+?저는\s+리브입니다\.?\s*)(.+)", p)
            if m2:
                out.append(m2.group(1).strip())
                out.extend(split_text(m2.group(2)))
            else:
                m3 = re.search(
                    r"(목소리가\s+잘\s+안\s+나요\.?\s*)(.+)",
                    p,
                )
                if m3:
                    out.append(m3.group(1).strip())
                    out.extend(split_text(m3.group(2)))
                else:
                    out.append(p)
    return [x for x in out if x]


@dataclass
class Line:
    start: float
    end: float
    text: str
    speaker: str | None = None


def load_lines() -> list[Line]:
    data = json.loads(RAW.read_text(encoding="utf-8"))
    lines: list[Line] = []
    for seg in data["segments"]:
        chunks = split_text(seg["text"])
        if len(chunks) == 1:
            lines.append(Line(seg["start"], seg["end"], chunks[0]))
        else:
            dur = seg["end"] - seg["start"]
            step = dur / len(chunks)
            for i, c in enumerate(chunks):
                s = seg["start"] + i * step
                e = seg["start"] + (i + 1) * step
                lines.append(Line(s, e, c))
    return lines


# ── speaker rules ─────────────────────────────────────────────────────────

def classify(text: str, prev: str | None) -> str | None:
    t = text.strip()

    # explicit self-ID
    if re.search(r"저는\s+리브", t) or re.search(r"리브입니다", t):
        return "리브"
    if re.search(r"저는\s+(?:메이|네이|매이)", t) or re.search(r"(?:메이|네이|매이)\s*입니다", t):
        return "메이"

    # talking about PD (not PD speaking)
    if re.search(r"PD님(?:이|께서|의)", t) and not re.match(r"PD", t):
        if re.search(r"저(?:는|희)", t):
            return None  # resolve by other rules

    # PD cues — directing / interviewing
    pd_patterns = [
        r"자기소개\s+한\s+번",
        r"처음\s+뵙겠",
        r"전(?:패|배)겠",
        r"분발하(?:세요|해)",
        r"^오케이[\s,.]",
        r"^됐습니다",
        r"^됐어요",
        r"^자[\s,.]",
        r"^네[\s,.](?!.*저(?:는|희))",
        r"해\s*주(?:세요|시)",
        r"하(?:세요|시죠|실)",
        r"찍(?:어|으)(?:볼|시)",
        r"촬영(?:을|하)",
        r"준비",
        r"시작",
        r"^혹시\s",
        r"아시(?:죠|세요)\?",
        r"하셨(?:어)?(?:요|죠)\?",
        r"^맞(?:죠|아요)\?",
        r"^그럼\s",
        r"^좀\s+자제",
        r"받(?:으)?셔(?:도|야)\s+돼",
        r"생각해\s*드릴게",
        r"^봐봐,",
        r"시간\s+(?:없|확인)",
        r"5시간부터\s+촬영",
        r"^음,?\s*맛있",
        r"질문이\s+",
        r"의상도\s+지금",
        r"채급이\s+높",
        r"방향성을\s+좀\s+찾",
        r"^이\s+촬영은\s+제가",
        r"^두\s+분\s+",
        r"^여기\s+거의\s+다\s+왔",
        r"^알(?:죠|아)\?\s*$",
        r"^와\.?\s*$",
        r"^와[\s,!]",
        r"^어\s+잘한다",
        r"^야\s+너\s+성공",
        r"^진짜\s+분발",
        r"^맞(?:긴|아)\s+해",
        r"^뭐\s+가(?:야|죠)",
        r"^그러(?:면|는데)\s",
        r"^아니(?:요)?,?\s*(?:받|오늘\s+안\s+바)",
        r"^저희\s+시간\s+없",
        r"^시간이\s+없",
        r"^빨리\s+먹",
        r"^아니,\s*그래서\s+시간",
    ]
    for p in pd_patterns:
        if re.search(p, t):
            return "PD"

    # 리브 cues
    rib_patterns = [
        r"사투리\s*편",
        r"원희(?:\s*언니)?(?:인\s+척|야\s+가영)",
        r"내가\s+(?:원희|할\s+수|말할)",
        r"PD님\s+자리\s+내가",
        r"주문하는\s+걸\s+찍",
        r"거기\s+진짜\s+아니",
        r"인천\s+걸그룹",
        r"인폭",
        r"머리\s+양보",
        r"왼쪽.*얼굴",
        r"이쁘게\s+나와",
        r"포테니",
        r"신체의\s+개인기",
        r"혀를\s+3개",
        r"한\s+손으로\s+해볼",
        r"저희\s+예쁘죠",
        r"카드\s+드리고",
        r"일리\s+동구",
        r"별로\s+신기하지",
        r"너무\s+많이\s+봤",
    ]
    for p in rib_patterns:
        if re.search(p, t):
            return "리브"

    # 메이 cues
    may_patterns = [
        r"자신감이\s+없",
        r"슈퍼스타.*자취",
        r"너무\s+긴장",
        r"1kg\s+빠",
        r"데뷔\s+무대",
        r"인생에서\s+제일\s+예쁜",
        r"힘들어\s*하(?:지|(?:는|) 않)",
        r"^네\s+여기",  # often misheard — skip
        r"매일\s+나오",
        r"피난래",
        r"언제\s+칭찬",
        r"아직.*긴장",
        r"촬영이\s+끝나",
        r"메이랑\s+있어",
    ]
    for p in may_patterns:
        if re.search(p, t):
            return "메이"

    # question → likely PD if short
    if t.endswith("?") or t.endswith("？"):
        if len(t) < 80 and not re.search(r"저(?:는|희)", t):
            return "PD"

    return None


def fix_transcription(text: str) -> str:
    """Correct common Whisper mis-hearings."""
    text = re.sub(r"\b네이\s+입니다\b", "메이입니다", text)
    text = re.sub(r"전패", "전배", text)
    text = re.sub(r"\b시금\b", "시험", text)
    text = re.sub(r"\b리셋\b", "리센", text)
    text = re.sub(r"\b리슨트\b", "리센느", text)
    return text


def anchor_speakers(lines: list[Line]) -> None:
    """Hard anchors from verified self-introductions and clear context."""
    for ln in lines:
        ln.text = fix_transcription(ln.text)
        t = ln.text

        if re.search(r"저는\s+리브", t):
            ln.speaker = "리브"
        elif re.search(r"(?:저는\s+)?(?:메이|네이|매이)\s*입니다", t):
            ln.speaker = "메이"
        elif re.search(r"목소리가\s+잘\s+안", t):
            ln.speaker = "메이"
        elif re.search(r"자기소개\s+한\s+번", t):
            ln.speaker = "PD"
        elif 54 <= ln.start <= 56 and re.search(r"처음\s+뵙|전배", t):
            ln.speaker = "리브"  # duo greeting PD; assign to 리브 as first speaker
        elif re.search(r"^안녕하세요\.?\s*$", t) and 55 <= ln.start <= 62:
            ln.speaker = "리브"
        elif re.search(r"^안녕하세요\.?\s*저는\s*$", t):
            ln.speaker = "메이"
        elif re.search(r"연습생의\s+하루", t):
            ln.speaker = "PD"
        elif re.search(r"^네\s+있습니다\.?$", t):
            ln.speaker = "PD"


def assign_speakers(lines: list[Line]) -> list[Line]:
    # skip narration before interview (~44s)
    interview_start = 44.0
    last: str | None = None
    rib_count = 0
    may_count = 0

    anchor_speakers(lines)

    for ln in lines:
        if ln.start < interview_start:
            ln.speaker = None
            continue

        if ln.speaker:
            last = ln.speaker
            if ln.speaker == "리브":
                rib_count += 1
            elif ln.speaker == "메이":
                may_count += 1
            continue

        sp = classify(ln.text, last)
        if sp:
            ln.speaker = sp
            last = sp
            if sp == "리브":
                rib_count += 1
            elif sp == "메이":
                may_count += 1
            continue

        # alternate between 리브/메이 when both talking (not PD)
        t = ln.text
        if re.search(r"언니", t):
            ln.speaker = "메이" if last == "리브" else "리브"
        elif re.search(r"^(?:아니|근데|그러니까|저희|우리)", t):
            ln.speaker = "리브" if last == "메이" else ("메이" if last == "리브" else "리브")
        elif last == "PD":
            # answer after PD question → default to 리브 first in duo
            ln.speaker = "리브" if rib_count <= may_count else "메이"
        elif last in ("리브", "메이"):
            ln.speaker = "메이" if last == "리브" else "리브"
        else:
            ln.speaker = "리브"

        last = ln.speaker
        if ln.speaker == "리브":
            rib_count += 1
        elif ln.speaker == "메이":
            may_count += 1

    return lines


def fmt_time(sec: float) -> str:
    m, s = divmod(int(sec), 60)
    h, m = divmod(m, 60)
    if h:
        return f"{h:02d}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def write_script(lines: list[Line]) -> None:
    chars = {"리브": [], "메이": [], "PD": []}
    chronological: list[tuple[str, Line]] = []

    for ln in lines:
        if not ln.speaker:
            continue
        chars[ln.speaker].append(ln)
        chronological.append((ln.speaker, ln))

    md: list[str] = [
        "# script_01",
        "",
        "**Source**: https://www.youtube.com/watch?v=5JZ5biQ_hMI  ",
        "**Title**: 저희도 리센느입니다…  ",
        "**Characters**: 리브, 메이, PD (3명)  ",
        f"**Extracted**: {len(chronological)} lines (Whisper small + rule-based speaker assignment)  ",
        "",
        "> 전사: faster-whisper (small). 화자 구분: 자기소개·발화 패턴·대화 turn 휴리스틱.  ",
        "> 00:00–00:44 구간은 내레이션/보이스오버로 제외.  ",
        "",
        "---",
        "",
        "## 타임라인 (전체)",
        "",
    ]

    for sp, ln in chronological:
        md.append(f"- `[{fmt_time(ln.start)}]` **{sp}**: {ln.text}")

    md.extend(["", "---", ""])

    for name in ("리브", "메이", "PD"):
        md.append(f"## {name}")
        md.append("")
        for ln in chars[name]:
            md.append(f"- `[{fmt_time(ln.start)}]` {ln.text}")
        md.append("")

    OUT.write_text("\n".join(md), encoding="utf-8")
    print(f"Wrote {OUT} — {len(chronological)} lines")
    for name in ("리브", "메이", "PD"):
        print(f"  {name}: {len(chars[name])}")


def main() -> None:
    lines = load_lines()
    lines = assign_speakers(lines)
    write_script(lines)


if __name__ == "__main__":
    main()
