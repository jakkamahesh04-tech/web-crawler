import pika

# -----------------------------

# Connect to RabbitMQ
# -----------------------------

connection = pika.BlockingConnection(
    pika.ConnectionParameters(host='localhost')
)

channel = connection.channel()

# Create durable queue
channel.queue_declare(queue='url_queue', durable=True)

# -----------------------------
# Seed URLs
# -----------------------------

seed_urls = [
    "https://iana.org/"
]

for url in seed_urls:
    channel.basic_publish(
        exchange='',
        routing_key='url_queue',
        body=url,
        properties=pika.BasicProperties(
            delivery_mode=2  # Make message persistent
        )
    )
    print("Sent:", url)

print("Producer finished sending URLs.")

connection.close()