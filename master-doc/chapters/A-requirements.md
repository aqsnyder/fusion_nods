+++
title = "Requirements"
lead = "Numbered, so that boards, code and tests can point to them, and beside each what speaks for it today and what is still to be shown. Must, Should and Could say how much it matters. P marks what the bench prototype has to meet as well. Numbers in italics are estimates."
reads = []
+++
**Nothing has been built, so nothing has been measured.** What stands behind a requirement today comes from drawings, calculations and simulations:

{{ page_table("docs/proof.md", cls="tight states") }}

{% for part in ["System", "Latency", "Thermal channel", "Low-light channel", "Display and eyepiece", "Registration", "Power", "Mechanical", "Toughness", "Aiming", "Compliance"] %}
### {{ part }}

{{ stand(part) }}

{% endfor %}
