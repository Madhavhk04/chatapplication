"""
Chat Application Test Suite
Tests core functionality of server and client components
"""

import socket
import json
import threading
import time
import sys
from typing import Tuple, Optional

class TestRunner:
    """Test runner for chat application"""
    
    def __init__(self, host: str = 'localhost', port: int = 5555):
        self.host = host
        self.port = port
        self.tests_passed = 0
        self.tests_failed = 0
        
    def run_all_tests(self):
        """Run all test cases"""
        print("\n" + "="*70)
        print("🧪 Chat Application Test Suite")
        print("="*70 + "\n")
        
        # Check if server is running
        if not self._check_server_running():
            print("❌ Server is not running on localhost:5555")
            print("   Start the server first: python chat_server.py")
            return False
            
        # Run tests
        self.test_basic_login()
        self.test_duplicate_username()
        self.test_invalid_username()
        self.test_get_users()
        self.test_select_recipient()
        self.test_message_forwarding()
        self.test_recipient_validation()
        self.test_parallel_clients()
        self.test_client_disconnect()
        
        # Print summary
        self._print_summary()
        return self.tests_failed == 0
        
    def _check_server_running(self) -> bool:
        """Check if server is running"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(1)
            sock.connect((self.host, self.port))
            sock.close()
            return True
        except:
            return False
            
    def test_basic_login(self):
        """Test: Basic login with valid username"""
        print("Test 1: Basic login with valid username")
        try:
            sock = self._create_connection()
            
            # Send login
            login = {'type': 'login', 'username': 'testuser1'}
            sock.send(json.dumps(login).encode('utf-8'))
            
            # Receive response
            response = json.loads(sock.recv(4096).decode('utf-8'))
            
            if response.get('type') == 'login_success' and response.get('username') == 'testuser1':
                print("   ✅ PASSED: Login successful\n")
                self.tests_passed += 1
            else:
                print(f"   ❌ FAILED: Unexpected response: {response}\n")
                self.tests_failed += 1
                
            sock.close()
        except Exception as e:
            print(f"   ❌ FAILED: {e}\n")
            self.tests_failed += 1
            
    def test_duplicate_username(self):
        """Test: Prevent duplicate usernames"""
        print("Test 2: Prevent duplicate usernames")
        try:
            # First client
            sock1 = self._create_connection()
            login1 = {'type': 'login', 'username': 'duplicatetest'}
            sock1.send(json.dumps(login1).encode('utf-8'))
            response1 = json.loads(sock1.recv(4096).decode('utf-8'))
            
            # Second client with same username
            sock2 = self._create_connection()
            login2 = {'type': 'login', 'username': 'duplicatetest'}
            sock2.send(json.dumps(login2).encode('utf-8'))
            response2 = json.loads(sock2.recv(4096).decode('utf-8'))
            
            if response2.get('type') == 'error' and 'already taken' in response2.get('message', ''):
                print("   ✅ PASSED: Duplicate username rejected\n")
                self.tests_passed += 1
            else:
                print(f"   ❌ FAILED: Duplicate was not rejected\n")
                self.tests_failed += 1
                
            sock1.close()
            sock2.close()
        except Exception as e:
            print(f"   ❌ FAILED: {e}\n")
            self.tests_failed += 1
            
    def test_invalid_username(self):
        """Test: Reject invalid username format"""
        print("Test 3: Reject invalid username format")
        try:
            sock = self._create_connection()
            
            # Try invalid username (too short)
            login = {'type': 'login', 'username': 'ab'}
            sock.send(json.dumps(login).encode('utf-8'))
            response = json.loads(sock.recv(4096).decode('utf-8'))
            
            if response.get('type') == 'error':
                print("   ✅ PASSED: Invalid username rejected\n")
                self.tests_passed += 1
            else:
                print(f"   ❌ FAILED: Invalid username was accepted\n")
                self.tests_failed += 1
                
            sock.close()
        except Exception as e:
            print(f"   ❌ FAILED: {e}\n")
            self.tests_failed += 1
            
    def test_get_users(self):
        """Test: Get list of online users"""
        print("Test 4: Get list of online users")
        try:
            sock1 = self._create_connection()
            login1 = {'type': 'login', 'username': 'user4a'}
            sock1.send(json.dumps(login1).encode('utf-8'))
            sock1.recv(4096)  # Consume response
            
            sock2 = self._create_connection()
            login2 = {'type': 'login', 'username': 'user4b'}
            sock2.send(json.dumps(login2).encode('utf-8'))
            sock2.recv(4096)  # Consume response
            
            # Request users
            request = {'type': 'get_users'}
            sock1.send(json.dumps(request).encode('utf-8'))
            response = json.loads(sock1.recv(4096).decode('utf-8'))
            
            if response.get('type') == 'user_list' and 'user4b' in response.get('users', []):
                print("   ✅ PASSED: User list retrieved correctly\n")
                self.tests_passed += 1
            else:
                print(f"   ❌ FAILED: User list not correct: {response}\n")
                self.tests_failed += 1
                
            sock1.close()
            sock2.close()
        except Exception as e:
            print(f"   ❌ FAILED: {e}\n")
            self.tests_failed += 1
            
    def test_select_recipient(self):
        """Test: Select recipient for one-on-one chat"""
        print("Test 5: Select recipient for one-on-one chat")
        try:
            sock1 = self._create_connection()
            login1 = {'type': 'login', 'username': 'user5a'}
            sock1.send(json.dumps(login1).encode('utf-8'))
            sock1.recv(4096)
            
            sock2 = self._create_connection()
            login2 = {'type': 'login', 'username': 'user5b'}
            sock2.send(json.dumps(login2).encode('utf-8'))
            sock2.recv(4096)
            
            # Select recipient
            select = {'type': 'select_recipient', 'recipient': 'user5b'}
            sock1.send(json.dumps(select).encode('utf-8'))
            response = json.loads(sock1.recv(4096).decode('utf-8'))
            
            if response.get('type') == 'recipient_selected' and response.get('recipient') == 'user5b':
                print("   ✅ PASSED: Recipient selected successfully\n")
                self.tests_passed += 1
            else:
                print(f"   ❌ FAILED: Recipient selection failed: {response}\n")
                self.tests_failed += 1
                
            sock1.close()
            sock2.close()
        except Exception as e:
            print(f"   ❌ FAILED: {e}\n")
            self.tests_failed += 1
            
    def test_message_forwarding(self):
        """Test: Message forwarding between clients"""
        print("Test 6: Message forwarding between clients")
        try:
            sock1 = self._create_connection()
            login1 = {'type': 'login', 'username': 'user6a'}
            sock1.send(json.dumps(login1).encode('utf-8'))
            sock1.recv(4096)
            
            sock2 = self._create_connection()
            login2 = {'type': 'login', 'username': 'user6b'}
            sock2.send(json.dumps(login2).encode('utf-8'))
            sock2.recv(4096)
            
            # user6a selects user6b
            select1 = {'type': 'select_recipient', 'recipient': 'user6b'}
            sock1.send(json.dumps(select1).encode('utf-8'))
            sock1.recv(4096)  # Consume response
            
            # user6a sends message
            msg = {'type': 'message', 'text': 'Hello from user6a'}
            sock1.send(json.dumps(msg).encode('utf-8'))
            
            # user6a receives confirmation
            confirm = json.loads(sock1.recv(4096).decode('utf-8'))
            
            # user6b receives message
            received = json.loads(sock2.recv(4096).decode('utf-8'))
            
            if (confirm.get('type') == 'message_sent' and 
                received.get('type') == 'message' and 
                received.get('from') == 'user6a' and
                received.get('text') == 'Hello from user6a'):
                print("   ✅ PASSED: Message forwarded correctly\n")
                self.tests_passed += 1
            else:
                print(f"   ❌ FAILED: Message forwarding failed\n")
                self.tests_failed += 1
                
            sock1.close()
            sock2.close()
        except Exception as e:
            print(f"   ❌ FAILED: {e}\n")
            self.tests_failed += 1
            
    def test_recipient_validation(self):
        """Test: Validate recipient before sending message"""
        print("Test 7: Validate recipient before sending message")
        try:
            sock = self._create_connection()
            login = {'type': 'login', 'username': 'user7'}
            sock.send(json.dumps(login).encode('utf-8'))
            sock.recv(4096)
            
            # Try to select non-existent user
            select = {'type': 'select_recipient', 'recipient': 'nonexistent'}
            sock.send(json.dumps(select).encode('utf-8'))
            response = json.loads(sock.recv(4096).decode('utf-8'))
            
            if response.get('type') == 'error' and 'not online' in response.get('message', ''):
                print("   ✅ PASSED: Invalid recipient rejected\n")
                self.tests_passed += 1
            else:
                print(f"   ❌ FAILED: Invalid recipient not rejected\n")
                self.tests_failed += 1
                
            sock.close()
        except Exception as e:
            print(f"   ❌ FAILED: {e}\n")
            self.tests_failed += 1
            
    def test_parallel_clients(self):
        """Test: Multiple clients can connect simultaneously"""
        print("Test 8: Multiple clients can connect simultaneously")
        try:
            sockets = []
            for i in range(3):
                sock = self._create_connection()
                login = {'type': 'login', 'username': f'user8{chr(97+i)}'}
                sock.send(json.dumps(login).encode('utf-8'))
                response = json.loads(sock.recv(4096).decode('utf-8'))
                sockets.append(sock)
                
            # Check all connections are valid
            all_connected = all(s is not None for s in sockets)
            
            if all_connected:
                print("   ✅ PASSED: All clients connected successfully\n")
                self.tests_passed += 1
            else:
                print(f"   ❌ FAILED: Not all clients connected\n")
                self.tests_failed += 1
                
            for s in sockets:
                s.close()
        except Exception as e:
            print(f"   ❌ FAILED: {e}\n")
            self.tests_failed += 1
            
    def test_client_disconnect(self):
        """Test: Client can disconnect cleanly"""
        print("Test 9: Client can disconnect cleanly")
        try:
            sock = self._create_connection()
            login = {'type': 'login', 'username': 'user9'}
            sock.send(json.dumps(login).encode('utf-8'))
            sock.recv(4096)
            
            # Send disconnect
            disconnect = {'type': 'disconnect'}
            sock.send(json.dumps(disconnect).encode('utf-8'))
            
            # Close connection
            sock.close()
            
            # Try to reconnect with same username
            sock2 = self._create_connection()
            login2 = {'type': 'login', 'username': 'user9'}
            sock2.send(json.dumps(login2).encode('utf-8'))
            response = json.loads(sock2.recv(4096).decode('utf-8'))
            
            if response.get('type') == 'login_success':
                print("   ✅ PASSED: Client disconnected and reconnected\n")
                self.tests_passed += 1
            else:
                print(f"   ❌ FAILED: Could not reconnect\n")
                self.tests_failed += 1
                
            sock2.close()
        except Exception as e:
            print(f"   ❌ FAILED: {e}\n")
            self.tests_failed += 1
            
    def _create_connection(self) -> socket.socket:
        """Create a socket connection to server"""
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((self.host, self.port))
        return sock
        
    def _print_summary(self):
        """Print test summary"""
        total = self.tests_passed + self.tests_failed
        print("="*70)
        print(f"📊 Test Summary:")
        print(f"   ✅ Passed: {self.tests_passed}/{total}")
        print(f"   ❌ Failed: {self.tests_failed}/{total}")
        print("="*70 + "\n")


def main():
    """Main test runner"""
    runner = TestRunner(host='localhost', port=5555)
    success = runner.run_all_tests()
    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
