#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
inject_burnet_lines_v17_final.py
- v17 최종 안정화본 (기본 경로를 manual_pdf_overrides_v17_final.json / xml_injected_v17_final 로 정렬)
- v15 기반 + v16/v16r/v17 전수 PDF 감사(783개 절, 6,762행 잠금)에서 도출된 6대 자동 보정 규칙 및 버그 수정 반영:
  1) strip_existing_burnet_milestones() 대시(—/–/―) 공백 유입 버그 수정:
     - 이미 주입된 XML 재실행 시 '—\n<milestone/>단어' 결합부에 불필요한 공백('— 단어')이
       삽입되지 않도록 원문 공백 유무를 보존하는 _join_stripped_milestone() 적용
  2) 대시(—/–) 결합 행말 1어절 오버슈트 자동 분할 (apply_v17_boundary_refinements_to_section):
     - 행 길이 >= 55자이면서 마지막 토큰 직전에 공백 없는 대시(wordA—wordB)가 걸린 경우,
       다음 행이 정상 폭(<= 63자)을 유지하면 대시 직후(wordB 앞)로 행 경계 스냅
  3) 발화·문단 말미(</said></p>, <milestone unit="para"/>) 1~3어절 잔여 행 흡수 방지:
     - 문단/발화 종료 직전 행이 >= 62자이고 말미 1~3어절(<= 22자, 종결부호 포함)을 떼어내도
       앞 행이 >= 48자이며 DjVu 행 시작 또는 >= 65자 조건을 만족하면 잔여 행 자동 분할
  4) 인라인 <said> 전환 직후 1어절 오버슈트 스냅 및 외곽 배치 (Parmenides 152e/159a/164b 패턴):
     - >= 62자 행이 '</said> <said>1어절'로 끝나고 다음 행이 동일 <said>를 이어가면
       <said> 시작점으로 경계를 당기고, 인라인 <said>의 첫 어절(offset=0)은 <milestone/><said>로 외곽 배치
  5) 스테파누스 절 말미 1어절 고립(고아) 행 자동 병합:
     - 절 마지막 행이 비운문·비화자전환·비종결부호 1어절(<= 9자)이고 직전 행과 합쳐도 <= 62자이면 병합
  6) 장행(>= 65자) 말미 구두점·소사 1~2어절 백트래킹 및 운문 분할 시행(<quote> + φησίν, + <quote><l><gap reason="lost"/>) 연속 처리
  7) 선택적 --normalize-bibl 플래그 추가 (Perseus <bibl> 내 그리스 문자 오기 ηομ. ιλ./οδ., ηες. ωδ 등 정규화)

[v15 변경 이력]
- v14 최종 안정화본 (기본 경로를 manual_pdf_overrides_v15_final.json / xml_injected_v15_final 로 정렬)
- v13 기반 + <milestone unit="para"/> 짧은 응답 행 누락 자동 복원(apply_para_hints_to_section):
  1) <milestone unit="para"/> 직후 Burnet 행 경계 자동 삽입 (서술 대화편 Phaedo/Republic/Charmides/
     Parmenides 및 Apology 등에서 화자 약어 없는 단독 짧은 응답 'ἔγωγε.'/'ναί.'/'ἔοικεν.' 등이
     DjVu OCR 소실로 누락되는 문제를 원천 차단)
     - 대화편별 기존 <para/> 일치율 >= 90% 자동 판별 가드 적용
     - Apology의 멜레토스 침묵 표기(<para/>...<para/>, 사이에 그리스어 토큰 없음)는 자동 제외
     - 기존 3-A 밀림 스냅(1~3어절, <=18자, 미종결) + 신규 누락 경계 삽입([PARA_TURN]) 통합
  2) v13 기존 기능 전원 유지 (<del> 토큰화 통합, <del> 시작 외곽 배치, SpeakerTurnHints >= 0.90,
     resolve_override_anchors 단조 증가 가드, revisionDesc 날짜만 갱신)

[v13 변경 이력]
- v12 기반 + <del> 토큰화 통합 및 <milestone unit="para"/> 스냅 보정 업그레이드:
  1) SKIP_TAGS에서 "del" 제거 (v13_anchored_overrides, include_del_tokens=True 100% 호환):
     - Burnet OCT 본문에 각괄호([...])로 인쇄되는 <del> 내부 어절을 정상 토큰화하여
       DjVu 정렬·오버라이드 복원 시 <del> 직전/내부 버넷 마일스톤 누락·밀림을 원천 차단
  2) <del> 시작 경계 마일스톤 외곽 배치:
     - 행 시작 토큰이 <del>의 맨 첫 어절(선행 텍스트 없음)인 경우 <del><milestone/>...</del> 대신
       <milestone/><del>...</del>로 형제 배치 (<del> 중간에서 행이 바뀔 때만 내부 배치)
  3) <milestone unit="para"/> 직후 1~2어절 밀림 자동 스냅(apply_para_snap_to_section):
     - Republic/Phaedo/Charmides/Euthydemus/Parmenides/Laws 등 <para/> 화자 전환 대화편에서
       <para/> 뒤 미종결 1~2어절(<=18자)만 앞 행 끝에 남고 다음 행이 밀린 패턴을 자동 보정
  4) resolve_override_anchors() 단조 증가(중복 인덱스 방지) 및 _meta.include_del_tokens 검증 추가
  5) append_revision_change() 중복 방지: 기존 Burnet 마일스톤 <change>가 있으면 새 줄을
     추가하지 않고 기존 항목의 when 날짜만 갱신(기존 who 속성·들여쓰기 보존)
  6) SpeakerTurnHints 자동 활성화 임계치 완화 (0.95 -> 0.90):
     - Laws(92.6%), Epinomis(92.3%)의 누락된 화자 전환 경계(~128건) 자동 복원
     - 인라인 조판 대화편(최고치 Meno 75.3%)과는 17%p 이상 분리되어 오작동 없음
  7) v12 기존 기능(짧은 화자 응답 보호, SpeakerTurnHints, 하이브리드 분철, 운문 힌트,
     *_djvu_fixed.txt 자동 우선 로드) 전원 유지

[v12 변경 이력]
- v11 기반 + 짧은 1~3어절 화자 응답 행 누락(예: ΕΥΘ. Ἔγωγε. / ΣΩ. Τίνα;) 3중 근본 수정:
  1) is_non_body_oct_line() 짧은 화자 응답 보호:
     - 화자 약어(예: EYO., EQ., ΣΩ., ΕΥΘ.) + 1~4어절 + 종결 구두점([.;?!·]) 형태는
       라틴 OCR 오인('Eyoye.', 'Tiva;', 'Eoikev.')으로 그리스어 글자가 0~1자만 남아도
       비평 장치/머리말이 아닌 한 본문 행으로 보존
  2) 1~2어절 짧은 행의 o_strong 완화 (resolve_volume_line_starts):
     - 단일 토큰이 OCR로 2글자 이상 깨져 유사도 < 0.65인 경우(v9 이후 역행 원인)에도,
       직전 행 끝 바로 다음(gap <= 1)에 맞물리고 화자 약어가 있거나 유사도 >= 0.50이면
       행 시작점을 정상 복원
  3) XML <p><said> 화자 전환 구조 힌트 (SpeakerTurnHints, 대화편별 자동 판별):
     - 문단 시작 <p><said>(rend!="merge") 중 2어절 이상 발화의 DjVu 행 시작 일치율이
       95% 이상인 대화편(에우튀프론·크라튈로스·테아이테토스·소피스트·정치가·필레보스·
       알키비아데스 1/2 등 ~20편)에만 자동 활성화해, OCR에서 완전히 소실된 짧은 화자 응답
       경계를 보완([SPEAKER_TURN])하고 1어절 드리프트(s+1 -> s)를 스냅 보정
     - 대시(—) 인라인 조판 대화편(파르메니데스·고르기아스·메논·법률 등)은 일치율 < 95%로
       자동 제외되어 거짓 줄바꿈을 만들지 않음
  4) resolve_override_anchors() 행 첫 단어(next_norms[0]) 우선 가중치(+4) 강화:
     - 원본 XML에 stray 'γ' 등 선행 오타가 남아 있어도 확정 첫 단어에 정확히 스냅
  5) 기존 v11 기능(하이브리드 분철, <bibl> 제외, 운문 힌트, manual_pdf_overrides.json 잠금,
     *_djvu_fixed.txt 자동 우선 로드) 전원 유지
"""

import argparse
import bisect
import json
import re
import unicodedata
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from difflib import SequenceMatcher
from pathlib import Path
from lxml import etree

CHANGE_WHO = "ALEXANDREIA Press"
CHANGE_DESC = 'Added Burnet OCT Stephanus line milestones (unit="line" ed="Burnet").'

VOL_FILES: dict[int, list[str]] = {
    1: ["platonisopera01platuoft_djvu.txt"],
    2: ["platonisopera02platuoft_djvu.txt"],
    3: ["platonisopera03platuoft_djvu.txt"],
    4: ["platonisopera04platuoft_djvu.txt"],
    5: ["p1platonisopera05platuoft_djvu.txt", "p2platonisopera05platuoft_djvu.txt"],
}

TLG_TO_VOL_NUM: dict[str, int] = {
    **{f"tlg{i:03d}": 1 for i in range(1, 9)},
    **{f"tlg{i:03d}": 2 for i in range(9, 17)},
    **{f"tlg{i:03d}": 3 for i in range(17, 29)},
    **{f"tlg{i:03d}": 4 for i in range(29, 33)},
    **{f"tlg{i:03d}": 5 for i in range(33, 37)},
}

# v10: "bibl" 추가 (Perseus XML의 그리스어 서지 표기 'ηομ. ιλ.' 혼입 방지)
# v13: "del" 제거 (OCT 각괄호([...]) 본문 토큰화 통합 및 <del> 직전/내부 버넷 마일스톤 복원 지원)
SKIP_TAGS = {"teiHeader", "note", "figDesc", "speaker", "label", "head", "bibl"}

# 정형시 율격 (Burnet OCT에서 <l> 1행 = 인쇄 1행)
STICHIC_METERS = {
    "dactylic", "iambic", "elegiac", "hexameter", "trimeter", "trochaic", "anapestic",
}

GREEK_WORD_RE = re.compile(r"[^\s.,;·:!?\"\u201c\u201d\u2018\u2019()\[\]<>—–\-|¦]+")

# 단일 하이픈(+뒤따르는 OCR 문장부호)만 어말 분철로 인정 — '---' 대화 대시는 제외
TRAILING_WORD_HYPHEN_RE = re.compile(
    r"(?<=[\u0370-\u03ff\u1f00-\u1fffA-Za-z])[-‐‑¬][.,;·\"'’‘ʼ᾽]*$"
)

LATIN_TO_GREEK_WORD_MAP = {
    "kal": "και", "kai": "και", "kaì": "και", "kaí": "και", "ka": "και", "και": "και",
    "xal": "και", "xai": "και",
    "ye": "γε", "yàp": "γαρ", "yap": "γαρ", "γὰp": "γαρ", "yαρ": "γαρ", "gar": "γαρ",
    "ws": "ωσ", "os": "ωσ", "às": "ωσ", "ωs": "ωσ", "ὡs": "ωσ",
    "eis": "εισ", "els": "εισ", "eἰσ": "εισ", "eὶσ": "εισ",
    "rovs": "τουσ", "rous": "τουσ", "rois": "τοισ", "tovs": "τουσ", "tois": "τοισ",
    "rà": "τα", "ra": "τα", "rò": "το", "ro": "το", "ròv": "τον", "rov": "τον",
    "rîs": "τησ", "ris": "τησ", "rjv": "την", "riv": "την", "rὴv": "την",
    "ri": "τι", "ti": "τι", "tí": "τι", "τὶ": "τι",
    "ei": "ει", "el": "ει", "eἰσ": "εισ", "eἰ": "ει", "eὶ": "ει",
    "ov": "ου", "ovk": "ουκ", "ovx": "ουχ", "ob": "ου", "oὐ": "ου", "oὐκ": "ουκ", "oὐχ": "ουχ",
    "ar": "αν", "àv": "αν", "av": "αν", "ἂv": "αν", "ἂν": "αν",
    "ev": "εν", "év": "εν", "ἐv": "εν",
    "ek": "εκ", "ék": "εκ", "ef": "εξ", "ἐf": "εξ",
    "dé": "δε", "dè": "δε", "de": "δε", "0€": "δε", "δὲ": "δε", "δe": "δε",
    "te": "τε", "re": "τε", "τe": "τε",
    "men": "μεν", "μὲv": "μεν", "μèν": "μεν",
    "oun": "ουν", "oiv": "ουν", "oὖv": "ουν", "oὖν": "ουν",
    "oti": "οτι", "öti": "οτι", "ὅrι": "οτι", "ὅτι": "οτι",
    "μή": "μη", "μὴ": "μη", "mh": "μη", "μh": "μη",
    "οὐ": "ου", "οὔ": "ου", "οὐκ": "ουκ", "οὐχ": "ουχ",
    "τά": "τα", "τὰ": "τα", "τό": "το", "τὸ": "το",
    "τόν": "τον", "τὸν": "τον", "τήν": "την", "τὴν": "την",
    "τοῖς": "τοισ", "τοῖσ": "τοισ", "τούς": "τουσ", "τοὺς": "τουσ",
    "τῶν": "των", "τῶv": "των", "τῶ": "τω",
    "col": "σοι", "coi": "σοι", "cov": "σου", "ce": "σε",
    "tq": "τω", "to": "το", "ta": "τα", "tv": "εν", "ol": "οι", "oi": "οι",
}

CHAR_HOMOGLYPHS = str.maketrans({
    "a": "α", "b": "β", "c": "σ", "d": "δ", "e": "ε",
    "f": "φ", "g": "γ", "h": "η", "i": "ι", "j": "η",
    "k": "κ", "l": "ι", "m": "μ", "n": "ν", "o": "ο",
    "p": "π", "q": "ω", "r": "ρ", "s": "σ", "t": "τ",
    "u": "υ", "v": "ν", "w": "ω", "x": "χ", "y": "γ",
    "z": "ζ",
    "0": "ο", "1": "ι", "3": "ε", "8": "θ",
    "ς": "σ", "ϲ": "σ", "ʼ": "", "᾽": "", "ʽ": "",
})

APPARATUS_STRONG_MARKERS = re.compile(
    r"\b(?:codd|secl|seclusi|vulg|libri|marg|Bekker|Schanz|Cobet|Hermann|Heindorf|"
    r"Stallbaum|Baiter|Burnet|Wilamowitz|Richards|Stephanus|Aldina|Steph|"
    r"Stobaeus|Stob|Eusebius|Eus|Proclus|Procl|Iulianus|Clemens|Olympiodorus|"
    r"Simplicius|Iamblichus|Athenaeus|Galenus|Plutarchus|Aristoteles|Laert|"
    r"Suid|Phot|Hesych|Etym|Schol|Berol|Vind|Ven|Vat|Bodl|Marc|Clark|"
    r"Schleiermacher|Madvig|Badham|Cornarius|Ficinus|Adam|Apelt|Bywater|Campbell|"
    r"Herodianus|Hirschig|Buttmann|Wyttenbach|Heusde|Sauppe|Spengel|Ritter|"
    r"Peipers|Boeckh|Winckelmann|Susemihl|Herwerden|Naber|Schneider|Morgenstern|"
    r"Jowett|Tucker|Dindorf|Meineke|Porson|Dobree|Elmsley|Valckenaer|Ruhnken|"
    r"Lobeck|Diels|Coisl|Vindob|Monac|Flor|Themistius|Aristides|Dionysius|Longinus)\b"
)

APPARATUS_SHORT_MARKERS = re.compile(
    r"\b(?:om|add|corr|ras|mg|fort|vel|vid|scr|pap|ci|cf|del|transp|recc|rec|pr|sup|"
    r"Ast|Ox|Par|Post|Kral|diog|Athen|Plut|Galen|Clem|Diog|Olymp|Theod|Orig|Simpl)\b"
)

APPARATUS_SIGLA_RE = re.compile(
    r"(?:^|\s)(?:BT|BW|TW|BTW|BTP|BTF|BTPF|AF|AD|AM|FD|FM|DM|AFD|AFM|ADM|AFDM|AO|AL|LO|AOL|"
    r"[ABTWDFMYOP]\d?['*]\s*:|:\s*[ABTWDFMYOP]\d?['*]?(?:\s|$))"
)

RUNNING_TITLE_WORDS = {
    "ΠΛΑΤΩΝΟΣ", "ΙΙΑΑΤΟΝΟΣ", "ΙΙΑΤΩΝΟΣ", "ΕΥΘΥΦΡΩΝ", "ΑΠΟΛΟΓΙΑ", "ΣΩΚΡΑΤΟΥΣ", "ΚΡΙΤΩΝ",
    "ΦΑΙΔΩΝ", "ΚΡΑΤΥΛΟΣ", "ΘΕΑΙΤΗΤΟΣ", "ΣΟΦΙΣΤΗΣ", "ΠΟΛΙΤΙΚΟΣ", "ΠΑΡΜΕΝΙΔΗΣ",
    "ΦΙΛΗΒΟΣ", "ΣΥΜΠΟΣΙΟΝ", "ΦΑΙΔΡΟΣ", "ΑΛΚΙΒΙΑΔΗΣ", "ΙΠΠΑΡΧΟΣ", "ΕΡΑΣΤΑΙ",
    "ΘΕΑΓΗΣ", "ΧΑΡΜΙΔΗΣ", "ΛΑΧΗΣ", "ΛΥΣΙΣ", "ΕΥΘΥΔΗΜΟΣ", "ΠΡΩΤΑΓΟΡΑΣ",
    "ΓΟΡΓΙΑΣ", "ΜΕΝΩΝ", "ΙΠΠΙΑΣ", "ΜΑΙΖΩΝ", "ΕΛΑΤΤΩΝ", "ΙΩΝ", "ΜΕΝΕΞΕΝΟΣ",
    "ΚΛΕΙΤΟΦΩΝ", "ΠΟΛΙΤΕΙΑΣ", "ΠΟΛΙΤΕΙΑ", "ΤΙΜΑΙΟΣ", "ΚΡΙΤΙΑΣ", "ΜΙΝΩΣ",
    "ΝΟΜΩΝ", "ΝΟΜΟΙ", "ΕΠΙΝΟΜΙΣ", "ΕΠΙΣΤΟΛΑΙ", "ΕΠΙΣΤΟΛΗ", "ΟΡΟΙ",
}


@dataclass
class OctLine:
    idx: int
    raw: str
    tokens: list[str]
    norm_tokens: list[str]
    diorisis_score: float = 1.0
    is_solo_hyphen_tail: bool = False
    has_speaker_abbr: bool = False


@dataclass
class XmlToken:
    node: etree._Element
    is_tail: bool
    offset: int
    raw: str
    norm: str
    sec_id: str


@dataclass
class VerseHints:
    """
    XML 운문 구조(<quote type="verse"> / <l>)에서 추출한 Burnet 행 경계 힌트:
    - hard_breaks: 반드시 새 Burnet 행으로 시작하는 토큰 인덱스 (블록 운문 첫 <l>,
                   정형시 내부 <l>, 블록 운문 </quote> 직후 산문 첫 토큰)
    - soft_breaks: 서정시(met="u") 내부 <l> 시작 토큰 (DjVu 앵커가 ±1어절 내에 있을 때만 스냅)
    """
    hard_breaks: set[int]
    soft_breaks: set[int]


@dataclass
class SpeakerTurnHints:
    """
    XML 화자 전환/단락 경계 힌트:
    - turn_starts: 문단 시작 <p><said>(rend!="merge") {첫 토큰 인덱스: 해당 발화의 총 어절 수}
    - para_starts: <milestone ... unit="para"/> 직후 첫 토큰 인덱스 집합 (v13)
    """
    turn_starts: dict[int, int]
    para_starts: set[int]


def local_name(tag) -> str:
    return tag.split("}", 1)[-1] if isinstance(tag, str) else ""


def is_greek_letter(ch: str) -> bool:
    return (
        ("\u0370" <= ch <= "\u03ff") or ("\u1f00" <= ch <= "\u1fff")
    ) and unicodedata.category(ch).startswith("L")


def strip_diacritics_upper(s: str) -> str:
    nfd = unicodedata.normalize("NFD", s)
    return "".join(ch for ch in nfd if unicodedata.category(ch) != "Mn").upper()


def normalize_greek(tok: str, allow_latin_ocr: bool = False) -> str:
    t = re.sub(
        r"^[^\w\u0370-\u03FF\u1F00-\u1FFFʼ᾽ʽ]+|[^\w\u0370-\u03FF\u1F00-\u1FFFʼ᾽ʽ]+$",
        "",
        tok,
    )
    if not t:
        return ""
    low = unicodedata.normalize("NFC", t).lower()
    if low in LATIN_TO_GREEK_WORD_MAP:
        return LATIN_TO_GREEK_WORD_MAP[low]
    nfd = unicodedata.normalize("NFD", low)
    no_acc = "".join(ch for ch in nfd if unicodedata.category(ch) != "Mn")
    if no_acc in LATIN_TO_GREEK_WORD_MAP:
        return LATIN_TO_GREEK_WORD_MAP[no_acc]
    stripped = no_acc.replace("ʼ", "").replace("᾽", "").replace("ʽ", "")
    if stripped in LATIN_TO_GREEK_WORD_MAP:
        return LATIN_TO_GREEK_WORD_MAP[stripped]

    grc_cnt = sum(1 for ch in stripped if is_greek_letter(ch))
    alpha_cnt = sum(1 for ch in stripped if ch.isalpha())

    if grc_cnt > 0 or (allow_latin_ocr and alpha_cnt > 0):
        mapped = stripped.translate(CHAR_HOMOGLYPHS)
        res = "".join(ch for ch in mapped if is_greek_letter(ch))
        return res
    return ""


def load_diorisis_corpus(diorisis_dir: Path | None) -> tuple[set[str], set[tuple[str, str, str]]]:
    lexicon: set[str] = set()
    trigrams: set[tuple[str, str, str]] = set()
    if diorisis_dir is None or not diorisis_dir.exists():
        return lexicon, trigrams

    supported_exts = {".xml", ".txt", ".tsv", ".csv", ".json"}
    files = sorted(
        p for p in diorisis_dir.rglob("*")
        if p.is_file() and not p.name.startswith("._") and p.suffix.lower() in supported_exts
    )

    for fp in files:
        norms: list[str] = []
        try:
            if fp.suffix.lower() == ".xml":
                parser = etree.XMLParser(recover=True, remove_blank_text=False)
                tree = etree.parse(str(fp), parser)
                root = tree.getroot()
                for el in root.iter():
                    lname = local_name(el.tag)
                    if lname in {"teiHeader", "note", "figDesc", "bibl"}:
                        continue
                    for txt in (el.text, el.tail):
                        if not txt:
                            continue
                        for m in GREEK_WORD_RE.finditer(txt):
                            nt = normalize_greek(m.group(0))
                            if nt:
                                norms.append(nt)
            elif fp.suffix.lower() == ".json":
                data = json.loads(fp.read_text(encoding="utf-8", errors="replace"))
                blob = json.dumps(data, ensure_ascii=False)
                for m in GREEK_WORD_RE.finditer(blob):
                    nt = normalize_greek(m.group(0))
                    if nt:
                        norms.append(nt)
            else:
                raw_txt = fp.read_text(encoding="utf-8", errors="replace")
                for m in GREEK_WORD_RE.finditer(raw_txt):
                    nt = normalize_greek(m.group(0))
                    if nt:
                        norms.append(nt)
        except Exception:
            continue

        lexicon.update(norms)
        for i in range(len(norms) - 2):
            trigrams.add((norms[i], norms[i + 1], norms[i + 2]))

    return lexicon, trigrams


SPEAKER_SHORT_REPLY_RE = re.compile(
    r"^(?:(?:\d{1,3}\s*[a-eα-ε]?|[a-e]|ς)\s+)?"
    r"([A-ZΑ-Ω'’]{1,5})\.(?:\s+)(.+)$"
)


def _is_short_speaker_reply_line(s: str) -> bool:
    """
    'EYO. \'Eyoye.', 'EQ. Tiva;', 'EYO. \'Eoikev.'처럼 라틴 OCR로 깨진
    1~4어절 짧은 화자 응답 행을 판별합니다 (비평 장치/머리말 제외).
    """
    m = SPEAKER_SHORT_REPLY_RE.match(s)
    if not m:
        return False
    abbr = m.group(1)
    rest = m.group(2).strip()
    # 비평 장치 약어(예: Cf., Pr., Sc., Vid., Stob., Eus., Schol.) 제외
    if abbr.lower() in {"cf", "pr", "sc", "vid", "stob", "eus", "schol", "cod", "codd", "om", "add", "del", "corr", "mg", "vel", "scr", "ed", "al"}:
        return False
    # 뒤따르는 여백 숫자(5, 10, 15, 20, 25) 제거 후 검사
    rest_clean = re.sub(r"\s+(?:\d{1,3}\s*[a-eα-ε]?|[a-eα-ε]|5|10|15|20|25)\s*$", "", rest).strip()
    if not rest_clean or "]" in rest_clean or ":" in rest_clean:
        return False
    if not re.search(r"[.;?!·\"'’”]$", rest_clean):
        return False
    rwords = rest_clean.split()
    if not (1 <= len(rwords) <= 4):
        return False
    # 전체 대문자(머리말/등장인물 목록) 제외 — 응답 본문에 소문자가 1자 이상 있어야 함
    if not any(ch.islower() for ch in rest_clean):
        return False
    norms = [normalize_greek(w, allow_latin_ocr=True) for w in rwords]
    norms = [n for n in norms if len(n) >= 2]
    return bool(norms)


def is_non_body_oct_line(line: str) -> bool:
    s = line.strip()
    if not s:
        return True

    words = s.split()
    grc_chars = [c for c in s if is_greek_letter(c)]
    is_short_reply = _is_short_speaker_reply_line(s)
    if len(grc_chars) < 2 and not is_short_reply:
        return True
    long_grc_words = [
        w for w in words
        if sum(1 for c in w if is_greek_letter(c)) >= 3
    ]

    if sum(1 for c in s if c in "^*/\\~`") >= 3 and len(long_grc_words) < 3:
        return True

    if len(words) >= 4 and len(long_grc_words) == 0 and not is_short_reply:
        return True

    has_unpaired_rbracket = ("]" in s) and ("[" not in s)
    has_app_punct = (
        has_unpaired_rbracket
        or bool(re.search(r"\s:\s", s))
        or bool(re.search(r"(?:^|\s)[ABTWDFMOP]\s*[:.]", s))
        or bool(re.search(r"(?:^|\s)[a-e]\s*\d{1,2}\s+", s))
    )

    if has_unpaired_rbracket and (
        re.search(r"(?:^|\s)[ABTWDFMYOPCLV]\d?['*]?(?:\s|:|$)", s)
        or ":" in s
        or bool(re.search(r"\b[a-e]\s*\d{1,2}\b", s))
        or APPARATUS_STRONG_MARKERS.search(s)
        or APPARATUS_SHORT_MARKERS.search(s)
    ):
        return True

    if APPARATUS_SIGLA_RE.search(s) and (has_app_punct or len(long_grc_words) < 6):
        return True

    if APPARATUS_STRONG_MARKERS.search(s):
        if has_app_punct or len(long_grc_words) < 6:
            return True

    if APPARATUS_SHORT_MARKERS.search(s):
        if has_app_punct or len(long_grc_words) < 4:
            return True

    if re.match(r"^(?:[a-eα-ε]\s*\d+|\d+\s*[a-eα-ε]|\d{1,2})\s+\S+.*(?:\]|\s:\s)", s):
        return True

    alpha = [c for c in s if c.isalpha()]
    lower_grc = [c for c in grc_chars if c.islower()]
    upper_ratio = (sum(1 for c in alpha if c.isupper()) / len(alpha)) if alpha else 0.0
    upper_tokens = [
        re.sub(r"[^\w\u0370-\u03FF]", "", strip_diacritics_upper(w)) for w in words
    ]
    if any(w in RUNNING_TITLE_WORDS for w in upper_tokens) and len(upper_tokens) <= 6:
        if upper_ratio > 0.75:
            return True
    if len(words) <= 5 and len(alpha) >= 5 and upper_ratio >= 0.88 and len(lower_grc) <= 1:
        return True

    return False


def _score_diorisis_line(
    norm_tokens: list[str],
    diorisis_lexicon: set[str] | None,
    diorisis_trigrams: set[tuple[str, str, str]] | None,
) -> float:
    if not diorisis_lexicon or not norm_tokens:
        return 1.0
    known_cnt = sum(1 for nt in norm_tokens if nt in diorisis_lexicon)
    known_ratio = known_cnt / len(norm_tokens)
    has_tri = False
    if diorisis_trigrams and len(norm_tokens) >= 3:
        has_tri = any(
            (norm_tokens[i], norm_tokens[i + 1], norm_tokens[i + 2]) in diorisis_trigrams
            for i in range(len(norm_tokens) - 2)
        )
    return round(min(1.0, known_ratio + (0.25 if has_tri else 0.0)), 3)


def parse_oct_volume(
    paths: list[Path],
    diorisis_lexicon: set[str] | None = None,
    diorisis_trigrams: set[tuple[str, str, str]] | None = None,
) -> list[OctLine]:
    raw_lines: list[str] = []
    for p in paths:
        raw_lines.extend(p.read_text(encoding="utf-8", errors="replace").splitlines())

    oct_lines: list[OctLine] = []
    pending_prefix = ""
    pending_from_idx: int | None = None
    pending_raw = ""

    lead_junk_re = re.compile(
        r"^[\s|¦·•.,;:—–\-ʼ᾽ʽ*\"'‘’“”\u1fbd-\u1fc1\u1fcd-\u1fcf\u1fdd-\u1fdf\u1fed-\u1fef\u1ffd\u1ffe]+"
    )
    lead_margin_re = re.compile(
        r"^(?:\d{1,3}\s*[a-eα-ε]?|[a-e]|ς|\d{1,2})\s+(?=[Α-Ωα-ωἀ-ῼA-Za-z\"'‘’“”*])"
    )
    trail_margin_re = re.compile(r"\s+(?:\d{1,3}\s*[a-eα-ε]?|[a-eα-ε]|5|10|15|20|25|Io|I5)\s*$")
    speaker_abbr_dot_re = re.compile(r"^[A-ZΑ-Ω'’]{1,5}\.\s*")
    speaker_abbr_alt_re = re.compile(r"^[A-ZΑ-Ω]{2,5}[,:]\s+(?=[Α-Ωα-ωἀ-ῼA-Za-z\"'‘’“”*])")
    solo_tail_punct_re = re.compile(r"[.;?!·:\"\'’”\]\)]+$")

    def _flush_pending_to_prev(tok_raw: str, tok_norm: str) -> None:
        """분철된 완전 단어를 앞줄(L1) 끝에 귀속합니다."""
        nonlocal pending_from_idx, pending_raw
        if not tok_norm:
            return
        if pending_from_idx is not None and 0 <= pending_from_idx < len(oct_lines):
            prev_ln = oct_lines[pending_from_idx]
            prev_ln.tokens.append(tok_raw)
            prev_ln.norm_tokens.append(tok_norm)
            prev_ln.diorisis_score = _score_diorisis_line(
                prev_ln.norm_tokens, diorisis_lexicon, diorisis_trigrams
            )
        else:
            oct_lines.append(
                OctLine(
                    idx=len(oct_lines),
                    raw=pending_raw,
                    tokens=[tok_raw],
                    norm_tokens=[tok_norm],
                    diorisis_score=_score_diorisis_line(
                        [tok_norm], diorisis_lexicon, diorisis_trigrams
                    ),
                )
            )

    for raw in raw_lines:
        s = raw.strip()
        if is_non_body_oct_line(s):
            continue

        s = lead_junk_re.sub("", s)
        s = lead_margin_re.sub("", s)
        s = trail_margin_re.sub("", s)
        s = lead_junk_re.sub("", s)
        s2 = speaker_abbr_dot_re.sub("", s, count=1)
        had_speaker = s2 != s
        if not had_speaker:
            s2 = speaker_abbr_alt_re.sub("", s, count=1)
            had_speaker = s2 != s
        s = lead_junk_re.sub("", s2).strip()
        if not s:
            continue

        is_solo_tail_line = False
        solo_merged_tok: tuple[str, str] | None = None

        if pending_prefix:
            parts = s.split(maxsplit=1)
            first_part = parts[0] if parts else ""
            rest_part = parts[1] if len(parts) > 1 else ""
            first_norm = normalize_greek(first_part, allow_latin_ocr=True)
            rest_norms = [
                nt for t in GREEK_WORD_RE.findall(rest_part)
                if (nt := normalize_greek(t, allow_latin_ocr=True))
            ]

            # (a) 분철 사이에 낀 여백 숫자 오인 잡음 행(예: 구두점 없는 1–2자 'σι', 'τι') 무시
            if (
                not rest_norms
                and not had_speaker
                and len(first_norm) <= 2
                and not solo_tail_punct_re.search(first_part)
            ):
                continue

            # (b) 화자 전환이거나 첫 글자가 대문자이면 거짓 하이픈(행말 오인 대시) → 앞줄에 원형 복원 후 비병합
            first_alpha = next((ch for ch in first_part if ch.isalpha()), "")
            is_false_hyphen = had_speaker or (bool(first_alpha) and first_alpha.isupper())

            if is_false_hyphen:
                p_norm = normalize_greek(pending_prefix, allow_latin_ocr=True)
                _flush_pending_to_prev(pending_prefix, p_norm)
                pending_prefix = ""
                pending_from_idx = None
                pending_raw = ""
            else:
                merged_raw = pending_prefix + first_part
                merged_norm = normalize_greek(merged_raw, allow_latin_ocr=True)
                # (c) 하이브리드 분기: 뒷줄이 뒷조각 하나로 끝나는 단독 종료 행인지 판별
                if not rest_norms and not TRAILING_WORD_HYPHEN_RE.search(first_part):
                    # 단독 뒷조각 종료 행 → 뒷줄(현재 행)에 귀속해 Burnet 행 번호 증발 방지
                    is_solo_tail_line = True
                    if merged_norm:
                        solo_merged_tok = (merged_raw, merged_norm)
                    s = ""
                else:
                    # 일반 분철 → 기본 앞줄 귀속 (완전 단어를 앞줄 L1 끝에 추가, 현재 행은 다음 단어부터)
                    _flush_pending_to_prev(merged_raw, merged_norm)
                    s = rest_part
                pending_prefix = ""
                pending_from_idx = None
                pending_raw = ""

        if is_solo_tail_line:
            if solo_merged_tok is not None:
                m_raw, m_norm = solo_merged_tok
                oct_lines.append(
                    OctLine(
                        idx=len(oct_lines),
                        raw=raw.strip(),
                        tokens=[m_raw],
                        norm_tokens=[m_norm],
                        diorisis_score=_score_diorisis_line(
                            [m_norm], diorisis_lexicon, diorisis_trigrams
                        ),
                        is_solo_hyphen_tail=True,
                    )
                )
            continue

        # 현재 행 어말 분철 하이픈 감지
        new_pending_prefix = ""
        m_hyph = TRAILING_WORD_HYPHEN_RE.search(s)
        if m_hyph and len(s) > 2:
            s_no_hyphen = s[: m_hyph.start()].rstrip()
            parts = s_no_hyphen.rsplit(maxsplit=1)
            if len(parts) == 2:
                s, new_pending_prefix = parts[0], parts[1]
            elif parts:
                new_pending_prefix = parts[0]
                s = ""

        raw_toks = GREEK_WORD_RE.findall(s)
        tokens: list[str] = []
        norm_tokens: list[str] = []
        for t in raw_toks:
            nt = normalize_greek(t, allow_latin_ocr=True)
            if nt:
                tokens.append(t)
                norm_tokens.append(nt)

        cur_line_idx: int | None = None
        if norm_tokens:
            cur_line_idx = len(oct_lines)
            oct_lines.append(
                OctLine(
                    idx=cur_line_idx,
                    raw=raw.strip(),
                    tokens=tokens,
                    norm_tokens=norm_tokens,
                    diorisis_score=_score_diorisis_line(
                        norm_tokens, diorisis_lexicon, diorisis_trigrams
                    ),
                    has_speaker_abbr=had_speaker,
                )
            )

        if new_pending_prefix:
            pending_prefix = new_pending_prefix
            pending_from_idx = cur_line_idx
            pending_raw = raw.strip()

    # 파일 끝 미처리 pending_prefix 정리
    if pending_prefix:
        p_norm = normalize_greek(pending_prefix, allow_latin_ocr=True)
        _flush_pending_to_prev(pending_prefix, p_norm)

    return oct_lines


def _quote_is_stichic(quote_node: etree._Element) -> bool:
    """
    <quote> 내부 첫 <l>의 met 속성이 정형시(dactylic/iambic/elegiac 등)인지 판별합니다.
    서정시(met="u", 예: 프로타고라스 시모니데스·고르기아스 핀다로스)는 False를 반환합니다.
    """
    l_elems = quote_node.findall(".//{*}l")
    if not l_elems:
        return False
    first_met = (l_elems[0].get("met") or "").strip().lower()
    if any(m in first_met for m in STICHIC_METERS):
        return True
    # met 속성이 비어 있더라도 내부 모든 <l>에 4어절 이상이고 어말 하이픈 분철이 없으면 정형시로 간주
    if not first_met:
        has_hyph = any(
            ("".join(el.itertext()).strip().endswith(("-", "‐", "‑", "¬")))
            for el in l_elems
        )
        if not has_hyph and all(len(GREEK_WORD_RE.findall("".join(el.itertext()))) >= 4 for el in l_elems):
            return True
    return False


def _is_paragraph_initial_said(node: etree._Element) -> bool:
    """<p> 직계 자식으로 문단 맨 앞에 오는 비병합(rend!='merge') <said>인지 판별합니다."""
    if node.get("rend") == "merge":
        return False
    parent = node.getparent()
    if parent is None or local_name(parent.tag) != "p":
        return False
    if parent.text and any(is_greek_letter(c) for c in parent.text):
        return False
    idx = parent.index(node)
    for sib in parent[:idx]:
        sl = local_name(sib.tag)
        if sl == "said":
            return False
        if sl not in SKIP_TAGS:
            if any(is_greek_letter(c) for c in "".join(sib.itertext())):
                return False
        if sib.tail and any(is_greek_letter(c) for c in sib.tail):
            return False
    return True




def _is_burnet_milestone_el(node: etree._Element) -> bool:
    return (
        local_name(node.tag) == "milestone"
        and (node.get("unit") or "").strip() == "line"
        and (node.get("ed") or "").strip() == "Burnet"
    )


def _join_stripped_milestone(prev_s: str, tail_s: str) -> str:
    """
    Burnet 마일스톤 제거 시 앞뒤 텍스트를 원문 공백 규칙에 맞게 재결합합니다.
    특히 'wordA—\n<milestone/>wordB'처럼 대시 직후 공백 없이 줄바꿈된 자리에서
    불필요한 공백('— ')이 유입되는 문제를 방지합니다.
    """
    m = re.search(r"([ \t]*)\r?\n[ \t]*$", prev_s)
    if not m:
        return prev_s + tail_s
    head = prev_s[: m.start()]
    pre_spaces = m.group(1)
    if not head:
        return tail_s
    if tail_s.startswith((" ", "\t", "\n", "\r")):
        return head + tail_s
    if not pre_spaces and head[-1] in ("—", "–", "―"):
        return head + tail_s
    if not pre_spaces and tail_s.startswith(("—", "–", "―")):
        return head + tail_s
    return head + " " + tail_s


def strip_existing_burnet_milestones(root: etree._Element) -> int:
    """
    입력 XML에 이미 주입된 <milestone unit="line" ed="Burnet" .../> 태그들을
    텍스트 앞뒤 공백·줄바꿈과 함께 깨끗하게 제거해 중복 주입을 방지합니다 (v17 대시 공백 보존).
    """
    removed = 0
    for ms in list(root.findall(".//{*}milestone")):
        if not _is_burnet_milestone_el(ms):
            continue
        parent = ms.getparent()
        if parent is None:
            continue
        idx = parent.index(ms)
        tail = ms.tail or ""
        if idx == 0:
            prev_txt = parent.text or ""
            parent.text = _join_stripped_milestone(prev_txt, tail)
        else:
            prev_sib = parent[idx - 1]
            prev_tail = prev_sib.tail or ""
            prev_sib.tail = _join_stripped_milestone(prev_tail, tail)
        parent.remove(ms)
        removed += 1
    return removed


# v17: 선택적 <bibl> 그리스 문자/약어 정규화 (--normalize-bibl 옵션용)
BIBL_NORMALIZE_RULES: list[tuple[re.Pattern[str], str]] = [
    (re.compile(r"\bηομ\.\s*ιλ\."), "Hom. Il."),
    (re.compile(r"\bηομ\.\s*οδ\."), "Hom. Od."),
    (re.compile(r"\bηες\.\s*ωδ\b"), "Hes. WD"),
    (re.compile(r"\bHom\.\s*Od(?!\.)\b"), "Hom. Od."),
    (re.compile(r"\bHom\.\s*Il(?!\.)\b"), "Hom. Il."),
]


def normalize_bibl_tags(root: etree._Element) -> int:
    """XML 본문 내 <bibl> 태그의 그리스 문자 오변환 및 누락 마침표를 정규화합니다."""
    changed = 0
    for el in root.findall(".//{*}bibl"):
        if not el.text:
            continue
        new_txt = el.text
        for pat, repl in BIBL_NORMALIZE_RULES:
            new_txt = pat.sub(repl, new_txt)
        if new_txt != el.text:
            el.text = new_txt
            changed += 1
    return changed


def extract_xml_tokens(
    root: etree._Element,
) -> tuple[list[XmlToken], list[str], VerseHints, SpeakerTurnHints]:
    """
    XML 본문에서 토큰열·절 순서와 함께 운문 구조 힌트(VerseHints) 및
    문단 시작 화자 전환 힌트(SpeakerTurnHints)를 추출합니다.
    """
    body = root.find(".//{*}text/{*}body")
    if body is None:
        body = root

    tokens: list[XmlToken] = []
    section_order: list[str] = []
    hard_breaks: set[int] = set()
    soft_breaks: set[int] = set()
    turn_starts: dict[int, int] = {}
    para_starts: set[int] = set()
    current_sec: str | None = None

    pending_hard = False
    pending_soft = False
    pending_para = False
    para_saw_ellipsis = False
    quote_stichic_stack: list[bool] = []
    quote_seen_first_l_stack: list[bool] = []
    # active paragraph-initial <said> stack: [first_tok_idx_or_None, word_count]
    said_turn_stack: list[list[int | None]] = []

    def add_text_tokens(node: etree._Element, text: str | None, is_tail: bool):
        nonlocal pending_hard, pending_soft, pending_para, para_saw_ellipsis
        if not text or current_sec is None:
            return
        found_greek = False
        for m in GREEK_WORD_RE.finditer(text):
            raw_tok = m.group(0)
            norm_tok = normalize_greek(raw_tok, allow_latin_ocr=False)
            if norm_tok:
                found_greek = True
                tok_idx = len(tokens)
                if pending_hard:
                    hard_breaks.add(tok_idx)
                    pending_hard = False
                    pending_soft = False
                elif pending_soft:
                    soft_breaks.add(tok_idx)
                    pending_soft = False
                if pending_para:
                    para_starts.add(tok_idx)
                    pending_para = False
                    para_saw_ellipsis = False
                if said_turn_stack:
                    top_said = said_turn_stack[-1]
                    if top_said[0] is None:
                        top_said[0] = tok_idx
                    top_said[1] = (top_said[1] or 0) + 1
                tokens.append(
                    XmlToken(
                        node=node,
                        is_tail=is_tail,
                        offset=m.start(),
                        raw=raw_tok,
                        norm=norm_tok,
                        sec_id=current_sec,
                    )
                )
        if pending_para and not found_greek and ("..." in text or "…" in text):
            para_saw_ellipsis = True

    def walk(node: etree._Element):
        nonlocal current_sec, pending_hard, pending_soft, pending_para, para_saw_ellipsis
        lname = local_name(node.tag)
        if lname == "milestone":
            u_attr = (node.get("unit") or "").strip()
            if u_attr == "section":
                sec_n = (node.get("n") or "").strip()
                if sec_n:
                    current_sec = sec_n
                    pending_para = False
                    para_saw_ellipsis = False
                    if not section_order or section_order[-1] != sec_n:
                        section_order.append(sec_n)
            elif u_attr == "para" and current_sec is not None:
                # v14: <para/>...<para/> (그리스어 토큰 없는 침묵 표기, 예: Apology 멜레토스)는 줄바꿈 취소
                if pending_para and para_saw_ellipsis:
                    pending_para = False
                    para_saw_ellipsis = False
                else:
                    pending_para = True
                    para_saw_ellipsis = False

        entered_verse_quote = False
        is_split_verse_cont_l = False
        if lname == "quote" and node.find(".//{*}l") is not None:
            entered_verse_quote = True
            quote_stichic_stack.append(_quote_is_stichic(node))
            quote_seen_first_l_stack.append(False)

        if lname == "l":
            # v17: 삽입동사(φησίν 등)로 두 <quote>로 갈라진 동일 운문 시행의 후반부(<l><gap reason="lost"/>...) 판별
            if (
                quote_stichic_stack
                and not quote_seen_first_l_stack[-1]
                and not (node.text or "").strip()
                and len(node) > 0
                and local_name(node[0].tag) == "gap"
                and (node[0].get("reason") or "").strip() == "lost"
            ):
                q_parent = node.getparent()
                if q_parent is not None and local_name(q_parent.tag) == "quote":
                    gp = q_parent.getparent()
                    if gp is not None:
                        q_idx = gp.index(q_parent)
                        # 직전 형제(또는 <bibl> 건너뛴 형제)가 짧은 삽입동사(<=2어절)를 사이에 둔 이전 <quote type="verse">인지 확인
                        j_prev = q_idx - 1
                        inter_words: list[str] = []
                        while j_prev >= 0 and local_name(gp[j_prev].tag) in ("bibl", "milestone"):
                            if gp[j_prev].tail:
                                inter_words.extend(GREEK_WORD_RE.findall(gp[j_prev].tail))
                            j_prev -= 1
                        if j_prev >= 0 and local_name(gp[j_prev].tag) == "quote" and gp[j_prev].find(".//{*}l") is not None:
                            if gp[j_prev].tail:
                                inter_words.extend(GREEK_WORD_RE.findall(gp[j_prev].tail))
                            prev_ls = gp[j_prev].findall(".//{*}l")
                            prev_last_words = GREEK_WORD_RE.findall("".join(prev_ls[-1].itertext())) if prev_ls else []
                            if 1 <= len(inter_words) <= 2 and len(prev_last_words) <= 4:
                                is_split_verse_cont_l = True

            if quote_stichic_stack:
                is_first_l = not quote_seen_first_l_stack[-1]
                quote_seen_first_l_stack[-1] = True
                if is_split_verse_cont_l:
                    pass
                elif is_first_l or quote_stichic_stack[-1]:
                    pending_hard = True
                else:
                    pending_soft = True
            else:
                # <quote> 없이 단독 <l>인 경우
                met = (node.get("met") or "").strip().lower()
                if any(m in met for m in STICHIC_METERS) or not met:
                    pending_hard = True
                else:
                    pending_soft = True

        entered_p_said = False
        if lname == "said" and _is_paragraph_initial_said(node):
            entered_p_said = True
            said_turn_stack.append([None, 0])

        if lname not in SKIP_TAGS:
            add_text_tokens(node, node.text, is_tail=False)
            for child in node:
                walk(child)

        if entered_p_said:
            first_ti, w_cnt = said_turn_stack.pop()
            if first_ti is not None and (w_cnt or 0) > 0:
                turn_starts[first_ti] = int(w_cnt or 0)

        if entered_verse_quote:
            quote_stichic_stack.pop()
            quote_seen_first_l_stack.pop()
            # v17: </quote> 직후 짧은 삽입동사(φησίν 등) 뒤에 <quote><l><gap reason="lost"/>로 시행이 이어지면 줄바꿈 보류
            is_split_verse_mid = False
            parent_q = node.getparent()
            if parent_q is not None:
                q_idx = parent_q.index(node)
                j_nxt = q_idx + 1
                inter_w = list(GREEK_WORD_RE.findall(node.tail or ""))
                while j_nxt < len(parent_q) and local_name(parent_q[j_nxt].tag) in ("bibl", "milestone"):
                    if parent_q[j_nxt].tail:
                        inter_w.extend(GREEK_WORD_RE.findall(parent_q[j_nxt].tail))
                    j_nxt += 1
                if j_nxt < len(parent_q) and local_name(parent_q[j_nxt].tag) == "quote":
                    nxt_ls = parent_q[j_nxt].findall(".//{*}l")
                    if (
                        nxt_ls
                        and not (nxt_ls[0].text or "").strip()
                        and len(nxt_ls[0]) > 0
                        and local_name(nxt_ls[0][0].tag) == "gap"
                        and (nxt_ls[0][0].get("reason") or "").strip() == "lost"
                        and 1 <= len(inter_w) <= 2
                    ):
                        is_split_verse_mid = True
            if not is_split_verse_mid:
                # 블록 운문 </quote> 직후 산문(또는 다음 운문 연결어 'καὶ—')의 첫 토큰은 새 Burnet 행
                pending_hard = True

        add_text_tokens(node, node.tail, is_tail=True)

    walk(body)
    return (
        tokens,
        section_order,
        VerseHints(hard_breaks=hard_breaks, soft_breaks=soft_breaks),
        SpeakerTurnHints(turn_starts=turn_starts, para_starts=para_starts),
    )


def _ancestor_block(node: etree._Element) -> etree._Element | None:
    cur: etree._Element | None = node
    while cur is not None:
        if local_name(cur.tag) in ("said", "p", "l"):
            return cur
        cur = cur.getparent()
    return None


def _has_turn_or_sentence_break_between(t0: XmlToken, t1: XmlToken) -> bool:
    if _ancestor_block(t0.node) is not _ancestor_block(t1.node):
        return True
    src_text = (t0.node.tail if t0.is_tail else t0.node.text) or ""
    end_t0 = t0.offset + len(t0.raw)
    if t0.node is t1.node and t0.is_tail == t1.is_tail:
        between = src_text[end_t0 : t1.offset]
    else:
        between = src_text[end_t0 : end_t0 + 12]
    return bool(re.search(r"[.;?!·—]", between))


def apply_verse_hints_to_section(
    sec_anchors: list[tuple[int, int]],
    xs: int,
    xe: int,
    verse_hints: VerseHints,
) -> list[tuple[int, int]]:
    """
    절 [xs, xe) 내 DjVu 기반 앵커 목록에 XML 운문 구조 힌트를 병합합니다.
    - hard_breaks (블록 운문 시작, 정형시 <l> 시작, </quote> 직후 첫 토큰):
      1) 이미 ±2어절 이내에 DjVu 앵커가 있으면 그 앵커를 정확한 운문 경계(h)로 스냅합니다
         (단, 다른 hard_break와 충돌하는 앵커는 건드리지 않음).
      2) ±2어절 이내에 앵커가 전혀 없으면 (OCR 손상/짧은 연결행 'καὶ—' 등) h에 새 앵커를 삽입합니다.
    - soft_breaks (서정시 met="u" 내부 <l>):
      이미 ±1어절 이내에 DjVu 앵커가 있을 때만 정확한 <l> 시작으로 미세 스냅합니다.
    """
    hard_in_sec = sorted(h for h in verse_hints.hard_breaks if xs < h < xe)
    soft_in_sec = sorted(s for s in verse_hints.soft_breaks if xs < s < xe)
    if not hard_in_sec and not soft_in_sec:
        return sec_anchors

    hard_set = set(hard_in_sec) | {xs}
    anchors = list(sec_anchors)

    # 1) Hard breaks: snap nearest non-hard anchor within +-2, or insert
    for h in hard_in_sec:
        if any(lx == h for lx, _ in anchors):
            continue
        # ±2어절 내 스냅 가능한 후보 탐색 (이미 다른 hard_break에 고정된 앵커는 제외)
        best_i = -1
        best_dist = 99
        for i, (lx, _) in enumerate(anchors):
            if lx in hard_set:
                continue
            d = abs(lx - h)
            if d <= 2 and d < best_dist:
                best_dist = d
                best_i = i
        if best_i != -1:
            anchors[best_i] = (h, anchors[best_i][1])
        else:
            anchors.append((h, -1))

    # 2) Soft breaks: snap only if an anchor already exists within +-1 (never fabricate new lyric breaks)
    for s in soft_in_sec:
        if any(lx == s for lx, _ in anchors):
            continue
        for i, (lx, _) in enumerate(anchors):
            if lx in hard_set:
                continue
            if abs(lx - s) == 1:
                anchors[i] = (s, anchors[i][1])
                break

    # 중복 위치 제거 및 정렬
    dedup: dict[int, int] = {}
    for lx, l_id in anchors:
        if lx not in dedup or (dedup[lx] < 0 and l_id >= 0):
            dedup[lx] = l_id
    return sorted(dedup.items(), key=lambda p: p[0])


def apply_speaker_turn_hints_to_section(
    sec_anchors: list[tuple[int, int]],
    xs: int,
    xe: int,
    x_toks: list[XmlToken],
    speaker_hints: SpeakerTurnHints,
    verse_hints: VerseHints,
) -> list[tuple[int, int]]:
    """
    Burnet OCT가 화자 전환마다 줄을 바꾸는 대화편(다어절 <p><said> 일치율 >= 95%)에서
    OCR 소실로 누락된 <p><said> 시작점에 Burnet 행 경계를 보완합니다.
    - 이미 ±0에 앵커가 있으면 유지합니다.
    - 2어절 이상 발화에서 첫 단어만 OCR로 깨져 앵커가 s+1로 1어절 밀린 경우(문장/화자 경계 없음)
      s+1을 s로 스냅 보정합니다.
    - 그 외 누락된 화자 전환 시작점 s에는 새 앵커 (s, -1)을 삽입합니다.
    """
    turns_in_sec = sorted(
        (pos, wc) for pos, wc in speaker_hints.turn_starts.items() if xs < pos < xe
    )
    if not turns_in_sec:
        return sec_anchors

    protected = (
        {xs}
        | {h for h in verse_hints.hard_breaks if xs <= h < xe}
        | {pos for pos, _ in turns_in_sec}
    )
    anchors = list(sec_anchors)

    for s, wc in turns_in_sec:
        if any(lx == s for lx, _ in anchors):
            continue
        snapped = False
        if wc >= 2 and s + 1 < xe and (s + 1) not in protected:
            for i, (lx, l_id) in enumerate(anchors):
                if lx == s + 1 and not _has_turn_or_sentence_break_between(
                    x_toks[s], x_toks[s + 1]
                ):
                    anchors[i] = (s, l_id)
                    snapped = True
                    break
        if not snapped:
            anchors.append((s, -1))

    dedup: dict[int, int] = {}
    for lx, l_id in anchors:
        if lx not in dedup or (dedup[lx] < 0 and l_id >= 0):
            dedup[lx] = l_id
    return sorted(dedup.items(), key=lambda p: p[0])


def _slice_char_len(x_toks: list[XmlToken], a: int, b: int) -> int:
    if b <= a:
        return 0
    return sum(len(x_toks[i].raw) for i in range(a, b)) + max(0, b - a - 1)


def _has_sentence_end_in_span(x_toks: list[XmlToken], a: int, b: int) -> bool:
    """토큰 구간 [a, b) 내부(또는 b-1 직후)에 문장 종결 부호(.;?!·)가 있는지 판별합니다."""
    for i in range(a, b):
        t = x_toks[i]
        src = (t.node.tail if t.is_tail else t.node.text) or ""
        end_i = t.offset + len(t.raw)
        after = src[end_i : end_i + 3]
        if re.search(r"[.;?!·]", t.raw + after):
            return True
    return False


def apply_para_hints_to_section(
    sec_anchors: list[tuple[int, int]],
    xs: int,
    xe: int,
    x_toks: list[XmlToken],
    para_starts: set[int],
    verse_hints: VerseHints,
    insert_missing: bool = True,
) -> list[tuple[int, int]]:
    """
    v14: <milestone unit="para"/> 기반 Burnet 행 경계 스냅 및 누락 보완:
    1) (v13 3-A 스냅) <para/> 직후 1~3어절(<=18자, 문장 미종결)만 앞 행 끝에 남고
       다음 Burnet 행이 그 직후로 밀린 경우(보정 후 행 길이 <=64자) 해당 앵커를 p로 스냅
    2) (v14 누락 삽입) insert_missing=True(대화편 <para/> 일치율 >= 90%)인 경우,
       OCR 소실로 누락된 단독 짧은 응답(예: <para/>ἔγωγε.<para/>) 등 미일치 <para/>에
       새 Burnet 행 경계 (p, -1)을 삽입
    """
    paras_in_sec = sorted(p for p in para_starts if xs < p < xe)
    if not paras_in_sec:
        return sec_anchors

    protected = {xs} | {h for h in verse_hints.hard_breaks if xs <= h < xe} | set(paras_in_sec)
    anchors = sorted(sec_anchors, key=lambda pair: pair[0])

    for p in paras_in_sec:
        if any(lx == p for lx, _ in anchors):
            continue
        snapped = False
        # 1) 3-A 밀림 스냅 시도
        for i, (lx, l_id) in enumerate(anchors):
            if lx <= p:
                continue
            if lx - p > 3 or lx in protected:
                break
            aft_len = _slice_char_len(x_toks, p, lx)
            next_end = anchors[i + 1][0] if i + 1 < len(anchors) else xe
            new_line_len = _slice_char_len(x_toks, p, next_end)
            if (
                aft_len <= 18
                and new_line_len <= 64
                and not _has_sentence_end_in_span(x_toks, p, lx)
            ):
                anchors[i] = (p, l_id)
                snapped = True
            break
        # 2) 스냅되지 않았으면 누락된 <para/> 행 경계 삽입
        if not snapped and insert_missing:
            anchors.append((p, -1))
            anchors.sort(key=lambda pair: pair[0])

    dedup: dict[int, int] = {}
    for lx, l_id in anchors:
        if lx not in dedup or (dedup[lx] < 0 and l_id >= 0):
            dedup[lx] = l_id
    return sorted(dedup.items(), key=lambda p: p[0])


def _has_tight_dash_before_token(tok: XmlToken) -> bool:
    """토큰 직전에 공백 없이 em/en-dash(—/–/―)가 바로 붙어 있는지 판별합니다 (예: ἀποδέχεσθαι—ἔτι)."""
    src = (tok.node.tail if tok.is_tail else tok.node.text) or ""
    if tok.offset > 0 and src[tok.offset - 1] in ("—", "–", "―"):
        return True
    return False


def _is_inline_said_first_token(tok: XmlToken) -> bool:
    """Parmenides 등 인라인 <said> (<said> 내부의 자식 <said>)의 맨 첫 토큰인지 판별합니다."""
    if tok.is_tail or local_name(tok.node.tag) != "said":
        return False
    parent = tok.node.getparent()
    if parent is None or local_name(parent.tag) != "said":
        return False
    txt_before = (tok.node.text or "")[: tok.offset]
    return not txt_before.strip()


def _token_followed_by_punct(tok: XmlToken, punct_chars: str) -> bool:
    src = (tok.node.tail if tok.is_tail else tok.node.text) or ""
    end_pos = tok.offset + len(tok.raw)
    after = src[end_pos : end_pos + 3]
    if any(ch in punct_chars for ch in after):
        return True
    # 인라인 태그(<del>, <add>, <q>, <term> 등) 끝 토큰 바로 뒤 닫는 태그 바깥(tail) 구두점도 확인
    if not tok.is_tail and not src[end_pos:].strip():
        tail_after = (tok.node.tail or "")[:3]
        if any(ch in punct_chars for ch in tail_after):
            return True
    return False


def apply_v17_boundary_refinements_to_section(
    sec_anchors: list[tuple[int, int]],
    xs: int,
    xe: int,
    x_toks: list[XmlToken],
    oct_lines: list[OctLine],
    line_token_index: dict[str, list[tuple[int, int]]],
    verse_hints: VerseHints,
    speaker_hints: SpeakerTurnHints,
) -> list[tuple[int, int]]:
    """
    v17: v16/v16r/v17 전수 PDF 검수에서 도출된 5가지 경계 보정 규칙을
    미잠금(non-override) 절에 자동 적용합니다.
    1) 대시 결합(wordA—wordB) 행말 1어절 오버슈트 스냅 (길이 >= 55자)
    2) 인라인 <said> 전환 직후 1어절 오버슈트 스냅 (길이 >= 62자, Parmenides 패턴)
    3) 발화·문단 말미(</said></p>, <para/>) 1~3어절 잔여 행 흡수 분할 (길이 >= 62자)
    4) 스테파누스 절 말미 1어절 고립(고아) 행 앞줄 병합
    5) 장행(>= 65자) 말미 구두점·소사 1~2어절 백트래킹
    """
    if not sec_anchors:
        return sec_anchors

    anchors = sorted(sec_anchors, key=lambda p: p[0])
    hard_protected = (
        {xs}
        | {h for h in verse_hints.hard_breaks if xs <= h < xe}
        | {p for p in speaker_hints.para_starts if xs <= p < xe}
        | {t for t in speaker_hints.turn_starts if xs <= t < xe}
    )

    def _djvu_confirms_start(tok_norm: str) -> bool:
        return any(
            _is_line_start_token(oct_lines[li].norm_tokens, pi)
            for li, pi in line_token_index.get(tok_norm, ())
        )

    def _djvu_confirms_end(tok_norm: str) -> bool:
        return any(
            _is_line_end_token(oct_lines[li].norm_tokens, pi)
            for li, pi in line_token_index.get(tok_norm, ())
        )

    # Pass 1 & 2: 행말 대시 결합(wordA—wordB) 및 인라인 <said> 1어절 오버슈트 스냅
    for i in range(len(anchors) - 1):
        cur_lx = anchors[i][0]
        nxt_lx, nxt_lid = anchors[i + 1]
        if nxt_lx in hard_protected or nxt_lx - cur_lx <= 2:
            continue
        cur_len = _slice_char_len(x_toks, cur_lx, nxt_lx)
        nxt_end = anchors[i + 2][0] if i + 2 < len(anchors) else xe
        last_tok = x_toks[nxt_lx - 1]

        # Rule 1: 길이 >= 55자 + 마지막 토큰 직전에 공백 없는 대시(—/–)
        if cur_len >= 55 and _has_tight_dash_before_token(last_tok):
            new_cur_len = _slice_char_len(x_toks, cur_lx, nxt_lx - 1)
            new_nxt_len = _slice_char_len(x_toks, nxt_lx - 1, nxt_end)
            if new_cur_len >= 38 and new_nxt_len <= 63:
                if cur_len >= 60 or _djvu_confirms_start(last_tok.norm) or _djvu_confirms_end(x_toks[nxt_lx - 2].norm):
                    anchors[i + 1] = (nxt_lx - 1, nxt_lid)
                    continue

        # Rule 2: 길이 >= 62자 + 인라인 <said> 전환 첫 어절 오버슈트 (예: </said> <said>οὔ)
        if cur_len >= 62 and _is_inline_said_first_token(last_tok):
            if nxt_lx < nxt_end and _ancestor_block(last_tok.node) is _ancestor_block(x_toks[nxt_lx].node):
                new_nxt_len = _slice_char_len(x_toks, nxt_lx - 1, nxt_end)
                if new_nxt_len <= 63:
                    anchors[i + 1] = (nxt_lx - 1, nxt_lid)
                    continue

    # Pass 3: 장행(>= 65자) 말미 구두점·소사 1~2어절 백트래킹
    for i in range(len(anchors) - 1):
        cur_lx = anchors[i][0]
        nxt_lx, nxt_lid = anchors[i + 1]
        if nxt_lx in hard_protected or nxt_lx - cur_lx <= 4:
            continue
        cur_len = _slice_char_len(x_toks, cur_lx, nxt_lx)
        if cur_len < 65:
            continue
        nxt_end = anchors[i + 2][0] if i + 2 < len(anchors) else xe
        best_shift = 0
        for shift in (1, 2):
            cand = nxt_lx - shift
            if cand <= cur_lx + 2:
                break
            c_len = _slice_char_len(x_toks, cur_lx, cand)
            n_len = _slice_char_len(x_toks, cand, nxt_end)
            if 48 <= c_len <= 62 and n_len <= 62:
                if _token_followed_by_punct(x_toks[cand - 1], ".;,·—") or _djvu_confirms_start(x_toks[cand].norm):
                    best_shift = shift
                    break
        if best_shift:
            anchors[i + 1] = (nxt_lx - best_shift, nxt_lid)

    # Pass 4: 발화·문단 말미(</said></p>, <para/>) 1~3어절 잔여 행 흡수 분할
    i = 0
    while i < len(anchors):
        cur_lx = anchors[i][0]
        nxt_lx = anchors[i + 1][0] if i + 1 < len(anchors) else xe
        cur_len = _slice_char_len(x_toks, cur_lx, nxt_lx)
        at_block_end = (
            nxt_lx < xe
            and (
                nxt_lx in speaker_hints.para_starts
                or nxt_lx in speaker_hints.turn_starts
                or _ancestor_block(x_toks[nxt_lx - 1].node) is not _ancestor_block(x_toks[nxt_lx].node)
            )
        )
        if cur_len >= 62 and at_block_end and (nxt_lx - cur_lx) >= 5:
            if _token_followed_by_punct(x_toks[nxt_lx - 1], ".;?!"):
                split_pos = -1
                for tail_k in (1, 2, 3):
                    cand = nxt_lx - tail_k
                    if cand <= cur_lx + 3:
                        break
                    main_len = _slice_char_len(x_toks, cur_lx, cand)
                    tail_len = _slice_char_len(x_toks, cand, nxt_lx)
                    if 48 <= main_len <= 61 and tail_len <= 22:
                        if cur_len >= 65 or _djvu_confirms_start(x_toks[cand].norm):
                            split_pos = cand
                            break
                if split_pos != -1 and not any(lx == split_pos for lx, _ in anchors):
                    anchors.insert(i + 1, (split_pos, -1))
                    i += 1
        i += 1

    # Pass 5: 스테파누스 절 말미 1어절 고립(고아) 행 자동 병합
    if len(anchors) >= 2:
        last_lx, _ = anchors[-1]
        prev_lx, _ = anchors[-2]
        if (
            (xe - last_lx) == 1
            and last_lx not in hard_protected
            and last_lx not in verse_hints.soft_breaks
        ):
            orphan_tok = x_toks[last_lx]
            if (
                len(orphan_tok.raw) <= 9
                and not _token_followed_by_punct(orphan_tok, ".;?!·—")
                and _slice_char_len(x_toks, prev_lx, xe) <= 62
            ):
                anchors.pop()

    dedup: dict[int, int] = {}
    for lx, l_id in anchors:
        if lx not in dedup or (dedup[lx] < 0 and l_id >= 0):
            dedup[lx] = l_id
    return sorted(dedup.items(), key=lambda p: p[0])


def longest_increasing_pairs(pairs: list[tuple[int, int]]) -> list[tuple[int, int]]:
    if not pairs:
        return []
    pairs.sort(key=lambda p: (p[0], p[1]))
    dedup: list[tuple[int, int]] = []
    for x, y in pairs:
        if not dedup or dedup[-1][0] < x:
            dedup.append((x, y))
    ys = [p[1] for p in dedup]
    tails: list[int] = []
    tails_idx: list[int] = []
    prev = [-1] * len(ys)
    for i, y in enumerate(ys):
        pos = bisect.bisect_left(tails, y)
        if pos == len(tails):
            tails.append(y)
            tails_idx.append(i)
        else:
            tails[pos] = y
            tails_idx[pos] = i
        if pos > 0:
            prev[i] = tails_idx[pos - 1]
    res: list[tuple[int, int]] = []
    cur = tails_idx[-1]
    while cur != -1:
        res.append(dedup[cur])
        cur = prev[cur]
    res.reverse()
    return res


def _is_strong_token_match(xw: str, ow: str) -> bool:
    if xw == ow:
        return True
    if len(xw) >= 3 and len(ow) >= 3:
        if xw.endswith(ow) or ow.endswith(xw):
            return True
        if SequenceMatcher(None, xw, ow, autojunk=False).ratio() >= 0.65:
            return True
    return False


def global_align_sequences(
    x_norms: list[str],
    o_norms: list[str],
    diorisis_trigrams: set[tuple[str, str, str]] | None = None,
) -> tuple[dict[int, int], set[int]]:
    n, m = len(x_norms), len(o_norms)
    anchors: list[tuple[int, int]] = []

    for k in (5, 4, 3):
        if n < k or m < k:
            continue
        x_grams: dict[tuple[str, ...], list[int]] = defaultdict(list)
        for i in range(n - k + 1):
            x_grams[tuple(x_norms[i : i + k])].append(i)
        o_grams: dict[tuple[str, ...], list[int]] = defaultdict(list)
        for j in range(m - k + 1):
            o_grams[tuple(o_norms[j : j + k])].append(j)
        raw_pairs = []
        for g, xi_list in x_grams.items():
            if len(xi_list) == 1 and len(o_grams.get(g, ())) == 1:
                if k == 3 and diorisis_trigrams and g not in diorisis_trigrams:
                    continue
                raw_pairs.append((xi_list[0], o_grams[g][0]))
        if len(raw_pairs) >= max(5, n // 40):
            anchors = longest_increasing_pairs(raw_pairs)
            break

    full_anchors = [(0, 0)]
    for x_p, o_p in anchors:
        if x_p > full_anchors[-1][0] and o_p > full_anchors[-1][1]:
            full_anchors.append((x_p, o_p))
    if full_anchors[-1] != (n, m):
        full_anchors.append((n, m))

    o_to_x: dict[int, int] = {}
    o_strong: set[int] = set()
    for idx in range(len(full_anchors) - 1):
        x1, o1 = full_anchors[idx]
        x2, o2 = full_anchors[idx + 1]
        if x2 <= x1 or o2 <= o1:
            continue
        sm = SequenceMatcher(None, x_norms[x1:x2], o_norms[o1:o2], autojunk=False)
        for tag, i1, i2, j1, j2 in sm.get_opcodes():
            if tag == "equal":
                for off in range(i2 - i1):
                    oi = o1 + j1 + off
                    xi = x1 + i1 + off
                    o_to_x[oi] = xi
                    o_strong.add(oi)
            elif tag == "replace":
                span = min(i2 - i1, j2 - j1)
                for off in range(span):
                    oi = o1 + j1 + off
                    xi = x1 + i1 + off
                    o_to_x[oi] = xi
                    if _is_strong_token_match(x_norms[xi], o_norms[oi]):
                        o_strong.add(oi)
    return o_to_x, o_strong


def resolve_volume_line_starts(
    oct_lines: list[OctLine],
    line_first_o: dict[int, int],
    max_o_bound: int,
    vol_o_to_x: dict[int, int],
    vol_o_strong: set[int],
    vol_x_norms: list[str],
    vol_speaker_turn_gxs: set[int] | None = None,
) -> list[tuple[int, int]]:
    resolved: list[tuple[int, int]] = []
    prev_end_gx: int | None = None
    prev_unmapped_tail = 0

    for ln in oct_lines:
        o0 = line_first_o[ln.idx]
        if o0 >= max_o_bound:
            break
        n_tok = len(ln.norm_tokens)

        strong_mapped = [
            (k, vol_o_to_x[o0 + k])
            for k in range(n_tok)
            if (o0 + k) in vol_o_strong
        ]
        if not strong_mapped:
            # v12: 1~2어절 짧은 화자 응답(예: ΕΥΘ. Ἔγωγε. / ΚΛ. Ναί.)이 OCR 왜곡으로
            # o_strong(<0.65 또는 2글자)에서 탈락한 경우를 안전 조건 하에 구제
            if n_tok <= 2:
                weak_mapped = [
                    (k, vol_o_to_x[o0 + k])
                    for k in range(n_tok)
                    if (o0 + k) in vol_o_to_x
                ]
                if weak_mapped:
                    wk0, wgx0 = weak_mapped[0]
                    wlast_k, wlast_gx = weak_mapped[-1]
                    tight_after_prev = (
                        prev_end_gx is None or (0 <= wgx0 - (prev_end_gx + 1) <= 1)
                    )
                    best_sim = max(
                        SequenceMatcher(
                            None, vol_x_norms[gx_c], ln.norm_tokens[k_c], autojunk=False
                        ).ratio()
                        for k_c, gx_c in weak_mapped
                    )
                    is_xml_turn = bool(vol_speaker_turn_gxs and wgx0 in vol_speaker_turn_gxs)
                    if tight_after_prev and (
                        (ln.has_speaker_abbr and (best_sim >= 0.40 or is_xml_turn))
                        or (best_sim >= 0.50 and prev_end_gx is not None and wgx0 == prev_end_gx + 1)
                    ):
                        resolved.append((wgx0, ln.idx))
                        prev_end_gx = wlast_gx
                        prev_unmapped_tail = (n_tok - 1) - wlast_k
            continue

        ks, gxs = strong_mapped[0]
        last_k, last_gx = strong_mapped[-1]

        t0 = ln.norm_tokens[0]
        is_hyphen_tail_t0 = False
        if ks == 0:
            xw0 = vol_x_norms[gxs]
            if len(t0) >= 3 and len(xw0) > len(t0) + 1 and xw0.endswith(t0):
                is_hyphen_tail_t0 = True
        elif ks == 1 and gxs > 0:
            xw_prev = vol_x_norms[gxs - 1]
            if len(t0) >= 3 and len(xw_prev) > len(t0) + 1 and xw_prev.endswith(t0):
                is_hyphen_tail_t0 = True

        if is_hyphen_tail_t0:
            if ln.is_solo_hyphen_tail or n_tok == 1:
                # v11 하이브리드: 단독 뒷조각 종료 행(OCR에서 앞줄 하이픈이 누락된 경우 포함)은 뒷줄 귀속
                start_gx: int | None = gxs
            elif ks == 0:
                if len(strong_mapped) >= 2:
                    start_gx = strong_mapped[1][1]
                elif gxs + 1 < len(vol_x_norms):
                    start_gx = gxs + 1
                else:
                    start_gx = None
            else:
                start_gx = gxs
        elif ks == 0:
            start_gx = gxs
        elif ks <= 4:
            if prev_end_gx is not None:
                gap = gxs - (prev_end_gx + 1)
                if gap <= 0:
                    start_gx = gxs
                elif gap <= ks:
                    claim_prev = min(prev_unmapped_tail, gap)
                    claim_cur = gap - claim_prev
                    start_gx = gxs - claim_cur
                else:
                    start_gx = max(prev_end_gx + 1, gxs - ks)
            else:
                start_gx = max(0, gxs - ks)
        else:
            start_gx = None
            if prev_end_gx is not None:
                gap = gxs - (prev_end_gx + 1)
                if 0 <= gap <= ks:
                    claim_prev = min(prev_unmapped_tail, gap)
                    start_gx = gxs - (gap - claim_prev)

        if start_gx is not None:
            if prev_end_gx is not None and start_gx <= prev_end_gx and ks > 0:
                start_gx = gxs
            resolved.append((start_gx, ln.idx))

        prev_end_gx = last_gx
        prev_unmapped_tail = (n_tok - 1) - last_k

    return resolved


def append_revision_change(
    root: etree._Element, ns: str, who: str, when: str, desc: str
) -> None:
    header = root.find(f"{{{ns}}}teiHeader")
    if header is None:
        header = etree.Element(f"{{{ns}}}teiHeader")
        header.text = "\n    "
        header.tail = "\n  "
        root.insert(0, header)

    rev_desc = header.find(f"{{{ns}}}revisionDesc")
    if rev_desc is None:
        rev_desc = etree.SubElement(header, f"{{{ns}}}revisionDesc")
        rev_desc.text = "\n      "
        rev_desc.tail = "\n  "

    # v13: 동일한 Burnet 마일스톤 작업 기록이 이미 있으면 중복 추가하지 않고 날짜(when)만 갱신
    desc_stripped = desc.strip()
    for existing in rev_desc.findall(f"{{{ns}}}change"):
        ex_txt = (existing.text or "").strip()
        if ex_txt == desc_stripped or (
            desc_stripped == CHANGE_DESC
            and "Burnet" in ex_txt
            and 'ed="Burnet"' in ex_txt
        ):
            existing.set("when", when)
            return

    change_el = etree.Element(f"{{{ns}}}change", who=who, when=when)
    change_el.text = desc

    if len(rev_desc) == 0:
        if not (rev_desc.text and rev_desc.text.strip()):
            rev_desc.text = "\n      "
        change_el.tail = "\n    "
    else:
        change_el.tail = "\n      "

    rev_desc.insert(0, change_el)


LEGACY_XML_NAME_RE = re.compile(
    r"^(tlg0059\.tlg\d{3}\.perseus-grc\d+)(?: [A-Za-z0-9]+)+(\.xml)$"
)


def canonical_override_filename(fname: str) -> str:
    return LEGACY_XML_NAME_RE.sub(r"\1\2", fname.strip())


def load_manual_overrides(overrides_path: Path | None) -> dict[tuple[str, str], dict]:
    if overrides_path is None or not overrides_path.exists():
        return {}
    data = json.loads(overrides_path.read_text(encoding="utf-8"))
    parsed: dict[tuple[str, str], dict] = {}
    if isinstance(data, dict):
        meta = data.get("_meta")
        if isinstance(meta, dict) and not meta.get("include_del_tokens", False):
            print(
                f"  [경고] {overrides_path.name}은 구버전(include_del_tokens=False)입니다. "
                "<del> 포함 섹션에서 앵커가 어긋날 수 있으니 v13 overrides JSON 사용을 권장합니다."
            )
        for k, v in data.items():
            if "::" in k and isinstance(v, dict):
                fname, sec = k.split("::", 1)
                parsed[(canonical_override_filename(fname), sec.strip())] = v
    return parsed


def resolve_override_anchors(
    x_toks: list[XmlToken],
    xs: int,
    xe: int,
    ov: dict,
) -> list[tuple[int, str]]:
    sec_toks = x_toks[xs:xe]
    n_toks = len(sec_toks)
    if n_toks == 0:
        return []
    norms = [t.norm for t in sec_toks]
    resolved: list[tuple[int, str]] = []

    for item in ov.get("lines", []):
        idx = int(item.get("token_idx", 0))
        label = str(item.get("n", "")).strip()
        p_norms = item.get("prev_norms") or []
        n_norms = item.get("next_norms") or []

        def score_at(pos: int) -> int:
            if pos < 0 or pos >= n_toks:
                return -1
            sc = 0
            for k, wn in enumerate(n_norms):
                if pos + k < n_toks and norms[pos + k] == wn:
                    sc += 4 if k == 0 else 2
            for k, wp in enumerate(reversed(p_norms)):
                if pos - 1 - k >= 0 and norms[pos - 1 - k] == wp:
                    sc += 2 if k == 0 else 1
            return sc

        max_possible = (4 + 2 * max(0, len(n_norms) - 1) if n_norms else 0) + (
            2 + max(0, len(p_norms) - 1) if p_norms else 0
        )
        sc0 = score_at(idx)
        if 0 <= idx < n_toks and sc0 == max_possible:
            best_p = idx
        else:
            best_p, best_s = idx, sc0
            for cand in range(max(0, idx - 8), min(n_toks, idx + 9)):
                s = score_at(cand)
                if s > best_s or (s == best_s and abs(cand - idx) < abs(best_p - idx)):
                    best_p, best_s = cand, s
            best_p = max(0, min(n_toks - 1, best_p))
        if resolved and (xs + best_p) <= resolved[-1][0]:
            clamped = min(n_toks - 1, (resolved[-1][0] - xs) + 1)
            if (xs + clamped) > resolved[-1][0]:
                best_p = clamped
        resolved.append((xs + best_p, label))

    return resolved


def _is_line_end_token(line_norms: list[str], pos: int) -> bool:
    if pos < 0 or pos >= len(line_norms):
        return False
    return (len(line_norms) - 1 - pos) <= 2


def _is_line_start_token(line_norms: list[str], pos: int) -> bool:
    if pos < 0 or pos >= len(line_norms):
        return False
    return pos <= 2


def compute_line_break_proofs(
    x_toks: list[XmlToken],
    sec_anchors: list[tuple[int, int]],
    xe: int,
    oct_lines: list[OctLine],
    line_token_index: dict[str, list[tuple[int, int]]],
    verse_hints: VerseHints | None = None,
    active_speaker_turns: set[int] | None = None,
    active_para_turns: set[int] | None = None,
) -> list[dict[str, object]]:
    proofs: list[dict[str, object]] = []
    num_oct = len(oct_lines)
    hard_v = verse_hints.hard_breaks if verse_hints else set()
    spk_turns = active_speaker_turns or set()
    para_turns = active_para_turns or set()

    for idx in range(1, len(sec_anchors)):
        prev_start = sec_anchors[idx - 1][0]
        cur_start, _ = sec_anchors[idx]
        next_start = sec_anchors[idx + 1][0] if idx + 1 < len(sec_anchors) else xe

        if cur_start <= prev_start or cur_start >= next_start:
            proofs.append({
                "anchor_idx": idx,
                "lx": cur_start,
                "w_prev": "",
                "w_next": "",
                "prev_end_ok": False,
                "next_start_ok": False,
                "same_pair_ok": False,
                "double_pair_ok": False,
                "triple_pair_ok": False,
                "proof_level": "NONE",
            })
            continue

        cur_l_id = sec_anchors[idx][1]
        if cur_l_id >= 0 and cur_l_id < num_oct and oct_lines[cur_l_id].is_solo_hyphen_tail:
            proofs.append({
                "anchor_idx": idx,
                "lx": cur_start,
                "w_prev": x_toks[cur_start - 1].norm if cur_start > 0 else "",
                "w_next": x_toks[cur_start].norm,
                "prev_end_ok": True,
                "next_start_ok": True,
                "same_pair_ok": True,
                "double_pair_ok": True,
                "triple_pair_ok": False,
                "proof_level": "HYPHEN_TAIL",
            })
            continue

        if cur_start in hard_v:
            proofs.append({
                "anchor_idx": idx,
                "lx": cur_start,
                "w_prev": x_toks[cur_start - 1].norm if cur_start > 0 else "",
                "w_next": x_toks[cur_start].norm,
                "prev_end_ok": True,
                "next_start_ok": True,
                "same_pair_ok": True,
                "double_pair_ok": True,
                "triple_pair_ok": False,
                "proof_level": "VERSE_STRUCT",
            })
            continue

        if cur_start in spk_turns and cur_l_id < 0:
            proofs.append({
                "anchor_idx": idx,
                "lx": cur_start,
                "w_prev": x_toks[cur_start - 1].norm if cur_start > 0 else "",
                "w_next": x_toks[cur_start].norm,
                "prev_end_ok": True,
                "next_start_ok": True,
                "same_pair_ok": True,
                "double_pair_ok": True,
                "triple_pair_ok": False,
                "proof_level": "SPEAKER_TURN",
            })
            continue

        if cur_start in para_turns and cur_l_id < 0:
            proofs.append({
                "anchor_idx": idx,
                "lx": cur_start,
                "w_prev": x_toks[cur_start - 1].norm if cur_start > 0 else "",
                "w_next": x_toks[cur_start].norm,
                "prev_end_ok": True,
                "next_start_ok": True,
                "same_pair_ok": True,
                "double_pair_ok": True,
                "triple_pair_ok": False,
                "proof_level": "PARA_TURN",
            })
            continue

        prev_win = [t.norm for t in x_toks[max(prev_start, cur_start - 3) : cur_start]]
        next_win = [t.norm for t in x_toks[cur_start : min(next_start, cur_start + 3)]]
        w_prev = prev_win[-1] if prev_win else ""
        w_next = next_win[0] if next_win else ""

        prev_end_lines = {
            l_i for (l_i, p_i) in line_token_index.get(w_prev, ())
            if _is_line_end_token(oct_lines[l_i].norm_tokens, p_i)
        }
        next_start_lines = {
            l_i for (l_i, p_i) in line_token_index.get(w_next, ())
            if _is_line_start_token(oct_lines[l_i].norm_tokens, p_i)
        }

        prev_end_ok = bool(prev_end_lines)
        next_start_ok = bool(next_start_lines)
        same_pair_ok = any((l_i + 1) in next_start_lines for l_i in prev_end_lines)

        double_pair_ok = False
        triple_pair_ok = False

        if len(prev_win) >= 2 and len(next_win) >= 2:
            p2 = prev_win[-2:]
            n2 = next_win[:2]
            for l_i in prev_end_lines:
                if l_i + 1 >= num_oct:
                    continue
                o_cur = oct_lines[l_i].norm_tokens
                o_nxt = oct_lines[l_i + 1].norm_tokens
                if len(o_cur) >= 2 and len(o_nxt) >= 2:
                    if o_cur[-2:] == p2 and o_nxt[:2] == n2:
                        double_pair_ok = True
                        if (
                            len(prev_win) >= 3
                            and len(next_win) >= 3
                            and len(o_cur) >= 3
                            and len(o_nxt) >= 3
                        ):
                            if o_cur[-3:] == prev_win[-3:] and o_nxt[:3] == next_win[:3]:
                                triple_pair_ok = True
                                break

        if triple_pair_ok:
            level = "TRIPLE_PAIR"
        elif double_pair_ok:
            level = "DOUBLE_PAIR"
        elif same_pair_ok:
            level = "STRONG_PAIR"
        elif prev_end_ok and next_start_ok:
            level = "BOTH_SIDES"
        elif prev_end_ok or next_start_ok:
            level = "ONE_SIDE"
        else:
            level = "UNPROVEN"

        proofs.append({
            "anchor_idx": idx,
            "lx": cur_start,
            "w_prev": w_prev,
            "w_next": w_next,
            "prev_end_ok": prev_end_ok,
            "next_start_ok": next_start_ok,
            "same_pair_ok": same_pair_ok,
            "double_pair_ok": double_pair_ok,
            "triple_pair_ok": triple_pair_ok,
            "proof_level": level,
        })
    return proofs


def process_volume(
    vol_num: int,
    vol_xml_files: list[Path],
    oct_lines: list[OctLine],
    out_dir: Path,
    check_dir: Path,
    only_filter: str,
    change_date: str,
    change_desc: str,
    diorisis_lexicon: set[str],
    diorisis_trigrams: set[tuple[str, str, str]],
    manual_overrides: dict[tuple[str, str], dict],
    normalize_bibl: bool = False,
) -> list[tuple[str, str, int, float, float, int, int, int, int, str]]:
    vol_o_norms: list[str] = []
    vol_o_line_idx: list[int] = []
    line_first_o: dict[int, int] = {}

    line_token_index: dict[str, list[tuple[int, int]]] = defaultdict(list)
    for ln in oct_lines:
        line_first_o[ln.idx] = len(vol_o_norms)
        for pos_i, nt in enumerate(ln.norm_tokens):
            vol_o_norms.append(nt)
            vol_o_line_idx.append(ln.idx)
            line_token_index[nt].append((ln.idx, pos_i))

    parsed_docs = []
    vol_x_norms: list[str] = []
    vol_speaker_turn_gxs: set[int] = set()
    doc_global_offsets: list[tuple[int, int]] = []

    for xml_path in vol_xml_files:
        parser = etree.XMLParser(remove_blank_text=False)
        tree = etree.parse(str(xml_path), parser)
        root = tree.getroot()
        n_stripped = strip_existing_burnet_milestones(root)
        if n_stripped:
            print(f"  [초기화] {xml_path.name}: 기존 Burnet 마일스톤 {n_stripped}개 제거 후 재주입")
        if normalize_bibl:
            n_bibl = normalize_bibl_tags(root)
            if n_bibl:
                print(f"  [<bibl> 정규화] {xml_path.name}: {n_bibl}건 교정")
        x_toks, sec_order, verse_hints, speaker_hints = extract_xml_tokens(root)
        g_start = len(vol_x_norms)
        for ti in speaker_hints.turn_starts:
            vol_speaker_turn_gxs.add(g_start + ti)
        for pi in speaker_hints.para_starts:
            vol_speaker_turn_gxs.add(g_start + pi)
        vol_x_norms.extend(t.norm for t in x_toks)
        g_end = len(vol_x_norms)
        doc_global_offsets.append((g_start, g_end))
        parsed_docs.append((xml_path, tree, root, x_toks, sec_order, verse_hints, speaker_hints))

    max_o_bound = len(vol_o_norms)
    if vol_num == 5:
        for ln in oct_lines:
            if "ΟΡΟΙ" in ln.raw or "Πνεῦμα κίνησις ἀέρος" in ln.raw:
                max_o_bound = line_first_o[ln.idx]
                break

    vol_o_to_x, vol_o_strong = global_align_sequences(
        vol_x_norms, vol_o_norms[:max_o_bound], diorisis_trigrams
    )
    vol_x_to_o = {x_i: o_i for o_i, x_i in vol_o_to_x.items()}
    vol_x_to_strong_o = {vol_o_to_x[o_i]: o_i for o_i in vol_o_strong}

    vol_line_starts = resolve_volume_line_starts(
        oct_lines,
        line_first_o,
        max_o_bound,
        vol_o_to_x,
        vol_o_strong,
        vol_x_norms,
        vol_speaker_turn_gxs=vol_speaker_turn_gxs,
    )

    report_rows: list[tuple[str, str, int, float, float, int, int, int, int, str]] = []

    for (xml_path, tree, root, x_toks, sec_order, verse_hints, speaker_hints), (g_start, g_end) in zip(
        parsed_docs, doc_global_offsets
    ):
        if only_filter and only_filter.lower() not in xml_path.name.lower():
            continue

        ns = root.nsmap.get(None, "http://www.tei-c.org/ns/1.0")
        out_xml_path = out_dir / xml_path.name

        sec_spans: dict[str, list[int]] = {}
        for idx_t, xt in enumerate(x_toks):
            if xt.sec_id not in sec_spans:
                sec_spans[xt.sec_id] = [idx_t, idx_t + 1]
            else:
                sec_spans[xt.sec_id][1] = idx_t + 1

        doc_line_anchors: list[tuple[int, int]] = []
        seen_local_x: set[int] = set()
        for gx, l_id in vol_line_starts:
            if g_start <= gx < g_end:
                lx = gx - g_start
                if lx not in seen_local_x:
                    seen_local_x.add(lx)
                    doc_line_anchors.append((lx, l_id))

        doc_line_anchors.sort(key=lambda pair: pair[0])

        # v12/v13: 대화편별 문단 시작 <p><said>(2어절 이상)의 Burnet 행 시작 일치율 자동 판별
        # (인라인 조판 최고치 Meno 75.3% vs 줄바꿈 조판 최저치 Laws/Epinomis 92.3~92.6% -> 임계치 0.90)
        sec_start_lxs = {span[0] for span in sec_spans.values()}
        anchor_lx_set = {lx for lx, _ in doc_line_anchors} | sec_start_lxs
        multi_turn_lxs = [ti for ti, wc in speaker_hints.turn_starts.items() if wc >= 2]
        multi_turn_hits = sum(1 for ti in multi_turn_lxs if ti in anchor_lx_set)
        use_speaker_turn_hints = (
            len(multi_turn_lxs) >= 5
            and (multi_turn_hits / len(multi_turn_lxs)) >= 0.90
        )
        active_speaker_turns = set(speaker_hints.turn_starts.keys()) if use_speaker_turn_hints else set()

        # v14: 대화편별 <milestone unit="para"/>의 Burnet 행 시작 일치율 자동 판별 (>= 90%면 누락 삽입 활성화)
        para_lxs = sorted(speaker_hints.para_starts)
        para_hits = sum(1 for pi in para_lxs if pi in anchor_lx_set)
        use_para_turn_hints = (
            len(para_lxs) >= 1
            and (para_hits / len(para_lxs)) >= 0.90
        )
        active_para_turns = set(para_lxs) if use_para_turn_hints else set()

        insertions: dict[tuple[etree._Element, bool], list[tuple[int, str]]] = defaultdict(list)
        check_lines: list[str] = []

        for sec_id in sec_order:
            xs, xe = sec_spans.get(sec_id, (0, 0))
            if xe <= xs:
                continue

            sec_norms = [t.norm for t in x_toks[xs:xe]]
            d_cov = (
                sum(1 for nt in sec_norms if nt in diorisis_lexicon) / len(sec_norms)
                if (diorisis_lexicon and sec_norms)
                else 1.0
            )

            ov = manual_overrides.get((canonical_override_filename(xml_path.name), sec_id), {})
            if ov.get("skip_inject") and ov.get("lines"):
                locked_anchors = resolve_override_anchors(x_toks, xs, xe, ov)
                line_lens_ov: list[int] = []
                for idx_ov, (lx, label) in enumerate(locked_anchors):
                    target_tok = x_toks[lx]
                    insertions[(target_tok.node, target_tok.is_tail)].append(
                        (target_tok.offset, label)
                    )
                    next_x = locked_anchors[idx_ov + 1][0] if idx_ov + 1 < len(locked_anchors) else xe
                    line_lens_ov.append(max(0, next_x - lx))
                    preview = " ".join(t.raw for t in x_toks[lx:next_x])
                    check_lines.append(f"{label}\t[MANUAL_LOCKED]\t{preview}")
                max_lt_ov = max(line_lens_ov) if line_lens_ov else 0
                one_tok_ov = sum(1 for c in line_lens_ov if c <= 1)
                report_rows.append(
                    (xml_path.name, sec_id, len(locked_anchors), 1.0, round(d_cov, 3), max_lt_ov, one_tok_ov, 0, 0, "MANUAL_LOCKED")
                )
                continue

            sec_anchors = [(lx, l_id) for lx, l_id in doc_line_anchors if xs <= lx < xe]
            if not sec_anchors:
                sec_anchors.insert(0, (xs, -1))
            elif sec_anchors[0][0] > xs:
                first_lx, first_l = sec_anchors[0]
                snapped = False
                if (
                    first_lx == xs + 1
                    and xs + 1 < xe
                    and (xs + 1) not in verse_hints.hard_breaks
                ):
                    o_xs = vol_x_to_strong_o.get(g_start + xs)
                    in_earlier_oct_line = (
                        o_xs is not None
                        and first_l >= 0
                        and vol_o_line_idx[o_xs] < first_l
                    )
                    if not in_earlier_oct_line and not _has_turn_or_sentence_break_between(
                        x_toks[xs], x_toks[xs + 1]
                    ):
                        sec_anchors[0] = (xs, first_l)
                        snapped = True
                if not snapped:
                    sec_anchors.insert(0, (xs, first_l))

            # v10: XML 운문(<quote type="verse">/<l>) 구조 힌트 병합
            sec_anchors = apply_verse_hints_to_section(sec_anchors, xs, xe, verse_hints)

            # v12: 줄바꿈 조판 대화편(일치율 >= 95%)에서 누락된 <p><said> 화자 전환 경계 보완
            if use_speaker_turn_hints:
                sec_anchors = apply_speaker_turn_hints_to_section(
                    sec_anchors, xs, xe, x_toks, speaker_hints, verse_hints
                )

            # v14: <milestone unit="para"/> 직후 밀림 스냅 + 짧은 응답 누락 자동 삽입
            if speaker_hints.para_starts:
                sec_anchors = apply_para_hints_to_section(
                    sec_anchors,
                    xs,
                    xe,
                    x_toks,
                    speaker_hints.para_starts,
                    verse_hints,
                    insert_missing=use_para_turn_hints,
                )

            # v17: 대시 결합·인라인 <said>·문단 말미 잔여 행·절 끝 고아 행·장행 백트래킹 자동 보정
            sec_anchors = apply_v17_boundary_refinements_to_section(
                sec_anchors,
                xs,
                xe,
                x_toks,
                oct_lines,
                line_token_index,
                verse_hints,
                speaker_hints,
            )

            mapped_os = [
                vol_x_to_o[g_start + k_i]
                for k_i in range(xs, xe)
                if (g_start + k_i) in vol_x_to_o
            ]
            if mapped_os:
                os_min, os_max = min(mapped_os), max(mapped_os) + 1
                sim = SequenceMatcher(
                    None, sec_norms, vol_o_norms[os_min:os_max], autojunk=False
                ).ratio()
            else:
                sim = 0.0

            break_proofs = compute_line_break_proofs(
                x_toks,
                sec_anchors,
                xe,
                oct_lines,
                line_token_index,
                verse_hints,
                active_speaker_turns,
                active_para_turns,
            )
            proof_by_anchor_idx = {p["anchor_idx"]: p for p in break_proofs}
            unproven_breaks = sum(1 for p in break_proofs if p["proof_level"] in ("UNPROVEN", "NONE"))
            weak_ctx_breaks = sum(
                1 for p in break_proofs
                if p["proof_level"] not in ("DOUBLE_PAIR", "TRIPLE_PAIR", "VERSE_STRUCT", "HYPHEN_TAIL", "SPEAKER_TURN", "PARA_TURN")
            )

            line_lens: list[int] = []
            for line_no, (lx, _) in enumerate(sec_anchors, start=1):
                label = f"{sec_id}{line_no}"
                target_tok = x_toks[lx]
                insertions[(target_tok.node, target_tok.is_tail)].append(
                    (target_tok.offset, label)
                )
                next_x = sec_anchors[line_no][0] if line_no < len(sec_anchors) else xe
                line_lens.append(max(0, next_x - lx))
                preview = " ".join(t.raw for t in x_toks[lx:next_x])
                if line_no == 1:
                    p_tag = "SEC_START"
                else:
                    p_info = proof_by_anchor_idx.get(line_no - 1, {})
                    p_tag = str(p_info.get("proof_level", "UNPROVEN"))
                check_lines.append(f"{label}\t[{p_tag}]\t{preview}")

            max_lt = max(line_lens) if line_lens else 0
            one_tok = sum(1 for c in line_lens if c <= 1)
            if sim < 0.65 or max_lt >= 22 or unproven_breaks >= 4 or weak_ctx_breaks >= 7:
                flag = "PDF_CHECK_HIGH"
            elif sim < 0.85 or one_tok >= 2 or unproven_breaks >= 2 or weak_ctx_breaks >= 4:
                flag = "PDF_CHECK_MED"
            else:
                flag = "OK"

            report_rows.append(
                (xml_path.name, sec_id, len(sec_anchors), round(sim, 3), round(d_cov, 3), max_lt, one_tok, unproven_breaks, weak_ctx_breaks, flag)
            )

        for (node, is_tail), items in insertions.items():
            items.sort(key=lambda pair: pair[0], reverse=True)
            if not is_tail:
                text = node.text or ""
                for offset, label in items:
                    ms = etree.Element(f"{{{ns}}}milestone", unit="line", ed="Burnet", n=label)
                    # v13/v17: <del> 또는 인라인 <said>(부모가 <said>)의 첫 어절 시작은 직전 형제로 외곽 배치
                    node_lname = local_name(node.tag)
                    if not text[:offset].strip():
                        parent = node.getparent()
                        if parent is not None and (
                            node_lname == "del"
                            or (node_lname == "said" and local_name(parent.tag) == "said")
                        ):
                            ms.tail = ""
                            parent.insert(parent.index(node), ms)
                            continue
                    ms.tail = text[offset:]
                    text = text[:offset]
                    node.insert(0, ms)
                node.text = text
            else:
                parent = node.getparent()
                if parent is None:
                    continue
                node_idx = parent.index(node)
                tail = node.tail or ""
                for offset, label in items:
                    ms = etree.Element(f"{{{ns}}}milestone", unit="line", ed="Burnet", n=label)
                    ms.tail = tail[offset:]
                    tail = tail[:offset]
                    parent.insert(node_idx + 1, ms)
                node.tail = tail

        append_revision_change(root, ns, CHANGE_WHO, change_date, change_desc)

        out_xml_path.parent.mkdir(parents=True, exist_ok=True)
        raw_out = etree.tostring(
            tree,
            encoding="utf-8",
            xml_declaration=True,
            pretty_print=False,
        )
        try:
            from format_tei_xml import format_xml_bytes
            raw_out = format_xml_bytes(raw_out, indent_unit="  ")
        except ImportError:
            pass
        out_xml_path.write_bytes(raw_out)

        check_txt_path = check_dir / f"{xml_path.stem}.check.txt"
        check_txt_path.parent.mkdir(parents=True, exist_ok=True)
        check_txt_path.write_text("\n".join(check_lines) + "\n", encoding="utf-8")
        print(f"[완료] {xml_path.name} (Vol. {vol_num})")

    return report_rows


def main():
    parser = argparse.ArgumentParser(
        description="Perseus TEI XML에 DjVu/Diorisis 정제 + <del> 통합 + 운문/화자전환/<para/>·대시·말미 잔여행 자동 보정 기반 Burnet OCT 행 번호를 주입합니다 (v17)."
    )
    parser.add_argument("--xml-dir", default="xml_original_Perseus", help="원본 Perseus XML 폴더")
    parser.add_argument("--oct-dir", default="DjVu", help="Burnet OCT DjVu 텍스트 폴더")
    parser.add_argument("--diorisis-dir", default="DiorisisCorpus_Plato", help="Diorisis 플라톤 코퍼스 폴더")
    parser.add_argument("--out-dir", default="xml_injected_v17_final", help="병합 XML 출력 폴더")
    parser.add_argument("--check-dir", default="burnet_check_v17", help="행 단위 검수 로그 폴더")
    parser.add_argument("--overrides", default="manual_pdf_overrides_v17_final.json", help="PDF 수동 검수 완료 절 보호 JSON")
    parser.add_argument("--only", default="", help="특정 작품만 출력할 때 필터 지정 (예: tlg030)")
    parser.add_argument("--date", default=date.today().isoformat(), help="revisionDesc 날짜")
    parser.add_argument("--note", default=CHANGE_DESC, help="revisionDesc 작업내용")
    parser.add_argument("--normalize-bibl", action="store_true", help="<bibl> 내 그리스 문자 오기(ηομ. ιλ./οδ., ηες. ωδ 등)도 함께 정규화")
    args = parser.parse_args()

    xml_dir = Path(args.xml_dir)
    oct_dir = Path(args.oct_dir)
    diorisis_dir = Path(args.diorisis_dir) if args.diorisis_dir else None
    out_dir = Path(args.out_dir)
    check_dir = Path(args.check_dir)
    overrides_path = Path(args.overrides) if args.overrides else None

    all_xml_files = sorted(xml_dir.glob("*.xml"))
    if not all_xml_files:
        print(f"[오류] 대상 XML 파일을 찾지 못했습니다: {xml_dir}")
        return

    d_lexicon, d_trigrams = load_diorisis_corpus(diorisis_dir)
    if d_lexicon:
        print(f"[Diorisis] {diorisis_dir} 로드 완료 (고유 어휘 {len(d_lexicon):,}개, 3-gram {len(d_trigrams):,}개)")
    else:
        print(f"[Diorisis] 폴더가 비어 있거나 없어 DjVu 단독 모드로 진행합니다: {diorisis_dir}")

    manual_overrides = load_manual_overrides(overrides_path)
    if manual_overrides:
        print(f"[Overrides] 수동 검수 보호 항목 {len(manual_overrides)}개 로드")

    by_vol: dict[int, list[Path]] = defaultdict(list)
    for xf in all_xml_files:
        m = re.search(r"tlg0059\.(tlg\d{3})", xf.name)
        if m and m.group(1) in TLG_TO_VOL_NUM:
            by_vol[TLG_TO_VOL_NUM[m.group(1)]].append(xf)

    all_reports: list[tuple[str, str, int, float, float, int, int, int, int, str]] = []

    for vol_num in sorted(by_vol.keys()):
        vol_xmls = by_vol[vol_num]
        if args.only and not any(args.only.lower() in f.name.lower() for f in vol_xmls):
            continue

        vol_paths = []
        for fn in VOL_FILES[vol_num]:
            fixed_fn = fn.replace("_djvu.txt", "_djvu_fixed.txt")
            p_fixed = oct_dir / fixed_fn
            p_orig = oct_dir / fn
            vol_paths.append(p_fixed if p_fixed.exists() else p_orig)
        missing = [p for p in vol_paths if not p.exists()]
        if missing:
            print(f"[오류] Vol. {vol_num} OCT 파일이 없습니다: {missing}")
            continue

        print(f"[로딩] Vol. {vol_num} 파싱 및 전역 정렬 중 ({', '.join(p.name for p in vol_paths)})...")
        oct_lines = parse_oct_volume(vol_paths, d_lexicon, d_trigrams)
        rows = process_volume(
            vol_num=vol_num,
            vol_xml_files=vol_xmls,
            oct_lines=oct_lines,
            out_dir=out_dir,
            check_dir=check_dir,
            only_filter=args.only,
            change_date=args.date,
            change_desc=args.note,
            diorisis_lexicon=d_lexicon,
            diorisis_trigrams=d_trigrams,
            manual_overrides=manual_overrides,
            normalize_bibl=args.normalize_bibl,
        )
        all_reports.extend(rows)

    if all_reports:
        check_dir.mkdir(parents=True, exist_ok=True)
        summary_path = check_dir / "alignment_summary.tsv"
        lines = [
            "file\tsection\tinjected_lines\tmatch_ratio\tdiorisis_cov\tmax_line_tokens\tone_tok_lines\tunproven_breaks\tweak_ctx_breaks\treview_flag"
        ]
        low_conf = 0
        high_prio = 0
        for fname, sec, cnt, ratio, d_cov, max_lt, one_tok, unprov, weak_ctx, flag in all_reports:
            lines.append(f"{fname}\t{sec}\t{cnt}\t{ratio:.3f}\t{d_cov:.3f}\t{max_lt}\t{one_tok}\t{unprov}\t{weak_ctx}\t{flag}")
            if ratio < 0.85:
                low_conf += 1
            if flag == "PDF_CHECK_HIGH":
                high_prio += 1
        summary_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
        avg_sim = sum(r[3] for r in all_reports) / len(all_reports)
        print(f"\n[요약] 총 {len(all_reports)}개 절 처리 완료 | 평균 정합도: {avg_sim:.3f} | 0.85 미만: {low_conf}곳 | PDF 최우선(HIGH): {high_prio}곳")
        print(f"       병합 XML 위치 : {out_dir.resolve()}")
        print(f"       검수 리포트   : {summary_path.resolve()}")


if __name__ == "__main__":
    main()
