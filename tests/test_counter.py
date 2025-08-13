import re
from app.main import app

def _parse_count(html: str) -> int:
    """
    Extracts the number inside: <div class="count">N</div>
    """
    m = re.search(r'<div class="count">\s*(\d+)\s*</div>', html)
    assert m, "Could not find the count in the HTML."
    return int(m.group(1))

def test_reset_sets_next_to_zero():
    app.testing = True
    client = app.test_client()

    # Force JSON from /reset in case you later add a redirect for HTML requests
    rv = client.get("/reset", headers={"Accept": "application/json"})
    # Either JSON 200 or 204; handle JSON first (current behavior is JSON 200)
    assert rv.status_code in (200, 204)
    if rv.is_json:
        data = rv.get_json()
        assert data["status"] == "ok"
        assert data["counter"] == 0

    # First page load after reset should show 0
    rv = client.get("/")
    assert rv.status_code == 200
    count = _parse_count(rv.data.decode())
    assert count == 0

def test_wraps_after_9_back_to_0():
    app.testing = True
    client = app.test_client()

    # Start from clean state
    client.get("/reset", headers={"Accept": "application/json"})

    seen = []
    for _ in range(12):  # hit more than 10 times to observe wrapping
        rv = client.get("/")
        assert rv.status_code == 200
        seen.append(_parse_count(rv.data.decode()))

    # First 10 visits: 0..9
    assert seen[:10] == list(range(10))
    # 11th visit wraps to 0, 12th to 1
    assert seen[10] == 0
    assert seen[11] == 1
