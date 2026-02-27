<!-- Chat Application README -->

# 🔌 One-on-One Chat Application

A Python-based client-server chat application that enables real-time one-on-one messaging with a centralized server managing all connections and message routing.

## 📋 Architecture Overview

### Design Principles

1. **Centralized Server**: Single Python server manages all client connections, validates users, tracks online status, and routes messages
2. **Parallel Client Threads**: Each client runs two concurrent threads:
   - **Send Thread**: Handles user input and sends messages
   - **Receive Thread**: Listens for incoming messages from server
3. **Protocol Independence**: All messages use structured JSON format, making the backend independent of UI implementation
4. **One-on-One Communication**: Each client can select exactly one recipient at a time for focused conversation

### Component Structure

```
Chat Application
├── chat_server.py       (Central server managing all connections)
└── chat_client.py       (CLI client with send/receive threads)
```

## 🏗️ Component Details

### Server (chat_server.py)

**Responsibilities:**
- Listen for incoming client connections on a TCP socket
- Validate new clients with unique usernames (3-20 alphanumeric characters)
- Maintain registry of online users
- Forward messages only to intended recipients
- Handle client disconnections gracefully
- Thread-safe access to shared client state using locks

**Key Classes:**
- `ChatServer`: Main server class managing connections

**Key Methods:**
- `start()`: Start listening for connections
- `_handle_client()`: Manage individual client connection
- `_process_message()`: Route incoming messages
- `_handle_chat_message()`: Forward messages to recipient
- `_handle_select_recipient()`: Update client's chat target
- `_remove_client()`: Clean disconnection

**Thread Safety:**
- Uses `threading.Lock` to protect shared `clients` dictionary
- Each client connection runs in its own thread
- Safe concurrent access from multiple client threads

### Client (chat_client.py)

**Responsibilities:**
- Connect to server with unique username
- Display list of online users
- Select one user for one-on-one chat
- Send messages in parallel thread
- Receive messages in parallel thread without blocking
- Handle user commands (/users, /select, /quit)

**Key Classes:**
- `ChatClient`: Main client class handling connection and communication

**Key Methods:**
- `connect()`: Establish server connection and login
- `start()`: Start send and receive threads
- `_send_messages()`: Main loop handling user input and commands
- `_receive_messages()`: Background thread listening for server messages
- `_send_message()`: Send message to selected recipient
- `_handle_command()`: Process user commands
- `disconnect()`: Clean shutdown

**Threading Model:**
- Main thread: Input loop (send thread)
- Background thread: Receiving messages (receive thread)
- Both can operate independently for real-time communication

## 📱 Message Protocol (JSON Format)

### Login Message
```json
{
  "type": "login",
  "username": "alice"
}
```

### Login Success Response
```json
{
  "type": "login_success",
  "username": "alice",
  "online_users": ["bob", "charlie"]
}
```

### Get Users Request
```json
{
  "type": "get_users"
}
```

### User List Response
```json
{
  "type": "user_list",
  "users": ["bob", "charlie", "david"]
}
```

### Select Recipient
```json
{
  "type": "select_recipient",
  "recipient": "bob"
}
```

### Recipient Selected Confirmation
```json
{
  "type": "recipient_selected",
  "recipient": "bob"
}
```

### Chat Message
```json
{
  "type": "message",
  "text": "Hello! How are you?"
}
```

### Message Forwarding (Recipient View)
```json
{
  "type": "message",
  "from": "alice",
  "text": "Hello! How are you?"
}
```

### Message Delivery Confirmation
```json
{
  "type": "message_sent",
  "to": "bob",
  "text": "Hello! How are you?"
}
```

### Error Message
```json
{
  "type": "error",
  "message": "User \"bob\" is not online"
}
```

### Disconnect
```json
{
  "type": "disconnect"
}
```

## 🚀 Getting Started

### Prerequisites
- Python 3.7+
- Standard library only (socket, threading, json, logging)

### Running the Server

1. Open a terminal/PowerShell and navigate to the project directory
2. Start the server:
   ```bash
   python chat_server.py
   ```
   
   Expected output:
   ```
   2024-01-28 10:30:45,123 - INFO - Server started on localhost:5555
   ```

3. Server will listen on `localhost:5555` by default
4. Keep the server running - it handles all client connections

### Running Clients

1. Open a new terminal/PowerShell for each client
2. Start a client:
   ```bash
   python chat_client.py
   ```
   
3. Enter your username when prompted (3-20 alphanumeric characters):
   ```
   Enter your username (3-20 alphanumeric characters): alice
   ```

4. See connected users and use chat commands

## 💬 Client Commands

Once connected, use these commands:

| Command | Description | Example |
|---------|-------------|---------|
| `/users` | Display all online users | `/users` |
| `/select <username>` | Select a user to chat with | `/select bob` |
| `/quit` | Disconnect from server | `/quit` |
| Any text | Send message to selected recipient | `Hello!` |

## 📖 Usage Example

### Terminal 1 (Server)
```bash
$ python chat_server.py
2024-01-28 10:30:45,123 - INFO - Server started on localhost:5555
2024-01-28 10:30:52,456 - INFO - New connection from ('127.0.0.1', 54321)
2024-01-28 10:30:52,789 - INFO - User 'alice' logged in from ('127.0.0.1', 54321)
2024-01-28 10:30:58,123 - INFO - New connection from ('127.0.0.1', 54322)
2024-01-28 10:30:58,456 - INFO - User 'bob' logged in from ('127.0.0.1', 54322)
2024-01-28 10:30:59,789 - INFO - User 'alice' selected 'bob' as recipient
2024-01-28 10:31:02,123 - INFO - User forwarding message from 'alice' to 'bob'
```

### Terminal 2 (Client - alice)
```
============================================================
🔌 Chat Client
============================================================
Enter your username (3-20 alphanumeric characters): alice
✅ Connected as 'alice'
📊 Online users: 

============================================================
💬 Chat Commands:
  /users              - Show online users
  /select <username>  - Select user to chat with
  /quit               - Exit chat
  (any text)          - Send message to selected user
============================================================

[No recipient] > /users
📊 Online users: bob
[No recipient] > /select bob
✅ Now chatting with 'bob'
[bob] > Hello Bob! How are you?
✓ Message sent to bob
[bob] > 📨 bob: Hey alice! Doing great!
[bob] > /quit

👋 Disconnected from server
```

### Terminal 3 (Client - bob)
```
============================================================
🔌 Chat Client
============================================================
Enter your username (3-20 alphanumeric characters): bob
✅ Connected as 'bob'
📊 Online users: alice

============================================================
💬 Chat Commands:
  /users              - Show online users
  /select <username>  - Select user to chat with
  /quit               - Exit chat
  (any text)          - Send message to selected user
============================================================

[No recipient] > /select alice
✅ Now chatting with 'alice'
[alice] > 📨 alice: Hello Bob! How are you?
[alice] > Hey alice! Doing great!
✓ Message sent to alice
[alice] > /quit

👋 Disconnected from server
```

## 🔄 Real-Time Communication Flow

### Sequence: Two clients exchanging messages

```
alice (Terminal 2)          Server              bob (Terminal 3)
      |                      |                      |
      | /select bob          |                      |
      |----->recv----->|  update bob as recipient  |
      |                |                            |
      |  Hello Bob!    |                            |
      |----->send----->|  message_sent confirm      |
      |     confirm     |                            |
      |<-----recv-------|                            |
      |                |                  forward message
      |                |---->forward----->|
      |                |                  display "alice: Hello Bob!"
      |                |   message_sent   |
      |                |<-----send--------|
      |                |                  |
      |                | Hey alice!...    |
      |                |<----recv--------|
      |    display     |                  |
      | "bob: Hey..."  |                  |
      |<-----recv------|                  |
      |                | message_sent     |
      |                |----->forward---->|
```

## 🧪 Testing the Application

### Test Case 1: Basic Connection
1. Start server
2. Start one client and verify login succeeds
3. Check that client can view commands

**Expected Result**: Client connects and displays username and online users

### Test Case 2: Multiple Clients
1. Start server
2. Start client 1 (alice) 
3. Check `/users` shows empty list initially
4. Start client 2 (bob)
5. In alice's client, run `/users` again

**Expected Result**: alice now sees bob in the online users list

### Test Case 3: Recipient Selection
1. Start server, alice, and bob
2. In alice's client: `/select bob`
3. In bob's client: `/select alice`

**Expected Result**: Both clients show recipient selected confirmation

### Test Case 4: Message Exchange
1. Complete Test Case 3 setup
2. In alice's client: type "Hi Bob!" and press Enter
3. Watch bob's terminal for incoming message
4. In bob's client: type "Hi Alice!" and press Enter
5. Watch alice's terminal for incoming message

**Expected Result**: Messages appear instantly in recipient's terminal without disrupting input

### Test Case 5: Invalid Recipient
1. In alice's client: `/select nonexistent`

**Expected Result**: Error message "User \"nonexistent\" is not online"

### Test Case 6: Duplicate Username
1. Start server and client 1 (alice)
2. Start client 2 and try username "alice"

**Expected Result**: Connection rejected with "already taken" error

### Test Case 7: Offline Recipient
1. Start server, alice, and bob
2. alice: `/select bob`
3. bob: `/quit`
4. alice: send any message

**Expected Result**: Error message that bob is offline, recipient cleared

### Test Case 8: Parallel Send/Receive
1. Setup alice and bob chatting
2. Quickly type multiple messages in alice's client
3. While typing, watch for incoming messages from bob in the display

**Expected Result**: Messages display without blocking input line

## 🔐 Security Considerations

- Username validation prevents SQL injection (alphanumeric only)
- Messages are not encrypted (for local use only)
- No authentication beyond username uniqueness
- For production, consider:
  - User authentication/passwords
  - Message encryption (SSL/TLS)
  - Rate limiting to prevent DoS
  - Message size limits
  - User blocking/reporting

## 🎯 Future Enhancements

1. **Group Chat**: Support multiple recipients in one conversation
2. **Message History**: Persist messages to database
3. **Web UI**: Replace CLI with web interface
4. **User Profiles**: Display user status and last seen
5. **Typing Indicators**: Show when user is typing
6. **File Transfer**: Send files between users
7. **End-to-End Encryption**: Secure message privacy
8. **Mobile Clients**: Native mobile apps
9. **Authentication**: Username/password or OAuth
10. **Message Search**: Find past conversations

## 📝 Protocol Extensibility

The JSON protocol design allows easy addition of new features:

**New Message Type Example**:
```python
# Server-side
def _handle_typing_indicator(self, username: str, message: dict):
    """Handle typing indicator from client"""
    recipient = message.get('recipient')
    typing_message = {
        'type': 'user_typing',
        'user': username
    }
    # Forward to recipient...

# Client-side command
/typing <recipient>  # Notify recipient that you're typing
```

## 📄 Code Quality

- **Logging**: All important events logged with timestamps
- **Error Handling**: Graceful handling of network errors and disconnections
- **Thread Safety**: Lock-protected shared data structures
- **Documentation**: Comprehensive docstrings for all classes and methods
- **Separation of Concerns**: Server handles routing, client handles UI
- **Extensible Design**: Easy to add new message types and commands

## 📞 Troubleshooting

### "Connection refused" error
- Ensure server is running: `python chat_server.py`
- Check server is on localhost:5555
- Verify firewall allows localhost connections

### "Username already taken" error
- Username is already logged in
- Choose a different username
- Wait for previous session to timeout (automatic after disconnect)

### Messages not appearing
- Verify both clients have selected each other as recipients
- Check recipient username is correct (case-sensitive)
- Ensure both clients are still connected

### Server crashes
- Check error messages in server terminal
- Ensure port 5555 is available
- Try different port by modifying `port=5555` parameter

## 📚 References

- Python socket documentation: https://docs.python.org/3/library/socket.html
- Threading in Python: https://docs.python.org/3/library/threading.html
- JSON protocol: https://www.json.org/

---

**Version**: 1.0  
**Language**: Python 3.7+  
**Dependencies**: None (standard library only)
