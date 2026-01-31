# Custom HTTP Load Balancer

A high-performance, asynchronous HTTP load balancer built with Python and `aiohttp`. This project demonstrates a core concept of distributed systems: distributing network traffic across multiple servers using the Round Robin algorithm with active health checking.

## 🚀 Key Features

*   **Round Robin Balancing:** Evenly distributes incoming HTTP requests across available backend servers.
*   **Asynchronous Core:** Built on `aiohttp` to handle concurrent requests efficiently without blocking.
*   **Active Health Checks:** Periodically pings backends (every 10s) and automatically removes unhealthy nodes from the rotation.
*   **Zero-Downtime Recovery:** Automatically re-adds backend servers once they become healthy again.
*   **Dockerized Architecture:** Fully containerized setup using Docker Compose for easy deployment.

## 🛠️ Architecture

The system consists of:

*   **Load Balancer (Port 8000):** The entry point. Receives requests and forwards them to healthy backends.
*   **Backend Servers (Ports 8080, 8081, 8082):** Three simple Python HTTP servers acting as the upstream application nodes.

## 📋 Prerequisites

*   [Docker](https://www.docker.com/get-started) installed on your machine.
*   [Docker Compose](https://docs.docker.com/compose/install/) installed.

## 🏃‍♂️ Getting Started

1.  **Clone the repository** (if you haven't already):
    ```bash
    git clone <repository-url>
    cd http-load-balancer
    ```

2.  **Start the services**:
    Build and start the load balancer and backend containers.
    ```bash
    docker-compose up --build
    ```

3.  **Verify it's running**:
    You should see logs indicating the load balancer has started and is performing health checks:
    ```
    load_balancer_1  | [Health Check] http://backend8080:8080 is healthy.
    load_balancer_1  | [Health Check] http://backend8081:8081 is healthy.
    load_balancer_1  | [Health Check] http://backend8082:8082 is healthy.
    ```

## 🧪 Usage & Testing

Once the system is up, you can send requests to the load balancer at `http://localhost:8000`.

### Basic Test
Open your browser or use `curl` to hit the load balancer:

```bash
curl http://localhost:8000/
```

Repeat the command multiple times. You should see responses cycling through the different backends:

```
Response from Server 1
...
Response from Server 2
...
Response from Server 3
```

### Testing Health Checks
1.  **Stop a backend container** (e.g., backend8081):
    ```bash
    docker stop http-load-balancer-backend8081-1
    ```
2.  **Observe logs**: The load balancer will detect the failure and stop sending traffic to that node.
3.  **Send requests**: Traffic will only be routed to the remaining healthy nodes.
4.  **Restart the container**:
    ```bash
    docker start http-load-balancer-backend8081-1
    ```
5.  **Recovery**: The load balancer will detect the node is back and resume sending traffic to it.

## 📂 Project Structure

```
.
├── docker-compose.yml    # Orchestration for LB and 3 Backends
├── Dockerfile            # Image definition for the Load Balancer
├── load_balancer.py      # Main Load Balancer logic (aiohttp)
├── requirements.txt      # Python dependencies
├── server8080/           # Content for Backend 1
├── server8081/           # Content for Backend 2
└── server8082/           # Content for Backend 3
```
