from socket import *
import threading

HOST = '0.0.0.0'
PORT = 5000
BOARD_SIZE = 6
SHIPS = 4
TIMEOUT = 60

server = socket(AF_INET, SOCK_STREAM)
server.bind((HOST, PORT))
server.listen()
print("Server is listening...")

conn1, addr1 = server.accept()
conn2, addr2 = server.accept()

conn1.settimeout(TIMEOUT)
conn2.settimeout(TIMEOUT)

print("Player 1 connected:", addr1)
print("Player 2 connected:", addr2)


def create_board():
    return [["~" for _ in range(BOARD_SIZE)] for _ in range(BOARD_SIZE)]


def send_board(conn, board):
    board_str = "BOARD:\n"
    for row in board:
        board_str += " ".join(row) + "\n"
    conn.sendall(board_str.encode())


def recv_move(conn):
    data = conn.recv(1024)
    if (not data):
        raise ConnectionError("Client disconnected")
    row, col = map(int, data.decode().strip().split(","))
    if not (0 <= row < BOARD_SIZE and 0 <= col < BOARD_SIZE):
        raise ValueError
    return row, col


def place_ships(board, conn):
    placed = 0
    conn.sendall("Place your ships (row,col)\n".encode())
    while placed < SHIPS:
        try:
            conn.sendall(f"Place ship #{placed + 1}: ".encode())
            row, col = recv_move(conn)
            if board[row][col] == "~":
                board[row][col] = "S"
                placed += 1
            else:
                conn.sendall("Spot already taken\n".encode())
        except ValueError:
            conn.sendall("Invalid input\n".encode())
        except (ConnectionError, timeout):
            raise
    return board


def start_game(p1, p2):
    try:
        board_p1 = place_ships(create_board(), p1)
        board_p2 = place_ships(create_board(), p2)

        view_p1 = create_board()
        view_p2 = create_board()

        ships_p1 = SHIPS
        ships_p2 = SHIPS
        turn = 0

        while ships_p1 > 0 and ships_p2 > 0:
            current = p1 if turn == 0 else p2
            enemy = p2 if turn == 0 else p1
            enemy_board = board_p2 if turn == 0 else board_p1
            view_board = view_p1 if turn == 0 else view_p2

            current.sendall("YOUR TURN\n".encode())
            send_board(current, view_board)

            try:
                row, col = recv_move(current)
            except ValueError:
                current.sendall("Invalid input\n".encode())
                continue

            if (enemy_board[row][col] == "S"):
                enemy_board[row][col] = "H"
                view_board[row][col] = "H"
                current.sendall("HIT!\n".encode())
                enemy.sendall("You were hit!\n".encode())
                if (turn == 0):
                    ships_p2 -= 1
                    turn = 1
                else:
                    ships_p1 -= 1
                    turn = 0
            elif (enemy_board[row][col] == "~"):  
                enemy_board[row][col] = "O"
                view_board[row][col] = "O"
                current.sendall("MISS\n".encode())
                enemy.sendall("HE MISSED\n".encode())
                if (turn == 0):
                    turn = 1  
                else:
                    turn = 0    

            elif(enemy_board[row][col] in ("H", "O")): 
                current.sendall("you allredy shot this place.\n try again".encode())
                continue

        if (ships_p1 == 0):
            p1.sendall("You lost\n".encode())
            p2.sendall("You won\n".encode())
        else:
            p2.sendall("You lost\n".encode())
            p1.sendall("You won\n".encode())

    except (ConnectionError, timeout):
        try:
            p1.sendall("Opponent disconnected\n".encode())
        except:
            pass
        try:
            p2.sendall("Opponent disconnected\n".encode())
        except:
            pass
    finally:
        p1.close()
        p2.close()

game_thread = threading.Thread(target=start_game, args=(conn1, conn2))
game_thread.start()
