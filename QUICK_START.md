<!-- Quick Start Guide -->

# 🚀 Quick Start Guide

## One-Minute Setup

### What You Need
- Python 3.7 or higher
- 3 terminals/PowerShell windows

### Step 1: Start the Server
```bash
# Terminal 1
python chat_server.py
```

You should see:
```
2024-01-28 10:30:45,123 - INFO - Server started on localhost:5555
```

### Step 2: Start First Client
```bash
# Terminal 2
python chat_client.py
```

When prompted, enter a username:
```
Enter your username (3-20 alphanumeric characters): alice
```

### Step 3: Start Second Client
```bash
# Terminal 3
python chat_client.py
```

When prompted, enter a different username:
```
Enter your username (3-20 alphanumeric characters): bob
```

## Five-Minute Demo

### In Alice's Terminal (Terminal 2)

```
[No recipient] > /users
📊 Online users: bob

[No recipient] > /select bob
✅ Now chatting with 'bob'

[bob] > Hello Bob!
✓ Message sent to bob
```

### In Bob's Terminal (Terminal 3)

You'll see alice's message appear automatically:
```
📨 alice: Hello Bob!
```

Then type a response:
```
[alice] > Hi Alice! Great to see you!
✓ Message sent to alice
```

Alice's terminal will immediately show:
```
📨 bob: Hi Alice! Great to see you!
```

## Available Commands

| Command | Purpose |
|---------|---------|
| `/users` | See who's online |
| `/select bob` | Start chatting with bob |
| `/quit` | Exit the application |
| Just type | Send message to selected user |

## Testing the Application

### Run Automated Tests
```bash
# Terminal 4 (while server is running)
python chat_test.py
```

This runs 9 automated tests covering:
- Login validation
- Duplicate username prevention
- Message forwarding
- Client disconnection
- And more...

## Troubleshooting

### "Connection refused" error?
→ Make sure you started the server first (`python chat_server.py`)

### Can't select a user?
→ Make sure you have at least 2 clients connected
→ Use `/users` to see who's online

### Messages not showing up?
→ Make sure both users have selected each other
→ Check that you haven't `/quit`'d

## Next Steps

1. Read [CHAT_README.md](CHAT_README.md) for full documentation
2. Explore the code:
   - [chat_server.py](chat_server.py) - Server implementation
   - [chat_client.py](chat_client.py) - Client implementation
3. Modify and extend:
   - Change port number in server and client
   - Add new commands
   - Change emoji/colors in UI
   - Add message timestamps

## Architecture at a Glance

```
┌──────────┐         ┌──────────┐
│  alice   │         │   bob    │
│ (client) │         │ (client) │
└────┬─────┘         └────┬─────┘
     │                    │
     │     Messages       │
     └─────→ Server ←─────┘
           (router)
```

**Server**: Receives messages from one client, forwards to the other

**Client**: 
- Send Thread: Your input → Server
- Receive Thread: Server → Your screen

Both threads run at the same time, so you can type while receiving messages!

---

**Now you're ready to chat!** 💬
