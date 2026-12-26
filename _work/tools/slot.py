"""限制整台電腦同時開的瀏覽器數量，避免好幾個程式一起截圖時記憶體不夠。
用法：from slot import slot / with slot(): 開 chromium。程序結束名額自動釋放。"""
import socket,time,contextlib
@contextlib.contextmanager
def slot(n=6,base=47810):
    while True:
        for i in range(n):
            s=socket.socket(socket.AF_INET,socket.SOCK_STREAM)
            try: s.bind(('127.0.0.1',base+i))
            except OSError: s.close(); continue
            try: yield i
            finally: s.close()
            return
        time.sleep(.4)
