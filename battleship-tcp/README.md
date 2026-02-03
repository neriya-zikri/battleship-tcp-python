# Battleship TCP Game (Python)

This is a simple Battleship game using Python and TCP sockets.

## Files
- battleship_server.py – Server code
- battleship_client.py – Client code

## How to run
1. Start the server: `python battleship_server.py`
2. Start two clients: `python battleship_client.py`
3. Follow instructions in the client to place ships and shoot

## Game rules
- Board: 6x6
- Ships per player: 4
- Symbols: H = hit, O = miss, ~ = empty

## Notes
- Handles disconnections
- Timeout = 60 seconds

