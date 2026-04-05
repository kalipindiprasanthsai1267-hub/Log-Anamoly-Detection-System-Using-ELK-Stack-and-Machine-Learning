import random, time, datetime, uuid
#from datetime import datetime, timezone

apps = ["auth", "billing", "orders"]
users = ["alice", "bob", "charlie", "david"]
systems = ["web01", "api01"]
actions = ["login", "logout", "pay", "view"]
statuses = ["success", "failed", "unauthorized"]
log_types = ["INFO", "ERROR", "DEBUG"]

def generate_log():
    ts = datetime.datetime.utcnow().isoformat()
    #ts = datetime.datetime.now()
    #print(ts)
    #print(datetime.datetime.now())
    app = random.choice(apps)
    user = random.choice(users)
    system = random.choice(systems)
    ip = f"192.168.1.{random.randint(1,254)}"
    action = random.choice(actions)
    request_id = str(uuid.uuid4())
    session_id = str(uuid.uuid4())[:8]

    if random.random() < 0.12:
        status = random.choice(["failed", "unauthorized"])
        log_type = "ERROR"
        response_time = random.randint(2000, 5000)  # spike
    else:
        status = "success"
        log_type = "INFO"
        response_time = random.randint(100, 400)

    msg = (
        f"{ts} {log_type} {status} {action} "
        f"user={user} system={system} ip={ip} "
        f"app={app} request_id={request_id} session_id={session_id} "
        f"response_time={response_time} "
        f"msg=\"action performed\""
    )
    return msg, app

while True:
    log, app = generate_log()
    with open(f"{app}.log", "a") as f:
        f.write(log + "\n")
    time.sleep(0.15)  # high volume