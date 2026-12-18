"""open-quri の demo-api に質問を1問ずつ送り、回答を JSONL に残す。

使い方（open-quri のルートで、pnpm dev を動かしたまま別ターミナルから）:
  python3 send_questions.py questions.json answers_before.jsonl
Gemini の無料枠（1分に2問ほど）に合わせて、1問ごとに待つ。
429・503 などで失敗したら60秒待って1回だけ送り直す。
"""
import json
import sys
import time
import urllib.error
import urllib.request
import uuid

API = "http://localhost:8001/v1/chat"
WAIT_S = 35
RETRY_WAIT_S = 60


def ask(question: str) -> dict:
    body = json.dumps(
        {"message": question, "thread_id": None, "request_token": str(uuid.uuid4())}
    ).encode()
    req = urllib.request.Request(
        API, data=body, headers={"Content-Type": "application/json"}, method="POST"
    )
    text, types, error = [], [], None
    t0 = time.time()
    with urllib.request.urlopen(req, timeout=300) as res:
        for raw in res:
            line = raw.decode("utf-8").strip()
            if not line.startswith("data:"):
                continue
            data = line[5:].strip()
            if data == "[DONE]":
                break
            ev = json.loads(data)
            types.append(ev.get("type"))
            if ev.get("type") == "text-delta":
                text.append(ev.get("delta", ""))
            elif ev.get("type") == "error":
                error = ev.get("errorText") or json.dumps(ev, ensure_ascii=False)
    ok = "finish" in types and error is None
    return {
        "ok": ok,
        "answer": "".join(text),
        "error": error,
        "wall_s": round(time.time() - t0, 1),
    }


def main() -> None:
    qpath, outpath = sys.argv[1], sys.argv[2]
    only = {int(x) for x in sys.argv[3].split(",")} if len(sys.argv) > 3 else None
    questions = json.load(open(qpath, encoding="utf-8"))
    with open(outpath, "a", encoding="utf-8") as out:
        for i, q in enumerate(questions):
            if only and q["id"] not in only:
                continue
            for attempt in (1, 2):
                try:
                    r = ask(q["question"])
                except (urllib.error.URLError, TimeoutError) as e:
                    r = {"ok": False, "answer": "", "error": str(e), "wall_s": None}
                if r["ok"] or attempt == 2:
                    break
                print(f"#{q['id']} 失敗（{r['error']}）。{RETRY_WAIT_S}秒後に送り直す", flush=True)
                time.sleep(RETRY_WAIT_S)
            rec = {"id": q["id"], "question": q["question"], **r}
            out.write(json.dumps(rec, ensure_ascii=False) + "\n")
            out.flush()
            mark = "OK" if r["ok"] else "NG"
            print(f"[{mark}] #{q['id']} {r['wall_s']}秒 {len(r['answer'])}字", flush=True)
            if i < len(questions) - 1:
                time.sleep(WAIT_S)


if __name__ == "__main__":
    main()
