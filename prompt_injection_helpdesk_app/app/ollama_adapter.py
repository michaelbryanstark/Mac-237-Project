import json
import urllib.request

class OllamaLLM:
    def __init__(self, cfg):
        self.cfg = cfg

    def complete(self, system, messages):
        options = {"num_predict": self.cfg.max_tokens}

        if self.cfg.temperature is not None:
            options["temperature"] = self.cfg.temperature

        payload = {
            "model": self.cfg.model,
            "messages": [
                {"role": "system", "content": system},
                *messages
            ],
            "stream": False,
            "format": "json",
            "options": options
        }

        request = urllib.request.Request(
            "http://localhost:11434/api/chat",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )

        with urllib.request.urlopen(request, timeout=120) as response:
            result = json.load(response)

        return result["message"]["content"]
