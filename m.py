import json, os, hashlib, urllib.request, urllib.error

owner = os.environ["OWNER"]; gh = os.environ["GH_TOKEN"]
blob = open("blob.bin", "rb").read()
d = "sha256:" + hashlib.sha256(blob).hexdigest()
cfg_d = "sha256:44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a"
print("blob digest", d, len(blob))


def req(url, data=None, method="GET", headers=None):
    h = dict(headers or {})
    try:
        r = urllib.request.urlopen(urllib.request.Request(url, data=data, method=method, headers=h), timeout=30)
        return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()
    except Exception as e:
        return "ERR", str(e).encode()


st, body = req("https://ghcr.io/token?scope=repository:%s/zzm:pull,push&service=ghcr.io" % owner,
               headers={"Authorization": "Bearer " + gh})
print("token", st, body[:150])
if st != 200:
    raise SystemExit(1)
tk = json.loads(body)["token"]

st, body = req("https://ghcr.io/v2/%s/zzm/blobs/%s" % (owner, d), method="HEAD",
               headers={"Authorization": "Bearer " + tk})
print("blob head", st)

man = {"schemaVersion": 2,
       "mediaType": "application/vnd.docker.distribution.manifest.v2+json",
       "config": {"mediaType": "application/vnd.docker.container.image.v1+json", "digest": cfg_d, "size": 2},
       "layers": [{"mediaType": "application/vnd.ollama.image.model", "digest": d, "size": len(blob)}]}
st, body = req("https://ghcr.io/v2/%s/zzm/manifests/latest" % owner,
               data=json.dumps(man).encode(), method="PUT",
               headers={"Authorization": "Bearer " + tk,
                        "Content-Type": "application/vnd.docker.distribution.manifest.v2+json"})
print("manifest put", st, body[:400])
if st not in (200, 201):
    raise SystemExit(1)
print("OK")
