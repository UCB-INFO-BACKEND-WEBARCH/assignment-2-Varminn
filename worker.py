import os
from redis import Redis
from rq import Worker, Queue

redis_url = os.environ.get('REDIS_URL', 'redis://localhost:6379/0')
redis_conn = Redis.from_url(redis_url)

if __name__ == '__main__':
    worker = Worker([Queue(connection=redis_conn)], connection=redis_conn)
    worker.work()
