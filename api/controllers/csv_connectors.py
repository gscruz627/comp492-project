import csv
import io


def parse_csv(file):

    contents = file.read().decode(
        "utf-8-sig"
    )

    reader = csv.DictReader(
        io.StringIO(contents)
    )

    devices = []

    for row in reader:

        devices.append({
            "external_id": row.get(
                "external_id"
            ),

            "serial_number": row.get(
                "serial_number"
            ),

            "brand": row.get(
                "brand"
            ),

            "model": row.get(
                "model"
            ),

            "cpu": row.get(
                "cpu"
            ),

            "ram": row.get(
                "ram"
            ),

            "storage": row.get(
                "storage"
            ),

            "image": row.get(
                "image"
            ),

            "specs": row.get(
                "specs"
            )
        })

    return devices