"""Sync accepted LeetCode submissions to this repository and update README.md."""

from __future__ import annotations

import os
import re
import time
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parent.parent
SOLUTIONS_DIR = ROOT / "solutions"
README_PATH = ROOT / "README.md"

GRAPHQL_URL = "https://leetcode.com/graphql"
SUBMISSIONS_URL = "https://leetcode.com/api/submissions/"

EXT_MAP = {
    "cpp": "cpp",
    "c": "c",
    "python": "py",
    "python3": "py",
    "java": "java",
    "javascript": "js",
    "typescript": "ts",
}


def build_session() -> requests.Session:
    session_cookie = os.environ.get("LEETCODE_SESSION", "").strip()
    csrf_cookie = os.environ.get("LEETCODE_CSRF_TOKEN", "").strip()
    if not session_cookie or not csrf_cookie:
        raise RuntimeError(
            "Missing LEETCODE_SESSION or LEETCODE_CSRF_TOKEN environment variables."
        )
    sess = requests.Session()
    sess.cookies.set("LEETCODE_SESSION", session_cookie, domain=".leetcode.com")
    sess.cookies.set("csrftoken", csrf_cookie, domain=".leetcode.com")
    sess.headers.update(
        {
            "User-Agent": "Mozilla/5.0",
            "Referer": "https://leetcode.com",
            "x-csrftoken": csrf_cookie,
        }
    )
    return sess


def fetch_accepted_submissions(sess: requests.Session) -> dict[str, dict]:
    """Return latest accepted submission keyed by title_slug."""
    latest: dict[str, dict] = {}
    offset = 0
    limit = 20

    while True:
        resp = sess.get(
            SUBMISSIONS_URL, params={"offset": offset, "limit": limit}, timeout=30
        )
        resp.raise_for_status()
        data = resp.json()
        dumps = data.get("submissions_dump", [])
        if not dumps:
            break

        for sub in dumps:
            if sub.get("status_display") != "Accepted":
                continue
            slug = sub.get("title_slug")
            if slug and slug not in latest:
                latest[slug] = sub

        if not data.get("has_next"):
            break
        offset += limit
        time.sleep(0.5)

    return latest


def fetch_question_meta(sess: requests.Session, slug: str) -> dict:
    query = """
    query questionData($titleSlug: String!) {
      question(titleSlug: $titleSlug) {
        questionFrontendId
        title
        difficulty
        topicTags { name }
      }
    }
    """
    resp = sess.post(
        GRAPHQL_URL,
        json={"query": query, "variables": {"titleSlug": slug}},
        timeout=30,
    )
    resp.raise_for_status()
    return resp.json().get("data", {}).get("question") or {}


def update_readme(rows: list[dict]) -> None:
    counts = {"Easy": 0, "Medium": 0, "Hard": 0}
    for r in rows:
        diff = r["difficulty"]
        if diff in counts:
            counts[diff] += 1

    total = len(rows)
    lines = [
        f"**Total Solved:** {total} (Easy: {counts['Easy']} | Medium: {counts['Medium']} | Hard: {counts['Hard']})",
        "",
        "| # | Problem | Difficulty | Topics | Solution |",
        "|---|---------|------------|--------|----------|",
    ]
    for r in sorted(rows, key=lambda x: int(x["id"]) if x["id"].isdigit() else 999999):
        topics = ", ".join(r["topics"][:3]) if r["topics"] else "-"
        lines.append(
            f"| {r['id']} | [{r['title']}](https://leetcode.com/problems/{r['slug']}/) | {r['difficulty']} | {topics} | [{r['filename']}]({r['rel_path']}) |"
        )

    block = "<!-- STATS_START -->\n" + "\n".join(lines) + "\n<!-- STATS_END -->"
    content = README_PATH.read_text(encoding="utf-8")
    updated = re.sub(
        r"<!-- STATS_START -->.*?<!-- STATS_END -->",
        block,
        content,
        flags=re.DOTALL,
    )
    README_PATH.write_text(updated, encoding="utf-8")


def main() -> None:
    sess = build_session()
    accepted = fetch_accepted_submissions(sess)
    print(f"Found {len(accepted)} unique accepted problems.")

    rows: list[dict] = []
    for slug, sub in accepted.items():
        meta = fetch_question_meta(sess, slug)
        qid = str(meta.get("questionFrontendId") or "0")
        title = meta.get("title") or sub.get("title") or slug
        difficulty = meta.get("difficulty") or "Unknown"
        topics = [t["name"] for t in meta.get("topicTags", [])]

        lang = sub.get("lang", "cpp")
        ext = EXT_MAP.get(lang, "txt")
        folder_name = f"{qid.zfill(4)}-{slug}"
        target_dir = SOLUTIONS_DIR / difficulty / folder_name
        target_dir.mkdir(parents=True, exist_ok=True)

        filename = f"solution.{ext}"
        sol_path = target_dir / filename
        sol_path.write_text(sub.get("code", ""), encoding="utf-8")

        prob_readme = target_dir / "README.md"
        prob_readme.write_text(
            f"# {qid}. {title}\n\n"
            f"- **Difficulty:** {difficulty}\n"
            f"- **Language:** {lang}\n"
            f"- **Runtime:** {sub.get('runtime', 'N/A')} | **Memory:** {sub.get('memory', 'N/A')}\n"
            f"- **Topics:** {', '.join(topics) if topics else 'N/A'}\n"
            f"- **Problem Link:** https://leetcode.com/problems/{slug}/\n",
            encoding="utf-8",
        )

        rows.append(
            {
                "id": qid,
                "title": title,
                "slug": slug,
                "difficulty": difficulty,
                "topics": topics,
                "filename": filename,
                "rel_path": f"solutions/{difficulty}/{folder_name}/{filename}",
            }
        )
        time.sleep(0.3)

    update_readme(rows)
    print("Sync complete.")


if __name__ == "__main__":
    main()
