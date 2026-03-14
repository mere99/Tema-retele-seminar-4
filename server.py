import socket
import threading

# Configurații server
HOST = "127.0.0.1"
PORT = 9999

# Resursa partajată (Baza de date în memorie)
product_db = {}
db_lock = threading.Lock()

def handle_client(conn, addr):
    print(f"[CONNECT] Client nou conectat: {addr}")
    buf = b""
    
    with conn:
        try:
            while True:
                chunk = conn.recv(1024)
                if not chunk:
                    break
                
                buf += chunk
                # Procesăm comenzile linie cu linie (Framing bazat pe \n)
                while b"\n" in buf:
                    line, buf = buf.split(b"\n", 1)
                    request = line.decode("utf-8").strip()
                    
                    if not request:
                        continue
                        
                    print(f"[RECV] Comanda de la {addr}: {request}")
                    response = process_command(request)
                    
                    # Trimitem răspunsul înapoi cu terminator de linie
                    conn.sendall((response + "\n").encode("utf-8"))
                    
                    if request.upper() == "QUIT":
                        return
        except ConnectionResetError:
            print(f"[ERR] Conexiune pierdută cu {addr}")
        finally:
            print(f"[DISCONNECT] Client deconectat: {addr}")

def process_command(raw_command):
    parts = raw_command.split()
    if not parts:
        return "ERROR: Empty command"
    
    cmd = parts[0].upper()
    args = parts[1:]

    with db_lock:
        # --- Comenzi Obligatorii ---
        if cmd == "ADD":
            if len(args) < 2: return "ERROR: Missing key or value"
            product_db[args[0]] = args[1]
            return "OK - record add"

        elif cmd == "GET":
            if len(args) < 1: return "ERROR: Missing key"
            val = product_db.get(args[0])
            return f"DATA {val}" if val else "ERROR invalid key"

        elif cmd == "REMOVE":
            if len(args) < 1: return "ERROR: Missing key"
            if args[0] in product_db:
                del product_db[args[0]]
                return "OK value deleted"
            return "ERROR: Key not found"

        # --- Comenzi Noi ---
        elif cmd == "LIST":
            # Formatează: DATA|key1=val1,key2=val2
            items = [f"{k}={v}" for k, v in product_db.items()]
            return "DATA|" + ",".join(items)

        elif cmd == "COUNT":
            return f"DATA {len(product_db)}"

        elif cmd == "CLEAR":
            product_db.clear()
            return "all data deleted"

        elif cmd == "UPDATE":
            if len(args) < 2: return "ERROR: Missing key or new value"
            if args[0] in product_db:
                product_db[args[0]] = args[1]
                return "Data updated"
            return "ERROR: Key not found"

        elif cmd == "POP":
            if len(args) < 1: return "ERROR: Missing key"
            if args[0] in product_db:
                val = product_db.pop(args[0])
                return f"DATA {val}"
            return "ERROR: Key not found"

        elif cmd == "QUIT":
            return "Goodbye!"

        else:
            return "ERROR: Unknown command"

def main():
    # Creare socket folosind șablonul din curs
    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        server.bind((HOST, PORT))
        server.listen(5)
        print(f"[*] Serverul rulează pe {HOST}:{PORT}")
        
        while True:
            conn, addr = server.accept()
            # Pornim un thread nou pentru fiecare client (din cursul de multiclient)
            thread = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
            thread.start()
            
    except KeyboardInterrupt:
        print("\n[*] Oprire server...")
    finally:
        server.close()

if __name__ == "__main__":
    main()