#!/usr/bin/env python3
# remotemon.py

import socket
import sys
import json
import struct
import pexpect


MAGIC = b"NETM"
REQUEST = 1
RESPONSE = 2
HEADER_FORMAT = "!4sBI"
HEADER_SIZE = 9
MAX_LENGTH = 1000000


# COMMAND LINE ARGUMENTS

print("Arguments:", sys.argv)

mode = None
server_ip = "127.0.0.1"
port = 7777

i = 1

while i < len(sys.argv):

    if sys.argv[i] == "-r":
        mode = "server"

    elif sys.argv[i] == "-t":
        mode = "client"

    elif sys.argv[i] == "-ip":
        i = i + 1
        server_ip = sys.argv[i]

    elif sys.argv[i] == "-p":
        i = i + 1
        port = int(sys.argv[i])

    else:
        print("Invalid argument")
        sys.exit()

    i = i + 1


if mode == "server":
    print("Running in SERVER mode")

elif mode == "client":
    print("Running in CLIENT mode")

else:
    print("Please select -r or -t")
    sys.exit()


# NETWORK MONITORING

def get_hostname():

    return socket.gethostname()


def run_command(command, args):

    child = pexpect.spawn(command, args)

    child.expect([pexpect.EOF, pexpect.TIMEOUT])

    command_output = child.before.decode()

    return command_output


def collect_network_information():

    hostname = get_hostname()

    command_output = run_command(
        "ip", ["-json", "link", "show"]
    )

    interfaces = json.loads(command_output)

    command_output = run_command(
        "ip", ["-json", "address", "show"]
    )

    addresses = json.loads(command_output)

    command_output = run_command(
        "ip", ["-json", "route", "show"]
    )

    routes = json.loads(command_output)

    network_data = {
        "hostname": hostname,
        "interfaces": interfaces,
        "addresses": addresses,
        "routes": routes
    }

    return network_data


# APPLICATION PROTOCOL

# todo: Create binary message header

def create_header(message_type, payload_length):
    pass


# todo: Receive an exact number of bytes

def receive_exact(sock, length):
    pass


# todo: Send header and message

def send_message(sock, message_type, data):
    pass


# todo: Receive and validate a message

def receive_message(sock, expected_type):
    pass


# TCP SERVER

def run_server(port):

    serverSock = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    serverSock.bind(("", port))
    serverSock.listen(1)

    print("Listening on port", port)

    connectSock, addr = serverSock.accept()

    print("Connection with", addr)

    # todo: Receive client request
    # todo: Collect network information
    # todo: Convert information to JSON
    # todo: Send response to client

    connectSock.close()
    serverSock.close()


# TCP CLIENT

def run_client(server_ip, port):

    clientSock = socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    )

    print("Connecting to", server_ip, port)

    clientSock.connect((server_ip, port))

    # todo: Send request to server
    # todo: Receive server response
    # todo: Decode JSON
    # todo: Display network information
    # todo: Save remote_network.json

    clientSock.close()


# START PROGRAM

if mode == "server":

    run_server(port)

elif mode == "client":

    run_client(server_ip, port)
