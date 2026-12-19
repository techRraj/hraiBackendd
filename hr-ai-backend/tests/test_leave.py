def test_leave_flow(client, admin_token):
    admin_headers = {"Authorization": f"Bearer {admin_token}"}
    
    # 1. Create employee (bob)
    r = client.post(
        "/api/v1/employees/",
        json={
            "email": "bob@hrtest.com",
            "password": "Password123!",
            "first_name": "Bob",
            "last_name": "Smith",
            "job_title": "Analyst",
            "hire_date": "2024-02-01",
            "salary": "40000",
            "role": "employee",
        },
        headers=admin_headers,
    )
    assert r.status_code == 201, f"Employee creation failed: {r.text}"
    emp_id = r.json()["id"]

    # 2. Login as bob
    r = client.post(
        "/api/v1/auth/login",
        json={"email": "bob@hrtest.com", "password": "Password123!"},
    )
    assert r.status_code == 200
    bob_token = r.json()["access_token"]
    bob_headers = {"Authorization": f"Bearer {bob_token}"}

    # 3. Bob creates leave request for himself
    r = client.post(
        "/api/v1/leave/",
        json={
            "employee_id": emp_id,
            "leave_type": "annual",
            "start_date": "2024-06-01",
            "end_date": "2024-06-03",
            "reason": "Vacation",
        },
        headers=bob_headers,
    )
    assert r.status_code == 201, r.text
    leave_id = r.json()["id"]

    # 4. Admin approves the leave
    r = client.post(
        f"/api/v1/leave/{leave_id}/decision",
        json={"status": "approved", "decision_note": "ok"},
        headers=admin_headers,
    )
    assert r.status_code == 200
    assert r.json()["status"] == "approved"