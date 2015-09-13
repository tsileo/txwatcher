import thread
import time
import json
import logging

from events import Events
import websocket

logging.basicConfig(level=logging.DEBUG)

log = logging.getLogger(__name__)


class TxWatcher(Events):
    __events__ = ['on_tx']

    def __init__(self, addresses=[]):
        self.addresses = set(addresses)
        self.events = Events()

    def on_message(self, ws, message):
        data = json.loads(message)
        log.debug("Receiving: {0}".format(data))
        self.on_tx(data)

    def on_error(self, ws, error):
        log.exception(error)

    def on_close(self, ws):
        log.critical('Closing WebSocket connection')

    def send(self, ws, msg):
        log.debug('Sending: %s', msg)
        ws.send(msg)

    def on_open(self, ws, *args):
        def run():
            for a in args:
                time.sleep(0.1)
                self.send(ws, a)
            # Ping every 30 secs so we won't get disconnected
            while 1:
                log.debug('Sending ping')
                ws.send('')
                time.sleep(30)
        thread.start_new_thread(run, ())

    def _run_forever(self, f):
        log.info('Starting Blockchain WebSocket server...')
        self.ws = websocket.WebSocketApp("wss://ws.blockchain.info/inv",
                                         on_message=self.on_message,
                                         on_error=self.on_error,
                                         on_close=self.on_close)
        self.ws.on_open = f
        self.ws.run_forever()

    def run_forever(self, on_open_callback):
        delay = 1
        while 1:
            # Trying to run_forever using an exponential backoff
            try:
                self._run_forever(on_open_callback)
            except websocket.WebSocketException, exc:
                log.exception(exc)
                log.warning('Trying to restart connection in {0} seconds...'.format(delay))
                time.sleep(delay)
                delay *= 2
            except Exception, exc:
                raise exc

    def _subscribe_to_addresses(self, ws):
        op_list = ['{"op": "addr_sub", "addr": "%s"}' % (addr, ) for addr in self.addresses]
        self.on_open(ws, *op_list)

    def subscribe_to_addresses(self, addresses=None):
        if addresses:
            self.addresses = self.addresses.union(addresses)
        self.run_forever(self._subscribe_to_addresses)

    def _subscribe_to_new_blocks(self, ws):
        self.on_open(ws, '{"op": "blocks_sub"}')

    def subscribe_to_new_blocks(self):
        self.run_forever(self._subscribe_to_new_blocks)

    def _subscribe_to_unconfirmed_tx(self, ws):
        self.on_open(ws, '{"op": "unconfirmed_sub"}')

    def subscribe_to_unconfirmed_tx(self):
        self.run_forever(self._subscribe_to_unconfirmed_tx)

if __name__ == '__main__':
    w = TxWatcher(['18eGUUxUsSetQYxJcQXEQTjSCUETEFeA4E'])
    # w.subscribe_to_addresses()
    w.subscribe_to_unconfirmed_tx()
    # w.subscribe_to_new_blocks()
