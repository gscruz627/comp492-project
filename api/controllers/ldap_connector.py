from ldap3 import Server, Connection, ALL

import ssl


def create_connection(config):

    server_address = config["server"]

    port = config.get("port", 389)

    use_ssl = config.get("ssl", False)

    username = config.get("username")

    password = config.get("password")

    server = Server(
        server_address,
        port=port,
        use_ssl=use_ssl,
        get_info=ALL
    )

    connection = Connection(
        server,
        user=username,
        password=password,
        auto_bind=True
    )

    return connection


def test_connection(config):

    connection = create_connection(config)

    connection.unbind()


def get_devices(config):

    connection = create_connection(config)

    base_dn = config["base_dn"]

    connection.search(
        search_base=base_dn,
        search_filter="(objectClass=computer)",
        attributes=["name", "dNSHostName", "serialNumber", "description"]
    )

    devices = []

    def first(value):
        if isinstance(value, list):
            return value[0] if value else None
        return value

    for entry in connection.entries:

        data = entry.entry_attributes_as_dict

        name = data.get("name", [None])
        hostname = data.get("dNSHostName", [None])
        serial = data.get("serialNumber", [None])
        description = data.get("description", [None])

        serial_number = first(serial)

        # AD computer objects do not always have serialNumber populated.
        # Use hostname/name as a fallback.
        if not serial_number:
            serial_number = first(hostname) or first(name)

        devices.append({
            "external_id": entry.entry_dn,
            "serial_number": serial_number,
            "brand": "Unknown",
            "model": first(name) or "Active Directory Device",
            "specs": first(description)
        })

    connection.unbind()

    return devices
