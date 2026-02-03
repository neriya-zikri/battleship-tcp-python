from socket import*

host = "127.0.0.1"
port = 5000

client=socket(AF_INET,SOCK_STREAM)
client.connect((host,port))
client.sendall("conected".encode()) 
data= client.recv(1024).decode() 
print(data)
n=1
while (True):
    data = client.recv(1024).decode()
    if (not data):
        break
    if ("won" in data or "lose" in data):
        print(data)
        break
    
    if data.startswith("board"):
        print("---- Your shots board ----")
        print(data.replace("board\n", ""))
    else:
        print(data)
    if "YOUR TURN" in data or "Place your ships" in data:
        user_input = input("enter row,col: ")
        client.sendall(user_input.encode())

client.close()
