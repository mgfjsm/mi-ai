# API Reference

## Base URL
```
http://localhost:8000
```

## Authentication
All endpoints accept optional authentication headers (JWT tokens).

## Response Format
All responses are JSON format with the following structure:
```json
{
  "success": true/false,
  "data": {...},
  "error": "error message if any",
  "timestamp": "2024-01-01T12:00:00"
}
```

---

## Endpoints

### 1. Health & Status

#### GET /health
Check if the API server is running and healthy.

**Response:**
```json
{
  "status": "healthy",
  "app": "AI Assistant",
  "version": "1.0.0",
  "mode": "offline",
  "platform": "windows"
}
```

**Status Codes:** 200 (OK)

---

#### GET /status
Get detailed application status and statistics.

**Response:**
```json
{
  "status": "running",
  "environment": "development",
  "debug": true,
  "total_commands": 42,
  "database": "connected",
  "timestamp": "2024-01-01T12:00:00"
}
```

**Status Codes:** 200 (OK), 500 (Error)

---

### 2. Commands

#### POST /api/commands/execute
Execute a new command.

**Parameters:**
- `user_id` (string, required): User identifier
- `command_text` (string, required): Command to execute
- `language` (string, optional): Command language (en, hi, hi-en). Default: "en"

**Request:**
```
POST /api/commands/execute?user_id=default_user&command_text=hello&language=en
```

**Response:**
```json
{
  "success": true,
  "command_id": 123
}
```

**Status Codes:** 200 (Success), 400 (Bad Request)

---

#### GET /api/commands/{command_id}
Retrieve details of a specific command.

**Parameters:**
- `command_id` (integer, path): ID of the command

**Request:**
```
GET /api/commands/123
```

**Response:**
```json
{
  "id": 123,
  "command_text": "hello world",
  "language": "en",
  "intent": "greeting",
  "confidence": 0.95,
  "executed": true,
  "result": "Command executed successfully",
  "created_at": "2024-01-01T12:00:00",
  "execution_time": 0.5
}
```

**Status Codes:** 200 (OK), 404 (Not Found), 400 (Error)

---

#### GET /api/commands/user/{user_id}
Get command history for a user.

**Parameters:**
- `user_id` (string, path): User identifier
- `limit` (integer, query, optional): Max commands to return. Default: 50

**Request:**
```
GET /api/commands/user/default_user?limit=50
```

**Response:**
```json
{
  "user_id": "default_user",
  "count": 5,
  "commands": [
    {
      "id": 123,
      "command_text": "hello",
      "intent": "greeting",
      "executed": true,
      "created_at": "2024-01-01T12:00:00"
    }
  ]
}
```

**Status Codes:** 200 (OK), 400 (Error)

---

### 3. Learning & Patterns

#### POST /api/learning/record
Record machine learning training data.

**Parameters:**
- `user_id` (string, required): User identifier
- `input_features` (JSON, required): Features extracted from command
- `output_label` (string, required): Expected output/intent
- `command_id` (integer, optional): Related command ID
- `feedback_score` (float, optional): Feedback score (-1.0 to 1.0)

**Request:**
```json
POST /api/learning/record
{
  "user_id": "default_user",
  "input_features": {"text": "open file", "length": 9},
  "output_label": "file_operation"
}
```

**Response:**
```json
{
  "success": true,
  "learning_id": 456
}
```

**Status Codes:** 200 (Success), 400 (Error)

---

#### GET /api/learning/patterns/{user_id}
Detect usage patterns from command history.

**Parameters:**
- `user_id` (string, path): User identifier

**Request:**
```
GET /api/learning/patterns/default_user
```

**Response:**
```json
{
  "user_id": "default_user",
  "patterns_count": 3,
  "patterns": [
    {
      "intent": "file_operation",
      "count": 15
    },
    {
      "intent": "browser",
      "count": 8
    }
  ]
}
```

**Status Codes:** 200 (OK), 400 (Error)

---

#### GET /api/learning/stats/{user_id}
Get learning and usage statistics.

**Parameters:**
- `user_id` (string, path): User identifier

**Request:**
```
GET /api/learning/stats/default_user
```

**Response:**
```json
{
  "total_commands": 42,
  "executed_commands": 40,
  "learning_records": 15,
  "patterns_detected": 3,
  "execution_rate": 95.24
}
```

**Status Codes:** 200 (OK), 400 (Error)

---

### 4. Automations

#### POST /api/automations/create
Create a new automation rule.

**Parameters:**
- `user_id` (string, required): User identifier
- `name` (string, required): Automation name
- `trigger_command` (string, required): Command that triggers automation
- `action_script` (string, required): Script to execute
- `platform_target` (string, optional): Target platform (windows, linux). Default: "windows"
- `requires_confirmation` (boolean, optional): Require user confirmation. Default: true

**Request:**
```json
POST /api/automations/create
{
  "user_id": "default_user",
  "name": "Open Browser",
  "trigger_command": "open browser",
  "action_script": "start chrome.exe",
  "platform_target": "windows"
}
```

**Response:**
```json
{
  "success": true,
  "automation_id": 789
}
```

**Status Codes:** 200 (Success), 403 (Forbidden), 400 (Error)

---

#### POST /api/automations/{automation_id}/execute
Execute an automation rule.

**Parameters:**
- `automation_id` (integer, path): Automation ID
- `user_id` (string, query): User identifier
- `force` (boolean, optional): Skip platform check. Default: false

**Request:**
```
POST /api/automations/789/execute?user_id=default_user
```

**Response:**
```json
{
  "success": true,
  "output": "Script executed successfully",
  "error": ""
}
```

**Status Codes:** 200 (OK), 400 (Error)

---

#### GET /api/automations/{user_id}
Get user's automations.

**Parameters:**
- `user_id` (string, path): User identifier

**Request:**
```
GET /api/automations/default_user
```

**Response:**
```json
{
  "user_id": "default_user",
  "count": 3,
  "automations": [
    {
      "id": 789,
      "name": "Open Browser",
      "trigger_command": "open browser",
      "enabled": true,
      "execute_count": 15
    }
  ]
}
```

**Status Codes:** 200 (OK), 400 (Error)

---

## Error Handling

Standard error response:
```json
{
  "error": "Detailed error message",
  "error_code": "COMMAND_NOT_FOUND"
}
```

**Common Error Codes:**
- `400`: Bad Request - Invalid parameters
- `403`: Forbidden - Permission denied
- `404`: Not Found - Resource not found
- `500`: Internal Server Error

---

## Rate Limiting

No rate limiting is currently implemented. Production deployments should implement appropriate rate limiting.

---

## Examples

### Execute Command and Get Result
```bash
# Execute command
curl -X POST "http://localhost:8000/api/commands/execute?user_id=user1&command_text=hello&language=en"

# Get result
curl "http://localhost:8000/api/commands/123"
```

### Get User Statistics
```bash
curl "http://localhost:8000/api/learning/stats/user1"
```

### Create Automation
```bash
curl -X POST "http://localhost:8000/api/automations/create" \
  -H "Content-Type: application/json" \
  -d '{
    "user_id": "user1",
    "name": "Close Browser",
    "trigger_command": "close browser",
    "action_script": "taskkill /IM chrome.exe"
  }'
```

---

## WebSocket Support

Future versions will support WebSocket for real-time updates:
```
ws://localhost:8000/ws/{user_id}
```

---

## Versioning

API version: `1.0.0`

Future versions will maintain backward compatibility where possible.
