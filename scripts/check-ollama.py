"""Check the local service and a small non-medical inference."""
import os, json, urllib.request, sys
model=sys.argv[1] if len(sys.argv)>1 else os.getenv("OLLAMA_MODEL","llama3.2:3b")
base="http://127.0.0.1:11434"
try:
    with urllib.request.urlopen(base+"/api/tags",timeout=5) as response:
        tags=json.load(response)
    print("Ollama reachable. Installed:",", ".join(m["name"] for m in tags["models"]))
    if model not in [m["name"] for m in tags["models"]]:
        raise SystemExit("Model not installed. Run: ollama pull "+model)
    body=json.dumps({"model":model,"messages":[{"role":"user","content":"Reply in one short sentence: the local server is working."}],"stream":False,"options":{"num_predict":40}}).encode()
    req=urllib.request.Request(base+"/api/chat",body,headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=120) as response:
        print("Model returned:",json.load(response)["message"]["content"])
except OSError as e:
    raise SystemExit("Ollama unavailable: "+str(e))
