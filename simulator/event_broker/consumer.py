import json
import sys
from typing import Any

import pika


def callback(ch, method, properties, body):
    payload: Any
    try:
        payload = json.loads(body.decode())
    except json.JSONDecodeError:
        payload = body.decode()
    print(f"Received: {payload}")
    ch.basic_ack(delivery_tag=method.delivery_tag)


def start_consumer(queue: str, host: str = "localhost"):
    connection = pika.BlockingConnection(pika.ConnectionParameters(host))
    try:
        channel = connection.channel()
        channel.queue_declare(queue=queue, durable=True)
        channel.basic_qos(prefetch_count=1)
        channel.basic_consume(queue=queue, on_message_callback=callback)
        print("Waiting for messages...")
        channel.start_consuming()
    finally:
        connection.close()


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("Usage: python consumer.py <queue> [host]")
        return 1

    queue = argv[1]
    host = argv[2] if len(argv) > 2 else "localhost"
    start_consumer(queue=queue, host=host)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
