#!/usr/bin/env python3
"""
DiorisisCorpus1.51.zip -> window.DIORISIS_LEMMA_FORMS (diorisis_lemmas.js) 생성기
- 각 토큰의 Beta Code form / lemma.entry 를 유니코드 그리스어로 변환
- 정규화 키(분음부호 제거, 소문자, ς->σ, 아포스트로피 제거) 기준으로 굴절형 묶음 생성
- search_index.js 가 있으면 플라톤 본문에 등장하는 정규화 토큰만 남겨 경량화
"""

from __future__ import annotations

import argparse
import json
import re
import unicodedata
import zipfile
from pathlib import Path
from typing import Dict, Set

WORD_RE = re.compile(r"[A-Za-z0-9\u0370-\u03FF\u1F00-\u1FFF]+")
APOSTROPHE_RE = re.compile(r"[\u02BC'\u2019\u1FBD\u1FBF]")

BETA_LETTERS = {
    "a": "α", "b": "β", "g": "γ", "d": "δ", "e": "ε", "z": "ζ",
    "h": "η", "q": "θ", "i": "ι", "k": "κ", "l": "λ", "m": "μ",
    "n": "ν", "c": "ξ", "o": "ο", "p": "π", "r": "ρ", "s": "σ",
    "j": "ς", "t": "τ", "u": "υ", "v": "ϝ", "f": "φ", "x": "χ",
    "y": "ψ", "w": "ω",
}

BETA_DIACRITICS = {
    ")": "\u0313",
    "(": "\u0314",
    "/": "\u0301",
    "\\": "\u0300",
    "=": "\u0342",
    "+": "\u0308",
    "|": "\u0345",
}


def beta_to_unicode(text: str) -> str:
    if not text:
        return ""
    out: list[str] = []
    upper_next = False
    pending_marks: list[str] = []

    for ch in text:
        if ch == "*":
            upper_next = True
            continue
        if ch in ("_", "^", "#"):
            continue
        if ch in BETA_DIACRITICS:
            mark = BETA_DIACRITICS[ch]
            if upper_next:
                pending_marks.append(mark)
            elif out:
                out.append(mark)
            continue

        lower = ch.lower()
        if lower in BETA_LETTERS:
            grk = BETA_LETTERS[lower]
            if upper_next or ch.isupper():
                grk = grk.upper()
                upper_next = False
            out.append(grk)
            if pending_marks:
                out.extend(pending_marks)
                pending_marks.clear()
        else:
            upper_next = False
            pending_marks.clear()
            if ch not in ("/", "\\", "=", ")", "(", "+", "|"):
                out.append(ch)

    joined = unicodedata.normalize("NFC", "".join(out))
    chars = list(joined)
    for i, c in enumerate(chars):
        if c not in ("σ", "ς"):
            continue
        prev_grk = i > 0 and ("\u0370" <= chars[i - 1] <= "\u1FFF")
        next_grk = i + 1 < len(chars) and ("\u0370" <= chars[i + 1] <= "\u1FFF")
        if c == "σ" and prev_grk and not next_grk:
            chars[i] = "ς"
        elif c == "ς" and next_grk:
            chars[i] = "σ"
    return "".join(chars)


def norm_fold(text: str) -> str:
    s = APOSTROPHE_RE.sub("", str(text or ""))
    s = unicodedata.normalize("NFD", s)
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return unicodedata.normalize("NFC", s).lower().replace("ς", "σ").strip()


def load_corpus_tokens(search_index_js: Path | None) -> Set[str]:
    if not search_index_js or not search_index_js.exists():
        return set()
    raw_txt = search_index_js.read_text(encoding="utf-8")
    idx = raw_txt.find("{")
    end = raw_txt.rfind("}")
    if idx == -1 or end == -1:
        return set()
    data = json.loads(raw_txt[idx : end + 1])
    tokens: Set[str] = set()
    for doc_secs in data.get("sections", []):
        for sec in doc_secs:
            if len(sec) >= 2 and sec[1]:
                for m in WORD_RE.finditer(norm_fold(sec[1])):
                    tokens.add(m.group(0))
    return tokens


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Diorisis lemma -> inflected forms JS map")
    parser.add_argument("zip_path", type=Path, help="DiorisisCorpus1.51.zip 경로")
    parser.add_argument("-o", "--output", type=Path, default=Path("diorisis_lemmas.js"))
    parser.add_argument("--search-index", type=Path, default=Path("search_index.js"))
    args = parser.parse_args()

    corpus_tokens = load_corpus_tokens(args.search_index)
    lemma_map: Dict[str, Set[str]] = {}

    with zipfile.ZipFile(args.zip_path) as zf:
        json_names = [n for n in zf.namelist() if n.endswith(".json")]
        for idx, name in enumerate(json_names, 1):
            payload = json.loads(zf.read(name).decode("utf-8", errors="replace"))
            for sent in payload.get("sentences", []):
                for tok in sent.get("tokens", []):
                    if tok.get("type") != "word":
                        continue
                    lemma_obj = tok.get("lemma") or {}
                    raw_entry = str(lemma_obj.get("entry") or "").strip()
                    raw_form = str(tok.get("form") or "").strip()
                    if not raw_entry or not raw_form:
                        continue

                    lem_uni = beta_to_unicode(raw_entry)
                    lem_key = norm_fold(lem_uni)
                    form_key = norm_fold(beta_to_unicode(raw_form))
                    if not lem_key or not form_key:
                        continue
                    if corpus_tokens and form_key not in corpus_tokens and form_key != lem_key:
                        continue

                    lemma_map.setdefault(lem_key, set()).add(form_key)
                    lemma_map[lem_key].add(lem_key)

            if idx % 100 == 0 or idx == len(json_names):
                print(f"[{idx}/{len(json_names)}] 처리 중... (lemmas: {len(lemma_map):,})")

    compact = {k: sorted(v) for k, v in sorted(lemma_map.items())}
    args.output.parent.mkdir(parents=True, exist_ok=True)
    js_content = (
        "window.DIORISIS_LEMMA_FORMS="
        + json.dumps(compact, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        + ";\n"
    )
    args.output.write_text(js_content, encoding="utf-8")
    size_mb = args.output.stat().st_size / (1024 * 1024)
    print(f"완료: {args.output} ({len(compact):,} lemmas, {size_mb:.2f} MB)")


if __name__ == "__main__":
    main()