"""変更前後の traces.jsonl を質問ごとに突き合わせ、秒数とトークン数を比べる。

使い方:
  python3 compare.py traces_before.jsonl traces_after.jsonl
同じ質問が複数回あるときは最後の1件を使う（失敗して送り直した分を除くため）。
"""
import json
import sys


def load(path: str) -> dict:
    rows = {}
    for line in open(path, encoding="utf-8"):
        if line.strip():
            r = json.loads(line)
            rows[r["question"]] = r
    return rows


def summary(rows: dict, keys: list) -> dict:
    sel = [rows[k] for k in keys]
    return {
        "件数": len(sel),
        "秒数": round(sum(r["elapsed_s"] for r in sel), 1),
        "入力トークン": sum(r["usage"]["input_tokens"] for r in sel),
        "出力トークン": sum(r["usage"]["output_tokens"] for r in sel),
        "回答字数": sum(r.get("answer_chars", len(r.get("answer", ""))) for r in sel),
        "検索回数": sum(len(r.get("tool_calls", [])) for r in sel),
    }


def main() -> None:
    before, after = load(sys.argv[1]), load(sys.argv[2])
    common = [q for q in before if q in after]
    only_b = [q for q in before if q not in after]
    only_a = [q for q in after if q not in before]
    sb, sa = summary(before, common), summary(after, common)
    print("| 項目 | 変更前 | 変更後 | 差 |")
    print("|---|---|---|---|")
    for k in sb:
        d = sa[k] - sb[k]
        pct = f"（{d / sb[k] * 100:+.1f}%）" if sb[k] else ""
        print(f"| {k} | {sb[k]} | {sa[k]} | {round(d, 1)}{pct} |")
    print()
    print("| 質問 | 秒数 前→後 | 入力トークン 前→後 | 出力トークン 前→後 |")
    print("|---|---|---|---|")
    for q in common:
        b, a = before[q], after[q]
        print(
            f"| {q[:30]}… | {b['elapsed_s']}→{a['elapsed_s']} | "
            f"{b['usage']['input_tokens']}→{a['usage']['input_tokens']} | "
            f"{b['usage']['output_tokens']}→{a['usage']['output_tokens']} |"
        )
    if only_b or only_a:
        print(f"\n片方にしかない質問: 前のみ {len(only_b)} 件、後のみ {len(only_a)} 件")
    m = {b["versions"].get("model") for b in before.values()} | {
        a["versions"].get("model") for a in after.values()
    }
    print(f"\nmodel: {sorted(x for x in m if x)}")


if __name__ == "__main__":
    main()
