#!/usr/bin/env python3
"""Update international webinars only.

Taiwan events in events.js are exported from the weekly monitor.
This script never changes events.js or announcements.js.
"""
from __future__ import annotations

import json
from datetime import datetime
from zoneinfo import ZoneInfo

from update_ortho_course_radar import (
    ROOT,
    from_efort_webinars,
    load_existing,
    webinar_fallbacks,
)


def main() -> None:
    existing = load_existing("webinars.js", "ORTHO_WEBINARS")
    webinars = webinar_fallbacks()
    errors = {}
    try:
        webinars.extend(from_efort_webinars())
    except Exception as exc:
        errors["EFORT webinars"] = f"{type(exc).__name__}: {exc}"
        webinars.extend(e for e in existing if e.get("source") == "EFORT")

    seen = set()
    rows = []
    for item in sorted(webinars, key=lambda e: (e["date"], e["source"], e["title"]), reverse=True):
        if item["url"] not in seen:
            seen.add(item["url"])
            rows.append(item)

    assert all(
        e["date"] and e["title"] and e["url"].startswith(("http://", "https://"))
        for e in rows
    )
    last_path = ROOT / "last-run.json"
    last = json.loads(last_path.read_text(encoding="utf-8")) if last_path.exists() else {}
    # Keep "updated" as the time the main event list was exported.
    last["webinars_updated"] = datetime.now(ZoneInfo("Asia/Taipei")).replace(tzinfo=None).isoformat(timespec="seconds")
    last["webinars"] = len(rows)
    last["errors"] = errors

    (ROOT / "webinars.js").write_text(
        "window.ORTHO_WEBINARS = " + json.dumps(rows, ensure_ascii=False, indent=2) + ";\n",
        encoding="utf-8",
    )
    last_path.write_text(json.dumps(last, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {len(rows)} webinars; {len(errors)} source errors")


if __name__ == "__main__":
    main()
