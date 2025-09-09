import socket
import os
import struct
import tkinter as tk
from tkinter import filedialog, messagebox

def send_file():
    host = ip_entry.get().strip()
    try:
        port = int(port_entry.get().strip())
    except ValueError:
        messagebox.showerror("에러", "포트는 숫자여야 합니다.")
        return

    path = file_path.get().strip()
    if not path:
        messagebox.showwarning("알림", "전송할 파일을 선택하세요.")
        return
    if not os.path.isfile(path):
        messagebox.showerror("에러", "선택한 경로가 파일이 아닙니다.")
        return

    file_name = os.path.basename(path)
    file_size = os.path.getsize(path)
    name_bytes = file_name.encode("utf-8")

    try:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            s.connect((host, port))

            # 1) 파일명 길이(4B)  2) 파일명  3) 파일 크기(8B)  4) 파일 데이터
            s.sendall(struct.pack("!I", len(name_bytes)))
            s.sendall(name_bytes)
            s.sendall(struct.pack("!Q", file_size))

            sent = 0
            with open(path, "rb") as f:
                while True:
                    chunk = f.read(65536)  # 64KB
                    if not chunk:
                        break
                    s.sendall(chunk)
                    sent += len(chunk)
                    status_var.set(f"전송 중... {sent}/{file_size} bytes")
                    root.update_idletasks()

            status_var.set(f"전송 완료: {file_name} ({file_size} bytes)")
            messagebox.showinfo("완료", f"전송 완료: {file_name}")
    except Exception as e:
        messagebox.showerror("전송 실패", f"오류: {e}")

def choose_file():
    file = filedialog.askopenfilename()
    if file:
        file_path.set(file)
        status_var.set("")

# ===== GUI =====
root = tk.Tk()
root.title("TCP 클라이언트")
root.geometry("720x520")  # 1.5배 확대 예시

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

# 파일 선택 영역
frm_file = tk.Frame(root)
frm_file.pack(fill="x", padx=10, pady=8)
file_path = tk.StringVar()
tk.Button(frm_file, text="파일 선택", width=16, command=choose_file).pack(side="left")
tk.Label(frm_file, textvariable=file_path, anchor="w").pack(side="left", padx=8)

# 상태 표시
status_var = tk.StringVar(value="")
status_label = tk.Label(root, textvariable=status_var, anchor="w")
status_label.pack(fill="x", padx=10, pady=6)

# 전송 버튼
frm_btn = tk.Frame(root)
frm_btn.pack(pady=10)
tk.Button(frm_btn, text="파일 전송", width=16, command=send_file).pack(side="left", padx=6)

root.mainloop()
