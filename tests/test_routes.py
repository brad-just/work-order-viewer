import re


def test_health(client):
    assert client.get("/health").json == {"status": "ok"}


def test_index_requires_department(client):
    r = client.get("/")
    assert r.status_code == 302 and "/login" in r.headers["Location"]


def test_login_sets_department_and_shows_only_that_department(custom_client):
    html = custom_client.get("/").get_data(as_text=True)
    assert "Custom Department" in html
    assert "Round Bowl" not in html  # Bowl-only product


def test_invalid_department_rejected(client):
    client.post("/login", data={"department": "Nope"})
    assert client.get("/").status_code == 302


def _quantities(html):
    rows = re.findall(r"<tr>(.*?)</tr>", html, re.S)[1:]  # skip header row
    cells = [re.findall(r'<td class="text-nowrap">(.*?)</td>', r) for r in rows]
    return [int(c[5]) for c in cells if c]  # 6th column is Qty


def test_sort_direction(custom_client):
    asc = _quantities(custom_client.get("/?sort=quantity&dir=asc").get_data(as_text=True))
    desc = _quantities(custom_client.get("/?sort=quantity&dir=desc").get_data(as_text=True))
    assert asc and asc == sorted(asc)
    assert desc == sorted(desc, reverse=True)


def test_unknown_sort_column_falls_back(custom_client):
    assert custom_client.get("/?sort=id;DROP TABLE work_orders").status_code == 200


def test_sort_state_is_not_shared_between_clients(app):
    a, b = app.test_client(), app.test_client()
    a.post("/login", data={"department": "Custom"})
    b.post("/login", data={"department": "Bowl"})
    assert "Custom Department" in a.get("/").get_data(as_text=True)
    assert "Bowl Department" in b.get("/").get_data(as_text=True)


def test_pdf_falls_back_to_placeholder(custom_client):
    r = custom_client.get("/pdf/999-999")
    assert r.status_code == 200 and r.mimetype == "application/pdf"


def test_pdf_rejects_odd_ids(custom_client):
    assert custom_client.get("/pdf/..%2Fsecret").status_code == 404


def test_logout_clears_session(custom_client):
    custom_client.get("/logout")
    assert custom_client.get("/").status_code == 302
