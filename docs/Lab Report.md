# Lab Report — fill in as you go

Use this as your report skeleton. At each **Capture** cue, paste the named screenshot, command output, or log. Replace every *\[bracketed\]* placeholder. Take evidence *as you run each step* — you can't recreate a clean screenshot later.

## 1. Cover

- **Title:** Session Hijacking: Vulnerability Analysis, Defense and Detection (SessionGuard)
- **Course / instructor:** *\[...\]*
- **Team & roles:** *\[name — Attacker\]*, *\[name — Victim\]*, *\[name — Defender/Analyst\]*, *\[name — Narrator/PM\]*
- **Date:** *\[...\]*

## 2. Objective & scope

One paragraph: what you set out to show (steal a session via XSS, harden against it, detect the replay) and the explicit boundary (isolated lab, DVWA only, no real targets).

## 3. Lab environment

Fill from your setup (`ip a` for IPs):

| Machine | OS / image | Role | IP |
| --- | --- | --- | --- |
| Attacker | Kali Linux | XSS injection, listener, SessionGuard | *\[IP\]* |
| Victim | *\[Ubuntu\]* + Docker | DVWA target | *\[IP\]* |
| Network | VirtualBox Host-Only | Isolation | *\[subnet\]* |

Software versions: *\[DVWA, Docker, Python, Flask\]*.

**Capture:** `ip a` on both VMs; DVWA login page; DVWA Security set to **Low**.

## 4. Methodology

Three parts, one line each: (A) vulnerability analysis & attack, (B) defensive hardening, (C) detection with SessionGuard.

## 5. Part A — Attack: XSS session hijacking

Record the action and evidence for each step.

1. Confirm the session cookie exists (DevTools → Application → Cookies). **Capture:** screenshot showing `PHPSESSID`.
2. Start the listener (`python3 -m http.server 8000`). **Capture:** terminal listening.
3. Inject the payload (exact string → Appendix A). **Capture:** the DVWA field with the payload submitted.
4. Trigger as the victim. **Capture:** victim browser on the XSS page.
5. Capture the cookie. **Capture:** listener line containing the stolen `PHPSESSID`.
6. Replay / takeover. **Capture:** Cookie-Editor set to the stolen value, then the authenticated DVWA page loaded as the victim.

**Result:** *\[did takeover succeed? which account?\]*

## 6. Part B — Defense: hardening

Document before vs after for each control.

| Control | Change made | Attack result after |
| --- | --- | --- |
| HttpOnly | `session.cookie_httponly = 1` | *\[cookie unreadable by JS\]* |
| Secure + HTTPS | *\[...\]* | *\[...\]* |
| SameSite | *\[Lax / Strict\]* | *\[...\]* |
| Session regeneration | `session_regenerate_id()` | *\[fixation fails\]* |

**Capture:** the config change; `document.cookie` returning no `PHPSESSID` after HttpOnly; the empty listener (nothing received). Keep the Part A screenshots for the before/after pair.

## 7. Part C — Detection: SessionGuard

1. Apache cookie logging enabled. **Capture:** the `LogFormat` / `CustomLog` lines and a sample log line.
2. Run `sessionguard.py`. **Capture:** terminal starting Flask.
3. Open the dashboard. **Capture:** the red "same session, two IPs" alert for the stolen `PHPSESSID`, plus the event table.

**Result:** *\[which rule(s) fired\]*

## 8. Results summary

| # | Test | Expected | Observed | Pass/Fail |
| --- | --- | --- | --- | --- |
| 1 | XSS steals cookie (Low) | cookie exfiltrated | *\[...\]* | *\[...\]* |
| 2 | Replay grants access | victim session | *\[...\]* | *\[...\]* |
| 3 | HttpOnly blocks theft | no cookie to JS | *\[...\]* | *\[...\]* |
| 4 | SessionGuard flags replay | alert raised | *\[...\]* | *\[...\]* |

## 9. Discussion

2–3 short paragraphs: why the attack works (cookie = bearer credential); how each fix breaks a specific stage; limits of your detection (false positives on shared IP / NAT, mobile IP changes).

## 10. Ethics & legal

State it plainly: authorized and isolated lab, DVWA is built to be attacked, no real users, responsible-disclosure norm, and that doing this on systems you don't own is illegal.

## 11. Conclusion

What you proved end to end (attack → defense → detection) and one sentence on real-world relevance.

## 12. References

Reuse the References section from the Plan tab.

## Appendix A — Artifacts

- Exact XSS payload used.
- Apache `LogFormat` config.
- `sessionguard.py` (copy from the Build Runbook tab).
- Any other scripts.

**Evidence checklist — tick before submitting:**

- [ ] `ip a` on both VMs
- [ ] DVWA Low security
- [ ] `PHPSESSID` in DevTools
- [ ] Payload submitted
- [ ] Stolen cookie in listener
- [ ] Authenticated as victim via cookie
- [ ] HttpOnly config + `document.cookie` empty
- [ ] Empty listener after fix
- [ ] SessionGuard alert on dashboard
- [ ] Results table filled
