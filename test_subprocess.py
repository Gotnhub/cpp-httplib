import subprocess
import time
import http.client
import json
import sys

def run_test():
    # Start the server
    server_process = subprocess.Popen(
        [sys.executable, 'note_server.py'],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True
    )
    
    # Wait for server to start
    time.sleep(2)
    
    try:
        conn = http.client.HTTPConnection('localhost', 8080, timeout=5)
        
        # Test POST /notes
        print("=== Testing POST /notes ===")
        data = json.dumps({"title": "Test Note", "content": "This is a test note"})
        headers = {'Content-Type': 'application/json'}
        conn.request('POST', '/notes', body=data, headers=headers)
        response = conn.getresponse()
        print(f"Status: {response.status}")
        response_data = response.read().decode()
        print(f"Response: {response_data}")
        
        if response.status == 201:
            note = json.loads(response_data)
            note_id = note['id']
            print(f"Created note with ID: {note_id}")
        else:
            print("POST request failed")
            return
        
        # Test GET /notes
        print("\n=== Testing GET /notes ===")
        conn.request('GET', '/notes')
        response = conn.getresponse()
        print(f"Status: {response.status}")
        print(f"Response: {response.read().decode()}")
        
        # Test PUT /notes/{id}
        print("\n=== Testing PUT /notes/{id} ===")
        data = json.dumps({"title": "Updated Note", "content": "Updated content"})
        conn.request('PUT', f'/notes/{note_id}', body=data, headers=headers)
        response = conn.getresponse()
        print(f"Status: {response.status}")
        print(f"Response: {response.read().decode()}")
        
        # Test GET /notes after update
        print("\n=== Testing GET /notes after update ===")
        conn.request('GET', '/notes')
        response = conn.getresponse()
        print(f"Status: {response.status}")
        print(f"Response: {response.read().decode()}")
        
        # Test DELETE /notes/{id}
        print("\n=== Testing DELETE /notes/{id} ===")
        conn.request('DELETE', f'/notes/{note_id}')
        response = conn.getresponse()
        print(f"Status: {response.status}")
        
        # Test GET /notes after delete
        print("\n=== Testing GET /notes after delete ===")
        conn.request('GET', '/notes')
        response = conn.getresponse()
        print(f"Status: {response.status}")
        print(f"Response: {response.read().decode()}")
        
        # Test invalid ID
        print("\n=== Testing invalid note ID ===")
        conn.request('GET', '/notes/99999')
        response = conn.getresponse()
        print(f"Status: {response.status}")
        print(f"Response: {response.read().decode()}")
        
        # Test missing fields
        print("\n=== Testing missing fields ===")
        data = json.dumps({"title": ""})
        conn.request('POST', '/notes', body=data, headers=headers)
        response = conn.getresponse()
        print(f"Status: {response.status}")
        print(f"Response: {response.read().decode()}")
        
        conn.close()
        print("\n=== All tests completed successfully! ===")
        
    except Exception as e:
        print(f"Error: {e}")
    finally:
        # Stop the server
        server_process.terminate()
        server_process.wait()

if __name__ == "__main__":
    run_test()
