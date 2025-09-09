import socket
import os
import struct
import threading
import tkinter as tk
from tkinter import messagebox, filedialog

server_socket = None
is_running = False

# ===== Tk 안전 출력 =====
def update_message(message: str):
    message_text.insert(tk.END, message + "\n")
    message_text.yview(tk.END)

def safe_update(message: str):
    # 백그라운드 스레드 -> 메인 스레드 위젯 갱신
    root.after(0, update_message, message)

def safe_info(title: str, msg: str):
    root.after(0, messagebox.showinfo, title, msg)

# 정확히 n바이트를 받을 때까지 반복
def recv_exact(sock: socket.socket, n: int) -> bytes:
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("소켓이 예상보다 일찍 종료되었습니다.")
        buf.extend(chunk)
    return bytes(buf)

def server_thread(host: str, port: int):
    global server_socket, is_running
    try:
        server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        # 빠른 재바인딩을 위해 (선택)
        server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_socket.bind((host, port))
        server_socket.listen(1)

        safe_update(f"서버가 {host}:{port}에서 대기 중...")

        # accept()는 블로킹: 종료 버튼에서 server_socket.close()로 깨울 수 있음
        client_socket, addr = server_socket.accept()
        with client_socket:
            safe_update(f"{addr[0]}와 연결됨")

            # 1) 파일명 길이(4바이트, 네트워크 바이트오더)
            raw = recv_exact(client_socket, 4)
            (name_len,) = struct.unpack("!I", raw)

            # 2) 파일명(UTF-8, name_len 바이트)
            name_bytes = recv_exact(client_socket, name_len)
            file_name = name_bytes.decode("utf-8")

            # 3) 파일 크기(8바이트, 부호 없는 정수)
            raw = recv_exact(client_socket, 8)
            (file_size,) = struct.unpack("!Q", raw)

            # 4) 파일 데이터 수신
            save_dir = file_path.get().strip() or r"C:\\"  # 기본값
            os.makedirs(save_dir, exist_ok=True)
            full_path = os.path.join(save_dir, file_name)

            received = 0
            with open(full_path, "wb") as f:
                while received < file_size:
                    # 한번에 너무 크게 안 받아도 됨 (64KB 권장)
                    chunk = client_socket.recv(min(65536, file_size - received))
                    if not chunk:
                        raise ConnectionError("파일 수신 중 연결이 끊겼습니다.")
                    f.write(chunk)
                    received += len(chunk)
                    # 진행상황 간단 출력 (원하면 progress bar로 확장 가능)
                    safe_update(f"수신 중... {received}/{file_size} bytes")

            safe_update(f"파일이 {full_path}에 저장되었습니다.")
            safe_info("파일 저장 완료", f"파일이 {full_path}에 저장되었습니다.")

    except OSError as e:
        # 소켓을 닫아 accept를 깨우면 여기로 들어올 수 있음 (정상 종료 케이스 포함)
        safe_update(f"서버 소켓 종료/오류: {e}")
    except Exception as e:
        safe_update(f"서버 실행 중 오류 발생: {e}")
    finally:
        try:
            if server_socket:
                server_socket.close()
        except:
            pass
        is_running = False
        safe_update("서버 종료됨.")

def start_server():
    global is_running
    if is_running:
        messagebox.showwarning("경고", "서버가 이미 실행 중입니다.")
        return
    host = ip_entry.get().strip() or "0.0.0.0"
    try:
        port = int(port_entry.get().strip())
    except ValueError:
        messagebox.showerror("에러", "포트는 숫자여야 합니다.")
        return

    is_running = True
    threading.Thread(target=server_thread, args=(host, port), daemon=True).start()

def stop_server():
    global server_socket, is_running
    # accept() 중이라면 close()로 깨움
    try:
        if server_socket:
            server_socket.close()
    except:
        pass
    is_running = False
    update_message("서버를 수동으로 종료했습니다.")

def choose_save_path():
    folder = filedialog.askdirectory()
    if folder:
        file_path.set(folder)

# ===== GUI =====
root = tk.Tk()
root.title("TCP 서버")
root.geometry("720x520")  # 1.5배 확대 예시

# 입력영역
frm_top = tk.Frame(root)
frm_top.pack(pady=6)

tk.Label(frm_top, text="서버 IP:").grid(row=0, column=0, sticky="e", padx=4)
ip_entry = tk.Entry(frm_top, width=22)
ip_entry.grid(row=0, column=1)
ip_entry.insert(0, "127.0.0.1")

tk.Label(frm_top, text="포트:").grid(row=0, column=2, sticky="e", padx=4)
port_entry = tk.Entry(frm_top, width=8)
port_entry.grid(row=0, column=3)
port_entry.insert(0, "6999")

# 저장 경로
file_path = tk.StringVar()
frm_path = tk.Frame(root)
frm_path.pack(fill="x", padx=10)
tk.Button(frm_path, text="저장 경로 선택", command=choose_save_path).pack(side="left")
tk.Label(frm_path, textvariable=file_path, anchor="w").pack(side="left", padx=8)

# 메시지창
message_text = tk.Text(root, height=18, width=84)
message_text.pack(padx=10, pady=6)

# 버튼줄
frm_btn = tk.Frame(root)
frm_btn.pack(pady=6)
tk.Button(frm_btn, text="서버 시작", width=16, command=start_server).pack(side="left", padx=6)
tk.Button(frm_btn, text="서버 종료", width=16, command=stop_server).pack(side="left", padx=6)

root.mainloop()
