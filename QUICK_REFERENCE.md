# 📋 Quick Reference Card

## One-on-One Chat Application

### 🚀 QUICK START (Copy-Paste Ready)

```bash
# Terminal 1 - Start Server
python chat_server.py

# Terminal 2 - Start Client Alice
python chat_client.py
# Enter username: alice

# Terminal 3 - Start Client Bob  
python chat_client.py
# Enter username: bob

# Terminal 4 - Run Tests
python chat_test.py
```

### 💬 CLIENT COMMANDS (Once Connected)

| Command | What It Does | Example |
|---------|------------|---------|
| `/users` | Show who's online | `/users` → "Online users: bob, charlie" |
| `/select <name>` | Pick someone to chat | `/select bob` → "Now chatting with bob" |
| `/quit` | Disconnect | `/quit` → "Disconnected from server" |
| `<any text>` | Send message | `hello` → Message sent to selected user |

### 🎮 TYPICAL SESSION

```
1. Start with no recipient selected
   [No recipient] > 

2. See who's online
   [No recipient] > /users
   📊 Online users: bob, charlie
   
3. Select someone to chat with
   [No recipient] > /select bob
   ✅ Now chatting with 'bob'
   
4. Type messages (auto-sends to bob)
   [bob] > Hi Bob, how are you?
   ✓ Message sent to bob
   
5. Receive messages in real-time
   📨 bob: Hey! Doing great!
   [bob] >  ← You can keep typing
   
6. Switch recipients or quit
   [bob] > /select charlie
   ✅ Now chatting with 'charlie'
   
   [charlie] > /quit
   👋 Disconnected from server
```

### 🗂️ FILES QUICK REFERENCE

**TO RUN THE APP:**
- `chat_server.py` - Start this first
- `chat_client.py` - Run multiple copies

**TO TEST:**
- `chat_test.py` - Automated tests (9 tests)

**TO LEARN:**
- `INDEX.md` - Start here
- `QUICK_START.md` - Get running (5 min)
- `ARCHITECTURE.md` - How it works
- `PROTOCOL.md` - Message format

**FOR DETAILS:**
- `CHAT_README.md` - Complete docs
- `IMPLEMENTATION.md` - Tech details
- `COMPLETION.md` - Project summary

### ⚙️ SERVER INFO

| Property | Value |
|----------|-------|
| **Host** | localhost |
| **Port** | 5555 |
| **Protocol** | JSON over TCP |
| **Max Msg Size** | 4096 bytes |
| **Validation** | Alphanumeric usernames (3-20 chars) |

### 🧵 THREADING MODEL

**Server:**
- Main thread accepts connections
- Spawns handler thread per client
- Threads access shared state safely (with locks)

**Client:**
- Main thread: Handle user input & send
- Background thread: Receive messages
- Both run simultaneously (no blocking)

### 📨 MESSAGE TYPES

| Type | Direction | Purpose |
|------|-----------|---------|
| `login` | Client→Server | User login |
| `login_success` | Server→Client | Login confirmed |
| `get_users` | Client→Server | Request user list |
| `user_list` | Server→Client | Send user list |
| `select_recipient` | Client→Server | Pick chat partner |
| `recipient_selected` | Server→Client | Selection confirmed |
| `message` | Both | Chat message |
| `error` | Server→Client | Error response |

### 🔒 SECURITY RULES

✓ Usernames: alphanumeric only (3-20 chars)  
✓ No duplicates: same user can't login twice  
✓ No self-chat: can't message yourself  
✓ Private routing: messages only to intended recipient  
✓ Online check: can't message offline users  

### ❌ COMMON ERRORS & FIXES

| Error | Cause | Fix |
|-------|-------|-----|
| Connection refused | Server not running | `python chat_server.py` |
| Username taken | Already logged in | Use different username |
| Invalid username | Format wrong | 3-20 alphanumeric chars |
| User not online | Wrong username/offline | `/users` to see online users |
| No recipient selected | Forgot to select | Use `/select <username>` |

### 💡 TIPS & TRICKS

- **List users anytime**: Type `/users` to refresh who's online
- **Switch recipients**: `/select` a new user to change chat partner
- **See commands**: App displays them when you connect
- **Type while receiving**: Type your message while others type theirs
- **Clean disconnect**: `/quit` properly closes connection

### 📊 TESTING

```bash
# Run all 9 tests
python chat_test.py

# Tests cover:
✓ Login validation
✓ Duplicate username prevention
✓ User list retrieval
✓ Recipient selection
✓ Message forwarding
✓ Error handling
✓ Parallel connections
✓ Clean disconnection
✓ Offline recipient handling
```

### 🎯 ARCHITECTURE IN A NUTSHELL

```
Client 1          JSON Messages         Client 2
(alice)   ◄────────────────────────►    (bob)
  │                                      │
  ├─ Main thread: Input                 ├─ Main thread: Input
  └─ BG thread: Messages                └─ BG thread: Messages
             │                │
             └──────┬─────────┘
                    │
                    ▼
            CENTRAL SERVER
            ├─ Accepts all connections
            ├─ Validates usernames
            ├─ Routes messages
            ├─ Tracks online users
            └─ Handles disconnection
```

### 🔧 CUSTOMIZE

**Change port:**
- Server: Line ~16, change `port=5555`
- Client: Line ~48, change `port=5555`

**Change host:**
- Server: Line ~16, change `host='localhost'`
- Client: Line ~48, change `host='localhost'`

**Add emoji:**
- Client: Modify any print statement with emoji codes

### 📈 PERFORMANCE

| Operation | Time | Notes |
|-----------|------|-------|
| Login | <10ms | Instant |
| Send message | <10ms | Very fast |
| Get users | <5ms | Immediate |
| Select recipient | <5ms | Instant |
| Receive message | Varies | Network dependent |

### 🎓 LEARNING LADDER

1. **Beginner**: Read QUICK_START.md
2. **Intermediate**: Read CHAT_README.md
3. **Advanced**: Read ARCHITECTURE.md + PROTOCOL.md
4. **Expert**: Study source code with comments

### 📞 KEY NUMBERS

- Port: **5555**
- Min username length: **3**
- Max username length: **20**
- Message buffer: **4096 bytes**
- Test cases: **9**
- Message types: **8**

### 🚨 IMPORTANT NOTES

⚠️ **Local only**: No internet routing (localhost)  
⚠️ **No encryption**: Plain text (educational only)  
⚠️ **No history**: Messages not saved  
⚠️ **No queuing**: Message lost if recipient offline  
⚠️ **One recipient**: Each user chats with one person at a time  

### ✅ VERIFICATION

Quick check that everything works:

```bash
# 1. Server running?
python chat_server.py
# Should see: "Server started on localhost:5555"

# 2. Client connects?
python chat_client.py
# Should see: "✅ Connected as 'alice'"

# 3. Tests pass?
python chat_test.py
# Should see: "✅ Passed: X/9"
```

### 🎉 YOU'RE ALL SET!

```
┌─────────────────────────────────────┐
│  Chat App Ready!                    │
│                                     │
│  Next: python chat_server.py        │
│  Then: python chat_client.py        │
│  Chat: /select <username>           │
└─────────────────────────────────────┘
```

---

**See [INDEX.md](INDEX.md) for full documentation**
