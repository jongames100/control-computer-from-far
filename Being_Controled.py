import socket
import time
import threading
from pynput.mouse import Button, Controller
import keyboard
from PIL import ImageGrab
import io

class Server:
    def __init__(self,host,port):
            self.server_socket=socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_SNDBUF, 3 * 1024 * 1024)
            self.server_socket.bind((host, port))
            self.mouse = Controller()
            self.left_pressed = False
            self.right_pressed = False
            self.middle_pressed = False

    def Listening_For_Client(self):
        found_client=False
        print("Listening for client...")
        while not found_client:
            try:
                data,self.client_addr=self.server_socket.recvfrom(3 * 1024 * 1024)
                if data==b"Get_Controled":
                    print("client found")
                    self.server_socket.sendto("Connected".encode(),self.client_addr)
                    found_client=True
            except Exception as e:
                print(f"Error receiving data: {e}")
                continue
         
    def Getting_Info(self):      
        while True:
            try:
                data,client=self.server_socket.recvfrom(3 * 1024 * 1024)
                print(data)
                if client==self.client_addr:
                    self.change_Mouse_Position(data[:10].decode())
                    print("here")
                    self.change_Mouse_Click(data[10:13].decode())
                    print("here2")
                    split_data=data[14:].decode().split(" ")
                    print("here3")
                    print(f"Split data: {split_data}")
                    if len(split_data)>=2:
                        self.use_keyboard_presses(split_data[:-1])
                        print("here4")
                    self.compress_and_send_screen()
                    print("here5")
                    time.sleep(0.02)
            except Exception as e:
                print(f"Error receiving data: {e}")
                

    def change_Mouse_Position(self,data):
        x=int(data[:4])
        if(int(data[4])==1):
            x=-x
        y=int(data[5:9])
        if(int(data[9])==1):
            y=-y
        try:
            self.mouse.position = (x, y)
        except Exception as e:
            print(f"Error moving mouse: {e}")

    def change_Mouse_Click(self,data):
        left_click=data[0]
        right_click=data[1]
        #middle_click=data[2]
        if left_click=="1" and not self.left_pressed:
            self.mouse.press(Button.left)
            self.left_pressed = True
        elif left_click=="0" and self.left_pressed:
            self.mouse.release(Button.left)
            self.left_pressed = False
        if right_click=="1" and not self.right_pressed:
            self.mouse.press(Button.right)
            self.right_pressed = True
        elif right_click=="0" and self.right_pressed:
            self.mouse.release(Button.right)
            self.right_pressed = False
            #not checked yet if the middle click works, need to check that and then add it here
 #       if middle_click=="1" and not self.middle_pressed:
 #           self.mouse.press(Button.middle)#not working
 #           self.middle_pressed = True
 #       elif middle_click=="0" and self.right_pressed:
 #           self.mouse.release(Button.middle)#not working
 #           self.middle_pressed = False
            
    def use_keyboard_presses(self,split_data):
        global pressed_keys
        print(f"Pressed keys: {split_data}")
        try:
            for key in split_data:
                if key[0] !=" " or key[-1] !=" " or key[0] !=None or key[-1] !=None:
                    if key[-1]=="n" and key[:-1] not in pressed_keys:
                        keyboard.press(key[:-1])#is it just a click? there is an  option for KEY_DOWN aqnd KEY_UP look into that later
                        pressed_keys.append(key[:-1])
                    elif key[:-1] in pressed_keys:
                        keyboard.release(key[:-1])
                        pressed_keys.remove(key[:-1])
        except Exception as e:
            print(f"Error handling keyboard input: {e}")
    
    def compress_and_send_screen(self):
        Buffer = io.BytesIO()
        screenshot=ImageGrab.grab()
        screenshot.save(Buffer, format="PNG")
        data=Buffer.getvalue()
        final_chunk = b"EOM"
        for i in range(0, len(data), 50000):
            chunk = data[i:i+50000]
            self.server_socket.sendto(chunk, self.client_addr)
            time.sleep(0.001)
        self.server_socket.sendto(final_chunk, self.client_addr)

        
    
    
if __name__=="__main__":
    host=""
    port=12345
    global pressed_keys
    pressed_keys=[]
    s=Server(host,port)
    s.Listening_For_Client()
    lock=threading.Lock()
    s.Getting_Info()
    #Get_Info_thread=threading.Thread(target=s.Getting_Info)     
    print("hi")
    
    
    
    
    
    

