# Development

[Documentation](README.md) · [Guide](GUIDE.md)

```bash
pip install -r requirements_test.txt
python -m pytest tests -q          # protocol + WebSocket tests, no HA needed

# the card has its own harness: renders every state and prints PASS/FAIL
python3 -m http.server 8899        # from the repository root
# only the test output: the DOM also carries PASS/FAIL literals in the script source
google-chrome --headless=new --virtual-time-budget=4000 --dump-dom \
  http://127.0.0.1:8899/preview/selftest.html | python3 -c "
import html, re, sys
body = re.search(r'<pre id=\"out\">(.*?)</pre>', sys.stdin.read(), re.S).group(1)
print('\n'.join(l for l in html.unescape(body).splitlines() if l.strip()))"
python tests/mock_device.py        # mock eMS Home for local end-to-end runs
```

## Probing a real device

`tools/probe_device.py` uses the integration's own WebSocket client and decoder,
so its output is exactly what Home Assistant sees. Run it on any machine that can
reach the device (e.g. the Home Assistant host):

```bash
python tools/probe_device.py --host 192.168.1.50 --password '***' --json report.json
```

It prints the HTTP endpoints, the connection state of both streams, the first raw
frames and the decoded values – the fastest way to tell whether a stream is
"connected but silent", whether frames fail to decode, or which meter registers
are unknown.

The tests cover protobuf decoding, scaling, unknown registers, fragmented frames,
ping/pong handling, reconnects and the handshake.
