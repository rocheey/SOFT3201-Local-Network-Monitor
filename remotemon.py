#!/usr/bin/env python3

import socket
import json
import struct
import argparse
import subprocess
import sys

# Protocol constants
MAGIC = b"NETM"
REQUEST = 1
RESPONSE = 2
HEADER_FORMAT = "!4sBI"
HEADER_SIZE = struct.calcsize(HEADER_FORMAT)
MAX_LENGTH = 1000000


# Command line arguments
def get_arguments():
    parser = argparse.ArgumentParser(description="Remote Network Monitor")

    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("-r", action="store_true", help="Run as server")
    mode.add_argument("-t", action="store_true", help="Run as client")

    parser.add_argument("-ip", default="127.0.0.1", help="Server IP address")
    parser.add_argument("-p", type=int, default=7777, help="Port number")

    args = parser.parse_args()

    if args.p < 1 or args.p > 65535:
        parser.error("Port must be between 1 and 65535")

    return args


# Run network commands
def run_command(command):
    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        check=True
    )

    return json.loads(result.stdout)


# Collect network information
def collect_network_information():
    hostname = socket.gethostname()

    links = run_command(["ip", "-json", "link", "show"])
    addresses = run_command(["ip", "-json", "address", "show"])
    routes = run_command(["ip", "-json", "route", "show"])

    interfaces = []

    for link in links:
        interface = {
            "name": link.get("ifname"),
            "mtu": link.get("mtu"),
            "mac": link.get("address"),
            "state": link.get("operstate"),
            "flags": link.get("flags"),
            "addresses": []
        }

        for address in addresses:
            if address.get("ifname") == link.get("ifname"):
                for addr in address.get("addr_info", []):
                    interface["addresses"].append({
                        "family": addr.get("family"),
                        "local": addr.get("local"),
                        "prefixlen": addr.get("prefixlen")
                    })

        interfaces.append(interface)

    network_info = {
        "hostname": hostname,
        "interfaces": interfaces,
        "routes": routes
    }

    return network_info


# Create binary header
def create_header(message_type, payload_length):
    return struct.pack(
        HEADER_FORMAT,
        MAGIC,
        message_type,
        payload_length
    )


# Receive exact number of bytes
def receive_exact(sock, length):
    data = b""

    while len(data) < length:
        packet = sock.recv(length - len(data))

        if not packet:
            raise ConnectionError("Connection closed before message was complete")

        data += packet

    return data


# Send a complete message
def send_message(sock, message_type, payload):
    if len(payload) > MAX_LENGTH:
        raise ValueError("Message is too large")

    header = create_header(message_type, len(payload))

    sock.sendall(header + payload)


# Receive and validate a message
def receive_message(sock, expected_type):
    header = receive_exact(sock, HEADER_SIZE)

    magic, message_type, payload_length = struct.unpack(
        HEADER_FORMAT,
        header
    )

    if magic != MAGIC:
        raise ValueError("Invalid message header")

    if message_type != expected_type:
        raise ValueError("Unexpected message type")

    if payload_length > MAX_LENGTH:
        raise ValueError("Message exceeds maximum allowed size")

    payload = receive_exact(sock, payload_length)

    return payload


# Run server
def run_server(port):
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        server_socket.bind(("", port))
        server_socket.listen(1)

        print("Server listening on port", port)

        while True:
            client_socket, address = server_socket.accept()

            print("Connection from", address)

            try:
                request = receive_message(client_socket, REQUEST)

                request_data = json.loads(request.decode("utf-8"))

                if request_data.get("request") != "network_info":
                    raise ValueError("Invalid request")

                network_info = collect_network_information()

                response = json.dumps(network_info).encode("utf-8")

                send_message(client_socket, RESPONSE, response)

                print("Network information sent successfully")

            except Exception as error:
                print("Client error:", error)

            finally:
                client_socket.close()

    finally:
        server_socket.close()


# Run client
def run_client(server_ip, port):
    client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)

    try:
        print("Connecting to", server_ip, "on port", port)

        client_socket.connect((server_ip, port))

        request = {
            "request": "network_info"
        }

        request_data = json.dumps(request).encode("utf-8")

        send_message(client_socket, REQUEST, request_data)

        response = receive_message(client_socket, RESPONSE)

        network_info = json.loads(response.decode("utf-8"))

        if not isinstance(network_info, dict):
            raise ValueError("Invalid response data")

        if "hostname" not in network_info:
            raise ValueError("Hostname missing from response")

        print("\nRemote Hostname:", network_info["hostname"])

        print("\nNetwork Interfaces:")

        for interface in network_info.get("interfaces", []):
            print("Name:", interface.get("name"))
            print("MTU:", interface.get("mtu"))
            print("MAC:", interface.get("mac"))
            print("State:", interface.get("state"))

        print("\nRoutes:")

        for route in network_info.get("routes", []):
            print(route)

        with open("remote_network.json", "w", encoding="utf-8") as file:
            json.dump(network_info, file, indent=4)

        print("\nNetwork information saved to remote_network.json")
        print("Bytes received:", len(response))

    except Exception as error:
        print("Client error:", error)

    finally:
        client_socket.close()


# Main program
def main():
    args = get_arguments()

    if args.r:
        run_server(args.p)

    elif args.t:
        run_client(args.ip, args.p)


if __name__ == "__main__":
    main()
