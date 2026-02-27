"""
Chat Server - Manages client connections and message routing
Handles user validation, online user tracking, and one-on-one message forwarding
"""

import socket
import threading
import json
import logging
from typing import Dict, Optional, Tuple

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class ChatServer:
    """
    Central chat server that manages all client connections and message routing.
    
    Attributes:
        host (str): Server host address
        port (int): Server port number
        clients (dict): Maps username -> (socket, recipient_username, address)
        lock (threading.Lock): Thread-safe access to clients dictionary
    """
    
    def __init__(self, host: str = 'localhost', port: int = 5555):
        """
        Initialize the chat server.
        
        Args:
            host: Server host address (default: localhost)
            port: Server port number (default: 5555)
        """
        self.host = host
        self.port = port
        self.clients: Dict[str, Tuple] = {}  # username -> (socket, recipient, address)
        self.lock = threading.Lock()
        self.server_socket = None
        
    def start(self):
        """Start the server and listen for incoming connections."""
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        
        try:
            self.server_socket.bind((self.host, self.port))
            self.server_socket.listen(5)
            logger.info(f"Server started on {self.host}:{self.port}")
            
            while True:
                try:
                    client_socket, address = self.server_socket.accept()
                    logger.info(f"New connection from {address}")
                    
                    # Handle client in a separate thread
                    client_thread = threading.Thread(
                        target=self._handle_client,
                        args=(client_socket, address),
                        daemon=True
                    )
                    client_thread.start()
                    
                except Exception as e:
                    logger.error(f"Error accepting connection: {e}")
                    
        except KeyboardInterrupt:
            logger.info("Server shutting down...")
        except Exception as e:
            logger.error(f"Server error: {e}")
        finally:
            self._shutdown()
            
    def _handle_client(self, client_socket: socket.socket, address: Tuple):
        """
        Handle individual client connection and communication.
        
        Args:
            client_socket: Client socket connection
            address: Client address tuple (host, port)
        """
        username = None
        try:
            # First message should be login with username
            data = client_socket.recv(4096).decode('utf-8')
            message = json.loads(data)
            
            if message.get('type') != 'login':
                response = {
                    'type': 'error',
                    'message': 'First message must be login'
                }
                client_socket.send(json.dumps(response).encode('utf-8'))
                client_socket.close()
                return
                
            username = message.get('username', '').strip()
            
            # Validate username
            if not username or not self._is_valid_username(username):
                response = {
                    'type': 'error',
                    'message': 'Invalid username. Use alphanumeric characters only (3-20 chars)'
                }
                client_socket.send(json.dumps(response).encode('utf-8'))
                client_socket.close()
                return
                
            # Check if username already taken
            with self.lock:
                if username in self.clients:
                    response = {
                        'type': 'error',
                        'message': f'Username "{username}" already taken'
                    }
                    client_socket.send(json.dumps(response).encode('utf-8'))
                    client_socket.close()
                    return
                    
                # Add client to connected users
                self.clients[username] = (client_socket, None, address)
                
            logger.info(f"User '{username}' logged in from {address}")
            
            # Send login success with online users list
            response = {
                'type': 'login_success',
                'username': username,
                'online_users': self._get_online_users(exclude=username)
            }
            client_socket.send(json.dumps(response).encode('utf-8'))
            
            # Handle client messages
            self._client_message_loop(client_socket, username)
            
        except json.JSONDecodeError:
            logger.error(f"Invalid JSON from {address}")
        except Exception as e:
            logger.error(f"Error handling client {username}: {e}")
        finally:
            self._remove_client(username, client_socket)
            
    def _client_message_loop(self, client_socket: socket.socket, username: str):
        """
        Handle incoming messages from a connected client.
        
        Args:
            client_socket: Client socket connection
            username: Username of the client
        """
        while True:
            try:
                data = client_socket.recv(4096).decode('utf-8')
                
                if not data:
                    logger.info(f"Client {username} disconnected")
                    break
                    
                message = json.loads(data)
                self._process_message(username, message)
                
            except json.JSONDecodeError:
                logger.error(f"Invalid JSON from {username}")
            except Exception as e:
                logger.error(f"Error in message loop for {username}: {e}")
                break
                
    def _process_message(self, username: str, message: dict):
        """
        Process incoming message from a client.
        
        Args:
            username: Username of the sending client
            message: Message dictionary with 'type' and other fields
        """
        msg_type = message.get('type')
        
        if msg_type == 'get_users':
            self._handle_get_users(username)
            
        elif msg_type == 'select_recipient':
            self._handle_select_recipient(username, message)
            
        elif msg_type == 'message':
            self._handle_chat_message(username, message)
            
        elif msg_type == 'disconnect':
            self._handle_disconnect(username)
            
        else:
            logger.warning(f"Unknown message type from {username}: {msg_type}")
            
    def _handle_get_users(self, username: str):
        """
        Send list of online users to requesting client.
        
        Args:
            username: Username of the requesting client
        """
        with self.lock:
            if username not in self.clients:
                return
                
            client_socket = self.clients[username][0]
            online_users = self._get_online_users(exclude=username)
            
        response = {
            'type': 'user_list',
            'users': online_users
        }
        
        try:
            client_socket.send(json.dumps(response).encode('utf-8'))
        except Exception as e:
            logger.error(f"Error sending user list to {username}: {e}")
            
    def _handle_select_recipient(self, username: str, message: dict):
        """
        Handle client selecting a recipient for one-on-one chat.
        
        Args:
            username: Username of the client
            message: Message containing 'recipient' field
        """
        recipient = message.get('recipient', '').strip()
        
        with self.lock:
            if username not in self.clients:
                return
                
            # Validate recipient exists and is online
            if recipient not in self.clients:
                response = {
                    'type': 'error',
                    'message': f'User "{recipient}" is not online'
                }
                self.clients[username][0].send(json.dumps(response).encode('utf-8'))
                return
                
            if recipient == username:
                response = {
                    'type': 'error',
                    'message': 'Cannot chat with yourself'
                }
                self.clients[username][0].send(json.dumps(response).encode('utf-8'))
                return
                
            # Update client's recipient
            client_socket, _, address = self.clients[username]
            self.clients[username] = (client_socket, recipient, address)
            
        logger.info(f"User '{username}' selected '{recipient}' as recipient")
        
        response = {
            'type': 'recipient_selected',
            'recipient': recipient
        }
        client_socket.send(json.dumps(response).encode('utf-8'))
        
    def _handle_chat_message(self, sender: str, message: dict):
        """
        Forward a chat message to the intended recipient.
        
        Args:
            sender: Username of the message sender
            message: Message dictionary containing 'text'
        """
        with self.lock:
            if sender not in self.clients:
                return
                
            client_socket, recipient, _ = self.clients[sender]
            
            # Check if recipient is set
            if not recipient:
                response = {
                    'type': 'error',
                    'message': 'No recipient selected. Use /select <username> first'
                }
                client_socket.send(json.dumps(response).encode('utf-8'))
                return
                
            # Check if recipient is still online
            if recipient not in self.clients:
                response = {
                    'type': 'error',
                    'message': f'Recipient "{recipient}" is offline'
                }
                client_socket.send(json.dumps(response).encode('utf-8'))
                self.clients[sender] = (client_socket, None, self.clients[sender][2])
                return
                
            recipient_socket = self.clients[recipient][0]
            
        # Forward message to recipient
        forwarded_message = {
            'type': 'message',
            'from': sender,
            'text': message.get('text', '')
        }
        
        try:
            recipient_socket.send(json.dumps(forwarded_message).encode('utf-8'))
            
            # Send delivery confirmation to sender
            confirmation = {
                'type': 'message_sent',
                'to': recipient,
                'text': message.get('text', '')
            }
            client_socket.send(json.dumps(confirmation).encode('utf-8'))
            
        except Exception as e:
            logger.error(f"Error forwarding message from {sender} to {recipient}: {e}")
            
    def _handle_disconnect(self, username: str):
        """
        Handle client disconnect request.
        
        Args:
            username: Username of the disconnecting client
        """
        logger.info(f"User '{username}' requested disconnect")
        
    def _remove_client(self, username: Optional[str], client_socket: socket.socket):
        """
        Remove client from connected users and close socket.
        
        Args:
            username: Username of the client (can be None if login failed)
            client_socket: Client socket to close
        """
        with self.lock:
            if username and username in self.clients:
                del self.clients[username]
                logger.info(f"User '{username}' removed from clients")
                
        try:
            client_socket.close()
        except:
            pass
            
    def _get_online_users(self, exclude: str = None) -> list:
        """
        Get list of all online users (excluding one if specified).
        
        Args:
            exclude: Username to exclude from the list
            
        Returns:
            List of online usernames
        """
        users = list(self.clients.keys())
        if exclude and exclude in users:
            users.remove(exclude)
        return sorted(users)
        
    def _is_valid_username(self, username: str) -> bool:
        """
        Validate username format.
        
        Args:
            username: Username to validate
            
        Returns:
            True if valid, False otherwise
        """
        if not username or len(username) < 3 or len(username) > 20:
            return False
        return username.isalnum()
        
    def _shutdown(self):
        """Clean up server resources."""
        if self.server_socket:
            try:
                self.server_socket.close()
            except:
                pass
        
        with self.lock:
            for username in list(self.clients.keys()):
                try:
                    self.clients[username][0].close()
                except:
                    pass
                    
        logger.info("Server shutdown complete")


if __name__ == '__main__':
    server = ChatServer(host='localhost', port=5555)
    server.start()
