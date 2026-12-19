def test_employee_crud(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    payload = {
        "email": "jane@hrtest.com",
        "password": "Password123!",
        "first_name": "Jane",
        "last_name": "Doe",
        "job_title": "Engineer",
        "hire_date": "2024-01-15",
        "salary": "50000",
        "role": "employee",
    }
    r = client.post("/api/v1/employees/", json=payload, headers=headers)
    assert r.status_code == 201, r.text
    emp_id = r.json()["id"]

    r = client.get(f"/api/v1/employees/{emp_id}", headers=headers)
    assert r.status_code == 200
    assert r.json()["employee_code"].startswith("EMP")

    r = client.get("/api/v1/employees/", headers=headers)
    assert r.status_code == 200
    assert r.json()["total"] >= 1
