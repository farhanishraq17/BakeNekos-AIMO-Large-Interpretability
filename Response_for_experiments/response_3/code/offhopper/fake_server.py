"""CPU stand-in for vLLM's OpenAI server, only to exercise nll_probe.py / tput.py / compare.py parsing.
Response shapes follow vllm 0.30 entrypoints/openai/completion/serving.py (prompt_logprobs per choice,
logprobs.token_logprobs with echo, token_ids with return_token_ids, SSE with include_usage).
  python fake_server.py PORT [SHIFT]   SHIFT adds to every logprob (simulates a numerics change)"""
import json
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(sys.argv[1])
SHIFT = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
GEN = [0]


def lp(i):
    return -((i % 7) + 1) / 10 + SHIFT


class H(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _json(self, obj):
        b = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if self.path == "/v1/models":
            return self._json({"data": [{"id": "zai-org/GLM-5.1-FP8"}]})
        b = (f"vllm:generation_tokens_total{{a=\"b\"}} {GEN[0]}\nvllm:num_requests_running 1\n"
             f"vllm:kv_cache_usage_perc 0.1\n").encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(b)))
        self.end_headers()
        self.wfile.write(b)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        ids, mt = body["prompt"], body["max_tokens"]
        out = [(ids[-1] + k + 1) % 1000 for k in range(mt)]
        GEN[0] += mt
        if body.get("stream"):
            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.end_headers()
            for t in out:
                self.wfile.write(f"data: {json.dumps({'choices': [{'text': 'x', 'token_ids': [t], 'finish_reason': None}]})}\n\n".encode())
                self.wfile.flush()
                time.sleep(0.001)
            self.wfile.write(f"data: {json.dumps({'choices': [{'text': '', 'finish_reason': 'length'}]})}\n\n".encode())
            self.wfile.write(f"data: {json.dumps({'choices': [], 'usage': {'completion_tokens': mt}})}\n\n".encode())
            self.wfile.write(b"data: [DONE]\n\n")
            return
        plp = None
        if body.get("prompt_logprobs") is not None or body.get("echo"):
            plp = [None] + [{str(i): {"logprob": lp(i), "rank": 1}} for i in ids[1:]]
        choice = {"text": "x" * mt, "finish_reason": "length", "prompt_logprobs": plp,
                  "token_ids": out if body.get("return_token_ids") else None}
        if body.get("logprobs"):
            tl = ([None] + [lp(i) for i in ids[1:]] if body.get("echo") else []) + [-0.1] * mt
            choice["logprobs"] = {"token_logprobs": tl}
        self._json({"choices": [choice], "usage": {"completion_tokens": mt}})


ThreadingHTTPServer(("127.0.0.1", PORT), H).serve_forever()
