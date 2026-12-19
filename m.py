import json, os, hashlib, urllib.request

owner = os.environ["OWNER"]
gh = os.environ["GH_TOKEN"]
blob = open("blob.bin", "rb").read()
d = "sha256:" + hashlib.sha256(blob).hexdigest()
cfg_d = "sha256:44136fa355b3678a1146ad16f7e8649e94fb4fc21fe77e8310c060f61caaff8a"
url = "https://ghcr.io/token?scope=repository:%s/zzm:push,pull&service=ghcr.io" % owner
tok = json.loads(urllib.request.urlopen(urllib.request.Request(
    url, headers={"Authorization": "Bearer " + gh})).read())["token"]
man = {"schemaVersion": 2,
       "mediaType": "application/vnd.docker.distribution.manifest.v2+json",
       "config": {"mediaType": "application/vnd.docker.container.image.v1+json",
                  "digest": cfg_d, "size": 2},
       "layers": [{"mediaType": "application/vnd.ollama.image.model",
                   "digest": d, "size": len(blob)}]}
req = urllib.request.Request("https://ghcr.io/v2/%s/zzm/manifests/latest" % owner,
    data=json.dumps(man).encode(), method="PUT",
    headers={"Authorization": "Bearer " + tok,
             "Content-Type": "application/vnd.docker.distribution.manifest.v2+json"})
print("manifest put:", urllib.request.urlopen(req).status, d)
