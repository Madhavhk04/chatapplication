"""
Chat Client - CLI interface for connecting to chat server
Runs send and receive in parallel threads for real-time two-way communication
"""

import socket
import threading
import json
import sys
import logging
from typing import Optional
from time import sleep

# Configure logging
logging.basicConfig(
    level=logging.WARNING,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ChatClient:
    """
    CLI chat client that connects to the server and handles sending/receiving messages.
    
    Attributes:
        host (str): Server host address
        port (int): Server port number
        username (str): Client's username
        recipient (str): Currently selected chat recipient
        socket (socket.socket): Connection socket to server
        running (bool): Whether the client is running
    """
    
    def __init__(self, host: str = 'localhost', port: int = 5555):
        """
        Initialize the chat client.
        
        Args:
            host: Server host address (default: localhost)
            port: Server port number (default: 5555)
        """
        self.host = host
        self.port = port
        self.username: Optional[str] = None
        self.recipient: Optional[str] = None
        self.socket: Optional[socket.socket] = None
        self.running = False
        self.receive_thread: Optional[threading.Thread] = None
        
    def connect(self) -> bool:
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.connect((self.host, self.port))
            
            # Get username from user
            while not self.username:
                self.username = input("Enter your username (3-20 alphanumeric characters): ").strip()
                
            # Send login message
            login_message = {
                'type': 'login',
                'username': self.username
            }
            self.socket.send(json.dumps(login_message).encode('utf-8'))
            
            # Wait for login response
            response = self.socket.recv(4096).decode('utf-8')
            response_data = json.loads(response)
            
            if response_data.get('type') == 'error':
                print(f"❌ Login failed: {response_data.get('message')}")
                self.socket.close()
                return False
                
            if response_data.get('type') != 'login_success':
                print("❌ Unexpected server response")
                self.socket.close()
                return False
                
            self.running = True
            print(f"✅ Connected as '{self.username}'")
            
            # Display online users
            online_users = response_data.get('online_users', [])
            if online_users:
                print(f"📊 Online users: {', '.join(online_users)}")
            else:
                print("📊 No other users online")
                
            return True
            
        except ConnectionRefusedError:
            print(f"❌ Cannot connect to server at {self.host}:{self.port}")
        except Exception as e:
            print(f"❌ Connection error: {e}")
            
        return False
        
    def start(self):
        """Start the client with send/receive threads."""
        if not self.connect():
            return
            
        # Start receive thread
        self.receive_thread = threading.Thread(
            target=self._receive_messages,
            daemon=True
        )
        self.receive_thread.start()
        
        # Run send loop in main thread
        self._send_messages()
        
    def _send_messages(self):
        """Main loop for sending messages and handling commands."""
        print("\n" + "="*60)
        print("💬 Chat Commands:")
        print("  /users              - Show online users")
        print("  /select <username>  - Select user to chat with")
        print("  /quit               - Exit chat")
        print("  (any text)          - Send message to selected user")
        print("="*60 + "\n")
        
        while self.running:
            try:
                # Get user input
                user_input = input(f"[{self.recipient or 'No recipient'}] > ").strip()
                
                if not user_input:
                    continue
                    
                # Handle commands
                if user_input.startswith('/'):
                    self._handle_command(user_input)
                else:
                    # Send regular message
                    self._send_message(user_input)
                    
            except KeyboardInterrupt:
                print("\n\nClosing...")
                self.disconnect()
                break
            except Exception as e:
                logger.error(f"Error in send loop: {e}")
                
    def _handle_command(self, command: str):
        """
        Handle client commands.
        
        Args:
            command: Command string starting with '/'
        """
        parts = command.split(maxsplit=1)
        cmd = parts[0].lower()
        
        if cmd == '/users':
            self._request_users()
        elif cmd == '/select':
            if len(parts) < 2:
                print("❌ Usage: /select <username>")
            else:
                self._select_recipient(parts[1])
        elif cmd == '/quit':
            self.disconnect()
        else:
            print(f"❌ Unknown command: {cmd}")
            
    def _request_users(self):
        """Request and display list of online users."""
        message = {'type': 'get_users'}
        try:
            self.socket.send(json.dumps(message).encode('utf-8'))
        except Exception as e:
            logger.error(f"Error requesting users: {e}")
            
    def _select_recipient(self, username: str):
        """
        Select a user to chat with.
        
        Args:
            username: Username of the recipient
        """
        message = {
            'type': 'select_recipient',
            'recipient': username
        }
        try:
            self.socket.send(json.dumps(message).encode('utf-8'))
        except Exception as e:
            logger.error(f"Error selecting recipient: {e}")
            
    def _send_message(self, text: str):
        """
        Send a message to the selected recipient.
        
        Args:
            text: Message text to send
        """
        if not self.recipient:
            print("❌ No recipient selected. Use /select <username> first")
            return
            
        message = {
            'type': 'message',
            'text': text
        }
        
        try:
            self.socket.send(json.dumps(message).encode('utf-8'))
        except Exception as e:
            logger.error(f"Error sending message: {e}")
            self.running = False
            
    def _receive_messages(self):
        """Thread function: continuously receive messages from server."""
        while self.running:
            try:
                data = self.socket.recv(4096).decode('utf-8')
                
                if not data:
                    print("\n❌ Server disconnected")
                    self.running = False
                    break
                    
                message = json.loads(data)
                self._handle_server_message(message)
                
            except json.JSONDecodeError:
                logger.error("Invalid JSON from server")
            except Exception as e:
                if self.running:
                    logger.error(f"Error receiving messages: {e}")
                    
    def _handle_server_message(self, message: dict):
        """
        Handle incoming message from server.
        
        Args:
            message: Message dictionary from server
        """
        msg_type = message.get('type')
        
        if msg_type == 'message':
            self._display_received_message(message)
            
        elif msg_type == 'message_sent':
            # Confirmation that our message was sent
            print(f"✓ Message sent to {message.get('to')}")
            
        elif msg_type == 'user_list':
            self._display_user_list(message)
            
        elif msg_type == 'recipient_selected':
            self.recipient = message.get('recipient')
            print(f"✅ Now chatting with '{self.recipient}'")
            
        elif msg_type == 'error':
            print(f"⚠️  {message.get('message')}")
            
        else:
            logger.warning(f"Unknown message type: {msg_type}")
            
    def _display_received_message(self, message: dict):
        """
        Display a received message from another user.
        
        Args:
            message: Message dictionary from server
        """
        sender = message.get('from')
        text = message.get('text', '')
        print(f"\n📨 {sender}: {text}")
        print(f"[{self.recipient or 'No recipient'}] > ", end='', flush=True)
        
    def _display_user_list(self, message: dict):
        """
        Display list of online users.
        
        Args:
            message: User list message from server
        """
        users = message.get('users', [])
        if users:
            print(f"📊 Online users: {', '.join(users)}")
        else:
            print("📊 No other users online")
            
    def disconnect(self):
        """Disconnect from server and cleanup."""
        self.running = False
        
        try:
            disconnect_message = {'type': 'disconnect'}
            self.socket.send(json.dumps(disconnect_message).encode('utf-8'))
        except:
            pass
            
        try:
            self.socket.close()
        except:
            pass
            
        print("👋 Disconnected from server")
        
    def run(self):
        """Main entry point to run the client."""
        self.start()


def main():
    """Main function to start the chat client."""
    print("\n" + "="*60)
    print("🔌 Chat Client")
    print("="*60)
    
    try:
        client = ChatClient(host='localhost', port=5555)
        client.run()
    except Exception as e:
        print(f"❌ Fatal error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
