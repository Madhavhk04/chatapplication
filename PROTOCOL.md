<!-- Message Protocol Specification -->

# 💬 Chat Protocol Specification

Complete specification of all JSON messages exchanged between client and server.

## Protocol Overview

- **Format**: UTF-8 encoded JSON
- **Transport**: TCP sockets
- **Port**: 5555 (default)
- **Host**: localhost (default)
- **Message Size**: Limited to 4096 bytes per recv()

## Message Categories

### 1. Authentication Messages

#### Client → Server: Login Request
```json
{
  "type": "login",
  "username": "alice"
}
```

**Fields:**
- `type` (string, required): Must be "login"
- `username` (string, required): 3-20 alphanumeric characters

**Server Responses:**
- Success: `login_success` message
- Failure: `error` message

---

#### Server → Client: Login Success
```json
{
  "type": "login_success",
  "username": "alice",
  "online_users": ["bob", "charlie", "david"]
}
```

**Fields:**
- `type` (string): Always "login_success"
- `username` (string): Confirmed username
- `online_users` (array): List of other online users (excludes self)

**When Sent:**
- Immediately after successful login validation
- Includes current list of other connected users

---

### 2. User Discovery Messages

#### Client → Server: Get Users List
```json
{
  "type": "get_users"
}
```

**Fields:**
- `type` (string, required): Must be "get_users"

**Purpose:**
- Request current list of online users
- Can be called anytime to refresh the list

---

#### Server → Client: User List Response
```json
{
  "type": "user_list",
  "users": ["bob", "charlie", "david"]
}
```

**Fields:**
- `type` (string): Always "user_list"
- `users` (array): List of online usernames (excludes requestor)

**When Sent:**
- In response to `get_users` request
- List is sorted alphabetically

---

### 3. Recipient Selection Messages

#### Client → Server: Select Recipient
```json
{
  "type": "select_recipient",
  "recipient": "bob"
}
```

**Fields:**
- `type` (string, required): Must be "select_recipient"
- `recipient` (string, required): Username of intended chat partner

**Server Validation:**
- Recipient must exist in online users list
- Recipient cannot be the same as sender
- Recipient must be currently connected

**Server Responses:**
- Success: `recipient_selected` message
- Failure: `error` message

---

#### Server → Client: Recipient Selected Confirmation
```json
{
  "type": "recipient_selected",
  "recipient": "bob"
}
```

**Fields:**
- `type` (string): Always "recipient_selected"
- `recipient` (string): Username of selected recipient

**When Sent:**
- Immediately after successful recipient validation
- Confirms the selection is active

---

### 4. Chat Messages

#### Client → Server: Send Chat Message
```json
{
  "type": "message",
  "text": "Hello Bob! How are you?"
}
```

**Fields:**
- `type` (string, required): Must be "message"
- `text` (string, required): The message content (can be empty string)

**Requirements:**
- A recipient must be selected
- Cannot send if selected recipient is offline

**Server Processing:**
- Validates recipient is online
- Forwards message to recipient
- Sends confirmation back to sender

---

#### Server → Recipient: Receive Chat Message
```json
{
  "type": "message",
  "from": "alice",
  "text": "Hello Bob! How are you?"
}
```

**Fields:**
- `type` (string): Always "message"
- `from` (string): Username of message sender
- `text` (string): The message content

**When Sent:**
- When server receives message from sender
- Immediately forwarded to the selected recipient

**Timing:**
- Near-instantaneous (sub-second latency on local network)
- Delivery guaranteed if recipient online
- No message queue if recipient offline (message is lost)

---

#### Server → Sender: Message Delivery Confirmation
```json
{
  "type": "message_sent",
  "to": "bob",
  "text": "Hello Bob! How are you?"
}
```

**Fields:**
- `type` (string): Always "message_sent"
- `to` (string): Username of recipient
- `text` (string): Echo of sent message content

**When Sent:**
- Immediately after successful forwarding to recipient
- Indicates message was received and processed by server
- Does NOT indicate message was viewed by recipient

---

### 5. Error Messages

#### Server → Client: Error Response
```json
{
  "type": "error",
  "message": "User \"bob\" is not online"
}
```

**Fields:**
- `type` (string): Always "error"
- `message` (string): Human-readable error description

**Common Error Scenarios:**

| Error Message | Cause |
|---------------|-------|
| "First message must be login" | Client sent non-login message first |
| "Invalid username..." | Username doesn't meet format requirements |
| "Username \"alice\" already taken" | Username already logged in |
| "User \"bob\" is not online" | Trying to select offline user |
| "Cannot chat with yourself" | Selected own username |
| "No recipient selected..." | Trying to send before selecting recipient |
| "Recipient \"bob\" is offline" | Selected recipient went offline |

---

### 6. Disconnection Messages

#### Client → Server: Disconnect Request
```json
{
  "type": "disconnect"
}
```

**Fields:**
- `type` (string, required): Must be "disconnect"

**Server Processing:**
- Removes user from online list
- Closes socket connection
- Notifies other clients (optional - current implementation doesn't)

**Client Processing:**
- Closes socket
- Exits application

---

## Message Exchange Examples

### Example 1: Simple Login and User Discovery

```
CLIENT                          SERVER

    {
      "type": "login",
      "username": "alice"
    }
                              -------→
                              Validate username
                              Store in clients dict
                          
                                    {
                                      "type": "login_success",
                                      "username": "alice",
                                      "online_users": ["bob"]
                                    }
    ←-------
    Display success
    Display online users

    {
      "type": "get_users"
    }
                              -------→
                              Query clients dict
                          
                                    {
                                      "type": "user_list",
                                      "users": ["bob"]
                                    }
    ←-------
    Display users
```

### Example 2: One-to-One Message Exchange

```
ALICE (Client)              SERVER              BOB (Client)

{
  "type": "select_recipient",
  "recipient": "bob"
}
                         -------→
                         Validate bob exists
                         Store bob as alice's
                         selected recipient

                         {
                           "type": "recipient_selected",
                           "recipient": "bob"
                         }
    ←-------
    Display "Now chatting
            with bob"

{
  "type": "message",
  "text": "Hi Bob!"
}
                         -------→
                         Lookup bob's socket
                         Forward message
                         {
                           "type": "message",
                           "from": "alice",
                           "text": "Hi Bob!"
                         }
                                             -------→
                                             Display message
                                             "alice: Hi Bob!"

                         {
                           "type": "message_sent",
                           "to": "bob",
                           "text": "Hi Bob!"
                         }
    ←-------
    Display "✓ Message sent
            to bob"
```

### Example 3: Error Case - Invalid Recipient

```
ALICE (Client)              SERVER

{
  "type": "select_recipient",
  "recipient": "charlie"
}
                         -------→
                         Look for charlie
                         NOT found in clients dict

                         {
                           "type": "error",
                           "message": "User \"charlie\" is not online"
                         }
    ←-------
    Display error message
    alice's recipient remains
    unchanged
```

## Protocol Extension Guidelines

The protocol is designed to be extensible. To add new features:

### 1. Typing Indicators (Example Future Feature)

```json
{
  "type": "user_typing",
  "recipient": "bob"
}
```

Server forwards to recipient:
```json
{
  "type": "user_typing",
  "from": "alice"
}
```

### 2. Message History Request

```json
{
  "type": "request_history",
  "from": "bob",
  "limit": 10
}
```

Server response:
```json
{
  "type": "history",
  "messages": [
    {"from": "alice", "text": "Hi", "timestamp": "2024-01-28T10:30:00"},
    {"from": "bob", "text": "Hey", "timestamp": "2024-01-28T10:30:05"}
  ]
}
```

### 3. Read Receipts

```json
{
  "type": "message_read",
  "sender": "alice",
  "message_id": 123
}
```

## Thread Safety Considerations

### Server-Side Thread Safety

The server uses `threading.Lock` to protect access to the `clients` dictionary:

```python
with self.lock:
    # Safe to access self.clients
    client_socket, recipient, address = self.clients[username]
    # Safe to modify self.clients
    self.clients[username] = (client_socket, new_recipient, address)
```

### Message Ordering Guarantee

Messages are guaranteed to be delivered in the order sent:
1. TCP guarantees in-order delivery
2. Single socket per client - no parallel sends
3. Server processes messages sequentially per client

### No Message Loss (for Online Recipients)

If recipient is online when message is sent:
- Message is guaranteed to be delivered
- Delivery confirmation is sent to sender

If recipient goes offline:
- Sender receives error message
- Message is NOT queued

## Performance Characteristics

| Operation | Typical Time |
|-----------|--------------|
| Login | < 10ms |
| Get users | < 5ms |
| Select recipient | < 5ms |
| Send message | < 10ms |
| Receive message | Depends on network |
| Error response | < 5ms |

## Limitations

1. **Message Size**: Limited to 4096 bytes per message
2. **No Message History**: Messages not persisted
3. **No Encryption**: Plain text over network
4. **No User Blocking**: All users can chat with all others
5. **No Group Chat**: Strictly one-on-one
6. **No Message IDs**: Cannot track individual messages
7. **No Delivery Guarantee**: No queue if recipient offline

## Future Protocol Versions

Proposed improvements for v2.0:

1. **Message IDs**: Track individual messages
2. **Timestamps**: Include send/receive times
3. **Message Status**: pending/sent/delivered/read
4. **Typing Indicators**: Show when user is typing
5. **User Status**: online/away/busy
6. **Read Receipts**: Confirm message was read
7. **Message Encryption**: TLS/SSL support
8. **File Transfers**: Send files and images
9. **Group Chat**: Multiple recipients
10. **Message History**: Query past conversations

---

**Current Version**: 1.0  
**Last Updated**: January 28, 2024
