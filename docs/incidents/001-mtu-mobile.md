RCA: docker pull fails on mobile data (MTU blackhole)
Quick notes (for revision)
• Issue: docker pull in the VM fails with TLS handshake timeout on mobile data, works on Wi-Fi. The mobile path carries smaller packets (about 1280 bytes) than the VM sends (1500), and the "too big" error never comes back, so big packets vanish silently.
• Resolution: lower the VM MTU: sudo ip link set enp0s1 mtu 1280 (temporary, lost on restart). Or pull on Wi-Fi.
• Key test: ping -M do -s 1464 -c 3 8.8.8.8 (-M do = Don't Fragment, -s = data size, total packet = size + 28, -c 3 = 3 pings). Big fails, small works = MTU problem.
• Pattern to remember: small requests work, big transfers hang → suspect MTU.
Summary
docker pull inside the VM failed with TLS handshake timeout when the Mac was on mobile data (phone hotspot), and worked on home Wi-Fi. Root cause: the mobile network path can only carry packets of roughly 1278–1327 bytes, but the VM sends up to 1500 bytes, and the "packet too big" message never comes back. Large packets were dropped silently (a PMTU blackhole). Lowering the VM's MTU fixed it.
Impact
• Could not pull container images on mobile data; lab setup blocked until switching to Wi-Fi.
• Small traffic (ping, DNS, opening a TCP connection) still worked, so the network looked healthy at first glance.

Key terms
• MTU (Maximum Transmission Unit): the biggest packet a link carries in one piece. Default 1500 bytes.
• Path MTU: the smallest MTU on the whole route. The weakest link decides.
• Fragmentation / DF flag: fragmentation splits a big packet into smaller ones. The Don't Fragment (DF) flag forbids it, so a too-big packet is dropped instead.
• ICMP "Fragmentation needed": the message a router should send back saying "too big, shrink it".
• PMTU blackhole: that message is lost or blocked, so big packets vanish with no error.
• MSS (Maximum Segment Size): the biggest data chunk in one TCP packet, about MTU − 40 bytes.
• MSS clamping: a router rewrites the MSS in the connection's first packet so later packets fit its link. Likely why Wi-Fi works.
• PPPoE: a tunnel many broadband lines use. It takes 8 bytes, so the Wi-Fi path MTU is 1492.
• TLS handshake: the start of an HTTPS connection. The server sends its certificate in big packets, which are the ones that got dropped.
• TTL: a hop counter on each packet. A different TTL on Wi-Fi vs mobile shows a different route.
App errors seen while building orders-api
Three errors came up while writing the FastAPI app on 13 Dec. Rule to remember: 4xx is the caller's fault, 5xx is the server's fault, and only a rise in 5xx should page someone.
1.  500 Internal Server Error
    ◦ Cause: GET /orders returned {"order": order}, but order was never defined, so Python raised NameError and FastAPI returned 500.
    ◦ How to find: the traceback in the uvicorn terminal. Its last line names the error and the line number.
    ◦ Fix: add orders = [] and return orders.
    ◦ In production: the same traceback is in the app logs (kubectl logs, New Relic).
2.  422 Unprocessable Content
    ◦ Cause: the POST body had no price, which the model required. Pydantic rejected the input before your code ran.
    ◦ How to find: the response body: "loc": ["body","price"], "type": "missing" points to the exact field.
    ◦ Fix: send the field, or make it optional, or remove it from the model.
3.  "Attribute app not found in module app.main" (startup error)
    ◦ Cause: a second, empty app/app/main.py, and uvicorn run from inside app/, so it loaded the wrong file.
    ◦ How to find: cat main.py showed the real file was fine, then find ~/orders-platform -name main.py showed two files.
    ◦ Fix: rm -r ~/orders-platform/app/app, then run uvicorn app.main:app from the repo root.
