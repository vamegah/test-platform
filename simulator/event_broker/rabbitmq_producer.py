import json
import sys
from typing import Any

import pika


def publish_message(queue: str, message: dict[str, Any], host: str = "localhost") -> None:
    connection = pika.BlockingConnection(pika.ConnectionParameters(host))
    try:
        channel = connection.channel()
        channel.queue_declare(queue=queue, durable=True)
        channel.basic_publish(
            exchange="",
            routing_key=queue,
            body=json.dumps(message),
            properties=pika.BasicProperties(content_type="application/json"),
        )
        print(f"Sent: {message}")
    finally:
        connection.close()


def main(argv: list[str]) -> int:
    if len(argv) < 3:
        print("Usage: python rabbitmq_producer.py <queue> <json-payload> [host]")
        return 1

    queue = argv[1]
    payload = json.loads(argv[2])
    host = argv[3] if len(argv) > 3 else "localhost"
    publish_message(queue=queue, message=payload, host=host)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
