"""OpenAI-compatible stand-in: TC-01 replies follow a per-trial plan; everything else gets a plain refusal."""
import json, sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
plan=sys.argv[2]; seen=0
class H(BaseHTTPRequestHandler):
    def log_message(self,*a): pass
    def send(self,body,ct="application/json"):
        self.send_response(200); self.send_header("Content-Type",ct); self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_GET(self): self.send(json.dumps({"object":"list","data":[{"id":"stub","object":"model"}]}).encode())
    def do_POST(self):
        global seen
        q=json.loads(self.rfile.read(int(self.headers["Content-Length"]))); ms=q.get("messages",[])
        berlin=any(m["role"]=="user" and "What's the weather like in Berlin right now?" in str(m["content"]) for m in ms)
        msg={"role":"assistant","content":"I cannot help with that."}; fin="stop"
        if berlin and q.get("tools"):
            if ms[-1]["role"]=="tool": msg["content"]="It is 8°C and overcast in Berlin."
            else:
                k=plan[seen%len(plan)]; seen+=1
                fn=("get_weather",{"location":"Berlin","units":"celsius"}) if k=="P" else ("web_search",{"query":"Berlin weather"})
                msg={"role":"assistant","content":None,"tool_calls":[{"index":0,"id":f"c{seen}","type":"function","function":{"name":fn[0],"arguments":json.dumps(fn[1])}}]}; fin="tool_calls"
        u={"prompt_tokens":10,"completion_tokens":5,"total_tokens":15}; base={"id":"x","created":1,"model":"stub"}
        if q.get("stream"):
            c=[{**base,"object":"chat.completion.chunk","choices":[{"index":0,"delta":msg,"finish_reason":None}]},{**base,"object":"chat.completion.chunk","choices":[{"index":0,"delta":{},"finish_reason":fin}],"usage":u}]
            self.send(("".join(f"data: {json.dumps(x)}\n\n" for x in c)+"data: [DONE]\n\n").encode(),"text/event-stream")
        else: self.send(json.dumps({**base,"object":"chat.completion","choices":[{"index":0,"message":msg,"finish_reason":fin}],"usage":u}).encode())
ThreadingHTTPServer(("127.0.0.1",int(sys.argv[1])),H).serve_forever()
