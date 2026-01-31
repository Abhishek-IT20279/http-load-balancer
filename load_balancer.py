import asyncio
from aiohttp import web, ClientSession
from itertools import cycle

# List of all backend servers (use Docker DNS names)
ALL_SERVERS = [
    "http://localhost:8080",
    "http://localhost:8081",
    "http://localhost:8082"
]
# These are the healthy servers initially assumed to be all servers
healthy_servers = set()

# Interval between health checks (seconds)
HEALTH_CHECK_INTERVAL = 10
HEALTH_CHECK_PATH = "/"

# Create an iterator for round robin selection
server_iterator = cycle(ALL_SERVERS)

async def health_check():
    global healthy_servers
    await asyncio.sleep(3)  # wait for Docker backends to start

    while True:
        current_healthy = set()
        async with ClientSession() as session:
            for server in ALL_SERVERS:
                try:
                    async with session.get(server + HEALTH_CHECK_PATH, timeout=3) as resp:
                        if resp.status == 200:
                            print(f"[Health Check] {server} is healthy.")
                            current_healthy.add(server)
                        else:
                            body = await resp.text()
                            print(f"[Health Check] {server} returned status: {resp.status}, body: {body}")
                except Exception as e:
                    print(f"[Health Check] {server} failed: {e}")
        healthy_servers = current_healthy
        print(f"[Health Check] Healthy servers: {healthy_servers}")
        await asyncio.sleep(HEALTH_CHECK_INTERVAL)

async def handle_request(request):
    if not healthy_servers:
        return web.Response(status=503, text="No healthy backend servers available.")

    for _ in range(len(ALL_SERVERS)):
        server = next(server_iterator)
        if server in healthy_servers:
            break
    else:
        return web.Response(status=503, text="No healthy backend servers available.")

    print(f"Forwarding request to: {server}")
    async with ClientSession() as session:
        try:
            async with session.request(
                method=request.method,
                url=server + request.path_qs,
                headers={key: value for key, value in request.headers.items() if key.lower() != 'host'},
                data=await request.read(),
                allow_redirects=False
            ) as resp:
                body = await resp.read()
                headers = resp.headers.copy()
                print(f"[Response from {server}] {body.decode(errors='ignore')}")
                return web.Response(body=body, status=resp.status, headers=headers)
        except Exception as e:
            print(f"[Proxy Error] Failed to forward to {server}: {e}")
            return web.Response(status=502, text=f"Bad Gateway: {str(e)}")

async def start_background_tasks(app):
    app['health_checker'] = asyncio.create_task(health_check())

async def cleanup_background_tasks(app):
    app['health_checker'].cancel()
    await app['health_checker']

app = web.Application()
app.router.add_route("*", "/{tail:.*}", handle_request)
app.on_startup.append(start_background_tasks)
app.on_cleanup.append(cleanup_background_tasks)

if __name__ == '__main__':
    print("Starting Load Balancer on port 8000")
    print("Health check interval:", HEALTH_CHECK_INTERVAL)
    print("Initial backend servers:", ALL_SERVERS)
    web.run_app(app, port=8000)
