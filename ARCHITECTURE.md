<!-- Architecture and Design Patterns -->

# 🏗️ Architecture & Design Patterns

Comprehensive visual guides to the chat application architecture.

## System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                         CHAT APPLICATION                         │
└─────────────────────────────────────────────────────────────────┘

┌──────────────────┐              ┌──────────────────┐
│   CLI Client 1   │              │   CLI Client 2   │
│   (Alice)        │              │   (Bob)          │
│                  │              │                  │
│  ┌────────────┐  │              │  ┌────────────┐  │
│  │Send Thread │  │              │  │Send Thread │  │
│  │(Main)      │  │              │  │(Main)      │  │
│  └─────┬──────┘  │              │  └─────┬──────┘  │
│        │         │              │        │         │
│  ┌─────▼──────┐  │              │  ┌─────▼──────┐  │
│  │Receive     │  │              │  │Receive     │  │
│  │Thread      │  │              │  │Thread      │  │
│  │(Async)     │  │              │  │(Async)     │  │
│  └─────┬──────┘  │              │  └─────┬──────┘  │
└────────┼─────────┘              └────────┼────────┘
         │                                 │
         │         JSON Protocol           │
         │  (TCP Sockets on :5555)         │
         │                                 │
         └────────────┬────────────────────┘
                      │
                      ▼
         ┌────────────────────────┐
         │   CENTRAL SERVER       │
         │   - Connection Mgmt    │
         │   - User Tracking      │
         │   - Message Routing    │
         │   - Validation         │
         │                        │
         │  ┌──────────────────┐  │
         │  │  clients Dict    │  │
         │  │  [user→socket]   │  │
         │  └──────────────────┘  │
         │        (locked)        │
         │                        │
         │  Thread-safe:          │
         │  - Multiple client     │
         │    handler threads    │
         │  - Lock-protected     │
         │    data access       │
         └────────────────────────┘
```

## Client Architecture

```
ChatClient Application
│
├─ connect() ──────────────────────┐
│  │                               │
│  ├─ Create socket                │
│  ├─ Get username from user       │
│  ├─ Send login JSON message      │
│  └─ Receive login_success        │
│                                  │
├─ start() ──────────────────────┐ │
│  │                            │ │
│  ├─ Spawn receive thread ────►├─┼─ _receive_messages()
│  │                            │ │
│  └─ Run send loop (main) ─────┼─┼─ _send_messages()
│                               │ │
│                               ▼ ▼

MAIN THREAD (Send)          BACKGROUND THREAD (Receive)
├─ Display prompt            ├─ Listen on socket
├─ Read user input           ├─ Parse JSON message
├─ Parse command             ├─ Handle by type:
│  │                         │  ├─ message → display
│  ├─ /users                │  ├─ user_list → display
│  ├─ /select               │  ├─ error → display
│  ├─ /quit                 │  └─ recipient_selected
│  └─ Send message          │
└─ Send JSON to socket       └─ Loop (no blocking)
```

## Server Architecture

```
ChatServer
│
├─ __init__() ────────────────────┐
│  └─ Initialize server state     │
│                                 │
├─ start() ──────────────────────┐│
│  │                            ││
│  ├─ Create server socket      ││
│  ├─ Bind to port 5555         ││
│  ├─ Listen for connections    ││
│  │                            ││
│  └─ Loop: Accept connections ││
│      │                        ││
│      └─ For each connection:  ││
│         │                     ││
│         └─ Spawn thread ──────┼┼──────┐
│            _handle_client()   ││      │
│                               ││      │
│                               ▼▼      ▼
│
├─ Shared State (with Lock)
│  └─ clients = {
│       "alice": (socket, "bob", address),
│       "bob": (socket, "alice", address),
│       "charlie": (socket, None, address),
│       ...
│     }
│
└─ Per-Client Thread
   ├─ _client_message_loop()
   │  ├─ Receive JSON from socket
   │  └─ Process messages
   │
   └─ _process_message()
      ├─ Route by type:
      │  ├─ login → validate, store
      │  ├─ get_users → send list
      │  ├─ select_recipient → update
      │  ├─ message → forward
      │  └─ disconnect → cleanup
      │
      └─ Thread-safe operations:
         └─ Always use lock when
            accessing clients dict
```

## Message Flow Diagram

```
ALICE (Client)          SOCKET              SERVER          SOCKET         BOB (Client)
                                           (localhost:5555)
     │                                          │                               │
     │ {type: login, username: alice}           │                               │
     ├────────────────────────────────────────►│                               │
     │                                     Validate/Store                       │
     │                      {type: login_success}                               │
     │◄────────────────────────────────────────┤                               │
     │                                          │                               │
     │ {type: select_recipient, recipient: bob}│                               │
     ├────────────────────────────────────────►│                               │
     │                            Update recipient                              │
     │                      {type: recipient_selected}                          │
     │◄────────────────────────────────────────┤                               │
     │                                          │                               │
     │ {type: message, text: "Hello Bob!"}      │                               │
     ├────────────────────────────────────────►│                               │
     │                          Lookup bob socket
     │                          Validate online
     │                          Forward message ────────────────────────────────►│
     │                                          │  {type: message,              │
     │                                          │   from: alice,               │
     │                                          │   text: "Hello Bob!"}        │
     │                                          │                        Display │
     │                                          │                        message│
     │                    {type: message_sent}  │                               │
     │◄────────────────────────────────────────┤                               │
     │ Display confirmation                    │                               │
     │                                          │                               │
     │                                          │ {type: message, text: "Hi"}   │
     │                                          │◄─────────────────────────────┤
     │◄────────────────────────────────────────┤                               │
     │                        Forward to alice
     │ Display received message                 │                               │
```

## Data Structures

### Server Client Registry

```python
clients = {
    "alice": (
        socket.socket(...),      # Connection socket
        "bob",                   # Selected recipient
        ("127.0.0.1", 54321)    # Client address
    ),
    "bob": (
        socket.socket(...),
        "alice",
        ("127.0.0.1", 54322)
    ),
    "charlie": (
        socket.socket(...),
        None,                    # No recipient selected
        ("127.0.0.1", 54323)
    )
}
```

### JSON Message Structure

```
All messages follow this pattern:

{
    "type": "message_type_string",  # Required: identifies message
    ...additional fields...         # Type-specific fields
}

Message Type Examples:
├─ login
├─ login_success
├─ error
├─ user_list
├─ get_users
├─ select_recipient
├─ recipient_selected
├─ message
├─ message_sent
└─ disconnect
```

## Threading Model

### Server Threading

```
Main Server Thread
│
├─ Bind to port
├─ Listen for connections
└─ Accept loop (blocking)
   │
   ├─ Accept connection from alice
   │  └─ Spawn Client Handler Thread 1
   │     ├─ Receive message loop
   │     ├─ Validate
   │     ├─ Access shared state (with lock)
   │     └─ Route message
   │
   ├─ Accept connection from bob
   │  └─ Spawn Client Handler Thread 2
   │     ├─ Receive message loop
   │     ├─ Validate
   │     ├─ Access shared state (with lock)
   │     └─ Route message
   │
   └─ Accept connection from charlie
      └─ Spawn Client Handler Thread 3
         ├─ Receive message loop
         ├─ Validate
         ├─ Access shared state (with lock)
         └─ Route message

Shared Resources (Lock-Protected):
└─ clients dictionary
   └─ Can be safely accessed from multiple threads
```

### Client Threading

```
Main Thread (Input/Send)            Background Thread (Receive)
│                                    │
├─ Get username                      └─ socket.recv(4096)
├─ Connect to server                    │
├─ Send login                           ├─ Parse JSON
├─ Receive login_success                ├─ Handle by type
│                                       │
├─ Display prompt "[bob] > "            ├─ If "message":
├─ Wait for user input                  │  └─ Display on screen
│  (BLOCKING, but that's OK)            │
├─ If user types "hello":               │
│  └─ Send message JSON                 │
│                                       ├─ If "error":
├─ Loop for more input                  │  └─ Display error
│                                       │
└─ If user types "/quit":               └─ Loop
   └─ Disconnect and exit
```

## Concurrency & Thread Safety

### Critical Section: Client Registry Access

```python
# UNSAFE - Can cause race condition:
if username in self.clients:
    socket = self.clients[username][0]
    socket.send(...)

# SAFE - Protected by lock:
with self.lock:
    if username in self.clients:
        socket = self.clients[username][0]
        # Now safe from other threads
socket.send(...)  # Sending is outside lock (safe)
```

### Why Lock is Needed

```
WITHOUT LOCK:                   WITH LOCK:
Thread 1        Thread 2        Thread 1        Thread 2
│               │               │               │
├─Check exists  │               ├─LOCK───────┐  │
│  (Alice in?)  │               │  Check     │  │
│               ├─Delete Alice  │  (Alice?)  │  │
│ Yes! → Get    │               │  Yes!      │  │
│   socket      │               │  Get socket│  │
│               │ socket=None   │             │  │
│ CRASH!        │               │  WAIT...    │  │
│ NoneType      │               │            │  │
│               │               │  DELETE────┤  │
│               │               │  UNLOCK    │  │
│               │               │            │  │
│               │               └────────────┘  │
│               ├─OK - exits    │               │
```

## State Transitions

### Client Connection State

```
NOT CONNECTED
    │
    ├─ Create socket
    ├─ Connect to server
    ▼
CONNECTED (Login Required)
    │
    ├─ Send: {type: login, username}
    ├─ Receive: {type: login_success} or {type: error}
    ▼
AUTHENTICATED
    │
    ├─ No recipient selected
    ├─ Can use /users, /select
    │
    ├─ /select <user>
    ▼
READY_TO_CHAT
    │
    ├─ Recipient selected
    ├─ Can send/receive messages
    │
    ├─ /quit or disconnect
    ▼
DISCONNECTED
```

### Server Message Processing State

```
CLIENT CONNECTED
    │
    ├─ Receive login message
    ├─ Validate username
    │
    ├─ Success: Add to clients dict
    │           Send login_success
    │
    └─ Failure: Send error
               Close connection

AUTHENTICATED CLIENT
    │
    ├─ Receive message
    ├─ Parse JSON
    │
    ├─ Type: get_users
    │  └─ Send user_list
    │
    ├─ Type: select_recipient
    │  ├─ Validate recipient
    │  └─ Update clients[username][1]
    │
    ├─ Type: message
    │  ├─ Get recipient from clients dict
    │  ├─ Check if online
    │  ├─ Forward message
    │  └─ Send confirmation
    │
    └─ Type: disconnect
       └─ Remove from dict
          Close connection
```

## Error Handling Flow

```
Client sends message
    │
    ▼
Server receives message
    │
    ├─ Decode JSON
    │  │
    │  └─ JSONDecodeError
    │     └─ Log and ignore
    │
    ├─ Extract message type
    │
    ├─ Type: select_recipient
    │  │
    │  ├─ Lookup recipient
    │  │  │
    │  │  └─ Not found
    │  │     └─ Send error
    │  │
    │  ├─ Check not self
    │  │  │
    │  │  └─ Self
    │  │     └─ Send error
    │  │
    │  └─ Update state
    │     └─ Send confirmation
    │
    ├─ Type: message
    │  │
    │  ├─ No recipient selected
    │  │  └─ Send error
    │  │
    │  ├─ Recipient offline
    │  │  └─ Send error
    │  │
    │  └─ Forward message
    │     └─ Send confirmation
    │
    └─ Unknown type
       └─ Log warning
```

## Network Communication Timeline

```
ALICE                SERVER               BOB
  │                    │                   │
  │ ---- login ----►   │                   │
  │                    │ [Process]         │
  │ ◄--- login_success-│                   │
  │                    │                   │
  │                    │ ◄- login ----     │
  │                    │ [Process]         │
  │                    │ --- login_success-►
  │                    │                   │
  │-- select_recipient ─►                  │
  │                    │ [Update state]    │
  │◄- recipient_selected                  │
  │                    │                   │
  │                    │-- select_recipient─►
  │                    │                  │
  │                    │◄- recipient_selected
  │                    │                   │
  │ ---- message ---►  │                   │
  │                    │ [Forward]         │
  │◄- message_sent -   │ --- message ----►│
  │                    │                  │
  │                    │ (msg appears)    │
```

## Extensibility Points

```
ChatServer
├─ _process_message()
│  │
│  ├─ Add new msg_type case
│  ├─ Create _handle_<type>() method
│  └─ Call from process_message
│
├─ Message types can include:
│  ├─ typing_indicator
│  ├─ user_status_change
│  ├─ message_read_receipt
│  ├─ file_transfer_request
│  ├─ call_initiated
│  └─ custom_feature
│
└─ Server stays main router
   No UI code needed

ChatClient
├─ _handle_command()
│  │
│  ├─ Add new /command
│  ├─ Create handler method
│  └─ Call from _send_messages()
│
├─ _handle_server_message()
│  │
│  ├─ Add new message type
│  ├─ Create handler method
│  └─ Call from message router
│
└─ UI can be completely replaced
   Protocol stays the same
```

## Protocol Sequence Examples

### Login Sequence
```
Client                          Server
  │                               │
  ├─ Create connection            │
  │ (TCP handshake)               │
  │◄──────────────────────────────┤
  │                               │
  │ Send: {type: login,           │
  │        username: alice}       │
  ├──────────────────────────────►│
  │                        Validate
  │                        Add to dict
  │                        Lock: OK
  │                               │
  │       {type: login_success,   │
  │        username: alice,       │
  │        online_users: [bob]}   │
  │◄──────────────────────────────┤
  │                               │
  ▼                               ▼
Ready to chat               Tracking alice
```

### Message Exchange Sequence
```
Alice                    Server                Bob
  │                        │                    │
  │ (already selected bob) │                    │
  │ Send: {type: message,  │                    │
  │        text: "Hi"}     │                    │
  ├───────────────────────►│                    │
  │                  Lock  │                    │
  │                  Find bob socket            │
  │                  Unlock                     │
  │                  Forward message────────────►
  │                        │ {type: message,    │
  │                        │  from: alice,      │
  │                        │  text: "Hi"}       │
  │                  Send confirmation          │
  │        {type: message_sent}                │
  │◄───────────────────────┤             Display│
  │ Display "sent to bob"  │             "alice: Hi"
  │                        │             (no blocking)
  │                        │                    │
  │ (can keep typing)      │ (can respond)      │
```

---

This comprehensive architecture documentation provides visual understanding of:
- System components and connections
- Threading models
- Data structures
- Message flows
- Error handling
- State transitions
- Concurrency safety
- Extensibility patterns
