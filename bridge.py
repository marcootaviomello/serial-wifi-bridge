import socket
import threading
import serial
import time


SERIAL_PORT = "COM10"      
SERIAL_BAUD = 115200

TCP_HOST = "192.168.4.1" 
TCP_PORT = 5000           

BUFFER_SIZE = 1024        



def serial_to_socket(ser, sock):
    """Lê da serial e envia para o socket."""
    while True:
        try:
            data = ser.read(ser.in_waiting or 1)  # lê o que tiver disponível
            if data:
                # print(f"[SERIAL→SOCKET] {data.hex(' ')}")
                sock.sendall(data)
        except Exception as e:
            print("[ERRO] serial_to_socket:", e)
            break


def socket_to_serial(ser, sock):
    """Lê do socket e envia para a serial."""
    while True:
        try:
            data = sock.recv(BUFFER_SIZE)
            if not data:
                print("[INFO] Conexão TCP encerrada pelo servidor.")
                break
            # print(f"[SOCKET→SERIAL] {data.hex(' ')}")
            ser.write(data)
        except Exception as e:
            print("[ERRO] socket_to_serial:", e)
            break


def main():
    ser = None
    sock = None

    try:
        #Abre serial
        print(f"Abrindo serial {SERIAL_PORT} @ {SERIAL_BAUD}...")
        ser = serial.Serial(SERIAL_PORT, SERIAL_BAUD, timeout=0.01)
        time.sleep(0.5)  # pequena folga após abrir a porta

        #Conecta ao servidor TCP
        print(f"Conectando ao servidor TCP {TCP_HOST}:{TCP_PORT}...")
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((TCP_HOST, TCP_PORT))
        print("Conectado! Bridge Serial ↔ TCP iniciada.")
        print("Ctrl+C para encerrar.\n")

        t1 = threading.Thread(target=serial_to_socket, args=(ser, sock), daemon=True)
        t2 = threading.Thread(target=socket_to_serial, args=(ser, sock), daemon=True)

        t1.start()
        t2.start()

        # Mantém o main vivo enquanto as threads rodam
        while t1.is_alive() and t2.is_alive():
            time.sleep(0.5)

    except KeyboardInterrupt:
        print("\n[INFO] Encerrando por Ctrl+C...")
    except Exception as e:
        print("[ERRO] main:", e)
    finally:
        if sock:
            try:
                sock.close()
            except:
                pass
        if ser and ser.is_open:
            try:
                ser.close()
            except:
                pass
        print("[INFO] Recursos fechados. Fim.")


if __name__ == "__main__":
    main()
