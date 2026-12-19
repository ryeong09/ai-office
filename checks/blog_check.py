#!/usr/bin/env python3
"""블로그 원고 자동 검증.

사용법:
  python3 blog_check.py 원고.txt --keyword "메인 키워드" --images img1.png img2.png ...

검사 항목:
  - 제목 맨 앞에 메인 키워드가 있는지 (첫 줄을 제목으로 봄)
  - 본문 1,500자 이상인지
  - 메인 키워드가 1,500자당 7회 미만인지
  - 해시태그가 최대 5개이고 첫 태그가 메인 키워드인지 (해시태그가 있을 때만)
  - 이미지 파일이 9개인지 (--images를 줬을 때만)

종료 코드: 전부 통과하면 0, 하나라도 실패하면 1.
"""

import argparse
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description="블로그 원고 자동 검증")
    parser.add_argument("txt", help="제목·본문 TXT 파일 경로")
    parser.add_argument("--keyword", required=True, help="메인 키워드")
    parser.add_argument("--images", nargs="*", default=None, help="이미지 파일 목록")
    args = parser.parse_args()

    try:
        with open(args.txt, encoding="utf-8") as f:
            text = f.read()
    except OSError as e:
        print(f"FAIL 파일 읽기: {e}")
        return 1

    lines = [line.strip() for line in text.splitlines() if line.strip()]
    title = lines[0] if lines else ""
    body = "\n".join(lines[1:])
    keyword = args.keyword.strip()
    results = []

    results.append(("제목 맨 앞 메인 키워드", title.startswith(keyword), title[:40]))

    body_len = len(body.replace(" ", "").replace("\n", ""))
    results.append(("본문 1,500자 이상", body_len >= 1500, f"{body_len}자"))

    count = body.count(keyword)
    limit = max(1, body_len // 1500) * 7
    results.append(("메인 키워드 1,500자당 7회 미만", count < limit, f"{count}회 / 기준 {limit}회 미만"))

    tags = [w[1:] for w in text.split() if w.startswith("#") and len(w) > 1]
    if tags:
        ok = len(tags) <= 5 and tags[0] == keyword.replace(" ", "")
        results.append(("태그 최대 5개·첫 태그 메인 키워드", ok, f"{len(tags)}개, 첫 태그 {tags[0]}"))
    else:
        results.append(("태그 최대 5개·첫 태그 메인 키워드", False, "태그 없음"))

    if args.images is not None:
        results.append(("이미지 9개", len(args.images) == 9, f"{len(args.images)}개"))

    all_ok = True
    for name, ok, detail in results:
        print(f"{'PASS' if ok else 'FAIL'} {name}: {detail}")
        all_ok = all_ok and ok
    print("결과:", "통과" if all_ok else "실패")
    return 0 if all_ok else 1


if __name__ == "__main__":
    sys.exit(main())
