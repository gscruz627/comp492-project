import requests


def get_token(config):

    base_url = config["url"].rstrip("/")

    response = requests.post(
        f"{base_url}/api/v1/oauth/token",
        data={
            "grant_type": "client_credentials",
            "client_id": config["client_id"],
            "client_secret": config["client_secret"]
        },
        timeout=30
    )

    response.raise_for_status()

    return response.json()["access_token"]


def test_connection(config):

    token = get_token(config)

    base_url = config["url"].rstrip("/")

    response = requests.get(
        f"{base_url}/api/v1/computers-inventory",
        headers={
            "Authorization": f"Bearer {token}",
            "Accept": "application/json"
        },
        params={"page-size": 1},
        timeout=30
    )

    response.raise_for_status()


def get_devices(config):

    token = get_token(config)

    base_url = config["url"].rstrip("/")

    devices = []

    page = 0

    while True:

        response = requests.get(
            f"{base_url}/api/v1/computers-inventory",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/json"
            },
            params={"page-size": 100, "page": page},
            timeout=30
        )

        response.raise_for_status()

        data = response.json()

        results = data.get("results", [])

        if not results:
            break

        for computer in results:

            hardware = computer.get("hardware", {})

            general = computer.get("general", {})

            serial = hardware.get("serialNumber")

            if not serial:
                continue

            devices.append({
                "external_id": str(computer.get("id")),
                "serial_number": serial,
                "brand": "Apple",
                "model": hardware.get("modelIdentifier", "Mac"),
                "cpu": hardware.get("processorType"),
                "ram": hardware.get("totalRam"),
                "storage": None,
                "specs": general.get("name")
            })

        page += 1

    return devices
