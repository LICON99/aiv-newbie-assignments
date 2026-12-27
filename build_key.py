#!/usr/bin/env python3
"""과제지 HTML의 각 문제 바로 밑에 답안을 끼워 넣어 해설지(HTML + PDF)를 만든다.

사용법:  python3 build_key.py week3-perception "3주차_LiDAR_지면제거_해설(운영진용).pdf"
입력:    week3-perception/week3-perception_과제지.html (문제), week3-perception/week3-perception_답안.html (<!-- Q:번호 --> 아래에 답안)
출력:    week3-perception/week3-perception_해설.html, week3-perception/ 안에 지정한 PDF
주차마다 weekN/ 폴더를 하나씩 둔다. 로고는 저장소 최상위의 aiv_logo.png를 함께 쓴다.
과제지 문구를 고친 뒤 다시 실행하면 해설지의 문제 문구도 따라 바뀐다.
"""
import re
import shutil
import subprocess
import sys
from pathlib import Path

MAC_CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"


def find_chrome():
    """macOS의 기본 설치 경로를 먼저 보고, 없으면 PATH에서 찾는다(Linux 등)."""
    if Path(MAC_CHROME).exists():
        return MAC_CHROME
    for name in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser"):
        found = shutil.which(name)
        if found:
            return found
    sys.exit("Chrome을 찾지 못했습니다. Chrome 또는 Chromium을 설치하세요.")


KEY_CSS = """
  @page { size: A4; margin: 15mm 19mm 16mm;
    @bottom-center { content: counter(page) " / " counter(pages); font-size: 8pt; color: #777; font-family: "Apple SD Gothic Neo", "NanumBarunGothic", "Noto Sans CJK KR", sans-serif; } }
  .badge { font-size: 9pt; font-weight: 700; color: #fff; background: #a35a00; border-radius: 2pt; padding: 1pt 5pt; margin-left: 6pt; vertical-align: middle; letter-spacing: 0; }
  h3 { break-after: avoid; }
  ol > li { font-weight: 600; }
  .ans { font-weight: 400; font-size: 9.4pt; line-height: 1.5; border-left: 2.5pt solid #17406d; background: #f6f9fc; padding: 4pt 9pt 5pt; margin: 4pt 0 8pt -14pt; }
  ol.subq .ans { margin-left: 0; }
  .ans.missing { border-color: #b00020; background: #fdeef0; color: #b00020; }
  .ans p { margin: 3pt 0; orphans: 3; widows: 3; }
  .ans ul { margin: 2pt 0 3pt; padding-left: 14pt; }
  .ans li { margin: 1.5pt 0; font-weight: 400; }
  .ans table { margin: 4pt 0 5pt; font-size: 8.8pt; break-inside: avoid; background: #fff; }
  .ans th { border: 0.6pt solid #b9c0c9; padding: 2.5pt 6pt; background: #e8edf3; font-weight: 600; text-align: left; }
  .ans td, .ans td:first-child { width: auto; background: none; font-weight: 400; padding: 2.5pt 6pt; }
  .ans .eq { text-align: center; margin: 5pt 0; font-size: 10pt; }
  .ans .note { color: #555; font-size: 8.6pt; }
  .ans .chk { border-top: 0.6pt dashed #9aa4b0; padding-top: 3pt; margin-top: 5pt; color: #333; }
  .frac { display: inline-flex; flex-direction: column; vertical-align: middle; text-align: center; margin: 0 2pt; }
  .frac > span:first-child { border-bottom: 0.7pt solid #1c1f23; padding: 0 3pt 1pt; }
  .frac > span:last-child { padding: 1pt 3pt 0; }
  i.v { font-family: "Times New Roman", serif; font-style: italic; font-size: 1.08em; }
"""


def load_answers(path):
    parts = re.split(r"<!--\s*Q:([\d-]+)\s*-->", path.read_text(encoding="utf-8"))
    return {parts[i]: parts[i + 1].strip() for i in range(1, len(parts), 2)}


def ans_block(key, answers, used):
    if key in answers:
        used.add(key)
        return f'<div class="ans">\n{answers[key]}\n</div>'
    return f'<div class="ans missing">{key}번 답안 없음 — 답안 파일에 &lt;!-- Q:{key} --&gt; 항목을 추가할 것</div>'


def build(week, pdf_name):
    here = Path(__file__).resolve().parent / week
    src = (here / f"{week}_과제지.html").read_text(encoding="utf-8")
    answers = load_answers(here / f"{week}_답안.html")
    used, out = set(), []
    in_req, top, sub, in_sub = False, 0, 0, False
    for line in src.splitlines():
        s = line.strip()
        if "<h2>요구사항</h2>" in s:
            in_req = True
        if not in_req:
            out.append(line)
            continue
        if s.startswith('<ol class="subq"'):
            in_sub, sub = True, 0
        elif s.startswith("<ol"):
            m = re.search(r'start="(\d+)"', s)
            top = int(m.group(1)) - 1 if m else 0
        elif s == "</ol>" and in_sub:
            in_sub = False
        elif s.startswith("<li>"):
            if in_sub:
                sub += 1
                key = f"{top}-{sub}"
            else:
                top += 1
                key = str(top)
            block = ans_block(key, answers, used)
            if s.endswith("</li>"):
                line = line[: line.rstrip().rfind("</li>")] + "\n" + block + "\n</li>"
            else:  # 하위 질문이 뒤따르는 부모 문제
                line = line + "\n" + block
        out.append(line)
    html = "\n".join(out)
    html = re.sub(r"@page \{[^}]*\}", "", html, count=1)
    html = html.replace("</style>", KEY_CSS + "</style>", 1)
    html = re.sub(r"(<h1>)(\d+주차) 과제(.*?)(</h1>)", r'\1\2 해설\3<span class="badge">운영진용</span>\4', html, count=1)
    html = re.sub(r"(<title>)(\d+주차) 과제", r"\1\2 해설", html, count=1)
    key_html = here / f"{week}_해설.html"
    key_html.write_text(html, encoding="utf-8")
    subprocess.run([find_chrome(), "--headless", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={here / pdf_name}", key_html.as_uri()],
                   check=True, stderr=subprocess.DEVNULL)
    unused = sorted(set(answers) - used)
    missing = html.count('class="ans missing"')
    print(f"해설지 생성: {pdf_name} (답안 {len(used)}개 삽입, 답안 없는 문제 {missing}개)")
    if unused:
        print("경고: 대응하는 문제가 없는 답안:", ", ".join(unused))


if __name__ == "__main__":
    wk = sys.argv[1] if len(sys.argv) > 1 else "week3-perception"
    build(wk, sys.argv[2] if len(sys.argv) > 2 else f"{wk}_해설.pdf")
