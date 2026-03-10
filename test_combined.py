import threading
import time
import http.client
import json
from http.server import HTTPServer
from note_server import NoteHandler

# Start server in a separate thread
server = None
server_thread = None

def run_server():
    global server
    server_address = ('localhost', 8080)
    server = HTTPServer(server_address, NoteHandler)
    server.serve_forever()

def run_tests():
    time.sleep(1)  # Give server time to start
    
    conn = http.client.HTTPConnection('localhost', 8080)
    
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
        conn.close()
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
    print("\n=== All tests completed! ===")

if __name__ == "__main__":
    # Start server thread
    server_thread = threading.Thread(target=run_server)
    server_thread.daemon = True
    server_thread.start()
    
    # Run tests
    run_tests()
    
    # Cleanup
    if server:
        server.shutdown()
        server.server_close()
