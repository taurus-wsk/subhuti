import sys
import time
from threading import Thread, Event

from openai import OpenAI


class DouBaoModel:
    def __init__(self):
        api_key = "a2f22606-078b-44b8-917b-9712f991b767"

        self.client = OpenAI(
            base_url="https://ark.cn-beijing.volces.com/api/v3",
            api_key=api_key,
        )

    def generate(self, node_str, prompt: str):

        la = LoadingAnimation()
        la.node_str = node_str
        stop_event = Event()
        t = Thread(target=la.loading_animation, args=(stop_event,), daemon=True)
        t.start()

        try:
            response = self.client.responses.create(
                model="ep-20260402225429-qb5zt",
                input=prompt
            )

            return response.output_text
        finally:
            stop_event.set()
            t.join()


class LoadingAnimation:
    def __init__(self):
        # Thread.__init__(self)
        self.node_str = "AI"

    # 加载动画
    def loading_animation(self, stop_event):
        symbols = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
        i = 0
        num: float = 0.1
        while not stop_event.is_set():
            sys.stdout.write(f'\r🤔 {self.node_str}处理中 {symbols[i]}  {num:.1f}s')
            sys.stdout.flush()
            i = (i + 1) % len(symbols)
            time.sleep(0.1)
            num = num + 0.1
        sys.stdout.write(f'\r✅ {self.node_str}完成！ {num:.1f}   \n')
        sys.stdout.flush()
