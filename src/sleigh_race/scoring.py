"""Independent exact-field judge. Expected data is never given to agents."""

def score(result, expected):
    got = {r["id"]: r for r in result.get("records", [])}
    want = {r["id"]: r for r in expected["records"]}
    fields = ["customer", "email", "city", "date", "amount_usd", "status", "priority"]
    correct = sum(got.get(i, {}).get(f) == r[f] for i, r in want.items() for f in fields)
    total = len(want) * len(fields) + len(expected["rejected"]) + 1
    correct += sum(i in result.get("rejected", []) for i in expected["rejected"])
    correct += set(got) == set(want)
    return {"agent": result["agent"], "correct": correct, "total": total,
            "score": round(100 * correct / total, 2), "records": len(got),
            "rejected": result.get("rejected", [])}

def judge(results, expected, mode):
    board = sorted((score(r, expected) for r in results), key=lambda x: (-x["score"], x["agent"]))
    return {"mode": mode, "winner": board[0]["agent"], "leaderboard": board,
            "winning_records": next(r["records"] for r in results if r["agent"] == board[0]["agent"])}
