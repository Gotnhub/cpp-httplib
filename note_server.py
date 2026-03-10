from http.server import HTTPServer, BaseHTTPRequestHandler
import json
from urllib.parse import urlparse

notes = {}
next_id = 1

class NoteHandler(BaseHTTPRequestHandler):
    def _send_response(self, status_code, data=None):
        self.send_response(status_code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
        if data is not None:
            self.wfile.write(json.dumps(data).encode('utf-8'))
    
    def do_OPTIONS(self):
        self.send_response(200)
        self.send_header('Access-Control-Allow-Origin', '*')
        self.send_header('Access-Control-Allow-Methods', 'GET, POST, PUT, DELETE, OPTIONS')
        self.send_header('Access-Control-Allow-Headers', 'Content-Type')
        self.end_headers()
    
    def do_GET(self):
        parsed_path = urlparse(self.path)
        if parsed_path.path == '/notes':
            notes_list = list(notes.values())
            self._send_response(200, notes_list)
        else:
            self._send_response(404, {'error': 'Not found'})
    
    def do_POST(self):
        parsed_path = urlparse(self.path)
        if parsed_path.path == '/notes':
            content_length = int(self.headers.get('Content-Length', 0))
            if content_length == 0:
                self._send_response(400, {'error': 'Missing request body'})
                return
            
            body = self.rfile.read(content_length).decode('utf-8')
            try:
                data = json.loads(body)
            except json.JSONDecodeError:
                self._send_response(400, {'error': 'Invalid JSON'})
                return
            
            if 'title' not in data or 'content' not in data:
                self._send_response(400, {'error': 'Missing required fields: title and content are required'})
                return
            
            title = data['title'].strip()
            content = data['content'].strip()
            
            if not title:
                self._send_response(400, {'error': 'Title cannot be empty'})
                return
            
            global next_id
            note = {
                'id': next_id,
                'title': title,
                'content': content
            }
            notes[next_id] = note
            next_id += 1
            
            self._send_response(201, note)
        else:
            self._send_response(404, {'error': 'Not found'})
    
    def do_PUT(self):
        parsed_path = urlparse(self.path)
        if parsed_path.path.startswith('/notes/'):
            try:
                note_id = int(parsed_path.path.split('/')[2])
            except (IndexError, ValueError):
                self._send_response(404, {'error': 'Note not found'})
                return
            
            if note_id not in notes:
                self._send_response(404, {'error': 'Note not found'})
                return
            
            content_length = int(self.headers.get('Content-Length', 0))
            if content_length == 0:
                self._send_response(400, {'error': 'Missing request body'})
                return
            
            body = self.rfile.read(content_length).decode('utf-8')
            try:
                data = json.loads(body)
            except json.JSONDecodeError:
                self._send_response(400, {'error': 'Invalid JSON'})
                return
            
            if 'title' not in data or 'content' not in data:
                self._send_response(400, {'error': 'Missing required fields: title and content are required'})
                return
            
            title = data['title'].strip()
            content = data['content'].strip()
            
            if not title:
                self._send_response(400, {'error': 'Title cannot be empty'})
                return
            
            note = notes[note_id]
            note['title'] = title
            note['content'] = content
            
            self._send_response(200, note)
        else:
            self._send_response(404, {'error': 'Not found'})
    
    def do_DELETE(self):
        parsed_path = urlparse(self.path)
        if parsed_path.path.startswith('/notes/'):
            try:
                note_id = int(parsed_path.path.split('/')[2])
            except (IndexError, ValueError):
                self._send_response(404, {'error': 'Note not found'})
                return
            
            if note_id not in notes:
                self._send_response(404, {'error': 'Note not found'})
                return
            
            del notes[note_id]
            self._send_response(204, None)
        else:
            self._send_response(404, {'error': 'Not found'})

def main():
    port = 8080
    server_address = ('localhost', port)
    httpd = HTTPServer(server_address, NoteHandler)
    
    print(f"Note server starting on http://localhost:{port}")
    print("Available endpoints:")
    print("  POST /notes    - Create a new note")
    print("  GET /notes     - Get all notes")
    print("  PUT /notes/{id} - Update a note")
    print("  DELETE /notes/{id} - Delete a note")
    print()
    print("Example request body:")
    print('  {"title":"Note Title","content":"Note Content"}')
    
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
        httpd.server_close()

if __name__ == '__main__':
    main()
