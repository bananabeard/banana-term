#!/usr/bin/python3
import random
import socket
import threading

serverAddress = ("0.0.0.0", 6400)

PETSCII_WHITE        = 0x05
PETSCII_LOCK_CASE    = 0x08
PETSCII_LOWER_CASE   = 0x0e
PETSCII_CURSOR_DOWN  = 0x11
PETSCII_REVERSE_ON   = 0x12
PETSCII_HOME         = 0x13
PETSCII_RED          = 0x1c
PETSCII_CURSOR_RIGHT = 0x1d
PETSCII_GREEN        = 0x1e
PETSCII_BLUE         = 0x1f
PETSCII_SPACE        = 0x20
PETSCII_ORANGE       = 0x81
PETSCII_UPPER_CASE   = 0x8e
PETSCII_BLACK        = 0x90
PETSCII_REVERSE_OFF  = 0x92
PETSCII_CLEAR        = 0x93
PETSCII_BROWN        = 0x95
PETSCII_LIGHT_RED    = 0x96
PETSCII_DARK_GRAY    = 0x97
PETSCII_GRAY         = 0x98
PETSCII_LIGHT_GREEN  = 0x99
PETSCII_LIGHT_BLUE   = 0x9a
PETSCII_LIGHT_GRAY   = 0x9b
PETSCII_PURPLE       = 0x9c
PETSCII_YELLOW       = 0x9e
PETSCII_CYAN         = 0x9f
PETSCII_CHECKERBOARD = 0xa6

PETSCII_COLORS = [
    PETSCII_BLACK,
    PETSCII_WHITE,
    PETSCII_RED,
    PETSCII_CYAN,
    PETSCII_PURPLE,
    PETSCII_GREEN,
    PETSCII_BLUE,
    PETSCII_YELLOW,
    PETSCII_ORANGE,
    PETSCII_BROWN,
    PETSCII_LIGHT_RED,
    PETSCII_DARK_GRAY,
    PETSCII_GRAY,
    PETSCII_LIGHT_GREEN,
    PETSCII_LIGHT_BLUE,
    PETSCII_LIGHT_GRAY]

PETSCII_COLOR_NAMES = [
    "black",
    "white",
    "red",
    "cyan",
    "purple",
    "green",
    "blue",
    "yellow",
    "orange",
    "brown",
    "light red",
    "dark gray",
    "gray",
    "light green",
    "light blue",
    "light gray"]

class ClientThread(threading.Thread):
    def __init__(self, client_socket):
        threading.Thread.__init__(self)
        self.client_socket = client_socket
    def run(self):
        print("new connection from %s:%s" % self.client_socket.getpeername())
        upper_case = True
        clientSocket.sendall(bytes([PETSCII_LOCK_CASE, petscii_upper_case(upper_case)]))
        clientSocket.sendall(bytes(main_screen()))
        while True:
            received = self.client_socket.recv(1)
            if len(received) == 0:
                break
            cc = received[0]
            if (cc >= 0x31) and (cc <= 0x39):
                pages = cc-0x30
                data = []
                for ii in range(pages):
                    data += random_screen(ii+1)
                data += main_screen()
                clientSocket.sendall(bytes(data))
            elif cc == 0x43:
                upper_case = not upper_case
                clientSocket.sendall(bytes([petscii_upper_case(upper_case)]))
            elif cc == 0x51:
                break
        print("connection from %s:%s closed" % self.client_socket.getpeername())
        clientSocket.close()

def main_screen():
    color_columns = 3
    name_columns = 0
    for name in PETSCII_COLOR_NAMES:
        name_columns = max(name_columns, len(name))
    result = [PETSCII_CLEAR, PETSCII_REVERSE_OFF, PETSCII_YELLOW]
    result += petscii_string("banana")
    result += [PETSCII_WHITE]
    result += petscii_string("-term speed test server")
    for ii in range(20):
        result += [PETSCII_HOME]
        result += [PETSCII_CURSOR_DOWN for _ in range(ii+3)]
        if (ii == 0) or (ii == 19):
            result += [PETSCII_CURSOR_RIGHT for _ in range(2)]
            for cc in range(16):
                result += [petscii_alternating_color(cc), petscii_hex(cc)]
        elif (ii == 1) or (ii == 18):
            result += [PETSCII_GRAY]
            result += [PETSCII_CURSOR_RIGHT for _ in range(21)]
            result += [PETSCII_CHECKERBOARD for _ in range(3+color_columns+name_columns)]
        else:
            rr = ii-2
            result += [petscii_alternating_color(rr), petscii_hex(rr), PETSCII_CURSOR_RIGHT]
            if rr >= 8:
                result += [PETSCII_REVERSE_ON]
            for cc in range(16):
                result += [petscii_alternating_color(rr+cc), screen_to_petscii(16*rr+cc)]
            if rr >= 8:
                result += [PETSCII_REVERSE_OFF]
            result += [PETSCII_CURSOR_RIGHT, petscii_alternating_color(rr), petscii_hex(rr)]
            result += [PETSCII_GRAY, PETSCII_CURSOR_RIGHT, PETSCII_CHECKERBOARD, PETSCII_REVERSE_ON, PETSCII_COLORS[rr]]
            result += [PETSCII_SPACE for _ in range(color_columns)]
            result += [PETSCII_GRAY, PETSCII_REVERSE_OFF, PETSCII_CHECKERBOARD]
            color_name = PETSCII_COLOR_NAMES[rr]
            result += petscii_string(color_name)
            result += [PETSCII_CURSOR_RIGHT for _ in range(name_columns-len(color_name))]
            result += [PETSCII_CHECKERBOARD]
    result += [PETSCII_HOME, PETSCII_CURSOR_DOWN]
    result += petscii_string("1-9: # of pages   q: quit   c: case")
    result += [PETSCII_PURPLE]
    return result

def petscii_alternating_color(value):
    if value%2 == 0:
        return PETSCII_GRAY
    else:
        return PETSCII_WHITE

def petscii_upper_case(upper_case):
    if upper_case:
        return PETSCII_UPPER_CASE
    else:
        return PETSCII_LOWER_CASE

def petscii_hex(value):
    if value <= 9:
        return 0x30+value
    else:
        return 0x41-10+value

def petscii_reverse(reverse):
    if reverse:
        return PETSCII_REVERSE_ON
    else:
        return PETSCII_REVERSE_OFF

def petscii_string(ss):
    result = []
    for cc in ss:
        c2 = ord(cc)
        if (c2 >= 0x41) and (c2 <= 0x5a):
            c2 += 0x20
        elif (c2 >= 0x61) and (c2 <= 0x7a):
            c2 -= 0x20
        result += [c2]
    return result

def random_screen(page):
    random.seed(101*page+16)
    result = [PETSCII_CLEAR, PETSCII_REVERSE_OFF, PETSCII_WHITE]
    result += petscii_string("page %s "%page)
    color = random.randrange(1, len(PETSCII_COLORS))
    reverse = random.randrange(2) == 0
    result += [PETSCII_COLORS[color], petscii_reverse(reverse)]
    for _ in range(40*25-1-7):
        if random.randrange(4) == 0:
            color2 = random.randrange(1, len(PETSCII_COLORS)-1)
            if color2 >= color:
                color2 += 1
            color = color2
            result += [PETSCII_COLORS[color]]
        if random.randrange(4) == 0:
            reverse = not reverse
            result += [petscii_reverse(reverse)]
        cc = random.randrange(256-64)+32
        if (cc >= 128) and (cc < 128+32):
            cc += 32
        if (cc == PETSCII_SPACE) and (not reverse):
            cc = PETSCII_CURSOR_RIGHT
        result += [cc]
    return result

def screen_to_petscii(value):
    value %= 128
    if value <= 0x1f:
        return value+0x40
    elif value <= 0x3f:
        return value
    elif value <= 0x5f:
        return value+0x20
    else:
        return value+0x40

server_socket = socket.create_server(serverAddress, family=socket.AF_INET, backlog=1, reuse_port=True)
print("Speed test server listening at %s:%s"%serverAddress)
while True:
    (clientSocket, _) = server_socket.accept()
    newThread = ClientThread(clientSocket)
    newThread.start()
