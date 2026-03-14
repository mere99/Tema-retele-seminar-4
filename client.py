import socket

def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.connect(("127.0.0.1", 9999))
        
        # Trimitem o listă de comenzi de test
        comenzi = ["ADD mere 5", "ADD pere 10", "LIST", "COUNT", "GET mere", "QUIT"]
        
        for cmd in comenzi:
            s.sendall((cmd + "\n").encode("utf-8"))
            data = s.recv(1024)
            print(f"Server raspunde la '{cmd}': {data.decode().strip()}")

if __name__ == "__main__":
    main()