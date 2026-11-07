# Dara Roche - C24479702 - Completion date 07/11/2026
#!/usr/bin/env python3
"""
Local Network Monitoring Application
SOFT3201

AI assistance used with permission from lecturer.
"""

import socket
import pexpect
import json


# Get the local hostname
def get_hostname():
    hostname = socket.gethostname()
    return hostname


# Execute a Linux command using pexpect
def run_command(command, args):
    try:
        child = pexpect.spawn(command, args, timeout=10)

        result = child.expect([pexpect.EOF, pexpect.TIMEOUT])

        if result == 1:
            child.close(force=True)
            print("Command timed out:", command)
            return None

        command_output = child.before.decode()

        child.close()

        if child.exitstatus != 0:
            print("Command failed:", command)
            return None

        return command_output

    except Exception as error:
        print("Error running command:", error)
        return None


# Parse JSON command output
def parse_output(command_output):
    if command_output is None or command_output.strip() == "":
        print("No command output available.")
        return []

    try:
        data = json.loads(command_output)
        return data

    except json.JSONDecodeError as error:
        print("Invalid JSON output:", error)
        return []


# Display network interface information
def display_interfaces(interfaces):
    print("\nNetwork Interface Information")

    for interface in interfaces:
        print("Interface name:", interface.get("ifname", "Not available"))
        print("MTU:", interface.get("mtu", "Not available"))
        print("MAC address:", interface.get("address", "Not available"))
        print("State:", interface.get("operstate", "Not available"))
        print("Flags:", interface.get("flags", []))
        print()


# Display IP address information
def display_addresses(addresses):
    print("\nIP Address Information")

    for interface in addresses:
        print("Interface name:", interface.get("ifname", "Not available"))

        for address in interface.get("addr_info", []):
            print("IP address:", address.get("local", "Not available"))
            print("Address family:", address.get("family", "Not available"))
            print("Prefix length:", address.get("prefixlen", "Not available"))

        print()


# Display routing information
def display_routes(routes):
    print("\nRouting Information")

    for route in routes:
        print("Destination:", route.get("dst", "Default route"))
        print("Gateway:", route.get("gateway", "Not available"))
        print("Interface:", route.get("dev", "Not available"))
        print()


# Save network information to JSON
def save_json(network_data):
    try:
        with open("local_network.json", "w") as outfile:
            json.dump(network_data, outfile, indent=4)

        print("\nNetwork information saved to local_network.json")

    except Exception as error:
        print("Error saving JSON file:", error)


# Main program
def main():

    # Get hostname
    hostname = get_hostname()

    print("Local Network Monitoring")
    print("========================")
    print("Hostname:", hostname)

    # Get network interface information
    command_output = run_command(
        "ip", ["-json", "link", "show"]
    )
    interfaces = parse_output(command_output)

    # Get IP address information
    command_output = run_command(
        "ip", ["-json", "address", "show"]
    )
    addresses = parse_output(command_output)

    # Get routing information
    command_output = run_command(
        "ip", ["-json", "route", "show"]
    )
    routes = parse_output(command_output)

    # Display collected information
    display_interfaces(interfaces)
    display_addresses(addresses)
    display_routes(routes)

    # Store information in a dictionary
    network_data = {
        "hostname": hostname,
        "interfaces": interfaces,
        "addresses": addresses,
        "routes": routes
    }

    # Display complete dictionary
    print("\nComplete Network Information")
    print(network_data)

    save_json(network_data)


if __name__ == "__main__":
    main()
