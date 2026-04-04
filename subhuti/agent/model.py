import sys
import time
from threading import Thread, Event

import ollama
import psutil

from subhuti.storage.config_manager import OLLAMA_MODEL


class OllamaModel:
    def __init__(self, temperature=0.1):
        self.model = OLLAMA_MODEL
        self.temperature = temperature

    def generate(self, prompt: str) -> str:
        # 纯字符串输入 → 纯字符串输出
        # 无消息格式校验！永远不报错！
        memory = psutil.virtual_memory()
        used_percent = memory.percent
        # 思考节点只需要小 ctx！大幅提速
        num_ctx = 2048
        if used_percent < 70:
            num_ctx = 3072
        elif used_percent < 85:
            num_ctx = 2048

        # 关键：改大，保证 JSON 能完整输出
        num_predict = 1024

        stop_event = Event()
        t = Thread(target=loading_animation, args=(stop_event,), daemon=True)
        t.start()

        try:
            response = ollama.generate(
                model=self.model,
                prompt=prompt,
                options={
                    "temperature": 0.6,  # 最稳定，0最守规则
                    "num_ctx": num_ctx,
                    "num_predict": num_predict,
                    "stream": False,
                    "stop": [],  # 不移除，不提前截断
                    "repeat_last_n": 0,  # 不重复
                    "repeat_penalty": 1.0,  # 不惩罚
                    "num_thread": 8,
                    "fast_think": True,
                    "think_depth": 1
                }
            )

            res = response.get("response", "").strip()
            return res
        finally:
            stop_event.set()
            t.join()


# 加载动画
def loading_animation(stop_event):
    symbols = ['⠋', '⠙', '⠹', '⠸', '⠼', '⠴', '⠦', '⠧', '⠇', '⠏']
    i = 0
    while not stop_event.is_set():
        sys.stdout.write(f'\r🤔 AI思考中 {symbols[i]}  ')
        sys.stdout.flush()
        i = (i + 1) % len(symbols)
        time.sleep(0.1)
    sys.stdout.write('\r✅ AI思考完成！    \n')
    sys.stdout.flush()
