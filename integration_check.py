"""
integration_check.py: checks the ML service (and, optionally, the full stack)
against the fixed API contract. Needs only: pip install requests

Examples (run from the repo root, one line each):
  python integration_check.py --video demo\\test.mp4
  python integration_check.py --video demo\\test.mp4 --api http://127.0.0.1:8000
  python integration_check.py --video demo\\test.mp4 --api http://127.0.0.1:8000 --bad demo\\broken.mp4 --noface demo\\noface.mp4
"""
import argparse
import sys
import time

import requests

ok_count = 0
fail_count = 0


def check(name, cond, extra=""):
    global ok_count, fail_count
    if cond:
        ok_count += 1
        print(f"  ok    {name}")
    else:
        fail_count += 1
        print(f"  FAIL  {name} {extra}")


PREDICT_KEYS = {"verdict", "confidence", "fake_probability", "frame_scores",
                "frame_times", "model_version", "processing_seconds"}
ANALYSIS_KEYS = {"id", "status", "filename", "verdict", "confidence",
                 "frame_scores", "frame_times", "model_version", "error_message"}
VERDICTS = {"real", "fake"}


def post_file(url, path, field):
    with open(path, "rb") as f:
        return requests.post(url, files={field: (path.split("\\")[-1].split("/")[-1], f)}, timeout=180)


def check_inference(base, video, bad, noface, field, expect_version):
    print(f"\n[1] Inference service  {base}")
    try:
        r = requests.get(f"{base}/health", timeout=10)
    except requests.RequestException as e:
        check("GET /health reachable", False, f"({e.__class__.__name__}: service not running?)")
        return None
    check("GET /health returns 200", r.status_code == 200, f"(got {r.status_code})")
    h = r.json() if r.ok else {}
    check("health.status == ok", h.get("status") == "ok")
    check(f"health.model_version == {expect_version}", h.get("model_version") == expect_version,
          f"(got {h.get('model_version')})")

    r = post_file(f"{base}/predict", video, field)
    check("POST /predict returns 200", r.status_code == 200, f"(got {r.status_code}: {r.text[:200]})")
    if r.status_code == 200:
        p = r.json()
        missing = PREDICT_KEYS - set(p)
        check("predict has every contract key", not missing, f"(missing {sorted(missing)})")
        check("verdict is real or fake", p.get("verdict") in VERDICTS, f"(got {p.get('verdict')})")
        fp = p.get("fake_probability")
        check("fake_probability in [0, 1]", isinstance(fp, (int, float)) and 0 <= fp <= 1)
        fs, ft = p.get("frame_scores") or [], p.get("frame_times") or []
        check("frame_scores and frame_times: same length, not empty", len(fs) == len(ft) > 0,
              f"({len(fs)} vs {len(ft)})")
        check("frame_times increasing", all(a < b for a, b in zip(ft, ft[1:])))
        check("predict.model_version matches health", p.get("model_version") == h.get("model_version"))
        print(f"        -> verdict={p.get('verdict')} fake_probability={fp} "
              f"processing_seconds={p.get('processing_seconds')}")

    for label, path, code in (("broken file", bad, "unreadable_file"), ("video without a face", noface, "no_face_detected")):
        if path:
            r = post_file(f"{base}/predict", path, field)
            check(f"{label}: 422", r.status_code == 422, f"(got {r.status_code})")
            check(f"{label}: detail code {code}", code in r.text, f"(body: {r.text[:150]})")
    return h.get("model_version")


def poll(api, aid, timeout=180):
    end = time.time() + timeout
    while time.time() < end:
        r = requests.get(f"{api}/api/analyses/{aid}", timeout=15)
        if r.ok and r.json().get("status") in ("done", "error"):
            return r.json()
        time.sleep(1.5)
    return None


def check_api(api, video, bad, noface, field, expect_version):
    print(f"\n[2] Full stack  {api}")
    try:
        r = post_file(f"{api}/api/analyses", video, field)
    except requests.RequestException as e:
        check("POST /api/analyses reachable", False, f"({e.__class__.__name__}: API not running?)")
        return
    check("POST /api/analyses returns 202", r.status_code == 202, f"(got {r.status_code}: {r.text[:200]})")
    if r.status_code != 202:
        return
    body = r.json()
    check("202 body has id and status", "id" in body and "status" in body, f"(got {sorted(body)})")
    check("first status is pending or processing", body.get("status") in ("pending", "processing"),
          f"(got {body.get('status')})")
    a = poll(api, body["id"])
    check("analysis reaches done or error before 180 s", a is not None)
    if a:
        check("final status is done", a.get("status") == "done", f"(got {a.get('status')}: {a.get('error_message')})")
        missing = ANALYSIS_KEYS - set(a)
        check("GET /api/analyses/{id} has every contract key", not missing, f"(missing {sorted(missing)})")
        check("verdict is real or fake", a.get("verdict") in VERDICTS, f"(got {a.get('verdict')})")
        check(f"model_version == {expect_version}", a.get("model_version") == expect_version,
              f"(got {a.get('model_version')}; old v0 rows are fine, new ones must be {expect_version})")
        check("frame_scores / frame_times same length, not empty",
              len(a.get("frame_scores") or []) == len(a.get("frame_times") or []) > 0)
    r = requests.get(f"{api}/api/analyses", timeout=15)
    check("GET /api/analyses returns a list containing the new id",
          r.ok and any(x.get("id") == body["id"] for x in (r.json() if isinstance(r.json(), list) else r.json().get("items", []))))

    for label, path in (("broken file", bad), ("video without a face", noface)):
        if path:
            r = post_file(f"{api}/api/analyses", path, field)
            if r.status_code == 202:
                a = poll(api, r.json()["id"])
                check(f"{label}: ends in status error with a message",
                      bool(a) and a.get("status") == "error" and bool(a.get("error_message")),
                      f"(got {a and a.get('status')}, {a and a.get('error_message')})")
            else:
                check(f"{label}: rejected cleanly (4xx)", 400 <= r.status_code < 500, f"(got {r.status_code})")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--video", required=True, help="a normal test video (e.g. demo\\test.mp4)")
    ap.add_argument("--inference", default="http://127.0.0.1:8001")
    ap.add_argument("--api", help="add this to test the whole stack, e.g. http://127.0.0.1:8000")
    ap.add_argument("--bad", help="a corrupted video file (error case)")
    ap.add_argument("--noface", help="a video without any face (error case)")
    ap.add_argument("--field", default="file", help="multipart field name (default: file)")
    ap.add_argument("--expect-version", default="v5")
    a = ap.parse_args()

    check_inference(a.inference, a.video, a.bad, a.noface, a.field, a.expect_version)
    if a.api:
        check_api(a.api, a.video, a.bad, a.noface, a.field, a.expect_version)

    print(f"\n{ok_count} passed, {fail_count} failed")
    sys.exit(1 if fail_count else 0)


if __name__ == "__main__":
    main()