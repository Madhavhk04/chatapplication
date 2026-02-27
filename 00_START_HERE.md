
# Terminal 1
python chat_server.py

# Terminal 2
python chat_client.py
# Username: alice

# Terminal 3
python chat_client.py
# Username: bob

# Chat
alice> /select bob
alice> Hello Bob!

bob:   (sees message instantly)
bob>   Hi Alice!
```

## Architecture 🏗️

```
┌─────────────────────────────────────────────┐
│                 NETWORK LAYER               │
│              (JSON over TCP)                │
└────────────────────────────────────────────┘
  ▲                      ▲                    ▲
  │ Socket 1             │                    │ Socket N
  │                      │                    │
┌────────┐         ┌──────────┐         ┌────────┐
│Client 1│         │  SERVER  │         │Client N│
│(Alice) │         │  (Router)│         │(Bob)   │
│        │         │          │         │        │
│Main TH │         │Thread 1  │────────▶│Main TH │
│(Send)  │────────▶│(Alice)   │         │(Send)  │
│        │         │          │         │        │
│BG TH   │         │Thread 2  │◀────────│BG TH   │
│(Recv)  │◀────────│(Bob)     │         │(Recv)  │
└────────┘         │          │         └────────┘
                   │Thread N  │
                   └──────────┘
                   (Thread-Safe
                    Dict w/ Lock)
```

## Test Results 🧪

```
python chat_test.py

✅ Test 1: Basic login
✅ Test 2: Duplicate username prevention  
✅ Test 3: Invalid username rejection
✅ Test 4: Get users list
✅ Test 5: Select recipient
✅ Test 6: Message forwarding
✅ Test 7: Recipient validation
✅ Test 8: Parallel clients
✅ Test 9: Client disconnect


1. Read:     QUICK_START.md (5 min)
2. Run:      python chat_server.py
3. Try:      python chat_client.py (2 instances)
4. Test:     python chat_test.py
5. Learn:    CHAT_README.md
6. Extend:   ARCHITECTURE.md + PROTOCOL.md

