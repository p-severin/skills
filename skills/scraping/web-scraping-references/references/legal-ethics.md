# Legal And Ethics Preflight

These notes are advisory. Do not make legal conclusions.

## Report Signals

Surface:

- robots.txt and ToS signals when practical
- login, paywall, captcha, anti-bot, or account risk
- personal data, sensitive data, or commercial-risk concerns
- rate-limit/cost concerns
- official API or permission path when visible

## Allowed without extra approval

- TLS impersonation for ordinary HTTP requests. All HTTP clients use it by default.
- lightweight browser and network inspection
- embedded JSON, XHR, REST, and GraphQL discovery
- pagination probing with small sample requests
- public endpoint payload/header inspection
- risk notes and recommendations

## Ask before escalation

- login/session reuse
- private browser profile or stored cookies
- captcha handling
- proxies, including rotation
- browser stealth and anti-detect browsers
- paid APIs
- high-rate crawling
- paywall access

## Preferred Safer Paths

- official API or export
- lower request rate
- caching and saved raw samples
- clear user decision on risk
- smallest sample needed for proof
