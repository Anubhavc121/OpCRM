#!/usr/bin/env python3
"""
Test script to verify Operations CRM functionality
Run this after starting the server: uvicorn main:app --reload
"""
import requests
import json
from typing import Dict, Any

BASE_URL = "http://localhost:8000/api/v1"


def pretty_print(title: str, data: Any):
    """Pretty print JSON response"""
    print(f"\n{'='*60}")
    print(f"  {title}")
    print('='*60)
    print(json.dumps(data, indent=2, default=str))


def test_create_organization() -> int:
    """Test creating an organization"""
    response = requests.post(
        f"{BASE_URL}/organizations",
        json={"name": "Demo Organization"}
    )
    data = response.json()
    pretty_print("CREATE ORGANIZATION", data)
    assert response.status_code == 201
    return data["id"]


def test_create_users(org_id: int) -> Dict[str, int]:
    """Test creating users with different roles"""
    users = {
        "admin": {
            "name": "Anubhav Admin",
            "email": "anubhav@techstartup.com",
            "role": "admin",
            "organization_id": org_id
        },
        "manager": {
            "name": "PoppyManager",
            "email": "poppy@techstartup.com",
            "role": "manager",
            "organization_id": org_id
        },
        "operator": {
            "name": "Charles Operator",
            "email": "charles@techstartup.com",
            "role": "operator",
            "organization_id": org_id
        }
    }
    
    user_ids = {}
    for role, user_data in users.items():
        response = requests.post(f"{BASE_URL}/users", json=user_data)
        data = response.json()
        pretty_print(f"CREATE {role.upper()} USER", data)
        assert response.status_code == 201
        user_ids[role] = data["id"]
    
    return user_ids


def test_create_task(org_id: int, manager_id: int) -> int:
    """Test creating a task as manager"""
    response = requests.post(
        f"{BASE_URL}/tasks",
        json={
            "title": "Implement authentication system",
            "description": "Add JWT-based authentication",
            "organization_id": org_id
        },
        headers={"X-User-ID": str(manager_id)}
    )
    data = response.json()
    pretty_print("CREATE TASK (Manager)", data)
    assert response.status_code == 201
    return data["id"]


def test_assign_task(task_id: int, operator_id: int, manager_id: int):
    """Test assigning a task"""
    response = requests.post(
        f"{BASE_URL}/tasks/{task_id}/assign",
        json={"user_id": operator_id},
        headers={"X-User-ID": str(manager_id)}
    )
    data = response.json()
    pretty_print("ASSIGN TASK (Manager assigns to Operator)", data)
    assert response.status_code == 200


def test_update_task_status(task_id: int, operator_id: int):
    """Test updating task status as operator"""
    response = requests.patch(
        f"{BASE_URL}/tasks/{task_id}/status",
        json={"status": "in_progress"},
        headers={"X-User-ID": str(operator_id)}
    )
    data = response.json()
    pretty_print("UPDATE TASK STATUS (Operator)", data)
    assert response.status_code == 200


def test_get_tasks(org_id: int, admin_id: int):
    """Test getting all tasks"""
    response = requests.get(
        f"{BASE_URL}/tasks",
        params={"organization_id": org_id},
        headers={"X-User-ID": str(admin_id)}
    )
    data = response.json()
    pretty_print("GET ALL TASKS (Admin)", data)
    assert response.status_code == 200


def test_get_activity_logs(org_id: int, admin_id: int):
    """Test getting activity logs"""
    response = requests.get(
        f"{BASE_URL}/activity-logs",
        params={"organization_id": org_id, "limit": 20},
        headers={"X-User-ID": str(admin_id)}
    )
    data = response.json()
    pretty_print("GET ACTIVITY LOGS (Admin)", data)
    assert response.status_code == 200


def test_operator_cannot_create_task(org_id: int, operator_id: int):
    """Test that operator cannot create tasks"""
    response = requests.post(
        f"{BASE_URL}/tasks",
        json={
            "title": "Unauthorized task",
            "description": "This should fail",
            "organization_id": org_id
        },
        headers={"X-User-ID": str(operator_id)}
    )
    pretty_print("OPERATOR TRIES TO CREATE TASK (Should Fail)", response.json())
    assert response.status_code == 403


def test_operator_cannot_update_others_task(task_id: int, org_id: int, manager_id: int, operator_id: int):
    """Test that operator cannot update unassigned tasks"""
    # Create a new task unassigned
    response = requests.post(
        f"{BASE_URL}/tasks",
        json={
            "title": "Unassigned task",
            "description": "Not assigned to operator",
            "organization_id": org_id
        },
        headers={"X-User-ID": str(manager_id)}
    )
    unassigned_task_id = response.json()["id"]
    
    # Try to update as operator
    response = requests.patch(
        f"{BASE_URL}/tasks/{unassigned_task_id}/status",
        json={"status": "completed"},
        headers={"X-User-ID": str(operator_id)}
    )
    pretty_print("OPERATOR TRIES TO UPDATE UNASSIGNED TASK (Should Fail)", response.json())
    assert response.status_code == 403


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("  OPERATIONS CRM - COMPREHENSIVE TEST SUITE")
    print("="*60)
    
    try:
        # 1. Create organization
        org_id = test_create_organization()
        
        # 2. Create users
        user_ids = test_create_users(org_id)
        
        # 3. Create task
        task_id = test_create_task(org_id, user_ids["manager"])
        
        # 4. Assign task
        test_assign_task(task_id, user_ids["operator"], user_ids["manager"])
        
        # 5. Update task status
        test_update_task_status(task_id, user_ids["operator"])
        
        # 6. Get all tasks
        test_get_tasks(org_id, user_ids["admin"])
        
        # 7. Get activity logs
        test_get_activity_logs(org_id, user_ids["admin"])
        
        # 8. Test access control - operator cannot create task
        test_operator_cannot_create_task(org_id, user_ids["operator"])
        
        # 9. Test access control - operator cannot update others' tasks
        test_operator_cannot_update_others_task(
            task_id, org_id, user_ids["manager"], user_ids["operator"]
        )
        
        print("\n" + "="*60)
        print("  ✅ ALL TESTS PASSED!")
        print("="*60 + "\n")
        
    except AssertionError as e:
        print(f"\n❌ TEST FAILED: {e}\n")
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Cannot connect to server.")
        print("Please start the server first: uvicorn main:app --reload\n")
    except Exception as e:
        print(f"\n❌ UNEXPECTED ERROR: {e}\n")


if __name__ == "__main__":
    main()
