import pytest
import pika
import time


def open_rabbitmq_connection(host, attempts=12, delay_seconds=2):
    last_error = None
    for _ in range(attempts):
        try:
            return pika.BlockingConnection(pika.ConnectionParameters(host))
        except pika.exceptions.AMQPConnectionError as exc:
            last_error = exc
            time.sleep(delay_seconds)
    raise last_error


def test_rabbitmq_message_flow(rabbitmq_host):
    connection = open_rabbitmq_connection(rabbitmq_host)
    channel = connection.channel()
    channel.queue_declare(queue="test_queue", durable=True)
    channel.queue_purge(queue="test_queue")

    channel.basic_publish(exchange="", routing_key="test_queue", body="hello")
    method_frame, _, body = channel.basic_get(queue="test_queue", auto_ack=False)
    assert method_frame is not None
    assert body.decode() == "hello"
    channel.basic_ack(method_frame.delivery_tag)
    connection.close()


def test_rabbitmq_idempotent_processing(rabbitmq_host):
    connection = open_rabbitmq_connection(rabbitmq_host)
    channel = connection.channel()
    channel.queue_declare(queue="idempotent_queue", durable=True)
    channel.queue_purge(queue="idempotent_queue")

    seen_ids = set()
    processed = []
    for payload in ["msg-1", "msg-1", "msg-2"]:
        channel.basic_publish(exchange="", routing_key="idempotent_queue", body=payload)

    for _ in range(3):
        method_frame, _, body = channel.basic_get(queue="idempotent_queue", auto_ack=False)
        if method_frame is None:
            break
        message_id = body.decode()
        if message_id not in seen_ids:
            seen_ids.add(message_id)
            processed.append(message_id)
        channel.basic_ack(method_frame.delivery_tag)

    assert processed == ["msg-1", "msg-2"]
    connection.close()
