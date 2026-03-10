#include <iostream>
#include <string>
#include <map>
#include <vector>
#include <cstdint>
#include <httplib.h>

using namespace httplib;

struct Note {
    uint64_t id;
    std::string title;
    std::string content;
};

std::map<uint64_t, Note> notes;
uint64_t next_id = 1;

std::string escape_json(const std::string &s) {
    std::string result;
    for (char c : s) {
        switch (c) {
            case '"': result += "\\\""; break;
            case '\\': result += "\\\\"; break;
            case '\b': result += "\\b"; break;
            case '\f': result += "\\f"; break;
            case '\n': result += "\\n"; break;
            case '\r': result += "\\r"; break;
            case '\t': result += "\\t"; break;
            default: result += c; break;
        }
    }
    return result;
}

std::string note_to_json(const Note &note) {
    return "{\"id\":" + std::to_string(note.id) + 
           ",\"title\":\"" + escape_json(note.title) + 
           "\",\"content\":\"" + escape_json(note.content) + "\"}";
}

std::string notes_to_json(const std::map<uint64_t, Note> &notes) {
    std::string result = "[";
    bool first = true;
    for (const auto &pair : notes) {
        if (!first) {
            result += ",";
        }
        result += note_to_json(pair.second);
        first = false;
    }
    result += "]";
    return result;
}

std::string trim(const std::string &s) {
    size_t start = s.find_first_not_of(" \t\n\r");
    size_t end = s.find_last_not_of(" \t\n\r");
    if (start == std::string::npos) return "";
    return s.substr(start, end - start + 1);
}

bool parse_json_value(const std::string &json, const std::string &key, std::string &value) {
    std::string search_key = "\"" + key + "\":";
    size_t pos = json.find(search_key);
    if (pos == std::string::npos) return false;
    
    pos += search_key.length();
    pos = json.find_first_not_of(" \t\n\r", pos);
    if (pos == std::string::npos) return false;
    
    if (json[pos] == '"') {
        pos++;
        size_t end_pos = pos;
        while (end_pos < json.length()) {
            if (json[end_pos] == '"' && (end_pos == 0 || json[end_pos - 1] != '\\')) {
                break;
            }
            end_pos++;
        }
        if (end_pos < json.length()) {
            value = json.substr(pos, end_pos - pos);
            return true;
        }
    }
    return false;
}

int main(void) {
    Server svr;

    if (!svr.is_valid()) {
        std::cerr << "server has an error..." << std::endl;
        return -1;
    }

    svr.Post("/notes", [](const Request &req, Response &res) {
        std::string title, content;
        if (!parse_json_value(req.body, "title", title) || 
            !parse_json_value(req.body, "content", content)) {
            res.status = 400;
            res.set_content("{\"error\":\"Missing required fields: title and content are required\"}", "application/json");
            return;
        }
        
        title = trim(title);
        content = trim(content);
        
        if (title.empty()) {
            res.status = 400;
            res.set_content("{\"error\":\"Title cannot be empty\"}", "application/json");
            return;
        }
        
        Note note;
        note.id = next_id++;
        note.title = title;
        note.content = content;
        notes[note.id] = note;
        
        res.status = 201;
        res.set_content(note_to_json(note), "application/json");
    });

    svr.Get("/notes", [](const Request & /*req*/, Response &res) {
        res.set_content(notes_to_json(notes), "application/json");
    });

    svr.Put(R"(/notes/(\d+))", [](const Request &req, Response &res) {
        uint64_t id = std::stoull(req.matches[1]);
        
        auto it = notes.find(id);
        if (it == notes.end()) {
            res.status = 404;
            res.set_content("{\"error\":\"Note not found\"}", "application/json");
            return;
        }
        
        std::string title, content;
        if (!parse_json_value(req.body, "title", title) || 
            !parse_json_value(req.body, "content", content)) {
            res.status = 400;
            res.set_content("{\"error\":\"Missing required fields: title and content are required\"}", "application/json");
            return;
        }
        
        title = trim(title);
        content = trim(content);
        
        if (title.empty()) {
            res.status = 400;
            res.set_content("{\"error\":\"Title cannot be empty\"}", "application/json");
            return;
        }
        
        it->second.title = title;
        it->second.content = content;
        
        res.set_content(note_to_json(it->second), "application/json");
    });

    svr.Delete(R"(/notes/(\d+))", [](const Request &req, Response &res) {
        uint64_t id = std::stoull(req.matches[1]);
        
        auto it = notes.find(id);
        if (it == notes.end()) {
            res.status = 404;
            res.set_content("{\"error\":\"Note not found\"}", "application/json");
            return;
        }
        
        notes.erase(it);
        res.status = 204;
    });

    svr.set_error_handler([](const Request & /*req*/, Response &res) {
        res.set_content("{\"error\":\"Not found\"}", "application/json");
    });

    std::cout << "Note server starting on http://localhost:8080" << std::endl;
    std::cout << "Available endpoints:" << std::endl;
    std::cout << "  POST /notes    - Create a new note" << std::endl;
    std::cout << "  GET /notes     - Get all notes" << std::endl;
    std::cout << "  PUT /notes/{id} - Update a note" << std::endl;
    std::cout << "  DELETE /notes/{id} - Delete a note" << std::endl;
    std::cout << std::endl;
    std::cout << "Example request body:" << std::endl;
    std::cout << "  {\"title\":\"Note Title\",\"content\":\"Note Content\"}" << std::endl;
    
    svr.listen("localhost", 8080);

    return 0;
}
