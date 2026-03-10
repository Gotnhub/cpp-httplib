import requests
import json

BASE_URL = "http://localhost:8080"

def test_create_note():
    print("=== Testing POST /notes ===")
    data = {
        "title": "Test Note",
        "content": "This is a test note content"
    }
    response = requests.post(f"{BASE_URL}/notes", json=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    assert response.status_code == 201, f"Expected 201, got {response.status_code}"
    return response.json()["id"]

def test_get_notes():
    print("\n=== Testing GET /notes ===")
    response = requests.get(f"{BASE_URL}/notes")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    return response.json()

def test_update_note(note_id):
    print("\n=== Testing PUT /notes/{id} ===")
    data = {
        "title": "Updated Test Note",
        "content": "This is updated content"
    }
    response = requests.put(f"{BASE_URL}/notes/{note_id}", json=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    assert response.status_code == 200, f"Expected 200, got {response.status_code}"
    return response.json()

def test_delete_note(note_id):
    print("\n=== Testing DELETE /notes/{id} ===")
    response = requests.delete(f"{BASE_URL}/notes/{note_id}")
    print(f"Status Code: {response.status_code}")
    assert response.status_code == 204, f"Expected 204, got {response.status_code}"

def test_invalid_note():
    print("\n=== Testing invalid note ID ===")
    response = requests.get(f"{BASE_URL}/notes/99999")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    assert response.status_code == 404, f"Expected 404, got {response.status_code}"

def test_missing_fields():
    print("\n=== Testing missing fields ===")
    data = {
        "title": ""
    }
    response = requests.post(f"{BASE_URL}/notes", json=data)
    print(f"Status Code: {response.status_code}")
    print(f"Response: {response.text}")
    assert response.status_code == 400, f"Expected 400, got {response.status_code}"

if __name__ == "__main__":
    try:
        # Test full workflow
        note_id = test_create_note()
        test_get_notes()
        test_update_note(note_id)
        test_get_notes()
        test_delete_note(note_id)
        test_get_notes()
        
        # Test error cases
        test_invalid_note()
        test_missing_fields()
        
        print("\n=== All tests passed! ===")
    except AssertionError as e:
        print(f"\n=== Test failed: {e} ===")
    except Exception as e:
        print(f"\n=== Error: {e} ===")
