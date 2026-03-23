import socket
import time
import pyautogui
from pynput import mouse
import  numpy as np
import ctypes
import keyboard
import threading
import cv2
from queue import Queue,Empty

class Client:
    def __init__(self,address):
        self.client_socket=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
        self.client_socket.setsockopt(socket.SOL_SOCKET,socket.SO_RCVBUF,3*1024*1024)
        self.address=address
        self.client_socket.settimeout(5)
        self.mouse_controller=mouse.Controller()
    
    def connect_to_server(self):
        data=''
        print("trying to find server...")
        while data!='Connected':
            try:
                self.client_socket.sendto("Get_Controled".encode(),self.address)
                data,server_address=self.client_socket.recvfrom(1024)
                data=data.decode()
                if(self.address!=server_address):
                    data=''
            except Exception as e:
                print(f"error: {e}")
        print("server found")
        time.sleep(1)
        
    
    def send_info(self):
        global list_events
        while True:
            massage=self.get_mouse_position()
            massage+=self.get_clicks()
            massage+=self.get_mousewheel_action()
            with lock:
                for event in list_events:
                    massage+=event
                print(massage)
                self.client_socket.sendto(massage.encode(),self.address)
                list_events=[]
            self.get_screen()
    
    def get_mouse_position(self):
        x,y=pyautogui.position()
        x=str(x)+'0'
        y=str(y)+'0'
        if(int(x)<0):
            x[-1]='1'
        if(int(y)<0):
            y[-1]='1'
        massage=str(x).zfill(5)+str(y).zfill(5)
        return massage
    
    def get_clicks(self):
        left_click='0'
        right_click='0'
        middle_click='0'
        if(ctypes.windll.user32.GetAsyncKeyState(0x01) & 0x8000 != 0):
            left_click='1'
        if(ctypes.windll.user32.GetAsyncKeyState(0x02) & 0x8000 != 0):
            right_click='1'
        if(ctypes.windll.user32.GetAsyncKeyState(0x04) & 0x8000 != 0):
            middle_click='1'
        return left_click+right_click+middle_click
    
    def get_mousewheel_action(self):     #need to make
        return '0'
            
    def get_keyboard_input(self):
        global list_events
        while True:
            event_type=''
            time.sleep(0.008)
            try:
                event=keyboard.read_event()
            except:
                pass
            with lock:
                if(event.event_type=='up'):
                    event_type='p'
                else:
                    event_type='n'
                list_events=list_events+[event.name,event_type,' ']
    
    def get_screen(self):
        chunk_size=2*1024*1024
        data=b''
        full_picture=b''
        try:
            while data!=b"EOM":
                full_picture+=data
                data,server_address=self.client_socket.recvfrom(chunk_size)
        except Exception as e:
            print(f"an error has ocured: {e}")
        print("perfect")
        self.display_image_from_bytes(full_picture)
        
    def display_image_from_bytes(self,image_bytes):
        global frame_queue
        try:
            np_arr=np.frombuffer(image_bytes,np.uint8)
            frame=cv2.imdecode(np_arr,cv2.IMREAD_COLOR)
            if frame is None:
                print("decode failed")
                return
            frame_queue.put(frame)
        except Exception as e:
            print(f"error acured: {e}")
            
        
        

if __name__=="__main__":
    ip='10.0.0.14'
    port=12345
    lock=threading.Lock()
    global frame_queue
    frame_queue=Queue(maxsize=3)
    global list_events
    list_events=[]
    c=Client((ip,port))
    c.connect_to_server()
    sendinfo=threading.Thread(target=c.send_info)
    keyboard_events=threading.Thread(target=c.get_keyboard_input)
    cv2.namedWindow("screen stream",cv2.WINDOW_NORMAL)
    print("starting to stream")
    cv2.setWindowProperty("screen stream",cv2.WND_PROP_FULLSCREEN,cv2.WINDOW_FULLSCREEN)
    #cv2.setWindowProperty("screen stream",cv2.WND_PROP_TOPMOST,1)
    cv2.resizeWindow("screen stream",1920,1080)
    sendinfo.start()
    keyboard_events.start()
    while True:
        try:
            frame=frame_queue.get(timeout=0.03)
            cv2.imshow("screen stream",frame)
            key=cv2.waitKey(1) & 0xFF
            if(key==ord('q')):
                print("shuting down")
                cv2.destroyAllWindows()
                break
        except Empty:
            pass
        except Exception as e:
            print(f"error {e}")
    