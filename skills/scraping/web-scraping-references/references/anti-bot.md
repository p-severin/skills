# Diagnose access failures

Check the response with [the shared markers](../scripts/block_markers.py).
Record names, never cookie values. A vendor cookie alone can accompany
a successful page. Confirm the expected record and check challenge evidence.

| Signal | Vendor and evidence |
|---|---|
| `__cf_bm`, `cf_clearance`, `cf-mitigated: challenge` | [Cloudflare](https://developers.cloudflare.com/cloudflare-challenges/challenge-types/challenge-pages/detect-response/) |
| `datadome`, captcha-delivery.com | [DataDome](https://docs.datadome.co/docs/cookie-session-storage) |
| `_abck`, `bm_sz` | [Akamai](https://www.akamai.com/) |
| `reese84`, `incap_ses_*` | [Imperva](https://www.imperva.com/) |
| `x-kpsdk-*` | Kasada [response headers](https://urlscan.io/result/01a1afda-61a5-73ca-8556-9460ec64d4f1/) |
| `_px3`, `_pxhd` | [HUMAN (PerimeterX)](https://docs.humansecurity.com/applications/about-enforcers) |
| `aws-waf-token`, 202 with `x-amzn-waf-action: challenge` | [AWS WAF](https://docs.aws.amazon.com/waf/latest/developerguide/waf-captcha-and-challenge-actions.html) |

## Access order

Follow [approval rules](legal-ethics.md) first. Respect access denials and
rate limits. For authorized access, advance one step only with probe or
fixture evidence. Stop at the first successful step.

1. Use the TLS client from the [registry](toolbox.md).
2. Render in a browser if the data requires JavaScript.
3. For an authorized session, let the browser establish the token and
   reuse it in a same-family TLS client within the same proxy session.
4. Consider an approved paid access API.

Do not deobfuscate scripts or automate challenges.
