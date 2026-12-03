import json
import os
import threading

import pika
from sqlalchemy import text

from common.platform import engine, log_event

QUEUE = "learnhub.notifications.v1"


def publish_pending(stop):
    connection = None
    channel = None
    while not stop.is_set():
        try:
            if connection is None or connection.is_closed:
                params = pika.ConnectionParameters(
                    host=os.getenv("AMQP_HOST", "rabbitmq"),
                    credentials=pika.PlainCredentials(os.environ["AMQP_USER"], os.environ["AMQP_PASSWORD"]),
                    heartbeat=15, socket_timeout=3, stack_timeout=6, blocked_connection_timeout=6,
                )
                connection = pika.BlockingConnection(params)
                channel = connection.channel()
                channel.queue_declare(queue=QUEUE, durable=True)
                channel.confirm_delivery()
                log_event("broker_connected")

            connection.process_data_events(time_limit=0)
            with engine.begin() as transaction:
                row = transaction.execute(text("""
                    SELECT id, payload FROM outbox ORDER BY sequence LIMIT 1 FOR UPDATE SKIP LOCKED
                """)).mappings().first()
                if row:
                    channel.basic_publish(
                        exchange="", routing_key=QUEUE, body=json.dumps(row["payload"]),
                        properties=pika.BasicProperties(
                            content_type="application/json", delivery_mode=2, message_id=str(row["id"]),
                        ),
                        mandatory=True,
                    )
                    transaction.execute(text("DELETE FROM outbox WHERE id = :id"), {"id": row["id"]})
            if row is None:
                stop.wait(0.75)
        except Exception as exc:
            log_event("outbox_retry", error=type(exc).__name__)
            close(connection)
            connection = None
            stop.wait(2)
    close(connection)


def close(connection):
    if connection and connection.is_open:
        try:
            connection.close()
        except (pika.exceptions.AMQPError, OSError):
            pass


def start_worker():
    stop = threading.Event()
    thread = threading.Thread(target=publish_pending, args=(stop,), daemon=True, name="outbox")
    thread.start()

    def shutdown():
        stop.set()
        thread.join(timeout=8)

    return shutdown
