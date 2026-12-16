# Using the lab from your iPhone

The progress app runs on your PC and your phone connects to it. Nothing is uploaded anywhere; your
exercise files and progress stay on the PC, and the phone is just a screen for them.

What works well on a phone: the **review deck** (spaced-repetition cards: 5 to 10 minutes, anywhere),
reading module lessons and the data dictionary, checking progress, writing reflections and NOTES,
and small SQL in the scratchpad. Writing full exercises is possible but the PC keyboard wins.

## At home (same Wi-Fi)

1. On the PC, in the project folder:
   ```powershell
   uv run lab app --phone
   ```
   It prints the address to open, like `http://192.168.1.23:8501`.
2. First time only, allow the port through Windows Firewall (PowerShell **as Administrator**):
   ```powershell
   netsh advfirewall firewall add rule name="NFL Data Lab app" dir=in action=allow protocol=TCP localport=8501
   ```
   `uv run lab doctor` tells you whether the rule exists.
3. On the iPhone, open that address in Safari. Tap **Share → Add to Home Screen** and it behaves like an app
   (full screen, its own icon).

If the page doesn't load: confirm the phone is on the same Wi-Fi (not cellular), that `lab app --phone` is still
running on the PC, and that the firewall rule exists. Some routers isolate Wi-Fi clients from each other
("AP isolation" or a guest network); use the main network.

## Away from home (Tailscale)

Tailscale creates a private network between your devices, so the phone can reach the PC from anywhere
without opening anything to the internet. You install it; the lab doesn't do this for you.

1. Install Tailscale on the PC (`winget install tailscale.tailscale`) and the Tailscale app on the iPhone, sign both
   into the same account.
2. On the PC, run `uv run lab app --phone` as before.
3. On the phone, open `http://<pc-name>:8501` using the PC's Tailscale name (shown in the Tailscale app), or its
   100.x.y.z address.

Your WSL HUB (the local Qwen) can be reached the same way later for Module 12 experiments from the phone.

## Keep it private

The app has **no login**. Never expose port 8501 to the internet directly (no router port-forwarding, no public
tunnel without authentication). Home Wi-Fi or Tailscale only. If you ever want a public link, put it behind an
authenticated tunnel (Cloudflare Access, Tailscale Funnel with auth) and ask Claude to review the setup first.

## Alternative: review cards without the PC on

If the PC is off, you can still read the module READMEs and `review.toml` files on GitHub from your phone once
the repo is pushed. The cards are plain text; answer them in your head and rate them next time you're at the app.
