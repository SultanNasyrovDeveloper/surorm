import contextlib
import urllib.request
from time import sleep

from .settings import SurrealConfig


class SurrealConnectionTester:
    MAX_RETRIES = 10
    RETRIES_SLEEP = 10

    def __init__(self, config: SurrealConfig):
        self.config = config

    def test(self) -> bool:
        url = f'http://{self.config.host}:{self.config.port}/health'
        try:
            with urllib.request.urlopen(url, timeout=5) as response:
                return response.status == 200
        except Exception:
            return False

    def wait(self) -> bool:
        is_connected = False
        retries = 0
        while not is_connected and retries < self.MAX_RETRIES:
            with contextlib.suppress(Exception):
                is_connected = self.test()
            if not is_connected:
                # logger.info(f'Unable to connect to surrealdb. Waiting {self.RETRIES_SLEEP} sec...')
                retries += 1
                sleep(self.RETRIES_SLEEP)
        if is_connected:
            pass
            # logger.info('Surreal db connection is available.')
        return is_connected
