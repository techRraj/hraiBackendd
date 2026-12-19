def test_leave_flow(client, admin_token):
    headers = {"Authorization": f"Bearer {admin_token}"}
    
    # पहले admin user के लिए employee record बनाएँ (leave endpoint के लिए ज़रूरी)
    r = client.post(
        "/api/v1/employees/",
        json={
            "email": "admin@hrtest.com",
            "password": "Admin@12345",
            "first_name": "Admin",
            "last_name": "User",
            "job_title": "HR Manager",
            "hire_date": "2024-01-01",
            "salary": "50000",
            "role": "admin",
        },
        headers=headers,
    )
    assert r.status_code == 201, f"Admin employee creation failed: {r.text}"
    
    # अब bob को बनाएँ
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
        headers=headers,
    )
    emp_id = r.json()["id"]

    r = client.post(
        "/api/v1/leave/",
        json={
            "employee_id": emp_id,
            "leave_type": "annual",
            "start_date": "2024-06-01",
            "end_date": "2024-06-03",
            "reason": "Vacation",
        },
        headers=headers,
    )
    assert r.status_code == 201, r.text
    leave_id = r.json()["id"]

    r = client.post(
        f"/api/v1/leave/{leave_id}/decision",
        json={"status": "approved", "decision_note": "ok"},
        headers=headers,
    )
    assert r.status_code == 200
    assert r.json()["status"] == "approved"