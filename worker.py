import pika
import requests
import os
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# -----------------------------
# Setup
# -----------------------------

if not os.path.exists("pages"):
    os.makedirs("pages")

visited = set()
MAX_PAGES = 20
processed_count = 0

# -----------------------------
# Connect to RabbitMQ
# -----------------------------

connection = pika.BlockingConnection(
    pika.ConnectionParameters(host='localhost')
)

channel = connection.channel()

channel.queue_declare(queue='url_queue', durable=True)

# Important for proper distribution
channel.basic_qos(prefetch_count=1)

print("Worker started. Waiting for URLs...")

# -----------------------------
# Callback Function
# -----------------------------

def callback(ch, method, properties, body):
    global processed_count

    url = body.decode()
    print("Processing:", url)

    # Stop after 20 pages
    if processed_count >= MAX_PAGES:
        print("Reached limit. Stopping worker.")
        ch.basic_ack(delivery_tag=method.delivery_tag)
        ch.stop_consuming()
        return

    if url in visited:
        ch.basic_ack(delivery_tag=method.delivery_tag)
        return

    try:
        response = requests.get(url, timeout=5, verify=False)

        if response.status_code == 200:
            html_content = response.text

            filename = f"pages/page_{processed_count + 1}.html"

            with open(filename, "w", encoding="utf-8") as f:
                f.write(html_content)

            processed_count += 1
            print("Saved:", filename)

            # Extract links
            soup = BeautifulSoup(html_content, "html.parser")
            links = soup.find_all("a", href=True)

            for link in links:
                new_url = urljoin(url, link["href"])

                channel.basic_publish(
                    exchange='',
                    routing_key='url_queue',
                    body=new_url,
                    properties=pika.BasicProperties(
                        delivery_mode=2
                    )
                )

    except Exception as e:
        print("Error:", e)

    visited.add(url)

    ch.basic_ack(delivery_tag=method.delivery_tag)


# -----------------------------
# Start Consuming
# -----------------------------

channel.basic_consume(
    queue='url_queue',
    on_message_callback=callback,
    auto_ack=False
)

try:
    channel.start_consuming()
except KeyboardInterrupt:
    pass

connection.close()
print("Worker stopped successfully.")